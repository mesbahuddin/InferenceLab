/* ===========================================================================
 * test/test_uart_rx.c — host-side test harness for answer.c
 *
 * Builds against test/stm32f4xx.h (a minimal mock of the ST CMSIS header)
 * and simulates the hardware side of the driver:
 *   - NDTR post-decrement on every received byte,
 *   - automatic NDTR reload in circular mode,
 *   - HT/TC flag setting in DMA1->HISR, and delivery of the stream IRQ
 *     (sim_produce_irq) when a lap completes,
 *   - IDLE flag in USART2->SR.
 * Note: DMA flow control is used (PFCTRL is NOT set — it is SDIO-only) and
 * CIRC is set, which the mock CR field reflects; T1 asserts both.
 *
 * Build & run (from the repository root):
 *   gcc -Wall -Wextra -std=c11 -Itest test/test_uart_rx.c -o test/test_uart_rx
 *   ./test/test_uart_rx
 * =========================================================================== */

#include <stdio.h>
#include <stdlib.h>

#include "stm32f4xx.h"      /* the mock (resolved via -Itest) */

/* ---- mock peripheral instances ------------------------------------------ */
RCC_TypeDef    mock_rcc;
GPIO_TypeDef   mock_gpioa;
USART_TypeDef  mock_usart2;
DMA_TypeDef    mock_dma1;

static uint32_t mock_nvic_enable[64];
static uint32_t mock_nvic_pending_cleared[64];

void NVIC_EnableIRQ(IRQn_Type irq)          { mock_nvic_enable[(int)irq] = 1u; }
void NVIC_DisableIRQ(IRQn_Type irq)         { mock_nvic_enable[(int)irq] = 0u; }
void NVIC_ClearPendingIRQ(IRQn_Type irq)    { mock_nvic_pending_cleared[(int)irq] = 1u; }
void NVIC_SetPriority(IRQn_Type irq, uint32_t pri) { (void)irq; (void)pri; }

/* ---- the driver under test (same translation unit: gives the test access
 *      to rx_buf, g_head, g_laps, g_lost and the ISRs) --------------------- */
#include "../answer.c"

/* ---- tiny check framework ------------------------------------------------ */
static int g_checks;
static int g_failures;

static void check(int cond, const char *what)
{
    g_checks++;
    if (!cond) {
        g_failures++;
        printf("  FAIL: %s\n", what);
    } else {
        printf("  ok:   %s\n", what);
    }
}

/* ---- hardware simulation -------------------------------------------------- */
static uint32_t sim_produced;   /* total bytes "received" by the DMA */

static uint8_t pattern(uint32_t i) { return (uint8_t)(i * 31u + 7u); }

/* One byte arrives: the DMA writes it at the current write position and
 * post-decrements NDTR (RM0090).  HT fires when NDTR hits half; TC fires
 * when NDTR hits 0 and NDTR reloads automatically (circular mode). */
static void sim_dma_byte(void)
{
    uint32_t i    = sim_produced++;
    uint32_t ndtr = DMA1_Stream5->NDTR;
    uint32_t pos  = (RX_BUF_SIZE - ndtr) & RX_BUF_MASK;

    rx_buf[pos] = pattern(i);                 /* DMA store to memory */

    ndtr--;                                   /* post-decrement */
    if (ndtr == RX_BUF_SIZE / 2u) {
        DMA1->HISR |= DMA_HISR_HTIF5;
    }
    if (ndtr == 0u) {
        DMA1->HISR |= DMA_HISR_TCIF5;
        ndtr = RX_BUF_SIZE;                   /* circular auto-reload */
    }
    DMA1_Stream5->NDTR = ndtr;
}

static void sim_produce(uint32_t n) { while (n-- != 0u) { sim_dma_byte(); } }

/* Emulate the hardware side of a handled DMA stream interrupt: call the
 * driver's ISR, then apply the write-1-to-clear semantics of DMA1->HIFCR
 * (the mock stores HIFCR as a plain field and does not trap the write, so
 * the flag clear is applied here — exactly the bits the handler clears). */
static void sim_run_dma_irq(void)
{
    DMA1_Stream5_IRQHandler();
    DMA1->HISR &= ~(DMA_HISR_TEIF5 | DMA_HISR_HTIF5 | DMA_HISR_TCIF5);
}

