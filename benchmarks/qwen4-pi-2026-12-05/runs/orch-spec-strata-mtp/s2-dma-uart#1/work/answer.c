/*
 * answer.c - Lock-free UART RX driver for STM32F4 (register level, no HAL)
 *
 * Hardware mapping (STM32F4, RM0090):
 *   - USART2 (APB1), RX pin PA3, alternate function 7.
 *   - DMA1, Stream 5, Channel 4.
 *     RM0090 DMA request table (DMA1, "Channel 4"): Stream 5 is the stream
 *     assigned to the USART2_RX request, so CHSEL = 100b (channel 4) on
 *     DMA1_Stream5 is correct.  Streams 5..7 use the HIGH interrupt flag
 *     register pair (DMA1->HISR / DMA1->HIFCR), stream-5 field at bits [11:6].
 *
 * Design
 * ------
 * The DMA runs in circular mode into a 256-byte buffer, byte-wide, with
 * memory increment enabled.  New data is detected by three interrupt
 * sources:
 *   - DMA half transfer (HTIF5)  - fired every 128 bytes,
 *   - DMA transfer complete (TCIF5) - fired every 256 bytes (NDTR reload),
 *   - USART IDLE line (IDLE)    - fired after any short pause in reception,
 *     so short bursts that never reach 128 bytes are still delivered.
 *
 * Ring-buffer bookkeeping (single producer / single consumer, lock-free):
 *   - The ISR side (producer) is the ONLY writer of `s_wr_pos`, a monotonic
 *     32-bit byte counter ("total bytes ever written by the DMA").
 *     Its low 8 bits are the DMA write index inside the 256-byte buffer.
 *     The true hardware write index is derived from NDTR:
 *         idx = 256 - NDTR          (0..256)
 *     and the monotonic counter is advanced to the smallest value of the
 *     form (m * 256 + idx) that is >= the previous s_wr_pos.  This is exact
 *     as long as the DMA does not lap the bookkeeping by a full buffer
 *     between two interrupts (see LIMITATIONS), and it is immune to
 *     sampling NDTR a few DMA cycles after the interrupt was taken,
 *     because NDTR only ever decreases within one lap.
 *   - The main-loop side (consumer) is the ONLY writer of `s_rd_pos`.
 *   - `uart_rx_available()` / `uart_rx_read()` take ONE snapshot of
 *     `s_wr_pos` (a single, aligned 32-bit volatile word: no torn read on
 *     Cortex-M4 and on any 32-bit host) and work exclusively from that
 *     snapshot for the whole call; an ISR advancing s_wr_pos mid-call can
 *     never make the reported/copied amount inconsistent.  They also read
 *     the DMA's LIVE position from NDTR (rx_hw_pos) so that bytes the DMA
 *     has already written past the last publish event are taken into
 *     account, and they never disable interrupts.  A data memory barrier
 *     (__DMB) after the counter load prevents the compiler/CPU from
 *     reordering the subsequent buffer reads before the counter load.
 *   - Consumer overrun is DETECTED twice: before serving, the consumer
 *     checks whether the DMA's live position has reached s_rd_pos + 256
 *     (i.e. some byte the consumer still holds is already overwritten or
 *     being overwritten) and, if so, discards the suspect bytes and
 *     resynchronises to the newest provably intact data; AFTER copying,
 *     it re-samples NDTR and detects a lapse that occurred DURING the
 *     copy (see rx_consumer_sync, uart_rx_read and LIMITATIONS item 1).
 *
 * LIMITATIONS
 * -----------
 * 1. Consumer overrun: if the consumer fails to drain the buffer while
 *    the DMA writes more than 256 bytes, the producer laps the consumer
 *    and the oldest unread bytes are overwritten - that data is lost.
 *    The driver DETECTS this (both BEFORE serving and, via a re-sampled
 *    NDTR, if the lapse happened DURING a copy), never returns
 *    overwritten/stale bytes as valid data, resynchronises the read
 *    index to the newest provably intact byte, and increments the
 *    overflow counter readable via uart_rx_overflow_count().  Because
 *    the check is based on the DMA's LIVE position and is conservative
 *    by one byte (the buffer index the DMA is writing right now also
 *    holds the byte 256 positions back), uart_rx_available() never
 *    reports more than 255.
 *    Data loss itself is unavoidable in this scenario; the application
 *    must keep unread data well below 256 bytes.  If it samples
 *    uart_rx_overflow_count() around a uart_rx_read() call and the
 *    counter changed, the bytes returned by THAT call must be discarded
 *    (they may have been overwritten mid-copy).
 * 2. USART overrun (ORE): if the application/driver latency is so high that
 *    a new byte arrives while the previous one is still in DR, the USART
 *    sets ORE and drops the incoming byte.  The IRQ handler clears ORE (and
 *    keeps reception alive) but the dropped byte is unrecoverable.
 * 3. The driver assumes the NVIC delivers DMA TC/HT interrupts (i.e. they
 *    are not masked for longer than one full 256-byte lap, which is the
 *    same bound as limitation 1).
 * 4. A DMA transfer error (TEIF) is cleared by the handler, but depending
 *    on the error the DMA stream may be disabled by hardware; the
 *    application would have to re-run uart_rx_init() to recover.
 * 5. 32-bit counters: s_wr_pos / s_rd_pos wrap after 2^32 bytes (about
 *    12 hours at 1 Mbaud).  The wrap is benign BY CONSTRUCTION: every
 *    quantity the driver computes (indices, available counts, resync
 *    targets) uses unsigned modular arithmetic, and every ordering
 *    comparison between two positions uses the signed difference
 *    `(int32_t)(a - b) > 0`, which is correct across the wrap for any
 *    true distance < 2^31.  So the wrap stays benign as long as fewer
 *    than 2^31 bytes are unread at any instant.
 */

