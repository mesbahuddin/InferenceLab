/* ============================================================================
 * STM32F4 UART RX driver — register-level CMSIS (no HAL, no LL)
 *
 * Hardware choice (fixed):
 *   - Peripheral : USART2
 *   - RX pin     : PA3, alternate function 7 (AF7)
 *   - DMA        : DMA1 Stream 5, Channel 4 (request mapped to USART2_RX)
 *   - Clocks     : APB1 clock frequency passed in as a parameter (pclk1_hz)
 *
 * Design:
 *   - 256-byte circular DMA buffer. DMA is the single producer of bytes,
 *     the main loop (uart_rx_read) is the single consumer.
 *   - Free-running 32-bit counters rx_head (produced) and rx_tail
 *     (consumed) make the ring unambiguous across wraparound; a
 *     single 32-bit aligned load/store on Cortex-M4 is atomic, and each
 *     counter has exactly one writer, so the structure is SPSC and
 *     lock-free without disabling interrupts.
 *   - New data is noticed via three interrupt sources: DMA half-transfer
 *     (HT, every 128 bytes), DMA transfer-complete (TC, every 256 bytes)
 *     and the USART IDLE-line interrupt (a partial buffer goes idle).
 *     HT+TC guarantee rx_update_head() runs at least every 128 bytes, so
 *     the position delta can never alias (see rx_update_head).
 * ==========================================================================*/

#include "stm32f4xx.h"

/* ------------------------------------------------------------------ */
/* Buffer and ring state                                               */
/* ------------------------------------------------------------------ */

#define UART_RX_BUF_SIZE 256u

/* Power-of-two check: the masking trick (pos & (SIZE-1)) relies on this. */
_Static_assert((UART_RX_BUF_SIZE & (UART_RX_BUF_SIZE - 1)) == 0,
               "UART_RX_BUF_SIZE must be a power of two");

/* 4-byte aligned buffer.
 * NOTE: the buffer must live in normal SRAM, NOT in CCM RAM. The F4 DMA
 * controller cannot access the Core Coupled Memory (0x10000000..0x1000FFFF),
 * so a buffer placed there would silently never receive data. (There is no
 * D-cache on the Cortex-M4F, so no cache maintenance is needed.) */
__attribute__((aligned(4)))
static uint8_t rx_buf[UART_RX_BUF_SIZE];

/* Free-running (monotonic) count of bytes produced by DMA.
 * NEVER masked; written ONLY in ISR context (rx_update_head, called from
 * DMA1_Stream5_IRQHandler and USART2_IRQHandler, which share the same
 * NVIC priority so they cannot preempt each other). */
static volatile uint32_t rx_head;

/* Free-running count of bytes consumed by the consumer.
 * Written ONLY by uart_rx_read(), i.e. main-loop context. */
static volatile uint32_t rx_tail;

/* Last DMA write position seen (0..255). ISR-only, never touched by the
 * consumer, so it needs no synchronisation. */
static uint32_t last_pos;

/* Number of times the consumer found data overwritten before reading it.
 * Means ONLY "the consumer fell behind and bytes were lost". DMA transfer
 * errors and UART line errors get their own counters below. */
static volatile uint32_t rx_overrun_count;

/* Number of DMA transfer errors (TEIF5) seen on stream 5. */
static volatile uint32_t rx_dma_error_count;

/* Number of UART line errors (ORE / NE / FE / PE) seen on USART2. */
static volatile uint32_t rx_line_error_count;

/* ------------------------------------------------------------------ */
/* Helpers                                                             */
/* ------------------------------------------------------------------ */

/* Current DMA write position inside rx_buf.
 *
 * NDTR counts remaining transfers and is reloaded to UART_RX_BUF_SIZE at
 * each (auto) reload in circular mode, so the number of bytes written since
 * the last reload is  pos = UART_RX_BUF_SIZE - NDTR.
 *
 * NDTR can be read as 0 in the transient moment when the counter has just
 * hit zero but before the hardware reloads it with 256; that would give
 * pos == 256, which is out of range, so it is folded back to 0 (the
 * position right after a full 256-byte lap is index 0 anyway). */
static uint32_t dma_write_pos(void)
{
    uint32_t ndtr = DMA1_Stream5->NDTR;
    uint32_t pos = UART_RX_BUF_SIZE - ndtr;
    if (pos >= UART_RX_BUF_SIZE) {
        pos = 0; /* NDTR read as 0 during circular reload -> wrap to 0 */
    }
    return pos;
}