/* Produce n bytes, delivering the transfer-complete interrupt whenever a
 * lap boundary occurs (as the real NVIC/DMA would). */
static void sim_produce_irq(uint32_t n)
{
    while (n-- != 0u) {
        sim_dma_byte();
        if ((DMA1->HISR & DMA_HISR_TCIF5) != 0u) {
            sim_run_dma_irq();
        }
    }
}

/* Reset all mock hardware state (the mock does not model HIFCR writes
 * clearing HISR, so flags are cleared explicitly between tests). */
static void sim_reset_hw(void)
{
    sim_produced = 0u;
    DMA1->HISR = 0u; DMA1->LISR = 0u;
    DMA1->HIFCR = 0u; DMA1->LIFCR = 0u;
    for (int s = 0; s < 8; s++) {
        DMA1->Stream[s].CR = 0u;   DMA1->Stream[s].NDTR = 0u;
        DMA1->Stream[s].PAR = 0u;  DMA1->Stream[s].M0AR = 0u;
        DMA1->Stream[s].M1AR = 0u; DMA1->Stream[s].FCR = 0u;
    }
    USART2->SR = 0u; USART2->DR = 0u; USART2->BRR = 0u;
    USART2->CR1 = 0u; USART2->CR2 = 0u; USART2->CR3 = 0u;
    GPIOA->MODER = 0u; GPIOA->PUPDR = 0u; GPIOA->AFR[0] = 0u; GPIOA->AFR[1] = 0u;
    RCC->AHB1ENR = 0u; RCC->APB1ENR = 0u;
    for (int i = 0; i < 64; i++) {
        mock_nvic_enable[i] = 0u; mock_nvic_pending_cleared[i] = 0u;
    }
    for (uint32_t i = 0; i < RX_BUF_SIZE; i++) { rx_buf[i] = 0xA5u; }
}

/* Read `n` bytes and verify they equal pattern[expected0 .. expected0+n-1]. */
static void check_stream(uint8_t *dst, size_t n, uint32_t expected0, const char *what)
{
    int ok = 1;
    for (size_t i = 0; i < n; i++) {
        if (dst[i] != pattern(expected0 + (uint32_t)i)) { ok = 0; break; }
    }
    char buf[128];
    snprintf(buf, sizeof(buf), "%s (%zu bytes from stream pos %u)", what, n, expected0);
    check(ok, buf);
}

/* ---- tests ---------------------------------------------------------------- */