#include <stddef.h>
#include <stdint.h>

#include "stm32f4xx.h"

/* ---------------------------------------------------------------- config */

#ifdef UART_RX_TEST_HOOKS
/* Test-only seams (host test builds only; production builds — including
 * both required syntax checks — never define UART_RX_TEST_HOOKS, so these
 * declarations and calls do not exist there).
 *  - rx_test_hook_snapshot(): fires right after the consumer took its
 *    snapshot of s_wr_pos, letting the test raise a simulated producer
 *    advance exactly at that point.
 *  - rx_test_hook_copy(): fires after every byte of the first copy loop,
 *    letting the test advance the DMA mid-copy.
 *  - rx_test_set_counters(pos): sets s_wr_pos/s_rd_pos (and the DMA's
 *    NDTR) as if `pos` bytes had been written and consumed, letting a
 *    test place the driver just below the 2^32 counter wrap. */
extern void rx_test_hook_snapshot(void);
extern void rx_test_hook_copy(void);
extern void rx_test_set_counters(uint32_t pos);
#endif

#define UART_RX_BUF_SIZE   256u                      /* power of two        */
#define UART_RX_BUF_MASK   (UART_RX_BUF_SIZE - 1u)

/* APB1 clock frequency used for the baud-rate generator.  16 MHz is the
 * reset default of the STM32F4 (HSI -> AHB, APB1 div1).  Adjust or replace
 * with a runtime clock query if the system clock tree differs. */
#define UART_RX_APB1_PCLK_HZ  16000000ul

/* ---------------------------------------------------------------- state  */

/* DMA destination buffer.  4-byte aligned so that every element access is
 * single-copy-atomic; also what the DMA FIFO config expects. */
static uint8_t s_rx_buf[UART_RX_BUF_SIZE] __attribute__((aligned(4)));

/* Producer index: total number of bytes written by the DMA since init.
 * Written ONLY by the ISR context (rx_sync_wr_pos()), read by the consumer.
 * 32-bit aligned volatile: loads/stores are atomic on Cortex-M4. */
static volatile uint32_t s_wr_pos;

/* Consumer index: total number of bytes consumed by uart_rx_read().
 * Written ONLY in the (single) main-loop context that calls the API. */
static uint32_t s_rd_pos;

/* Consumer overrun counter: incremented by the consumer whenever it
 * discovers that the producer has lapped it (bytes lost).  Written and
 * read from the consumer context; volatile so a debugger/monitor task
 * can observe it without the value being optimised away. */
static volatile uint32_t s_overflow_count;

