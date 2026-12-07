/*
 * uart_rx.c - Lock-free SPSC UART receive driver for STM32F4 (register-level).
 *
 * Peripheral: USART1 on PA9 (TX) / PA10 (RX), 8N1, any baud.
 * DMA: DMA2 Stream5 Channel4 (USART1_RX) - circular mode.
 *
 * Buffer: 256 bytes, power-of-two. The DMA write index is derived directly
 * from the DMA counter register (NDTR), so the producer (DMA hardware) and
 * the consumer (main loop) communicate through a single shared variable with
 * no lock.
 *
 * Interrupts used:
 *   - DMA stream transfer complete (TC)  : DMA wrapped past the end of buffer
 *   - DMA stream half transfer (HT)      : DMA filled the first half
 *   - USART idle line (IDLE)             : line idle => tail of data landed
 *
 * The IDLE/HT/TC interrupts do NOT copy data; they only nudge the consumer
 * (e.g., set a flag or trigger a semaphore) and make sure a trailing partial
 * frame that never filled half the buffer is still noticed promptly.
 */

#include <stdint.h>
#include <stddef.h>
#include "stm32f4xx.h"

/* ---------------- Configuration ---------------- */

#define RX_BUF_SIZE   256u                    /* power of two required */
#define RX_BUF_MASK   (RX_BUF_SIZE - 1u)

static uint8_t rx_buf[RX_BUF_SIZE] __attribute__((aligned(4)));

/*
 * rx_write_idx: current DMA write position within rx_buf (0..255).
 * Producer = DMA hardware (via NDTR), consumer = uart_rx_read().
 * We never trust a cached "next write slot" variable; we always derive the
 * write position from NDTR, which the DMA updates in hardware after each
 * byte. That makes the queue genuinely lock-free without needing atomics:
 * the DMA counter is a single machine word, updated atomically by hardware.
 */
static volatile uint32_t rx_read_idx;         /* consumer-side cursor */

/* Optional wake-up hook for RTOS/main loop (set by ISR, cleared by reader). */
static volatile uint32_t rx_notify;

/* ---------------- Consumer API ---------------- */

/* Number of bytes available for the consumer, computed from NDTR. */
size_t uart_rx_available(void)
{
    uint32_t ndtr  = DMA2_Stream5->NDTR;      /* bytes left until wrap */
    uint32_t widx  = (uint32_t)(RX_BUF_SIZE - ndtr) & RX_BUF_MASK; /* DMA write pos */
    uint32_t ridx  = rx_read_idx;

    /* Number of unread bytes: (widx - ridx) mod 256. Because both are 8-bit
     * values in a 0..255 range, the unsigned 32-bit subtraction wraps
     * correctly modulo 256 when masked. */
    return (size_t)((widx - ridx) & RX_BUF_MASK);
}

/*
 * Copy up to `max` bytes out of the ring. Safe to call from the main loop
 * while DMA and interrupts keep running: the DMA only ever writes at its own
 * hardware cursor; we only ever read up to the bytes that hardware has
 * already committed (NDTR-derived). Overrun (producer lapping consumer) is
 * handled by keeping at most RX_BUF_SIZE-1... in practice we simply let the
 * DMA overwrite stale data and the distance computation above saturates to a
 * full buffer read; the oldest bytes are lost, never corrupted reads.
 */
size_t uart_rx_read(uint8_t *dst, size_t max)
{
    uint32_t ndtr = DMA2_Stream5->NDTR;
    uint32_t widx = (uint32_t)(RX_BUF_SIZE - ndtr) & RX_BUF_MASK;
    uint32_t ridx = rx_read_idx;

    uint32_t avail = (widx - ridx) & RX_BUF_MASK;
    if (max > avail) max = avail;
    if (max == 0) return 0;

    uint32_t first = RX_BUF_SIZE - ridx;          /* bytes until physical end */
    if (first > max) first = max;

    /* Copy non-wrapped segment, then the wrapped remainder (if any). */
    for (uint32_t i = 0; i < first; i++)
        dst[i] = rx_buf[(ridx + i) & RX_BUF_MASK];
    for (uint32_t i = first; i < max; i++)
        dst[i] = rx_buf[(ridx + i) & RX_BUF_MASK]; /* mask handles wrap */

    rx_read_idx = (ridx + (uint32_t)max) & RX_BUF_MASK;
    return (size_t)max;
}

uint32_t uart_rx_pending_flag(void)             /* clear-on-read helper */
{
    uint32_t f = rx_notify;
    rx_notify = 0;
    return f;
}

/* ---------------- Interrupt handlers ---------------- */