/* Publish newly received DMA bytes by advancing rx_head.
 * Called from ISR context only (both DMA and USART ISR).
 *
 * delta = (pos - last_pos) mod UART_RX_BUF_SIZE  handles wraparound of the
 * DMA address. If MORE than 256 bytes arrived between two calls the delta
 * would alias (delta == 0 mod 256) and bytes would be lost — impossible in
 * practice, because DMA HT and TC interrupts fire every 128 bytes and the
 * USART IDLE interrupt additionally fires whenever the line pauses; both
 * ISRs run at the same NVIC priority so they can never delay each other.
 *
 * Both ISR entry points MUST keep the same NVIC priority (set in init):
 * if one could preempt the other, an update could be lost/reordered. */
static void rx_update_head(void)
{
    uint32_t pos = dma_write_pos();
    uint32_t delta = (pos - last_pos) & (UART_RX_BUF_SIZE - 1);
    last_pos = pos;
    rx_head += delta;
}

/* ------------------------------------------------------------------ */
/* Initialisation                                                      */
/* ------------------------------------------------------------------ */

void uart_rx_init(uint32_t pclk1_hz, uint32_t baud)
{
    /* 1. Clocks: GPIOA (AHB1), USART2 (APB1), DMA1 (AHB1). */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    RCC->APB1ENR |= RCC_APB1ENR_USART2EN;
    RCC->AHB1ENR |= RCC_AHB1ENR_DMA1EN;

    /* 2. PA3 -> alternate function mode, AF7 (USART2_TX is PA2/AF7;
     *    USART2_RX is PA3/AF7). AFR[0] covers pins 0..7. */
    GPIOA->MODER |= (3u << (2u * 3));          /* pin 3: 11 = alternate   */
    GPIOA->MODER &= ~(1u << (2u * 3 + 1));
    GPIOA->AFR[0] &= ~(0xFu << (4u * 3));      /* clear AF sel for pin 3  */
    GPIOA->AFR[0] |= (7u << (4u * 3));         /* AF7 = USART2            */
    GPIOA->PUPDR &= ~(3u << (2u * 3));         /* clear pull config        */
    GPIOA->PUPDR |= (1u << (2u * 3));          /* 01 = pull-up             */

    /* 3. Reset DMA1 Stream 5: clear EN and wait until the hardware has
     *    actually cleared it (stream must be disabled to reconfigure). */
    DMA1_Stream5->CR &= ~DMA_SxCR_EN;
    while (DMA1_Stream5->CR & DMA_SxCR_EN) {
        /* wait for clear */
    }

    /* 4. Clear every Stream 5 flag in the DMA interrupt status registers.
     *    Streams 4..7 live in the HISR/HIFCR high-stream registers, hence
     *    the DMA_HISR_*5 / DMA_HIFCR_C*5 names (real CMSIS naming). */
    DMA1->HIFCR = DMA_HIFCR_CTCIF5 | DMA_HIFCR_CHTIF5 | DMA_HIFCR_CTEIF5 |
                  DMA_HIFCR_CDMEIF5 | DMA_HIFCR_CFEIF5;

    /* 5. DMA stream configuration. */
    DMA1_Stream5->PAR  = (uint32_t)(uintptr_t)&USART2->DR; /* periph source addr */
    DMA1_Stream5->M0AR = (uint32_t)(uintptr_t)rx_buf;      /* mem destination    */
    DMA1_Stream5->NDTR = UART_RX_BUF_SIZE;        /* 256 transfers          */
    /* Channel 4 (USART2_RX request), memory increment, circular,
     * peripheral-to-memory (DIR=00), byte/byte sizes, priority high
     * (PL = 11: stream priority level, NOT a burst setting), and the
     * HT / TC / TE interrupt enables — without HTIE/TCIE/TEIE set in CR the
     * stream generates NO interrupts at all, no matter what HISR shows.
     * FCR keeps FIFO disabled (direct mode). */
    DMA1_Stream5->CR = (4u << DMA_SxCR_CHSEL_Pos) |
                       DMA_SxCR_MINC   |
                       DMA_SxCR_CIRC   |
                       DMA_SxCR_HTIE   |
                       DMA_SxCR_TCIE   |
                       DMA_SxCR_TEIE   |
                       (0u << DMA_SxCR_DIR_Pos)   |  /* p2m */
                       (0u << DMA_SxCR_PSIZE_Pos) |  /* byte */
                       (0u << DMA_SxCR_MSIZE_Pos) |  /* byte */
                       DMA_SxCR_PL;          /* PL = 11 (priority high) */
    DMA1_Stream5->FCR = 0u;                         /* FIFO direct mode     */

    /* 6. USART2 configuration: baud rate, DMA requests, idle/err ints.
     *    CR1/CR3 are ASSIGNED (not |=) so that stale bits left over from a
     *    bootloader or a previous session can never survive into this
     *    driver's configuration. */
    /* BRR with oversampling-by-16: USARTDIV = pclk / baud, we round: */
    USART2->BRR = (uint32_t)((pclk1_hz + baud / 2u) / baud);
    USART2->CR3 = USART_CR3_DMAR | USART_CR3_EIE; /* DMA rx + error interrupt */
    USART2->CR1 = USART_CR1_UE | USART_CR1_RE | USART_CR1_IDLEIE;

    /* 7. Clear any pending IDLE: read SR followed by a dummy DR read. */
    (void)USART2->SR;
    (void)USART2->DR;

    /* 8. Fresh ring state. */
    rx_head = 0;
    rx_tail = 0;
    last_pos = 0;
    rx_overrun_count = 0;
    rx_dma_error_count = 0;
    rx_line_error_count = 0;

    /* 9. Enable the DMA stream. */
    DMA1_Stream5->CR |= DMA_SxCR_EN;

    /* 10. Interrupts. The DMA stream ISR and the USART ISR get the SAME
     *     priority so neither can preempt the other (both call
     *     rx_update_head and must not interleave). */
    NVIC_SetPriority(DMA1_Stream5_IRQn, 5);
    NVIC_SetPriority(USART2_IRQn, 5);
    NVIC_EnableIRQ(DMA1_Stream5_IRQn);
    NVIC_EnableIRQ(USART2_IRQn);
}

