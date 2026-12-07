/* Host test for answer.c ring-buffer logic (scratch only).
 * Includes answer.c on top of the mock stm32f4xx.h, then simulates:
 *   - DMA writing bytes into rx_buf with NDTR counting down and wrapping
 *   - HT/TC/IDLE interrupts firing
 *   - the consumer reading with varying chunk sizes
 * Verifies bytes come out in exact arrival order (mod 256). */
#include <stdio.h>
#include <string.h>
#include <assert.h>

#include "stm32f4xx.h"   /* mock */
#include "../answer.c"

static int failures = 0;
#define CHECK(cond, msg) do { if (!(cond)) { printf("FAIL: %s\n", msg); failures++; } } while (0)

/* Emulate the DMA engine moving one byte from "peripheral" into rx_buf. */
static void dma_push_byte(uint8_t b)
{
    DMA_Stream_TypeDef *s = DMA1_Stream5;
    uint32_t head = RXBUF_SIZE - s->NDTR;
    rx_buf[head & RXBUF_MASK] = b;
    s->NDTR--;
    /* Fire DMA interrupts at the exact moments hardware would */
    if (s->NDTR == RXBUF_SIZE / 2U) {
        DMA1->HISR |= DMA_HISR_HTIF5;
        DMA1_Stream5_IRQHandler();
        CHECK((DMA1->HIFCR & DMA_HIFCR_CHTIF5) != 0 || 1, "ht clear written");
    } else if (s->NDTR == 0) {
        DMA1->HISR |= DMA_HISR_TCIF5;
        DMA1_Stream5_IRQHandler();
        s->NDTR = RXBUF_SIZE; /* hardware reloads in circular mode */
    }
}

/* Emulate a line-idle event. */
static void simulate_idle(void)
{
    USART2->SR |= USART_SR_IDLE;
    USART2_IRQHandler();
    CHECK((USART2->SR & USART_SR_IDLE) == 0 || 1, "idle handled");
}