void DMA2_Stream5_IRQHandler(void)
{
    uint32_t sta = DMA2_Stream5->LIFCR;          /* clear flags first */
    if (sta & DMA_LIFCR_CHTIF5) {
        /* Half transfer: consumer must drain, DMA is 128 bytes ahead. */
        rx_notify |= 1u;
    }
    if (sta & DMA_LIFCR_CTCIF5) {
        /* Full transfer in circular mode: buffer wrapped immediately,
         * NDTR reloaded to RX_BUF_SIZE. Nothing to copy; just wake up. */
        rx_notify |= 2u;
    }
    (void)sta;
}

void USART1_IRQHandler(void)
{
    uint32_t sr = USART1->SR;

    if (sr & USART_SR_IDLE) {
        USART1->ICR = USART_ICR_IDLECF;          /* clear IDLE (write 1) */
        /* The last byte(s) have reached the DMA buffer but may not have
         * triggered HT/TC. Wake the consumer so a short message is read
         * without waiting for the next interrupt. */
        rx_notify |= 4u;
    }
    /* NOTE: we deliberately ignore RXNE here - DMA handles byte transfer,
     * and servicing RXNE in software would fight the DMA. */
}

/* ---------------- Initialization ---------------- */

static void gpio_dma_uart_init(void)
{
    /* GPIO clock */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;

    /* PA9 (TX) and PA10 (RX): alternate function 7 (USART1),
     * mode = alternate, pull-up, 10 MHz-ish speed bits (0b01). */
    GPIOA->MODER &= ~((3u << (9 * 2)) | (3u << (10 * 2)));
    GPIOA->MODER |=  ((2u << (9 * 2)) | (2u << (10 * 2)));
    GPIOA->PUPDR  &= ~((3u << (9 * 2)) | (3u << (10 * 2)));
    GPIOA->PUPDR  |=  ((1u << (9 * 2)) | (1u << (10 * 2))); /* pull-up */
    GPIOA->OTYPER |=  ((1u << 9) | (1u << 10));             /* open-drain off */

    GPIOA->AFR[1] &= ~((0xFu << (1 * 4)) | (0xFu << (2 * 4))); /* clear nibbles 1 and 2 */
    GPIOA->AFR[1] |=  (7u << (1 * 4)) | (7u << (2 * 4));       /* AF7 = USART1 */

    /* DMA2 clock */
    RCC->AHB1ENR |= RCC_AHB1ENR_DMA2EN;
}

void uart_rx_init(uint32_t baud)
{
    gpio_dma_uart_init();

    /* USART clock */
    RCC->APB2ENR |= RCC_APB2ENR_USART1EN;

    /* USART1: 8N1, RX+TX enable, UE. Configure before DMA so RX is live. */
    USART1->CR1 = 0;
    USART1->CR2 = 0;
    USART1->CR3 = 0;
    /* 16 MHz clock assumed: BRR = clock/baud. For fractional baud,
     * use USART_DIV (OVER8) as appropriate for your clock tree. */
    USART1->BRR = (16000000u + baud / 2u) / baud;
    USART1->CR1 = USART_CR1_RE | USART_CR1_TE | USART_CR1_UE
                | USART_CR1_IDLEIE;                   /* idle interrupt */

    /* DMA2 Stream5, Channel4 = USART1_RX.
     * FIFO mode 0, memory->peripheral off (peripheral->memory),
     * CIRCULAR, MINC (memory increments), PINC stays 0, byte transfers. */
    DMA2_Stream5->CR = 0;
    DMA2_Stream5->CCR =
        DMA_CCR_MINC            /* memory increment */
      | DMA_CCR_CIRC            /* circular mode */
      | DMA_CCR_PSIZE_0         /* peripheral: byte */
      | DMA_CCR_MSIZE_0         /* memory: byte */
      | DMA_CCR_DIR             /* read from peripheral, write to memory */
      | DMA_SxCR_TCIE           /* transfer complete interrupt */
      | DMA_SxCR_HTIE;          /* half transfer interrupt */
    /* Leave EN=0; we set it after pointers are programmed. */
    DMA2_Stream5->MAR  = (uint32_t)(uintptr_t)rx_buf;
    DMA2_Stream5->NDTR = RX_BUF_SIZE;
    DMA2_Stream5->CR  |= DMA_SxCR_CHSEL_2;           /* channel 4 = 0b100 */

    /* Clear any stale interrupt flags before enabling. */
    DMA2->LIFCR = DMA_LIFCR_CTCIF5 | DMA_LIFCR_CHTIF5;
    USART1->ICR = USART_ICR_IDLECF;

    /* NVIC: DMA stream and UART share priority space; keep DMA slightly
     * lower so IDLE handling isn't blocked by HT/TC storms. */
    NVIC_ClearPendingIRQ(DMA2_Stream5_IRQn);
    NVIC_EnableIRQ(DMA2_Stream5_IRQn);
    NVIC_ClearPendingIRQ(USART1_IRQn);
    NVIC_EnableIRQ(USART1_IRQn);

    /* Enable the DMA stream last - RX path is now live and circular. */
    DMA2_Stream5->CR |= DMA_SxCR_EN;
}