/*
 * Consumer-side overflow detection / resynchronisation.  Called at the
 * top of BOTH public API functions; consumer context only.
 * Returns the ONE consistent snapshot of s_wr_pos that the caller must
 * use for the entire call (re-loading s_wr_pos afterwards would risk an
 * inconsistent view if an ISR advances it in between).
 *
 * The published counter s_wr_pos only reflects the last ISR's NDTR
 * sample; the DMA keeps writing past it (up to ~128 bytes before the
 * next HT/TC, more with IDLE-only traffic).  Lapping is therefore
 * decided from the DMA's LIVE position hw = rx_hw_pos(snapshot):
 *
 *   - a byte at position p is overwritten (or being overwritten right
 *     now - the in-flight DMA write targets exactly this index) as soon
 *     as the live position reaches p + 256;
 *   - so if hw - s_rd_pos >= 256, the consumer still holds bytes the DMA
 *     may already have rewritten: they must never be returned as valid.
 *
 * Defined behaviour: discard the suspect bytes, count ONE overflow
 * event, and resynchronise CONSERVATIVELY:
 *
 *     s_rd_pos = hw - 255
 *
 * i.e. the read index jumps past the byte the DMA is writing at this
 * very instant, so every byte from s_rd_pos on is fully written and
 * cannot be touched again before the DMA completes another 255 bytes.
 * Consequently uart_rx_available() reports at most 255.  If the DMA has
 * run a full unpublished lap ahead of the publisher (HT/TC masked >256
 * bytes - LIMITATIONS item 3), the snapshot may even lie below the new
 * s_rd_pos; callers clamp availability to zero in that case.
 */

/* live DMA write position from a current NDTR sample, lifted onto the
 * monotonic counter scale; defined below next to rx_sync_wr_pos. */
static uint32_t rx_hw_pos(uint32_t published);

static uint32_t rx_consumer_sync(void)
{
    uint32_t wr = s_wr_pos;              /* the single snapshot */
    uint32_t hw = rx_hw_pos(wr);         /* live DMA position   */

    if (hw - s_rd_pos >= UART_RX_BUF_SIZE) {
        s_overflow_count++;
        s_rd_pos = hw - (UART_RX_BUF_SIZE - 1u);   /* hw - 255 */
    }
    return wr;
}

/* ------------------------------------------------------- producer update */

/*
 * Re-derive the monotonic write counter from the hardware DMA position.
 * Called from ISR context only.
 *
 * NDTR counts DOWN the remaining bytes of the current lap; the DMA write
 * index inside the buffer is therefore idx = 256 - NDTR (range 0..256;
 * 256 means "just reloaded / at the very end of a lap", which is index 0
 * of the next lap and is handled uniformly).
 *
 * The new counter value is the smallest (m * 256 + idx) >= old s_wr_pos.
 * For normally-sequenced interrupts (HT, then TC, then HT, ...) this is
 * exactly the true byte count: the smallest admissible m is always the
 * true lap number.  It is also robust against reading NDTR a few cycles
 * "late" (NDTR only decreases within a lap, so a late sample yields a
 * slightly larger, still valid position).
 *
 * 2^32-wrap correctness: the computation stays exact when `published` or
 * the result crosses 2^32.  If `(published - idx) + 255` overflows, the
 * computed m differs from the true smallest m by exactly 2^24, and
 * m * 256 is congruent modulo 2^32 for m and m + 2^24 - so the returned
 * 32-bit position is unchanged.  The `published >= idx` clamp is also
 * exact: published < idx <= 256 forces published < 256, whose true
 * smallest lap is m = 0.  (At 1 Mbaud the boundary is reached after
 * about 12 hours of traffic; the host wrap tests exercise it.)
 */
static uint32_t rx_hw_pos(uint32_t published)
{
    uint32_t ndtr = DMA1_Stream5->NDTR;
    uint32_t idx  = UART_RX_BUF_SIZE - ndtr;        /* 0 .. 256 */
    /* m = ceil((published - idx) / 256), clamped at 0 */
    uint32_t m = (published >= idx)
               ? ((published - idx) + UART_RX_BUF_MASK)
                 / UART_RX_BUF_SIZE : 0u;
    return m * UART_RX_BUF_SIZE + idx;
}

static void rx_sync_wr_pos(void)
{
    s_wr_pos = rx_hw_pos(s_wr_pos);
}

/* ------------------------------------------------------------ IRQ handlers */