/* ------------------------------------------------------------------ */
/* Interrupt handlers                                                  */
/* ------------------------------------------------------------------ */

void DMA1_Stream5_IRQHandler(void)
{
    uint32_t hisr = DMA1->HISR;

    /* HT and TC are tested SEPARATELY from TE and each other: a TC with no
     * HT (e.g. the consumer drained the buffer and the next lap completed
     * without an intervening HT check) must still publish the data. The
     * combined HT|TC test means a simultaneous HT+TC yields one correct
     * delta computation rather than two. */
    if (hisr & (DMA_HISR_HTIF5 | DMA_HISR_TCIF5)) {
        DMA1->HIFCR = DMA_HIFCR_CHTIF5 | DMA_HIFCR_CTCIF5;
        rx_update_head();
    }

    if (hisr & DMA_HISR_TEIF5) {
        /* DMA transfer error (e.g. FIFO/direct-mode misconfiguration).
         * This is a bus/peripheral fault, NOT a consumer overrun, so it is
         * counted separately from rx_overrun_count. */
        DMA1->HIFCR = DMA_HIFCR_CTEIF5;
        rx_dma_error_count++;
    }
}

void USART2_IRQHandler(void)
{
    uint32_t sr = USART2->SR;

    if (sr & USART_SR_IDLE) {
        /* IDLE line detected: a partial chunk has just finished arriving.
         * Clearing IDLE = read SR then read DR; with DMA running the DR
         * read is harmless (data goes to the DMA, not to us) and is the
         * mandatory IDLE-clear sequence. */
        (void)USART2->DR;
        rx_update_head();
    }

    if (sr & (USART_SR_ORE | USART_SR_NE | USART_SR_FE)) {
        /* Overrun / noise / framing / parity error. Same SR-then-DR read
         * sequence clears them; with DMA the byte still ends up (or is
         * harmlessly discarded) by hardware, nothing special is needed here.
         * A line error says nothing about the consumer keeping up, so it is
         * counted in rx_line_error_count, NOT in rx_overrun_count. */
        (void)USART2->DR;
        rx_line_error_count++;
    }
}

/* ------------------------------------------------------------------ */
/* Public API                                                          */
/* ------------------------------------------------------------------ */