static void test_init_programs_registers(void)
{
    printf("[T1] uart_rx_init() programs the right registers\n");
    sim_reset_hw();
    uart_rx_init();

    check((RCC->AHB1ENR & RCC_AHB1ENR_GPIOAEN) != 0u, "RCC AHB1 GPIOA clock enabled");
    check((RCC->APB1ENR & RCC_APB1ENR_USART2EN) != 0u, "RCC APB1 USART2 clock enabled");

    check((GPIOA->MODER & GPIO_MODER_MODE3_Msk) == GPIO_MODER_MODE3_1,
          "PA3 in alternate-function mode (MODER3=10b)");
    check((GPIOA->AFR[0] & GPIO_AFRL_AFSEL3_Msk) == (7u << GPIO_AFRL_AFSEL3_Pos),
          "PA3 alternate function = AF7 (USART2)");
    check((GPIOA->PUPDR & GPIO_PUPDR_PUPD3_Msk) == GPIO_PUPDR_PUPD3_0,
          "PA3 pull-up configured");

    uint32_t cr = DMA1_Stream5->CR;
    check((cr & DMA_SxCR_CHSEL_Msk) == (0x4u << DMA_SxCR_CHSEL_Pos),
          "DMA CHSEL = channel 4 (USART2_RX per RM0090 Table 43)");
    check((cr & DMA_SxCR_PL_Msk) == (0x1u << DMA_SxCR_PL_Pos),
          "DMA stream priority = medium");
    check((cr & DMA_SxCR_MINC) != 0u, "DMA memory increment enabled");
    check((cr & DMA_SxCR_CIRC) != 0u, "DMA circular mode enabled");
    check((cr & DMA_SxCR_PFCTRL) == 0u,
          "DMA peripheral flow control OFF (PFCTRL=0: DMA flow control for "
          "a USART; PFCTRL=1 is SDIO-only and would ignore NDTR)");
    check((cr & DMA_SxCR_HTIE) != 0u, "DMA half-transfer interrupt enabled");
    check((cr & DMA_SxCR_TCIE) != 0u, "DMA transfer-complete interrupt enabled");
    check((cr & DMA_SxCR_TEIE) != 0u, "DMA transfer-error interrupt enabled");
    check((cr & DMA_SxCR_EN) != 0u, "DMA stream enabled");
    check((cr & (0x7u << DMA_SxCR_POSIZE_Pos)) == 0u, "DMA peripheral data size = byte");
    check((cr & (0x7u << DMA_SxCR_MSIZE_Pos)) == 0u, "DMA memory data size = byte");
    check((cr & DMA_SxCR_DIR_Msk) == 0u, "DMA direction = peripheral-to-memory");
    check((cr & DMA_SxCR_PINC) == 0u, "DMA peripheral increment off (fixed to DR)");

    check(DMA1_Stream5->NDTR == RX_BUF_SIZE, "NDTR programmed with 256");
    check(DMA1_Stream5->PAR == (uint32_t)(uintptr_t)&USART2->DR, "PAR points at USART2->DR");
    check(DMA1_Stream5->M0AR == (uint32_t)(uintptr_t)rx_buf, "M0AR points at the RX ring buffer");

    check(USART2->BRR == 139u, "BRR = round(16 MHz / 115200) = 139 (0x8B)");
    check((USART2->CR1 & (USART_CR1_RE | USART_CR1_IDLEIE | USART_CR1_UE)) ==
          (USART_CR1_RE | USART_CR1_IDLEIE | USART_CR1_UE),
          "USART CR1: RE + IDLEIE + UE set");
    check((USART2->CR1 & USART_CR1_TE) == 0u, "USART transmitter disabled (RX only)");
    check((USART2->CR3 & USART_CR3_DMAR) != 0u, "USART CR3: DMA requests enabled");

    check(mock_nvic_enable[DMA1_Stream5_IRQn] == 1u, "DMA1_Stream5_IRQn enabled in NVIC");
    check(mock_nvic_enable[USART2_IRQn] == 1u, "USART2_IRQn enabled in NVIC");
    check(mock_nvic_pending_cleared[DMA1_Stream5_IRQn] == 1u,
          "pending DMA stream-5 IRQ cleared before enabling");
}

static void test_wraparound_reads(void)
{
    printf("[T2] wraparound: write across the buffer end, read in odd chunks\n");
    sim_reset_hw();
    uart_rx_init();

    uint8_t buf[300];
    uint32_t expect = 0u;      /* next expected stream position */

    /* 1. fill 250 bytes: positions 0..249 */
    sim_produce(250u);
    check(DMA1_Stream5->NDTR == 6u, "NDTR = 256-250 = 6 after 250 bytes");
    check(uart_rx_available() == 250u, "available() == 250");

    /* 2. consume 245 of them -> consumer index sits at 245 */
    check(uart_rx_read(buf, 245u) == 245u, "read 245 bytes");
    check_stream(buf, 245u, expect, "chunk A");
    expect += 245u;

    /* 3. 20 more bytes: positions 250..255, then wrap to 0..13 (TC fired
     *    at byte 256 and NDTR reloaded; TC interrupt delivered, laps=1).
     *    Read window now straddles the buffer end. */
    sim_produce_irq(20u);
    check(DMA1_Stream5->NDTR == 242u, "NDTR reloaded and counts down (242)");
    check(uart_rx_available() == 25u, "available() == 25 across the wrap");
    check(uart_rx_read(buf, 25u) == 25u, "read 25 bytes across the wrap");
    check_stream(buf, 25u, expect, "chunk B (crosses buffer end)");
    expect += 25u;
    check(uart_rx_available() == 0u, "available() == 0 after draining");

    /* 4. more traffic with deliberately odd chunk sizes */
    sim_produce_irq(100u);
    size_t chunks1[] = { 7u, 13u, 61u, 19u };
    for (size_t c = 0; c < 4u; c++) {
        check(uart_rx_read(buf, chunks1[c]) == chunks1[c], "odd-size read");
        check_stream(buf, chunks1[c], expect, "odd chunk");
        expect += chunks1[c];
    }

    /* 5. one more end-crossing: consumer index at 114, DMA writes from 114
     *    to 255 then wraps to 0..107 (second lap boundary, IRQ delivered). */
    sim_produce_irq(250u);
    check(uart_rx_available() == 250u, "available() == 250 (second lap)");
    size_t chunks2[] = { 7u, 13u, 61u, 97u, 72u };
    for (size_t c = 0; c < 5u; c++) {
        check(uart_rx_read(buf, chunks2[c]) == chunks2[c], "odd-size read (lap 2)");
        check_stream(buf, chunks2[c], expect, "odd chunk (lap 2)");
        expect += chunks2[c];
    }
    check(uart_rx_available() == 0u, "available() == 0 after lap 2");
    check(g_lost == 0u, "no bytes lost (consumer kept up)");
    check(DMA1_Stream5->NDTR == 148u, "NDTR consistent after 620 bytes");
}