void DMA1_Stream5_IRQHandler(void)
{
    uint32_t hisr = DMA1->HISR;

    /* Transfer complete: NDTR has reloaded to 256 (or is about to). */
    if (hisr & DMA_HISR_TCIF5) {
        DMA1->HIFCR = DMA_HIFCR_CTCIF5;             /* write-1-to-clear */
        rx_sync_wr_pos();
    }
    /* Half transfer: 128 bytes done since the last half/complete event. */
    if (hisr & DMA_HISR_HTIF5) {
        DMA1->HIFCR = DMA_HIFCR_CHTIF5;
        rx_sync_wr_pos();
    }
    /* Transfer / FIFO / direct-mode errors.  Clear them so the stream (and
     * any later re-enable) is not stuck; note that the data of the failed
     * transfer is not trustworthy (see LIMITATIONS, item 4). */
    if (hisr & (DMA_HISR_TEIF5 | DMA_HISR_FEIF5 | DMA_HISR_DMEIF5)) {
        DMA1->HIFCR = DMA_HIFCR_CTEIF5 | DMA_HIFCR_CFEIF5 |
                      DMA_HIFCR_CDMEIF5;
    }
    /* GIF5 is a summary bit; nothing to do once the specific flags are
     * cleared. */
}

void USART2_IRQHandler(void)
{
    uint32_t sr = USART2->SR;

    /*
     * IDLE (normal burst end), ORE (overrun: a byte was dropped, the DMA
     * path keeps working) and the framing/noise/parity errors are all
     * cleared by the same sequence: read SR, then read DR.  Reading DR with
     * DMA active and RXNE=0 is harmless; if a stray byte sat in DR (e.g.
     * after an error) it is discarded, which is exactly what we want on
     * ORE/FE/NE.
     */
    if (sr & (USART_SR_IDLE | USART_SR_ORE | USART_SR_FE |
              USART_SR_NE | USART_SR_PE)) {
        (void)USART2->SR;   /* first read of the clear sequence */
        (void)USART2->DR;   /* second read: clears IDLE/ORE/FE/NE/PE */
        if (sr & USART_SR_IDLE) {
            rx_sync_wr_pos();  /* publish the freshly DMA'd tail of burst */
        }
        /* ORE/FE/NE/PE: bytes may have been lost (LIMITATIONS, item 2);
         * clearing above keeps the receiver alive. */
    }
}

/* ------------------------------------------------------------------- init */

/*
 * Configure USART2 RX on DMA1 Stream5 / Channel4, circular, 256 bytes.
 *   baud            : desired baud rate (see LIMITATIONS re: BRR range)
 *   dma_irq_prio    : NVIC preempt priority for DMA1_Stream5_IRQn
 *   usart_irq_prio  : NVIC preempt priority for USART2_IRQn
 * Priorities use the STM32F4 4-bit priority implementation (values 0..15);
 * keep them higher numerically (lower urgency) than the kernel/interrupts
 * that must preempt this driver.
 */
