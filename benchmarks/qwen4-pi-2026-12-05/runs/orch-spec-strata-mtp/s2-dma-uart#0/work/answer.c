/* ===========================================================================
 * answer.c — Lock-free single-producer/single-consumer UART RX driver
 *
 * Target : STM32F411 / STM32F407 (Cortex-M4), register-level CMSIS only.
 * Periph : USART2 on pins PA2 (TX, unused here) / PA3 (RX), AF7.
 * DMA    : DMA1 Stream 5, Channel 4.
 *          RM0090 Rev 23 Table 43 ("DMA1 request mapping", Channel 4 row):
 *            Stream0=UART5_RX  Stream1=USART3_RX  Stream2=UART4_RX
 *            Stream3=USART3_TX Stream4=UART4_TX   Stream5=USART2_RX
 *            Stream6=USART2_TX Stream7=UART5_TX
 *          RM0383 Rev 4 Table 27 (STM32F411xC/E) gives the same mapping:
 *          Channel 4 / Stream 5 = USART2_RX.  (Stream 2 / Channel 4 is
 *          UART4_RX — a different peripheral.)  Stream 5 lives in the
 *          DMA1 "high" register half, so its interrupt flags are in
 *          HISR/HIFCR, not LISR/LIFCR (those cover streams 0..3 only).
 *
 * Model (SPSC, lock-free):
 *   - Producer = DMA hardware.  It owns the buffer contents and the DMA
 *     counter NDTR.  The driver NEVER writes the write index in software;
 *     it is always derived from DMA1_Stream5->NDTR, so exactly one agent
 *     (the DMA) advances it.
 *   - Consumer = main loop, via uart_rx_read()/uart_rx_available().  It
 *     owns g_rd (ring index) and g_ctot (monotonic bytes consumed).
 *   - The DMA ISR owns the lap counter g_laps, the DMA-side overrun event
 *     counter g_ovr and the DMA-side notification counter g_dma_evt.
 *   - The USART ISR owns g_usart_evt (IDLE notifications) and g_uart_err.
 *   Every shared variable has exactly ONE writer context; no variable is
 *   written from two contexts, so no lock and no interrupt disabling is
 *   ever needed.  All shared variables are single aligned 32-bit words
 *   (single-copy atomic on Cortex-M4).
 *
 * Overrun detection (consumer falls behind):
 *   With only NDTR + a ring index, "empty" and "exactly 256 pending" are
 *   indistinguishable.  This driver removes that ambiguity and makes
 *   consumer overrun detectable:
 *     - The DMA TC interrupt increments g_laps once per completed 256-byte
 *       lap, so the consumer can compute the TOTAL bytes produced
 *       (g_laps*256 + bytes-in-current-lap) and hence the true number of
 *       unread bytes, including the exactly-256 case (reported as 256,
 *       not 0).
 *     - Absolute unread U = produced - g_ctot.  U > 256 means the DMA has
 *       overwritten at least (U - 256) bytes the consumer never read: a
 *       real overrun.  It is detected in two places:
 *         * the DMA ISR at every HT/TC checkpoint (so it is also caught
 *           when the application never reads), and
 *         * uart_rx_read() itself, which then resynchronises g_rd to the
 *           oldest surviving byte and skips the lost bytes in the
 *           accounting, so the stream stays aligned afterwards.
 *     - Reporting: uart_rx_overrun() returns a BOOLEAN — 1 if at least one
 *       overrun happened since the last uart_rx_clear_overrun(), else 0.
 *       Multiple events coalesce, and the ISR-side and read()-side
 *       detections of the SAME lost-data episode never double-report.
 *       uart_rx_clear_overrun() acknowledges all pending indications.
 *   Remaining limitation — hard limit of lap counting: g_laps is only
 *   updated at TC interrupt SERVICE time.  If the TC ISR is delayed longer
 *   than one full lap (256 byte-times), or if two laps complete between two
 *   services (HT/TC flag folding), a lap is LOST: g_laps under-counts,
 *   the consumer under-reports (it never over-reports), and that particular
 *   data loss is not detected — the overrun checks themselves run on the
 *   same under-counted total.  A consumer that drains faster than the line
 *   (ISR latency << 256 byte-times) can never hit this.  Full discussion in
 *   answer.md ("Hard limit of lap counting").
 * =========================================================================== */

#include "stm32f4xx.h"
#include <stddef.h>
#include <stdint.h>
#include <string.h>

/* APB1 (USART2) clock in Hz.  Override with -D if your clock tree differs,
 * e.g. -DUART_RX_PCLK1_HZ=25000000 for a 25 MHz APB1. */
