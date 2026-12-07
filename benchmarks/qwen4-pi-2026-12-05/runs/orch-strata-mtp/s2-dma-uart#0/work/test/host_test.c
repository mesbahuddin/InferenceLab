/* Host test for answer.c using a fake stm32f4xx.h (in test/).
 * Simulates DMA writes + HT/TC/IDLE interrupts and checks the driver. */
#include "../answer.c"

#include <stdio.h>
#include <string.h>

/* ------------------------------------------------------------------ */
/* Fake peripherals                                                    */
/* ------------------------------------------------------------------ */

static DMA_Stream_TypeDef dma1_stream5_inst;
static DMA_TypeDef        dma1_inst;
static USART_TypeDef      usart2_inst;
static GPIO_TypeDef       gpioa_inst;
static RCC_TypeDef        rcc_inst;

DMA_Stream_TypeDef *const DMA1_Stream5 = &dma1_stream5_inst;
DMA_TypeDef        *const DMA1         = &dma1_inst;
USART_TypeDef      *const USART2       = &usart2_inst;
GPIO_TypeDef       *const GPIOA        = &gpioa_inst;
RCC_TypeDef        *const RCC          = &rcc_inst;

void NVIC_SetPriority(IRQn_Type irq, uint32_t priority) { (void)irq; (void)priority; }
void NVIC_EnableIRQ(IRQn_Type irq) { (void)irq; }

/* ------------------------------------------------------------------ */
/* Test helpers                                                        */
/* ------------------------------------------------------------------ */

static int failures = 0;

#define CHECK(cond, name) do {                                        \
    if (cond) { printf("PASS: %s\n", name); }                         \
    else { printf("FAIL: %s (line %d)\n", name, __LINE__); failures++; } \
} while (0)

/* Fake DMA position tracker (mirrors what the hardware does): writes one
 * byte into rx_buf, decrements NDTR, reloads NDTR to 256 on wrap. */
static uint32_t sim_pos; /* next write index, 0..255 */

static void sim_dma_write(uint8_t byte)
{
    rx_buf[sim_pos] = byte;
    sim_pos++;
    if (DMA1_Stream5->NDTR > 0) {
        DMA1_Stream5->NDTR--;
    }
    if (DMA1_Stream5->NDTR == 0) {
        DMA1_Stream5->NDTR = UART_RX_BUF_SIZE; /* circular reload */
    }
    if (sim_pos >= UART_RX_BUF_SIZE) {
        sim_pos = 0;
    }
}

/* NOTE: the fake HIFCR is a plain register — writing it does NOT clear the
 * matching HISR bits, so every simulation helper must reset HISR itself
 * after calling the handler (real hardware clears them on a write-1). */

/* Raise a DMA HT+TC interrupt and run the handler. */
static void sim_dma_irq(void)
{
    DMA1->HISR |= DMA_HISR_HTIF5 | DMA_HISR_TCIF5;
    DMA1_Stream5_IRQHandler();
    DMA1->HISR = 0;   /* emulate the ISR's HIFCR write-1-to-clear */
    DMA1->HIFCR = 0;
}

/* Raise ONLY the TC flag (no HT) and run the handler. */
static void sim_dma_tc_only_irq(void)
{
    DMA1->HISR |= DMA_HISR_TCIF5;
    DMA1_Stream5_IRQHandler();
    DMA1->HISR = 0;
    DMA1->HIFCR = 0;
}

/* Raise ONLY the transfer-error flag and run the handler. */
static void sim_dma_te_irq(void)
{
    DMA1->HISR |= DMA_HISR_TEIF5;
    DMA1_Stream5_IRQHandler();
    DMA1->HISR = 0;
    DMA1->HIFCR = 0;
}

/* Raise a UART line error (ORE) and run the USART handler. */
static void sim_line_error_irq(void)
{
    USART2->SR |= USART_SR_ORE;
    USART2_IRQHandler();
    USART2->SR = 0;
}

/* Raise an IDLE interrupt and run the USART handler. */
static void sim_idle_irq(void)
{
    USART2->SR |= USART_SR_IDLE;
    USART2_IRQHandler();
    USART2->SR = 0;
}

/* Reset everything between test cases. */
static void reset_all(void)
{
    memset(&dma1_stream5_inst, 0, sizeof(dma1_stream5_inst));
    memset(&dma1_inst, 0, sizeof(dma1_inst));
    memset(&usart2_inst, 0, sizeof(usart2_inst));
    memset(&gpioa_inst, 0, sizeof(gpioa_inst));
    memset(&rcc_inst, 0, sizeof(rcc_inst));
    sim_pos = 0;
    uart_rx_init(16000000u, 115200u);
}

/* ------------------------------------------------------------------ */
/* Test cases                                                          */
/* ------------------------------------------------------------------ */