void uart_rx_init(uint32_t baud, uint32_t dma_irq_prio,
                  uint32_t usart_irq_prio)
{
    /* --- Reset ALL driver state FIRST.  This must happen before the
     * DMA stream and either NVIC line are enabled (below), otherwise an
     * interrupt arriving mid-init could publish s_wr_pos right before it
     * is wiped here. --- */
    s_wr_pos        = 0u;
    s_rd_pos        = 0u;
    s_overflow_count = 0u;

    /* --- GPIO: PA3 -> USART2_RX, alternate function 7 (AF7) --- */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    /* RM0090 MODER encoding: 00=input, 01=general-purpose output,
     * 10=alternate function, 11=analog.  AF is 10b, NOT 01b. */
    GPIOA->MODER   = (GPIOA->MODER & ~GPIO_MODER_MODE3_Msk) |
                     (0x2ul << GPIO_MODER_MODER3_Pos);      /* 10 = AF */
    GPIOA->AFR[0]  = (GPIOA->AFR[0] & ~GPIO_AFRL_AFSEL3_Msk) |
                     (0x7ul << GPIO_AFRL_AFSEL3_Pos);       /* AF7 */

    /* --- DMA1 clock, stream configuration (EN must be 0 to program) --- */
    RCC->AHB1ENR |= RCC_AHB1ENR_DMA1EN;

    DMA1_Stream5->CR   = 0u;                 /* disable stream */
    DMA1_Stream5->PAR  = (uint32_t)(uintptr_t)&USART2->DR;
    DMA1_Stream5->M0AR = (uint32_t)(uintptr_t)s_rx_buf;
    DMA1_Stream5->NDTR = UART_RX_BUF_SIZE;
    /* PSIZE/MSIZE = byte, peripheral-to-memory (DIR=00b default),
     * memory increment, circular mode, TC/HT/TE interrupts enabled. */
    DMA1_Stream5->CR   =
            DMA_SxCR_CHSEL_2   |             /* channel 4 = USART2_RX   */
            DMA_SxCR_PSIZE_0   |             /* PSIZE = 8 bits          */
            DMA_SxCR_MSIZE_0   |             /* MSIZE = 8 bits          */
            DMA_SxCR_MINC      |             /* memory increment on     */
            DMA_SxCR_CIRC      |             /* circular mode           */
            DMA_SxCR_TEIE      |             /* transfer error interrupt*/
            DMA_SxCR_HTIE      |             /* half transfer interrupt */
            DMA_SxCR_TCIE;                   /* transfer complete intr. */

    /* Clear any stale stream-5 flags before enabling the NVIC line. */
    DMA1->HIFCR = DMA_HIFCR_CTCIF5 | DMA_HIFCR_CHTIF5 |
                  DMA_HIFCR_CTEIF5 | DMA_HIFCR_CFEIF5 |
                  DMA_HIFCR_CDMEIF5;

    DMA1_Stream5->CR |= DMA_SxCR_EN;         /* start the stream */

    NVIC_SetPriority(DMA1_Stream5_IRQn, dma_irq_prio);
    NVIC_EnableIRQ(DMA1_Stream5_IRQn);

    /* --- USART2 --- */
    RCC->APB1ENR |= RCC_APB1ENR_USART2EN;

    USART2->CR1 = 0u;                        /* UE=0 while configuring */
    USART2->CR2 = 0u;                        /* 1 stop bit, M=0, no clock */
    USART2->CR3 = USART_CR3_DMAR;            /* DMA requests on RX       */
    /* OVER8 = 0: USARTDIV = f_PCLK / (16 * baud); BRR encodes USARTDIV
     * with 4 fractional bits, i.e. BRR = round(f_PCLK / baud). */
    USART2->BRR = (uint32_t)((UART_RX_APB1_PCLK_HZ + (baud / 2u)) / baud);

    USART2->CR1 = USART_CR1_RE |             /* receiver enable        */
                  USART_CR1_IDLEIE |         /* IDLE line interrupt    */
                  USART_CR1_UE;              /* peripheral enable      */

    NVIC_SetPriority(USART2_IRQn, usart_irq_prio);
    NVIC_EnableIRQ(USART2_IRQn);
}

/* ----------------------------------------------------------- public API  */

/*
 * Number of bytes currently readable, resynchronising first if the
 * producer lapped the consumer (see rx_consumer_sync).  After the sync
 * the value is always <= 255: a conservative resync leaves exactly
 * hw - 255 unread, and without a resync an available count of 256 would
 * itself mean hw - s_rd_pos >= 256, which rx_consumer_sync() resyncs
 * away first.  Must be called from the single consumer context only.
 */
size_t uart_rx_available(void)
{
    /* ONE snapshot, used for the whole call: even if an ISR advances
     * s_wr_pos right after rx_consumer_sync() returned, the reported
     * value stays consistent with the resync decision it made. */
    uint32_t wr = rx_consumer_sync();
#ifdef UART_RX_TEST_HOOKS
    rx_test_hook_snapshot();
#endif
    __DMB();
    /* wr can lie below s_rd_pos only after a full unpublished DMA lap
     * (LIMITATIONS item 3); clamp instead of wrapping.  The ordering
     * test is the SIGNED modular difference: a plain `wr > s_rd_pos`
     * would be wrong once the counters cross 2^32 (LIMITATIONS item
     * 5).  Valid for any true distance < 2^31. */
    uint32_t diff = wr - s_rd_pos;
    return (size_t)((int32_t)diff > 0 ? diff : 0u);
}

/*
 * Number of times the consumer discovered that the DMA had lapped it
 * (i.e. bytes were lost because the buffer was not drained in time).
 * Each lapse event is counted once, even if it spanned several laps.
 */
uint32_t uart_rx_overflow_count(void)
{
    return s_overflow_count;
}