#ifndef UART_RX_PCLK1_HZ
#define UART_RX_PCLK1_HZ 16000000UL
#endif

#define RXBUF_SIZE 256u
#define RXBUF_MASK (RXBUF_SIZE - 1u)          /* power of two -> cheap wrap */

/* Stream-5 interrupt/flag mask used by the ISR (HISR = status, HIFCR =
 * clear-on-write-1; stream 5 is in the high half of DMA1). */
#define RX_DMA_FLAGS (DMA_HISR_TCIF5 | DMA_HISR_HTIF5 | \
                      DMA_HISR_TEIF5 | DMA_HISR_DMEIF5)
#define RX_DMA_CLEAR_MASK (DMA_HIFCR_CTCIF5 | DMA_HIFCR_CHTIF5 | \
                           DMA_HIFCR_CTEIF5 | DMA_HIFCR_CDMEIF5)

/* DMA target buffer.  4-byte aligned (harmless; only bytes are used). */
static uint8_t g_rxbuf[RXBUF_SIZE] __attribute__((aligned(4)));

/* ---- Consumer-owned state (written ONLY by uart_rx_read(), main loop) --- */
static volatile uint32_t g_rd   = 0;  /* ring read index, 0..255            */
static volatile uint32_t g_ctot = 0;  /* monotonic bytes consumed           */
/* Consumer-owned overrun bookkeeping: */
static volatile uint32_t g_ovr_c   = 0; /* sticky: read() saw U > 256       */
static volatile uint32_t g_ovr_ack = 0; /* ack watermark for g_ovr (ISR)    */

/* ---- DMA ISR-owned state (written ONLY by DMA1_Stream5_IRQHandler) ------ */
static volatile uint32_t g_laps    = 0; /* completed 256-byte laps (TC)     */
static volatile uint32_t g_ovr     = 0; /* overrun events seen by the ISR   */
static volatile uint32_t g_dma_evt = 0; /* HT/TC data-arrival notifications */
static volatile uint32_t g_dma_err = 0; /* sticky TEIF/DMEIF                */

/* ---- USART ISR-owned state (written ONLY by USART2_IRQHandler) ---------- */
static volatile uint32_t g_usart_evt = 0; /* IDLE data-arrival notifications */
static volatile uint32_t g_uart_err  = 0; /* sticky ORE/NE/FE/PE             */

/* ==========================================================================
 * Internal helper: true number of readable bytes.
 *
 * Write position from hardware: NDTR = bytes left in the current lap, so
 * bytes-written-this-lap = (RXBUF_SIZE - NDTR) & 255 (this also normalises
 * a transient NDTR == 0 to the same value as NDTR == RXBUF_SIZE, i.e.
 * offset 0).  The lap counter g_laps (ISR-owned, incremented on every TC)
 * turns that into a monotonic production total:
 *
 *     produced = g_laps * 256 + ((256 - NDTR) & 255)
 *     unread   = produced - g_ctot          (g_ctot = consumer's total)
 *
 * Sampling order matters, and the only safe order is g_laps FIRST, then
 * NDTR.  g_laps is incremented by the TC ISR only AFTER the DMA has
 * finished writing the lap and reloaded NDTR, so for any two samples with
 * t(laps) <= t(NDTR):
 *
 *   - no wrap between the two loads -> both samples describe the same lap
 *     and the result is exact;
 *   - wrap (with or without the TC ISR having run) between the two loads
 *     -> NDTR is already reloaded (small offset) while the lap snapshot is
 *     the pre-wrap count: produced under-reports by up to one lap.
 *
 * In every case produced <= bytes actually written, i.e. the estimate can
 * only LAG, never lead — under-reporting is always safe (the data is
 * still in the buffer, and the wrap completes within one DMA cycle so the
 * next call sees it), while over-reporting would hand out bytes that were
 * never written.  The reverse order (NDTR first) is UNSAFE: a TC landing
 * between the loads pairs a stale pre-wrap offset with the fresh lap count
 * and over-reports produced by a full lap — both deterministic race tests
 * in test/test_uart.c ([race-a], [race-b]) pin this down.
 *
 * unread > 256  -> the DMA overwrote unread bytes (consumer overrun).
 * unread <= 0   -> empty, or the lap view is transiently stale after a
 *                  wrap whose TC the ISR has not serviced yet (window B):
 *                  clamped to 0, never negative, never garbage.
 * unread == 256 -> exactly one full buffer pending: reported as 256
 *                  (the old NDTR-only arithmetic reported 0 here).
 *
 * resync != 0 (called from uart_rx_read): on overrun, drop the lost bytes
 * from the accounting (g_ctot += unread - 256) and move g_rd to the oldest
 * surviving byte ((produced - 256) & 255, which equals the current write
 * offset) so subsequent reads stay aligned; also latch g_ovr_c.
 * ========================================================================== */