static void test_randomized_stress(void)
{
    printf("[T3] randomized stress: 300 rounds of random produce/read\n");
    sim_reset_hw();
    uart_rx_init();

    static uint8_t buf[256];
    uint32_t expect = 0u;   /* consumed stream position */
    uint32_t lag = 0u;      /* produced - consumed */

    srand(12345u);          /* deterministic */
    int rounds = 300;
    for (int r = 0; r < rounds; r++) {
        /* Keep enough ring room before producing: lag stays < 256 so the
         * consumer never laps and available() is always exact. */
        if (lag > 100u) {
            size_t avail0 = uart_rx_available();
            if (avail0 > 0u) {
                check(uart_rx_read(buf, avail0) == avail0, "drain read");
                check_stream(buf, avail0, expect, "drain chunk");
                expect += (uint32_t)avail0;
                lag = 0u;
            }
        }

        uint32_t k = 1u + ((uint32_t)rand() % 120u);
        sim_produce_irq(k);
        lag += k;                          /* <= 220 < 256 */

        size_t avail = uart_rx_available();
        size_t take = avail;
        if ((rand() & 1u) != 0u) {         /* read a smaller, odd amount */
            uint32_t skip = (uint32_t)rand() % 40u;
            take = (skip < (uint32_t)avail) ? (avail - skip) : 0u;
        }
        if (take > 0u) {
            check(uart_rx_read(buf, take) == take, "random read length");
            check_stream(buf, take, expect, "random chunk");
            expect += (uint32_t)take;
            lag -= (uint32_t)take;
        }
    }
    check(g_lost == 0u, "no overrun during stress");
    check(lag == sim_produced - expect, "bookkeeping consistent");
}

static void test_overrun_accounting(void)
{
    printf("[T4] overrun: producer laps a sleeping consumer\n");
    sim_reset_hw();
    uart_rx_init();

    static uint8_t buf[256];

    /* Produce 300 bytes without reading: lap 1 (256 bytes, TC fires and is
     * delivered), then 44 bytes of lap 2 overwrite positions 0..43 — the
     * oldest unread data. */
    sim_produce_irq(300u);
    check(DMA1_Stream5->NDTR == 212u, "NDTR = 212 after 300 produced");
    check(g_laps == 1u, "TC ISR incremented the lap counter");
    check(DMA1->HIFCR == DMA_HIFCR_CTCIF5, "TC flag cleared via HIFCR (write-1-to-clear)");

    /* The ISR does NOT account for losses any more — that is the consumer's
     * job (keeps g_head/g_lost single-writer). */
    check(g_lost == 0u, "TC ISR does not account for losses");
    check(uart_rx_available() == 256u, "available() clamped to ring capacity (256)");

    /* The first read resynchronizes g_head and counts the 44 overwritten
     * bytes; what comes out is the newest data still in the ring. */
    check(uart_rx_read(buf, 256u) == 256u, "resync read returns 256 bytes");
    check_stream(buf, 256u, 44u, "post-overrun data is the newest 256 bytes (stream 44..299)");
    check(g_lost == 44u, "consumer counted exactly 44 overwritten bytes");
    check(uart_rx_lost() == 44u, "uart_rx_lost() reports 44");
    check(uart_rx_available() == 0u, "ring drained after the resync read");

    /* The stream continues correctly from the resync point. */
    sim_produce_irq(10u);
    check(uart_rx_read(buf, 10u) == 10u, "read 10 more bytes");
    check_stream(buf, 10u, 300u, "stream continues correctly post-overrun");
    check(g_lost == 44u, "lost count stable — no new losses");
}