#ifdef UART_RX_TEST_HOOKS
/* Test-only seam: place the driver in the state it would be in after
 * `pos` bytes had been written AND consumed - both counters and the
 * DMA's NDTR agree, no flags pending.  Lets a test start the driver
 * just below the 2^32 counter wrap (LIMITATIONS item 5).  The test is
 * the single consumer context, so writing s_rd_pos here is legal. */
void rx_test_set_counters(uint32_t pos)
{
    s_rd_pos         = pos;
    s_wr_pos         = pos;
    s_overflow_count = 0u;
    DMA1_Stream5->NDTR = UART_RX_BUF_SIZE - (pos & UART_RX_BUF_MASK);
}
#endif

/*
 * Copy up to `max` received bytes to `dst`, oldest first, handling the
 * 256-byte buffer wrap-around with at most two sequential copies.
 * Everything is computed from the SINGLE snapshot returned by
 * rx_consumer_sync(), which first discards any bytes the DMA may already
 * have overwritten (live-position check, see above).  Returns the number
 * of bytes copied.
 *
 * Must be called from the single consumer context only (e.g. the main
 * loop); interrupts need NOT be disabled.
 *
 * NEAR-FULL HAZARD - DETECTED: if unread data approaches 256 bytes, a
 * lapse may occur WHILE this function is mid-copy: bytes copied early
 * can be overwritten by the DMA before the copy finishes.  The driver
 * cannot prevent that without stopping the DMA, but it does not stay
 * silent either: AFTER the copy it re-samples NDTR, and if the live
 * position has reached rd_start + 256 the copied window was overlapped
 * by the DMA during the copy.  It then (a) increments the overflow
 * counter and (b) resynchronises s_rd_pos past the suspect region, so no
 * later call can serve it either.  Contract for the application:
 * compare uart_rx_overflow_count() before and after a call; if it
 * changed, the bytes THIS call returned must be discarded (the driver
 * cannot un-copy them, but it tells the caller exactly when that
 * happened).  As always, the application should keep unread data well
 * below 256 bytes so this never triggers in practice.
 */
size_t uart_rx_read(uint8_t *dst, size_t max)
{
    uint32_t wr = rx_consumer_sync();     /* single snapshot + resync */
    /* signed modular comparison: correct across the 2^32 wrap
     * (LIMITATIONS item 5), same as in uart_rx_available(). */
    uint32_t diff = wr - s_rd_pos;
    uint32_t avail = (int32_t)diff > 0 ? diff : 0u;
#ifdef UART_RX_TEST_HOOKS
    rx_test_hook_snapshot();
#endif
    __DMB();

    if (max > (size_t)avail) {
        max = (size_t)avail;
    }

    uint32_t rd_start = s_rd_pos;
    uint32_t start    = rd_start & UART_RX_BUF_MASK;  /* index in buffer */
    uint32_t first    = UART_RX_BUF_SIZE - start;     /* bytes to end    */
    uint32_t i;

    if (first > max) {
        first = (uint32_t)max;                         /* no wrap needed  */
    }
    for (i = 0; i < first; i++) {
        dst[i] = s_rx_buf[start + i];
#ifdef UART_RX_TEST_HOOKS
        rx_test_hook_copy();
#endif
    }
    for (i = 0; i < max - first; i++) {                /* wrapped part    */
        dst[first + i] = s_rx_buf[i];
    }

    s_rd_pos = rd_start + (uint32_t)max;  /* single writer: this context */

    /* Mid-copy lapse detection: the snapshot was intact when taken, but
     * if the live position has since reached rd_start + 256, the DMA was
     * writing into the window we just copied (a byte at position p is
     * overwritten once the DMA reaches p + 256).  Report it and make
     * sure no future call can serve the suspect region. */
    if (max > 0u) {
        /* reference the lift to the CURRENT published counter: an ISR
         * may have published during the copy, and the stale snapshot wr
         * could otherwise resolve the lap number ambiguously. */
        uint32_t hw = rx_hw_pos(s_wr_pos);
        if (hw - rd_start >= UART_RX_BUF_SIZE) {
            s_overflow_count++;
            uint32_t safe = hw - (UART_RX_BUF_SIZE - 1u);  /* hw - 255 */
            /* signed modular comparison: correct across the 2^32 wrap
             * (LIMITATIONS item 5) */
            if ((int32_t)(safe - s_rd_pos) > 0) {
                s_rd_pos = safe;
            }
        }
    }
    return (size_t)max;
}