static size_t rx_unread(int resync)
{
    const uint32_t laps     = g_laps;              /* lap count FIRST ... */
    const uint32_t ndtr     = DMA1_Stream5->NDTR; /* ... offset SECOND   */
    const uint32_t wr       = (RXBUF_SIZE - ndtr) & RXBUF_MASK;
    const uint32_t produced = (laps * RXBUF_SIZE) + wr;
    const uint32_t diff     = produced - g_ctot;
    const int32_t  unread   = (int32_t)diff;

    if (unread <= 0) {
        return 0u;                                 /* empty (or stale view) */
    }
    if ((uint32_t)unread > RXBUF_SIZE) {
        if (resync != 0) {
            g_ovr_c = 1u;
            g_rd    = (produced - RXBUF_SIZE) & RXBUF_MASK; /* == wr */
            g_ctot += diff - RXBUF_SIZE;          /* skip the lost bytes */
        }
        return RXBUF_SIZE;                        /* buffer full of newest */
    }
    return (size_t)unread;
}

/* ==========================================================================
 * Public API
 * ========================================================================== */

/* Initialise USART2 RX + DMA1 Stream 5 (channel 4 = USART2_RX) circular
 * reception.  `baud` is the desired baud rate; BRR = round(PCLK1/baud) for
 * 16x oversampling.  Callable once at boot. */
void uart_rx_init(uint32_t baud)
{
    /* 1. Clocks: GPIOA (PA3), DMA1, USART2 (APB1). */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN | RCC_AHB1ENR_DMA1EN;
    RCC->APB1ENR |= RCC_APB1ENR_USART2EN;

    /* 2. PA3 -> USART2_RX alternate function (AF7), input.
     *    MODER=10 (AF), OTYPER=0 (push-pull; irrelevant for input but
     *    deterministic), PUPD=01 (pull-up, keeps RX high when idle). */
    GPIOA->MODER  = (GPIOA->MODER  & ~(3u << (2u * 3))) | (2u << (2u * 3));
    GPIOA->OTYPER &= ~(1u << 3);
    GPIOA->PUPDR   = (GPIOA->PUPDR & ~(3u << (2u * 3))) | (1u << (2u * 3));
    GPIOA->AFR[0]  = (GPIOA->AFR[0] & ~(0xFu << (4u * 3))) | (7u << (4u * 3));

    /* 3. USART2 configuration (UE = 0 while configuring). */
    USART2->CR1 = 0u;
    USART2->CR2 = 0u;                        /* 1 stop bit */
    /* DMAR: RX DMA requests; EIE: error interrupts (ORE/NE/FE/PE) so the
     * USART error path is actually entered (they set SR bits and, with EIE,
     * raise USART2_IRQn even while the DMA drains DR). */
    USART2->CR3 = USART_CR3_DMAR | USART_CR3_EIE;
    USART2->BRR = (UART_RX_PCLK1_HZ + (baud / 2u)) / baud; /* rounded */
    USART2->CR1 = USART_CR1_RE              /* receiver enable */
                | USART_CR1_IDLEIE          /* IDLE line interrupt */
                | USART_CR1_UE;             /* peripheral enable */

    /* 4. DMA1 Stream 5 (EN = 0 while configuring).
     *    PAR  = &USART2->DR   (peripheral source address)
     *    M0AR = g_rxbuf, NDTR = 256, circular, memory-increment.
     *    CHSEL = 4 selects Channel 4, which for Stream 5 is USART2_RX
     *    (RM0090 Table 43 / RM0383 Table 27).  Channel 4 on Stream 2 would
     *    be UART4_RX — a different peripheral. */
    DMA1_Stream5->CR   = 0u;
    DMA1_Stream5->PAR  = (uintptr_t)&USART2->DR;
    DMA1_Stream5->M0AR = (uintptr_t)g_rxbuf;
    DMA1_Stream5->NDTR = RXBUF_SIZE;
    DMA1->HIFCR = RX_DMA_CLEAR_MASK;         /* clear stale flags */
    /* CR: CHSEL=4 (Channel 4 = USART2_RX); DIR=00 (peripheral->memory,
     * i.e. no DIR bits set); CIRC on; PINC=0 (peripheral address fixed);
     * PSIZE=MSIZE=00 (8-bit transfers); PL=00 (low priority, per RM0090:
     * 00=low ... 11=very high); HTIE+TCIE enable the half/transfer-complete
     * interrupts; TEIE enables the transfer-error interrupt; EN starts it. */
    DMA1_Stream5->CR = DMA_SxCR_CHSEL_2      /* CHSEL field = 4 -> Channel 4 */
                     | DMA_SxCR_CIRC         /* circular mode */
                     | DMA_SxCR_MINC         /* memory increment on */
                     | DMA_SxCR_HTIE         /* half-transfer interrupt */
                     | DMA_SxCR_TCIE         /* transfer-complete interrupt */
                     | DMA_SxCR_TEIE         /* transfer-error interrupt */
                     | DMA_SxCR_EN;

    /* 5. Reset the software state and enable the interrupts. */
    g_rd = g_ctot = 0u;
    g_ovr_c = g_ovr_ack = 0u;
    g_laps = g_ovr = g_dma_evt = g_dma_err = 0u;
    g_usart_evt = g_uart_err = 0u;
    NVIC_ClearPendingIRQ(USART2_IRQn);
    NVIC_EnableIRQ(USART2_IRQn);
    NVIC_ClearPendingIRQ(DMA1_Stream5_IRQn);
    NVIC_EnableIRQ(DMA1_Stream5_IRQn);
}