static void test_idle_handler(void)
{
    printf("[T5] USART2 IDLE interrupt handling\n");
    sim_reset_hw();
    uart_rx_init();

    uint8_t buf[16];
    sim_produce_irq(5u);

    /* An IDLE event with error flags set alongside it (they share the
     * SR-then-DR clear sequence). */
    USART2->SR = USART_SR_IDLE | USART_SR_ORE | USART_SR_FE | USART_SR_NE;
    USART2_IRQHandler();

    /* The handler must only READ the SR/DR pair (the mock cannot trap DR
     * reads in pure C — the SR+DR sequence itself is verified by inspection;
     * what we can verify is that the handler leaves state untouched). */
    check(USART2->SR == (USART_SR_IDLE | USART_SR_ORE | USART_SR_FE | USART_SR_NE),
          "handler does not write SR");
    check(uart_rx_available() == 5u, "ring state intact after IDLE handler");
    check(uart_rx_read(buf, 5u) == 5u, "read 5 bytes after IDLE handler");
    check_stream(buf, 5u, 0u, "bytes intact across IDLE handler");

    /* Model the hardware side of the clear: the SR+DR read sequence clears
     * IDLE (and the error flags). */
    USART2->SR = 0u;

    /* Ring keeps working afterwards. */
    sim_produce(3u);
    check(uart_rx_read(buf, 3u) == 3u, "read 3 more bytes");
    check_stream(buf, 3u, 5u, "stream continues after IDLE handler");
}

static void test_half_transfer_handler(void)
{
    printf("[T6] DMA half-transfer interrupt handling\n");
    sim_reset_hw();
    uart_rx_init();

    uint8_t buf[128];
    sim_produce(128u);
    check((DMA1->HISR & DMA_HISR_HTIF5) != 0u, "HTIF5 set when NDTR hits half");
    check(DMA1_Stream5->NDTR == 128u, "NDTR = 128 at half transfer");

    DMA1_Stream5_IRQHandler();
    check(DMA1->HIFCR == DMA_HIFCR_CHTIF5, "HT flag cleared via HIFCR");

    DMA1->HISR = 0u;   /* mock: no auto-clear on HIFCR write */
    check(uart_rx_available() == 128u, "available() == 128");
    check(uart_rx_read(buf, 128u) == 128u, "read the half buffer");
    check_stream(buf, 128u, 0u, "half-buffer contents correct");
}

static void test_edge_cases(void)
{
    printf("[T7] edge cases: empty reads, capped reads, exactly-full ring\n");
    sim_reset_hw();
    uart_rx_init();

    uint8_t buf[64];
    check(uart_rx_read(buf, 0u) == 0u, "read(max=0) returns 0");
    check(uart_rx_available() == 0u, "available() == 0 on empty ring");
    check(uart_rx_read(buf, 16u) == 0u, "read on empty ring returns 0");

    sim_produce(10u);
    check(uart_rx_read(buf, 4u) == 4u, "capped read: 4 of 10");
    check(uart_rx_read(buf, 100u) == 6u, "read larger than available returns 6");
    check(uart_rx_available() == 0u, "ring drained");

    /* Exactly-full case: a full lap produced with nothing consumed reports
     * the FULL 256 available (absolute producer count, no ambiguity). */
    static uint8_t big[256];
    sim_produce_irq(256u);
    check(uart_rx_available() == 256u, "exactly-full ring reports 256");
    check(g_lost == 0u, "no losses at the exactly-full boundary");
    check(uart_rx_read(big, 256u) == 256u, "read the full lap");
    check_stream(big, 256u, 10u, "full-lap contents correct");
    check(uart_rx_available() == 0u, "ring empty again");

    /* The stream keeps going afterwards. */
    sim_produce_irq(1u);
    check(uart_rx_available() == 1u, "next byte available");
    check(uart_rx_read(buf, 1u) == 1u, "read the next byte");
    /* 10 + 256 = 266 bytes were produced before it. */
    check(buf[0] == pattern(266u), "byte is stream position 266");
}