/* (a) 10 bytes + IDLE -> read back correctly. */
static void test_a_simple(void)
{
    reset_all();
    uint8_t expected[10];
    for (int i = 0; i < 10; i++) {
        expected[i] = (uint8_t)(0x10 + i);
        sim_dma_write(expected[i]);
    }
    sim_idle_irq();

    CHECK(uart_rx_available() == 10, "a: available == 10");
    uint8_t got[10];
    memset(got, 0xEE, sizeof(got));
    size_t n = uart_rx_read(got, sizeof(got));
    CHECK(n == 10 && memcmp(got, expected, 10) == 0, "a: 10 bytes read back");
    CHECK(uart_rx_available() == 0, "a: empty after read");
}

/* (b) wraparound across the 256 boundary. */
static void test_b_wraparound(void)
{
    reset_all();
    uint8_t expected[300];
    for (int i = 0; i < 300; i++) {
        expected[i] = (uint8_t)(i * 7 + 3);
    }

    /* Send first 200 bytes, TC fires, read them out. */
    for (int i = 0; i < 200; i++) {
        sim_dma_write(expected[i]);
    }
    sim_dma_irq(); /* TC after a big chunk */
    uint8_t got[300];
    CHECK(uart_rx_read(got, 300) == 200, "b: first 200 read");
    CHECK(memcmp(got, expected, 200) == 0, "b: first 200 contents");

    /* Now DMA wraps past 256 while we send 100 more, with HT/TC firing
     * every 128 bytes (here: two bursts of 50 + 50). */
    for (int i = 200; i < 250; i++) sim_dma_write(expected[i]);
    for (int i = 250; i < 300; i++) sim_dma_write(expected[i]);
    sim_dma_irq();
    sim_idle_irq();

    CHECK(uart_rx_available() == 100, "b: 100 available after wrap");
    size_t n = uart_rx_read(got, sizeof(got));
    CHECK(n == 100, "b: second batch length");
    CHECK(memcmp(got, expected + 200, 100) == 0, "b: wrapped contents");
}

/* (c) partial reads with small max. */
static void test_c_partial_reads(void)
{
    reset_all();
    uint8_t expected[50];
    for (int i = 0; i < 50; i++) {
        expected[i] = (uint8_t)(0xA0 + i);
        sim_dma_write(expected[i]);
    }
    sim_idle_irq();

    uint8_t got[64];
    CHECK(uart_rx_read(got, 20) == 20, "c: first partial read = 20");
    CHECK(memcmp(got, expected, 20) == 0, "c: first partial contents");
    CHECK(uart_rx_available() == 30, "c: 30 left");
    CHECK(uart_rx_read(got, 100) == 30, "c: second read = 30");
    CHECK(memcmp(got, expected + 20, 30) == 0, "c: second read contents");
    CHECK(uart_rx_read(got, 10) == 0, "c: empty read returns 0");
}

/* (d) overrun: >256 bytes written without reading. */
static void test_d_overrun(void)
{
    reset_all();
    /* 300 bytes arrive, ISR every 128-ish bytes, nothing is read. */
    uint8_t expected[300];
    for (int i = 0; i < 300; i++) {
        expected[i] = (uint8_t)(i ^ 0x5A);
    }
    for (int i = 0; i < 128; i++) sim_dma_write(expected[i]);
    sim_dma_irq();
    for (int i = 128; i < 256; i++) sim_dma_write(expected[i]);
    sim_dma_irq();
    for (int i = 256; i < 300; i++) sim_dma_write(expected[i]);
    sim_dma_irq();

    CHECK(uart_rx_available() == UART_RX_BUF_SIZE, "d: available clamped");
    uint32_t before = uart_rx_overruns();
    uint8_t got[64];
    CHECK(uart_rx_read(got, sizeof(got)) == 0, "d: overrun drops all data");
    CHECK(uart_rx_overruns() == before + 1, "d: overrun count incremented");
    CHECK(uart_rx_available() == 0, "d: ring resynced to empty");

    /* Fresh data after the overrun reads fine. */
    for (int i = 0; i < 5; i++) {
        expected[i] = (uint8_t)(0xF0 + i);
        sim_dma_write(expected[i]);
    }
    sim_idle_irq();
    CHECK(uart_rx_read(got, sizeof(got)) == 5 &&
          memcmp(got, expected, 5) == 0, "d: data after overrun OK");
}