/* Number of bytes currently available for uart_rx_read().
 * Runs entirely in the consumer context; never disables interrupts.
 * Resolves the empty-vs-full ambiguity via the ISR lap counter, so exactly
 * 256 pending bytes are reported as 256 (not 0). */
size_t uart_rx_available(void)
{
    return rx_unread(0);
}

/* Copy up to `max` received bytes into dst.  Returns the number of bytes
 * copied (0 if none).
 *
 * Safe from the consumer loop while ISRs fire: g_rd/g_ctot are written only
 * here, the write position is only advanced by DMA hardware, and the copy
 * is bounded by a single NDTR snapshot taken before the copy.  If a
 * consumer overrun is detected (unread > 256) the lost bytes are dropped
 * from the accounting and the read index resynchronised, so the stream
 * stays aligned; uart_rx_overrun() then reports the event. */
size_t uart_rx_read(uint8_t *dst, size_t max)
{
    size_t n = rx_unread(1);
    uint32_t first;

    if (n == 0u || max == 0u) {
        return 0u;
    }
    if (max < n) {
        n = max;                             /* clamp to what is available */
    }

    const uint32_t rd = g_rd;               /* re-read (rx_unread may have
                                             * resynchronised it above) */
    /* Copy, splitting at the buffer end if the read spans the wrap. */
    first = RXBUF_SIZE - rd;                /* bytes from rd to end */
    if (first > n) {
        first = (uint32_t)n;
    }
    memcpy(dst, &g_rxbuf[rd], first);
    if (n > first) {
        memcpy(dst + first, g_rxbuf, n - first);
    }

    /* Ensure the copies complete before advertising the slots as consumed. */
    __DMB();
    g_rd   = (rd + (uint32_t)n) & RXBUF_MASK;  /* only the consumer writes */
    g_ctot += (uint32_t)n;
    return n;
}

/* Data-arrival notifications: monotonic count of IDLE (USART) + HT/TC (DMA)
 * events.  Written only by the two ISRs (one counter each), read-only here,
 * so the application can poll it for changes or feed it to an event flag /
 * RTOS semaphore to wake on new data. */
uint32_t uart_rx_event_count(void)
{
    return g_usart_evt + g_dma_evt;
}

/* Boolean overrun indication: 1 if at least one overrun has happened since
 * the last uart_rx_clear_overrun() — whether it was seen by the DMA ISR or
 * by uart_rx_read()'s own resync path — else 0.  Events coalesce: one
 * lost-data episode detected by both the ISR and read() still yields
 * exactly 1, and N laps-lost events yield 1, not N.  Consumer context only. */
size_t uart_rx_overrun(void)
{
    return (size_t)(((g_ovr != g_ovr_ack) || (g_ovr_c != 0u)) ? 1u : 0u);
}

/* Acknowledge all pending overrun indications.  Consumer context only.
 * The ISR counter is acknowledged by copying a snapshot into the
 * consumer-owned watermark g_ovr_ack (single writer, no lost events: an
 * ISR increment that lands during the call simply stays unacknowledged). */