static void test_multi_lap_overrun_resync(void)
{
    printf("[T8] overrun by more than one lap, then keep-up across more laps\n");
    sim_reset_hw();
    uart_rx_init();

    static uint8_t buf[256];

    /* Sleep for 700 bytes: two full laps complete (IRQs delivered, laps=2)
     * and 188 bytes of lap 3 arrive — the consumer reads nothing. */
    sim_produce_irq(700u);
    check(g_laps == 2u, "two laps completed and delivered");
    check(uart_rx_available() == 256u, "available() clamped to 256 after 2-lap overrun");

    /* Resync: the oldest 444 bytes were overwritten; the read exposes the
     * newest 256 (stream 444..699). */
    check(uart_rx_read(buf, 256u) == 256u, "resync read returns 256 bytes");
    check_stream(buf, 256u, 444u, "post-overrun data is the newest 256 bytes");
    check(g_lost == 444u, "lost == 444 counted once at resync");
    check(uart_rx_lost() == 444u, "uart_rx_lost() == 444");
    uint32_t expect = 700u;    /* consumed stream position */

    /* Now keep up across six further full laps: every byte is read before
     * the next lap starts, so the lost count must stay at 444 and every
     * chunk must match the transmitted pattern. */
    for (int lap = 0; lap < 6; lap++) {
        sim_produce_irq(RX_BUF_SIZE);
        check(uart_rx_available() == RX_BUF_SIZE, "full lap available");
        check(uart_rx_read(buf, RX_BUF_SIZE) == RX_BUF_SIZE, "drain full lap");
        check_stream(buf, RX_BUF_SIZE, expect, "keep-up lap contents correct");
        expect += RX_BUF_SIZE;
    }
    check(g_lost == 444u, "lost count stable across further laps (no new overruns)");
    check(uart_rx_available() == 0u, "ring drained");
    check(g_laps == 8u, "lap counter consistent (2 + 6)");
}

static void test_transfer_error_restart(void)
{
    printf("[T9] transfer error: hardware clears EN, handler restarts stream\n");
    sim_reset_hw();
    uart_rx_init();

    uint8_t buf[8];

    /* Emulate the hardware: on a transfer error the DMA clears CR.EN (the
     * stream halts) and raises TEIF5. */
    DMA1_Stream5->CR &= ~DMA_SxCR_EN;
    DMA1->HISR |= DMA_HISR_TEIF5;

    DMA1_Stream5_IRQHandler();

    check((DMA1_Stream5->CR & DMA_SxCR_EN) != 0u, "TE handler re-enabled the stream (EN=1)");
    check(DMA1->HIFCR == DMA_HIFCR_CTEIF5, "TE flag cleared via HIFCR");
    check((DMA1_Stream5->CR & DMA_SxCR_CIRC) != 0u, "circular mode preserved across restart");
    DMA1->HISR = 0u;   /* mock: no auto-clear on HIFCR write */

    /* Reception continues from the current NDTR/M0AR. */
    sim_produce_irq(8u);
    check(uart_rx_read(buf, 8u) == 8u, "read 8 bytes after TE restart");
    check_stream(buf, 8u, 0u, "stream intact across TE restart");
}

int main(void)
{
    printf("uart_rx host tests (mock CMSIS, NDTR simulation)\n");
    test_init_programs_registers();
    test_wraparound_reads();
    test_randomized_stress();
    test_overrun_accounting();
    test_idle_handler();
    test_half_transfer_handler();
    test_edge_cases();
    test_multi_lap_overrun_resync();
    test_transfer_error_restart();

    printf("\n%d checks, %d failures\n", g_checks, g_failures);
    if (g_failures == 0) {
        printf("ALL TESTS PASSED\n");
        return 0;
    }
    printf("TEST FAILURES\n");
    return 1;
}