/* Number of unread bytes currently in the ring (saturating). */
size_t uart_rx_available(void)
{
    uint32_t h = rx_head;
    uint32_t t = rx_tail;
    uint32_t n = h - t; /* free-running counters, unsigned wrap is fine */
    if (n > UART_RX_BUF_SIZE) {
        n = UART_RX_BUF_SIZE; /* consumer fell behind: clamp to buffer */
    }
    return (size_t)n;
}

/* Copy up to `max` received bytes into dst, return how many were copied.
 *
 * Lock-free SPSC contract:
 *   - rx_head is written ONLY by the ISRs, rx_tail ONLY here. Each
 *     counter therefore has a single writer and a single reader; a
 *     32-bit aligned load/store is atomic on Cortex-M4, so no critical
 *     section or interrupt masking is required. `volatile` prevents the
 *     compiler from caching or splitting the accesses.
 *   - __DMB() after reading rx_head orders the subsequent buffer copy
 *     after the counter load; __DMB() before publishing the new tail
 *     guarantees the copied data is observed before the consumer
 *     publishes that those slots are free (no reordering hazard).
 *
 * Limitation: with circular DMA the hardware keeps writing regardless of
 * the consumer, so overflow can only be DETECTED, never prevented. The
 * consumer must drain faster than 256 bytes per inter-arrival interval. */
size_t uart_rx_read(uint8_t *dst, size_t max)
{
    uint32_t h = rx_head;   /* single aligned 32-bit load: atomic */
    __DMB();                /* order buffer reads after head load  */
    uint32_t t = rx_tail;

    uint32_t n = h - t;

    if (n > UART_RX_BUF_SIZE) {
        /* We fell more than a full buffer behind: older data has been
         * overwritten. Drop everything and resync to "empty". */
        rx_tail = h;
        rx_overrun_count++;
        return 0;
    }

    if (n > (uint32_t)max) {
        n = (uint32_t)max;
    }
    if (n == 0) {
        return 0;
    }

    /* Up to two chunks: the read region may straddle the wrap point. */
    {
        uint32_t idx   = t & (UART_RX_BUF_SIZE - 1);
        uint32_t first = UART_RX_BUF_SIZE - idx;
        if (first > n) {
            first = n;
        }
        for (uint32_t i = 0; i < first; i++) {
            dst[i] = rx_buf[idx + i];
        }
        for (uint32_t i = first; i < n; i++) {
            dst[i] = rx_buf[i - first];
        }
    }

    /* Post-copy overwrite check.
     *
     * The pre-copy check above only proved "not more than one lap behind AT
     * ENTRY". The DMA keeps writing WHILE we copy, so it can lap the very
     * region we just read: bytes we already copied out may be garbage in the
     * buffer, and worse, publishing the tail would claim those slots as
     * consumed. Re-read the head (h2) after the copy; if more than a full
     * buffer has arrived since the tail we started from, the DMA wrapped all
     * the way around the region we were reading -> resync to "empty" and
     * report an overrun instead of publishing the tail.
     *
     * This is a BEST-EFFORT check: rx_head only advances in the HT/TC/IDLE
     * ISRs, so h2 can lag the DMA by up to a fraction of a lap and a lap that
     * completes entirely between the two loads could still slip through. With
     * circular DMA an overflow can be detected but never prevented; the only
     * real fix is to drain faster than 256 bytes per inter-arrival interval. */
    __DMB();                /* copy complete before re-reading head  */
    {
        uint32_t h2 = rx_head;
        if ((h2 - t) > UART_RX_BUF_SIZE) {
            rx_tail = h2;   /* drop the lapped region entirely */
            rx_overrun_count++;
            return 0;
        }
    }

    __DMB();                /* copy complete before publishing tail */
    rx_tail = t + n;

    return (size_t)n;
}

/* Total number of consumer overruns detected so far: the consumer fell more
 * than a full buffer behind and data was lost. Does NOT include DMA or UART
 * errors (see uart_rx_dma_errors / uart_rx_line_errors). */
uint32_t uart_rx_overruns(void)
{
    return rx_overrun_count;
}

/* Total number of DMA transfer errors (TEIF5) on stream 5. */
uint32_t uart_rx_dma_errors(void)
{
    return rx_dma_error_count;
}

/* Total number of USART2 line errors (ORE / NE / FE). */
uint32_t uart_rx_line_errors(void)
{
    return rx_line_error_count;
}