void uart_rx_clear_overrun(void)
{
    g_ovr_ack = g_ovr;
    g_ovr_c   = 0u;
}

/* ==========================================================================
 * Interrupt handlers
 * ========================================================================== */

/* USART2: IDLE-line detection + framing/parity/noise/overrun errors.
 *
 * IDLE marks the end of a variable-length frame: it bumps g_usart_evt so
 * the application learns that a complete message just arrived (new-data
 * notification).  Error flags (latched into sticky g_uart_err) are cleared
 * with the documented "read SR, then read DR" sequence; with DMA active the
 * DMA normally drains DR, so the dummy read is harmless.  No ring
 * bookkeeping happens here. */
void USART2_IRQHandler(void)
{
    const uint32_t sr  = USART2->SR;
    const uint32_t err = sr & (USART_SR_ORE | USART_SR_NE |
                               USART_SR_FE  | USART_SR_PE);

    if ((sr & USART_SR_IDLE) != 0u) {
        g_usart_evt++;                    /* new data: frame boundary */
    }
    if (err != 0u) {
        g_uart_err |= err;               /* sticky, consumer-side diagnos. */
    }
    if (((sr & USART_SR_IDLE) != 0u) || (err != 0u)) {
        (void)USART2->SR;                /* clear sequence, stage 1 */
        (void)USART2->DR;                /* clear sequence, stage 2 */
    }
}

/* DMA1 Stream 5: half-transfer / transfer-complete / error flags.
 *
 * Stream 5 sits in the DMA1 high half: status comes from HISR (NOT the
 * write-only HIFCR), and flags are cleared by writing 1 to the matching
 * HIFCR bits.
 *
 * Functional roles:
 *   - HT/TC are new-data notifications (g_dma_evt++): they wake the
 *     application periodically (HT every 128 bytes) and at every lap
 *     boundary (TC), so the consumer drains long before a lap can overrun.
 *   - TC closes a lap: g_laps++ makes the consumer's absolute production
 *     total exact, which is what resolves the empty-vs-256-pending
 *     ambiguity and enables overrun detection.
 *   - At every checkpoint the ISR compares absolute production against the
 *     consumer's g_ctot; more than 256 bytes unread means the DMA has
 *     overwritten unconsumed data -> g_ovr++ (reported by
 *     uart_rx_overrun()).  This catches overruns even if the application
 *     never calls the read API.  The TC checkpoint is always exact.  The
 *     HT checkpoint is only evaluated when TC is NOT pending in the same
 *     word: if both are set the flags may be folded (ISR latency > 128
 *     bytes) and the lap count at HT time is then ambiguous; the exact TC
 *     check (and the consumer-side check in uart_rx_read) still cover that
 *     case.
 *   - TEIF/DMEIF are latched sticky in g_dma_err (a robust app would
 *     re-initialise the stream on them). */
void DMA1_Stream5_IRQHandler(void)
{
    const uint32_t hisr = DMA1->HISR & RX_DMA_FLAGS;
    const uint32_t tc   = hisr & DMA_HISR_TCIF5;
    const uint32_t ht   = hisr & DMA_HISR_HTIF5;

    if (hisr == 0u) {
        return;
    }

    if (tc != 0u) {
        /* Lap boundary: exact production total, exact overrun check. */
        g_laps++;                         /* one full lap completed */
        {
            const uint32_t produced = g_laps * RXBUF_SIZE;
            if ((int32_t)(produced - g_ctot) > (int32_t)RXBUF_SIZE) {
                g_ovr++;                  /* consumer fell > 256 behind */
            }
        }
        g_dma_evt++;                      /* new-data notification */
    }
    if (ht != 0u) {
        if (tc == 0u) {
            /* Half-lap checkpoint: 128 bytes into the current lap.
             * Exact, because no unserviced TC can exist (its flag would be
             * set), so g_laps is still the lap count at HT time. */
            const uint32_t produced = (g_laps * RXBUF_SIZE) + (RXBUF_SIZE / 2u);
            if ((int32_t)(produced - g_ctot) > (int32_t)RXBUF_SIZE) {
                g_ovr++;
            }
        }
        g_dma_evt++;                      /* new-data notification */
    }
    if ((hisr & (DMA_HISR_TEIF5 | DMA_HISR_DMEIF5)) != 0u) {
        g_dma_err |= hisr & (DMA_HISR_TEIF5 | DMA_HISR_DMEIF5);
    }

    DMA1->HIFCR = hisr & RX_DMA_CLEAR_MASK;  /* write-1-to-clear */
}