/* (e) a TC-only interrupt (no HT) must still publish the data. */
static void test_e_tc_only(void)
{
    reset_all();
    uint8_t expected[128];
    for (int i = 0; i < 128; i++) {
        expected[i] = (uint8_t)(0x30 + i);
        sim_dma_write(expected[i]);
    }
    /* No HT flag at all — only TC. */
    sim_dma_tc_only_irq();

    CHECK(uart_rx_available() == 128, "e: TC-only publishes 128 bytes");
    uint8_t got[128];
    CHECK(uart_rx_read(got, sizeof(got)) == 128 &&
          memcmp(got, expected, 128) == 0, "e: TC-only data read back");

    /* 128 more bytes (the ring now wraps), again TC-only: the new half must
     * be published and readable at the wrapped indices. */
    uint8_t expected2[128];
    for (int i = 0; i < 128; i++) {
        expected2[i] = (uint8_t)(0xC0 + i);
        sim_dma_write(expected2[i]);
    }
    sim_dma_tc_only_irq();
    CHECK(uart_rx_available() == 128,
          "e: second TC-only batch published");
    CHECK(uart_rx_read(got, sizeof(got)) == 128 &&
          memcmp(got, expected2, 128) == 0, "e: second batch contents");
    CHECK(uart_rx_available() == 0, "e: empty after both reads");
    CHECK(uart_rx_overruns() == 0, "e: no overrun on TC-only path");
}

/* (f) init must program the interrupt enables and the key CR/CR3 bits. */
static void test_f_init_registers(void)
{
    reset_all();
    CHECK((DMA1_Stream5->CR & (DMA_SxCR_HTIE | DMA_SxCR_TCIE | DMA_SxCR_TEIE)) ==
          (DMA_SxCR_HTIE | DMA_SxCR_TCIE | DMA_SxCR_TEIE),
          "f: CR has HTIE|TCIE|TEIE");
    CHECK((DMA1_Stream5->CR & DMA_SxCR_CIRC) == DMA_SxCR_CIRC,
          "f: CR has CIRC");
    CHECK((DMA1_Stream5->CR & DMA_SxCR_MINC) == DMA_SxCR_MINC,
          "f: CR has MINC");
    CHECK(((DMA1_Stream5->CR >> DMA_SxCR_CHSEL_Pos) & 7u) == 4u,
          "f: CHSEL == 4 (USART2_RX)");
    CHECK((DMA1_Stream5->CR & DMA_SxCR_EN) == DMA_SxCR_EN, "f: CR has EN");
    /* In real hardware a write to HIFCR clears the matching HISR bits and
     * HIFCR reads back 0. The fake keeps the written mask instead, so this
     * checks that init wrote ALL five stream-5 clear bits. */
    CHECK((DMA1->HIFCR & (DMA_HIFCR_CFEIF5 | DMA_HIFCR_CDMEIF5 |
                          DMA_HIFCR_CTEIF5 | DMA_HIFCR_CHTIF5 |
                          DMA_HIFCR_CTCIF5)) ==
          (DMA_HIFCR_CFEIF5 | DMA_HIFCR_CDMEIF5 | DMA_HIFCR_CTEIF5 |
           DMA_HIFCR_CHTIF5 | DMA_HIFCR_CTCIF5),
          "f: init clears all stream 5 HISR flags");
    CHECK((USART2->CR3 & USART_CR3_DMAR) == USART_CR3_DMAR,
          "f: USART CR3 has DMAR");
    CHECK((USART2->CR1 & (USART_CR1_UE | USART_CR1_RE | USART_CR1_IDLEIE)) ==
          (USART_CR1_UE | USART_CR1_RE | USART_CR1_IDLEIE),
          "f: USART CR1 has UE|RE|IDLEIE");
}

/* (g) a DMA transfer error is counted separately from consumer overruns. */
static void test_g_dma_error_counter(void)
{
    reset_all();
    CHECK(uart_rx_dma_errors() == 0, "g: dma error counter starts at 0");
    CHECK(uart_rx_line_errors() == 0, "g: line error counter starts at 0");

    /* Some data flows and is consumed cleanly first. */
    uint8_t byte = 0x77;
    for (int i = 0; i < 8; i++) sim_dma_write(byte);
    sim_idle_irq();
    uint8_t got[8];
    CHECK(uart_rx_read(got, sizeof(got)) == 8, "g: pre-error data read");

    sim_dma_te_irq();
    CHECK(uart_rx_dma_errors() == 1, "g: TE sets dma_errors to 1");
    CHECK(uart_rx_overruns() == 0, "g: TE does not set overruns");

    sim_dma_te_irq();
    CHECK(uart_rx_dma_errors() == 2, "g: second TE counted");
    CHECK(uart_rx_overruns() == 0, "g: still no overrun");

    /* A UART line error goes to the line-error counter only. */
    sim_line_error_irq();
    CHECK(uart_rx_line_errors() == 1, "g: ORE sets line_errors to 1");
    CHECK(uart_rx_overruns() == 0, "g: ORE does not set overruns");
    CHECK(uart_rx_dma_errors() == 2, "g: ORE does not set dma_errors");
}

int main(void)
{
    printf("--- UART RX driver host tests ---\n");
    test_a_simple();
    test_b_wraparound();
    test_c_partial_reads();
    test_d_overrun();
    test_e_tc_only();
    test_f_init_registers();
    test_g_dma_error_counter();
    printf("--- %s (%d failures) ---\n",
           failures ? "FAILED" : "ALL TESTS PASSED", failures);
    return failures ? 1 : 0;
}