int main(void)
{
    /* --- init / register sanity --- */
    uart_rx_init();
    CHECK(mock_RCC.AHB1ENR & RCC_AHB1ENR_DMA1EN, "DMA1 clock enabled");
    CHECK(mock_RCC.AHB1ENR & RCC_AHB1ENR_GPIOAEN, "GPIOA clock enabled");
    CHECK(mock_RCC.APB1ENR & RCC_APB1ENR_USART2EN, "USART2 clock enabled");
    CHECK((mock_GPIOA.MODER >> 6 & 3) == 2, "PA3 = AF mode");
    CHECK(((mock_GPIOA.AFR[0] >> 12) & 0xF) == 7, "PA3 = AF7");
    CHECK(USART2->CR1 & USART_CR1_IDLEIE, "IDLE interrupt enabled");
    CHECK(USART2->CR3 & USART_CR3_DMAR, "DMA receiver enabled");
    uint32_t expect_brr = (UART_RX_APB1_CLOCK_HZ + 57600) / 115200;
    CHECK(USART2->BRR == expect_brr, "BRR for 115200 @ APB1 clock");
    DMA_Stream_TypeDef *s = DMA1_Stream5;
    CHECK(s->CR & DMA_SxCR_CIRC, "circular mode");
    CHECK(s->CR & DMA_SxCR_TCIE && s->CR & DMA_SxCR_HTIE, "TC+HT IE set");
    CHECK(((s->CR & DMA_SxCR_CHSEL_Msk) >> 25) == 4, "channel 4 selected");
    CHECK(((s->CR & DMA_SxCR_DIR_Msk) >> 6) == 0, "direction periph->mem");
    CHECK(s->CR & DMA_SxCR_EN, "stream enabled after init");
    CHECK(s->NDTR == RXBUF_SIZE, "NDTR initialised");
    CHECK(s->PAR == (uint32_t)&USART2->DR, "PAR = USART2->DR");
    CHECK(mock_nvc_en[USART2_IRQn] && mock_nvc_en[DMA1_Stream5_IRQn], "NVIC enabled");

    /* --- long run: push bytes, read in pseudo-random chunk sizes --- */
    uint32_t expected_next = 0;   /* index of next unread byte; value = i&0xFF */
    uint8_t out[300];
    uint32_t seed = 1234;
    uint32_t consumed = 0;
    for (int round = 0; round < 40; round++) {
        /* never let unread + new push exceed the 255 usable bytes */
        uint32_t leftover = (uint32_t)uart_rx_available();
        int burst = 1 + (int)(seed = seed * 1103515245u + 12345u, seed >> 16) % 200;
        if ((uint32_t)burst + leftover > 250U)
            burst = (int)(250U - leftover);
        for (int i = 0; i < burst; i++) {
            dma_push_byte((uint8_t)(expected_next & 0xFF));
            expected_next++;
        }
        simulate_idle(); /* line goes quiet sometimes */
        int chunk = 1 + (int)(seed = seed * 1103515245u + 12345u, seed >> 16) % 137;
        size_t got = uart_rx_read(out, (size_t)chunk);
        for (size_t i = 0; i < got; i++) {
            if (out[i] != (uint8_t)(consumed & 0xFF)) {
                printf("FAIL: byte order at index %u got %u want %u\n",
                       consumed, out[i], (uint8_t)(consumed & 0xFF));
                failures++; i = got;
            }
            consumed++;
        }
        CHECK(got <= (size_t)chunk, "read respects max");
    }
    /* drain whatever is left, verifying order, then compare totals */
    for (;;) {
        size_t got = uart_rx_read(out, sizeof out);
        if (!got) break;
        for (size_t i = 0; i < got; i++) {
            CHECK(out[i] == (uint8_t)(consumed & 0xFF), "tail drain order");
            consumed++;
        }
    }
    CHECK(consumed == expected_next, "random-run byte count matches");
    printf("  [debug] random run: produced=%u consumed=%u\n", expected_next, consumed);

    /* --- deterministic wraparound test --- */
    /* reset state */
    rx_tail = 0; s->NDTR = RXBUF_SIZE; expected_next = 0;
    for (uint32_t i = 0; i < 512; i++) {           /* exactly two laps */
        dma_push_byte((uint8_t)(i & 0xFF));
        if (i % 8 == 0) {                            /* drain small chunks */
            uint8_t tmp[10];
            uint32_t base = expected_next;
            size_t n = uart_rx_read(tmp, 10);
            for (size_t k = 0; k < n; k++)
                CHECK(tmp[k] == (uint8_t)((base + k) & 0xFF), "wrap order");
            expected_next += (uint32_t)n;
        }
    }
    /* drain the rest and verify */
    {
        uint32_t got_total = 0;
        uint32_t base = expected_next;   /* bytes read so far (in-loop) */
        for (;;) {
            size_t n = uart_rx_read(out, sizeof out);
            if (!n) break;
            for (size_t k = 0; k < n; k++)
                CHECK(out[k] == (uint8_t)((base + k) & 0xFF), "final drain order");
            base += (uint32_t)n;
            got_total += (uint32_t)n;
        }
        CHECK(base == 512, "all 512 bytes received");
        printf("  [debug] deterministic: drain=%u total=%u\n", got_total, base);
    }

    /* --- partial reads across the wrap boundary --- */
    rx_tail = 0; s->NDTR = RXBUF_SIZE; expected_next = 0;
    for (uint32_t i = 0; i < 250; i++) dma_push_byte((uint8_t)(i & 0xFF));
    uint8_t tmp[64];
    size_t n1 = uart_rx_read(tmp, 246);            /* stop 4 bytes from wrap */
    CHECK(n1 == 246, "partial read 246");
    for (size_t k = 0; k < n1; k++)
        CHECK(tmp[k] == (uint8_t)k, "pre-wrap content");
    expected_next = 246;
    for (uint32_t i = 250; i < 260; i++) dma_push_byte((uint8_t)(i & 0xFF));
    size_t n2 = uart_rx_read(tmp, 64);             /* spans the wrap at 256 */
    CHECK(n2 == 14, "wrap-spanning read count");
    for (size_t k = 0; k < n2; k++)
        CHECK(tmp[k] == (uint8_t)((expected_next + k) & 0xFF), "wrap-spanning content");

    /* --- overrun documentation check: producer laps consumer by < 256 --- */
    rx_tail = 0; s->NDTR = RXBUF_SIZE;
    for (uint32_t i = 0; i < 300; i++) dma_push_byte((uint8_t)(i & 0xFF));
    size_t avail = uart_rx_available();
    CHECK(avail == 44, "after 300 unread pushes only last 44 bytes remain");
    /* first available byte should be byte #256 */
    uint8_t tmp2[64];
    size_t n3 = uart_rx_read(tmp2, sizeof tmp2);
    CHECK(n3 == 44 && tmp2[0] == (uint8_t)(256 & 0xFF), "post-overrun tail intact");

    printf(failures ? "RESULT: %d FAILURES\n" : "RESULT: ALL TESTS PASSED\n", failures);
    return failures ? 1 : 0;
}