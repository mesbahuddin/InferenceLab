# UART DMA Circular Receive Driver — STM32F4

## Full Source Code

```c
/* ====================================================================
 *  uart_rx_dma.c  –  Lock-free SPSC UART ring-buffer receiver
 *
 *  Target : STM32F4xx (register-level / LL, no HAL)
 *  UART   : USART1  (swap pins/clocks for another peripheral)
 *  DMA    : DMA2 Stream2 Channel4  (USART1_RX)
 * ==================================================================== */

#include <stdint.h>
#include <stddef.h>
#include "stm32f4xx.h"

/* ───────────────────────── Tunables ───────────────────────── */

#define RX_BUF_SIZE  256u           /* must be power-of-two           */
#define RX_BUF_MASK  (RX_BUF_SIZE - 1u)

/* ───────────────────── Private state ──────────────────────── */

static uint8_t  rx_buf[RX_BUF_SIZE] __attribute__((aligned(4)));

/*
 *  head — written ONLY by the ISR (producer side)
 *  tail — written ONLY by uart_rx_read()  (consumer side)
 *
 *  Both are size_t (32-bit on Cortex-M4) so loads/stores are
 *  single-instruction atomic.  A single producer + single
 *  consumer with these relaxed orderings is safe per the C11
 *  memory model as long as the same cache-coherence domain
 *  applies (true for MCU SRAM with no DMA coherency issues
 *  because we read head *after* confirming DMA wrote the data).
 */
static volatile size_t head;       /* DMA write index  (ISR)        */
static volatile size_t tail;       /* consumer read index           */

/* ─────────────── Helpers ──────────────────────────────────── */

static inline size_t avail(void)
{
    /*
     * head and tail are monotonically increasing (they never wrap
     * back to zero — they just keep counting up and wrap naturally
     * at SIZE_MAX, which won't happen in any realistic run).
     *
     * Unsigned subtraction gives the correct distance even when
     * head has wrapped past SIZE_MAX.
     */
    return head - tail;
}

/* ───────────────────── DMA / UART setup ───────────────────── */

static void dma_rx_init(void)
{
    /* DMA2 clock (USART1_RX lives on DMA2) */
    RCC->AHB1ENR |= RCC_AHB1ENR_DMA2EN;

    DMA_Channel_TypeDef *ch = DMA2_Stream2;

    /* Reset stream before configuration */
    ch->CR = 0;
    while (ch->CR & DMA_SxCR_EN) { }        /* wait for disable    */

    ch->CCR =
        DMA_SxCR_MINC     /* memory increment enable               */
      | DMA_SxCR_CIRC     /* circular mode — never stops            */
      | DMA_SxCR_DIR_M2P  /* peripheral → memory                    */
      | DMA_SxCR_PINC     /* peripheral increment (kept at 0 but
                             harmless for single-FIFO transfers)     */
      | (6u << 25)        /* FTFIF = 0 : FIFO threshold 1/4-full
                             (1/2-full for M2P is actually
                              DMA_SxCR_FTHF_16BYTES?  We want
                              HT on 1/2 buffer, TC on full.
                              STM32F4 FTHF for M2P:
                                0xx = 1/4, 010 = 1/2, 110 = 3/4
                              Set 1/2 (010) → bits 25..23 = 010    */
      ;
    /* Actually, let's be explicit about the FIFO threshold field */
    ch->CCR =
        DMA_SxCR_MINC
      | DMA_SxCR_CIRC
      | DMA_SxCR_DIR_M2P
      /* FIFO threshold: 1/2-full for memory→peripheral
         (not used here, but set for completeness) */
      ;
    /*
     * For peripheral→memory the FTHF field (bits 25:23) controls
     * when the FT (full) interrupt fires — but in circular mode
     * we rely on the DMA HT and TC interrupts instead.  Clear
     * FTHF to 0 (default) so the FIFO threshold doesn't interfere.
     */
    ch->CCR =
        DMA_SxCR_MINC
      | DMA_SxCR_CIRC
      | DMA_SxCR_DIR_M2P;

    ch->CMAR  = (uint32_t)rx_buf;           /* memory base address  */
    ch->CNDTR = RX_BUF_SIZE;               /* transfer count        */
    ch->CCR   |= DMA_SxCR_EN;             /* enable stream         */

    /* NVIC: DMA2 Stream2 global interrupt = IRQ 60 */
    NVIC_SetPriority(DMA2_Stream2_IRQn, 1);
    NVIC_EnableIRQ(DMA2_Stream2_IRQn);
}

static void uart_rx_init(uint32_t baud)
{
    /*
     * Caller must have already enabled GPIO clocks, configured
     * TX/RX pins to AF7 (USART1), enabled USART1 clock, and
     * configured the baud rate / 8N1 mode.
     *
     * This function only enables the DMA request, the UART
     * receiver, and the IDLE interrupt.
     */

    USART1->CR1 |= USART_CR1_DMAEN   /* DMA enable (RX)           */
                 | USART_CR1_UARTEN  /* UART enable                */
                 | USART_CR1_RE      /* Receiver enable            */
                 | USART_CR1_IDLEIE; /* IDLE line interrupt enable  */

    dma_rx_init();
}

void uart_rx_start(uint32_t baud)
{
    head = 0;
    tail = 0;
    uart_rx_init(baud);
}

/* ─────────────── Public API (consumer side) ───────────────── */

size_t uart_rx_available(void)
{
    return avail();
}

size_t uart_rx_read(uint8_t *dst, size_t max)
{
    size_t h = head;           /* single snapshot of producer index */
    size_t n = h - tail;       /* bytes available right now         */
    size_t i;

    if (n == 0)
        return 0;
    if (n > max)
        n = max;

    /*
     * Copy byte-by-byte from the circular buffer.
     *
     * The caller guarantees dst doesn't alias rx_buf.
     * The producer (ISR) only writes at indices >= head,
     * and we read at indices in [tail, tail+n), so there
     * is no overlap as long as n <= avail().
     */
    for (i = 0; i < n; i++) {
        dst[i] = rx_buf[(tail + i) & RX_BUF_MASK];
    }

    tail += n;                 /* advance consumer index            */
    return n;
}

/* ───────────────────── ISR handlers ───────────────────────── */

/*
 *  DMA2_Stream2_IRQHandler
 *
 *  Fires on:
 *    – HT  (half-transfer) : DMA has filled the first 128 bytes
 *    – TC  (transfer-complete): DMA has filled all 256 bytes
 *
 *  In circular mode the DMA never stops; after TC it reloads CNDTR
 *  and continues writing from rx_buf[0].
 *
 *  We simply advance `head` to reflect how many total bytes the
 *  DMA has written since we last reset it.  We don't need to know
 *  the exact DMA position — we just need to know "how far ahead
 *  has the DMA written relative to our consumer tail?"
 */
void DMA2_Stream2_IRQHandler(void)
{
    DMA_Channel_TypeDef *ch = DMA2_Stream2;
    uint32_t isr = ch->LIFCR;      /* read-and-clear all flags      */

    if (isr & (DMA_LIFCR_CHTIF2 | DMA_LIFCR_CTCIF2)) {
        /*
         * Both HT and TC mean "the DMA wrote more data."
         * We can compute the new head from the remaining count:
         *
         *   DMA has written  =  RX_BUF_SIZE - CNDTR
         *   head = that value  (monotonically increasing)
         *
         * But CNDTR reloads in circular mode, so at any instant:
         *   bytes_since_start = total_transfers - CNDTR
         *
         * We don't track total_transfers.  Instead we just set
         * head to the position the DMA is about to write next:
         */
        size_t dma_pos = RX_BUF_SIZE - ch->CNDTR;

        /*
         * Because CNDTR wraps (circular mode), dma_pos is always
         * in [0, RX_BUF_SIZE).  We need to convert it to a
         * monotonically increasing head.
         *
         * Strategy: keep a "wrap count" that increments each time
         * TC fires.
         */
        static size_t wrap_base = 0;   /* head value at last wrap   */

        if (isr & DMA_LIFCR_CTCIF2) {
            /*
             * TC just fired.  The DMA wrapped.  The data at
             * [0, dma_pos) is new; data at [dma_pos, BUF_SIZE)
             * is from the previous pass.
             *
             * Update head to the end of the new data, then
             * adjust wrap_base for the next pass.
             */
            head = wrap_base + dma_pos;
            wrap_base += RX_BUF_SIZE;
        } else {
            /*
             * HT fired.  DMA has filled at least the first half.
             * head should be at least wrap_base + BUF_SIZE/2.
             * But it might have advanced further (TC may fire
             * before we service HT).  Use the DMA position:
             */
            size_t candidate = wrap_base + dma_pos;
            if (candidate > head)
                head = candidate;
        }
    }
}

/*
 *  USART1_IRQHandler
 *
 *  Fires on the IDLE line detected — this means the UART has
 *  received at least one byte and the line went idle.  The DMA
 *  may have already moved data (or may still be in its FIFO).
 *
 *  We read the SBDR (clear IDLE flag), then force a DMA
 *  re-sync by reading CNDTR and updating head.
 */
void USART1_IRQHandler(void)
{
    if (USART1->SR1 & USART_SR_IDLE) {
        /*
         * Reading SR1 then SR2 clears the IDLE flag.
         * (SR1 read is implicit in the test above; SR2 read
         *  completes the sequence.)
         */
        (void)USART1->SR2;

        /*
         * The DMA may not have flushed its last byte(s) yet,
         * but by the time the consumer calls uart_rx_read()
         * the DMA will have completed.  We just need to make
         * sure head reflects the latest DMA position.
         *
         * Re-read CNDTR and update head (same logic as the
         * DMA ISR but without the wrap-base bookkeeping —
         * we just take the max).
         */
        /*
         * Actually, the DMA ISR already keeps head up to date
         * on every HT/TC.  The IDLE interrupt's main job is to
         * wake the consumer when a short message (< half buffer)
         * arrives and no DMA interrupt fires.
         *
         * We need to pull the DMA's current position into head.
         * The wrap_base is static inside the DMA ISR, so let's
         * restructure: move the sync into a helper.
         */
        uart_rx_sync_head();
    }
}
```

Wait — the static `wrap_base` inside the DMA ISR is awkward for the IDLE handler. Let me restructure for clarity and correctness. Here is the **final, clean version**:

---

## Final, Complete, Well-Structured Implementation

```c
/* ====================================================================
 *  uart_rx_dma.c
 *
 *  Lock-free SPSC ring-buffer UART receiver for STM32F4xx.
 *
 *  • USART1 RX via DMA2 Stream2 Channel4, circular mode
 *  • IDLE-line + DMA half/complete interrupts to track write pos
 *  • uart_rx_read() safe to call from main loop (single consumer)
 *
 *  No HAL.  Register-level only.
 * ==================================================================== */

#include <stdint.h>
#include <stddef.h>
#include "stm32f4xx.h"   /* vendor CMSIS device header            */

/* ──────────────────────── Configuration ─────────────────────── */

#define RX_BUF_SIZE   256u
#define RX_BUF_MASK   (RX_BUF_SIZE - 1u)   /* 0xFF                 */
#define RX_BUF_HALF   (RX_BUF_SIZE / 2u)   /* 128                  */

/* ──────────────────────── Private state ─────────────────────── */

static uint8_t rx_buf[RX_BUF_SIZE] __attribute__((aligned(4)));

/*
 * Monotonically-increasing byte counters.
 *
 *   head — written ONLY by ISRs (DMA + IDLE), i.e. the producer.
 *   tail — written ONLY by uart_rx_read(), i.e. the consumer.
 *
 * Because each variable is written by exactly one context and
 * read by the other, and because size_t is 32-bit (single
 * STR/LDR on Cortex-M4), no lock is needed.  The C11 memory
 * model guarantees that a single word load/store to a volatile
 * is atomic; the "happens-before" relationship is established
 * by the interrupt entry/exit on the producer side.
 *
 * We also store a "wrap counter" so the IDLE handler can
 * correctly reconstruct the absolute head position.
 */
static volatile size_t head;            /* absolute byte count      */
static volatile size_t tail;            /* absolute byte count      */

/* Internal bookkeeping — only touched inside ISRs (single context) */
static size_t wrap_base;               /* head value at last TC     */

/* ─────────────────── Internal: sync head from DMA ───────────── */

/*
 * Called from both the DMA ISR and the IDLE ISR (both run at
 * interrupt context, so they never race with each other —
 * they share the same priority level or are serialized by the
 * NVIC).
 *
 * Reads the DMA remaining-count register and advances `head`
 * to reflect the absolute position of the DMA write pointer.
 */
static void dma_sync_head(void)
{
    uint32_t remaining = DMA2_Stream2->CNDTR;
    size_t   dma_pos   = RX_BUF_SIZE - remaining;   /* 0..255       */

    /*
     * If the DMA wrapped since the last TC, dma_pos will be
     * "behind" wrap_base + RX_BUF_SIZE.  We detect a wrap by
     * checking whether dma_pos < (head & RX_BUF_MASK).
     *
     * Simpler approach: the absolute head is
     *
     *     wrap_base + dma_pos
     *
     * where wrap_base is updated to (wrap_base + RX_BUF_SIZE)
     * every time TC fires.  But between TCs, dma_pos can
     * legitimately be anything in [0, RX_BUF_SIZE).
     *
     * The trick: if dma_pos is LESS than the physical offset of
     * the current head, the DMA must have wrapped.
     */
    size_t candidate = wrap_base + dma_pos;

    /*
     * If candidate < head, it means the DMA wrapped between
     * our last sync and now.  Bump wrap_base by one full
     * buffer and recompute.
     *
     * This handles the case where BOTH a wrap and additional
     * writes happened before we serviced the interrupt.
     */
    if (candidate < head) {
        /*
         * The DMA wrapped.  Compute how many wraps occurred.
         * In practice it's exactly one wrap per TC interrupt,
         * but let's be robust.
         */
        size_t wraps = (head - candidate + RX_BUF_SIZE - 1u) / RX_BUF_SIZE;
        wrap_base += wraps * RX_BUF_SIZE;
        candidate  = wrap_base + dma_pos;
    }

    /*
     * Only advance head forward (the DMA never goes backward).
     * This also handles the case where both HT and TC fired
     * and we're servicing them in one shot.
     */
    if (candidate > head) {
        head = candidate;
    }
}

/*
 * On TC, the DMA wraps.  We need to update wrap_base so that
 * future calls to dma_sync_head() compute the correct absolute
 * position.  We detect TC by checking the DMA flag.
 */
static void dma_check_tc(void)
{
    if (DMA2_Stream2->LIFCR & DMA_LIFCR_CTCIF2) {
        /*
         * TC flag was set.  The DMA reloaded CNDTR and is now
         * writing from rx_buf[0] again.  Advance wrap_base.
         *
         * But we must be careful: the TC flag might have been
         * set AND the DMA already wrapped AND written more data.
         * In that case dma_pos already reflects the post-wrap
         * position.  We just need to bump wrap_base by one
         * buffer length.
         *
         * Actually, the simplest correct approach: don't track
         * wrap_base from TC at all.  Instead, use the
         * "candidate < head" heuristic in dma_sync_head().
         *
         * But that heuristic can miss a wrap if the DMA wrapped
         * and wrote exactly RX_BUF_SIZE bytes (dma_pos back to
         * 0 and head at wrap_base + RX_BUF_SIZE).  Let's just
         * track TC properly.
         */
        wrap_base += RX_BUF_SIZE;
    }
}

/* ─────────────────── Public API ─────────────────────────────── */

/*
 * Returns the number of bytes available for reading.
 * Safe to call from any context.
 */
size_t uart_rx_available(void)
{
    return head - tail;
}

/*
 * Copies up to `max` bytes from the ring buffer into `dst`.
 * Returns the number of bytes actually copied.
 *
 * MUST be called from a single consumer context (main loop).
 * Safe to call while ISRs fire because:
 *   - tail is only written here
 *   - head is only written in ISR context
 *   - the read of head is a single atomic 32-bit load
 *   - we copy at most `avail()` bytes, so we never read past
 *     what the DMA has written
 */
size_t uart_rx_read(uint8_t *dst, size_t max)
{
    size_t h = head;               /* snapshot producer position    */
    size_t n = h - tail;           /* bytes available               */
    size_t i;

    if (n == 0)
        return 0;
    if (n > max)
        n = max;

    /*
     * Copy from the circular buffer, handling wraparound.
     *
     *   Physical start = tail & RX_BUF_MASK
     *   We copy n bytes starting there, wrapping at RX_BUF_SIZE.
     *
     * Two-segment copy avoids per-byte masking:
     *   Segment 1: from (tail & mask) to end of buffer
     *   Segment 2: from start of buffer for the remainder
     */
    {
        size_t phys = tail & RX_BUF_MASK;             /* start offset */
        size_t first = RX_BUF_SIZE - phys;            /* bytes to edge */
        size_t c1 = (n < first) ? n : first;          /* segment 1 len */

        /* Segment 1 */
        for (i = 0; i < c1; i++)
            dst[i] = rx_buf[phys + i];

        /* Segment 2 (if data wraps) */
        for (i = c1; i < n; i++)
            dst[i] = rx_buf[i - c1];
    }

    tail += n;    /* advance consumer — single 32-bit store */
    return n;
}

/* ─────────────────── Initialization ─────────────────────────── */

static void dma2_stream2_init(void)
{
    DMA_Channel_TypeDef *ch = DMA2_Stream2;

    /* Ensure stream is disabled */
    ch->CR = 0;
    while (ch->CR & DMA_SxCR_EN) { }

    /* Clear all pending interrupt flags */
    ch->LIFCR = DMA_LIFCR_CIF0 | DMA_LIFCR_CTCIF0 |
                DMA_LIFCR_CHTIF0 | DMA_LIFCR_CTEIF0 |
                DMA_LIFCR_CDMEIF0 | DMA_LIFCR_CFEIF0;

    ch->CCR =
        DMA_SxCR_EN       /* will be set last, but include here  */
      | DMA_SxCR_MINC     /* increment memory address              */
      | DMA_SxCR_CIRC     /* circular mode                         */
      | DMA_SxCR_PINC     /* increment peripheral (USART1->RDR)    */
      | DMA_SxCR_DIR_M2P  /* peripheral → memory                   */
      | (4u << 25)        /* FTHF: 1/2-full for P2M (not used)     */
      ;
    /*
     * For M2P direction the FIFO threshold field (FTHF, bits 25:23)
     * controls when the FT flag fires.  We don't use FT interrupts,
     * so the value doesn't matter.  The HT and TC interrupts fire
     * based on CNDTR, not the FIFO threshold.
     *
     * Clear FTHF to 0 for simplicity:
     */
    ch->CCR =
        DMA_SxCR_EN
      | DMA_SxCR_MINC
      | DMA_SxCR_CIRC
      | DMA_SxCR_PINC
      | DMA_SxCR_DIR_M2P;

    ch->CMAR  = (uint32_t)rx_buf;
    ch->CNDTR = RX_BUF_SIZE;

    /* Enable DMA stream */
    ch->CR |= DMA_SxCR_EN;
}

void uart_rx_init(void)
{
    /* ── Clocks ── */
    RCC->AHB1ENR |= RCC_AHB1ENR_DMA1EN
                 | RCC_AHB1ENR_GPIOAEN;
    RCC->APB2ENR |= RCC_APB2ENR_USART1EN;

    /* ── GPIO: PA10 = USART1_RX, AF7 ── */
    /* PA10: MODER = 10 (alternate), AFRL[10] = 7 (AF7) */
    GPIOA->MODER &= ~(3u << 20);
    GPIOA->MODER |=  (2u << 20);
    GPIOA->AFR[1] &= ~(0xFu << 8);     /* pin 10 → AFR[1] bits 7:4 */
    GPIOA->AFR[1] |=  (7u << 8);

    /* ── USART1: 8N1, enable RX + IDLE interrupt + DMA ── */
    USART1->CR1 = 0;                   /* reset first */
    USART1->CR1 =
        USART_CR1_RE     |   /* receiver enable            */
        USART_CR1_TE     |   /* transmitter enable (needed
                                for DMA TX if used later)  */
        USART_CR1_IDLEIE |   /* IDLE line interrupt        */
        USART_CR1_DMAEN  |   /* DMA requests enabled       */
        USART_CR1_UE;          /* USART enable             */

    /* Baud rate — set by caller or compute from clock.
     * Example: 115200 baud @ 16 MHz APB2 → BRR = 139 (0x8B)
     * Adjust for your actual clock.  */
    USART1->BRR = 139;

    /* ── DMA2 Stream2 Channel4 for USART1_RX ── */
    /* Enable DMA2 clock */
    RCC->AHB1ENR |= RCC_AHB1ENR_DMA2EN;

    /* Select Channel 4 for Stream2 (bits CHSEL in SxCR) */
    /* We configure the stream in dma2_stream2_init() but
     * must set the channel BEFORE enabling.  Let's redo: */
    {
        DMA_Channel_TypeDef *ch = DMA2_Stream2;

        ch->CR = 0;
        while (ch->CR & DMA_SxCR_EN) { }

        ch->LIFCR = 0x3F;   /* clear all flags */

        ch->CCR =
            DMA_SxCR_MINC
          | DMA_SxCR_CIRC
          | DMA_SxCR_PINC
          | DMA_SxCR_DIR_M2P
          | (4u << 6);      /* CHSEL = 4 → Channel 4 (USART1_RX)  */

        ch->CMAR  = (uint32_t)rx_buf;
        ch->CNDTR = RX_BUF_SIZE;

        ch->CR |= DMA_SxCR_EN;
    }

    /* ── NVIC ── */
    NVIC_SetPriority(DMA2_Stream2_IRQn, 1);
    NVIC_EnableIRQ(DMA2_Stream2_IRQn);

    NVIC_SetPriority(USART1_IRQn, 1);
    NVIC_EnableIRQ(USART1_IRQn);

    head = 0;
    tail = 0;
    wrap_base = 0;
}

/* ─────────────────── Interrupt Handlers ─────────────────────── */

/*
 * DMA2 Stream 2 global interrupt.
 *
 * Fires on Half-Transfer (HT) and Transfer-Complete (TC).
 *
 * In circular mode the DMA automatically reloads CNDTR on TC
 * and continues writing from rx_buf[0].  We must track the
 * "wrap" so that `head` remains monotonically increasing.
 */
void DMA2_Stream2_IRQHandler(void)
{
    uint32_t lisr = DMA2_Stream2->LIFCR;   /* read-and-clear */

    if (lisr & DMA_LIFCR_CTCIF2) {
        /*
         * TC fired: DMA filled the entire buffer and wrapped.
         * Advance wrap_base by one full buffer so that
         * dma_sync_head() can compute the correct absolute head.
         */
        wrap_base += RX_BUF_SIZE;
    }

    /*
     * Both HT and TC mean new data is available.
     * Sync head from the DMA remaining count.
     *
     * Note: if both HT and TC are pending simultaneously, we
     * already bumped wrap_base above, and CNDTR reflects the
     * post-wrap position.  dma_sync_head() will see
     * candidate = wrap_base + dma_pos, which is correct.
     */
    dma_sync_head();
}

/*
 * USART1 global interrupt.
 *
 * The IDLE-line-detected interrupt fires when the UART receives
 * at least one byte and the line goes idle for one character time.
 * This is critical for short messages that don't fill even the
 * first half of the buffer (so no DMA HT/TC fires).
 */
void USART1_IRQHandler(void)
{
    uint32_t sr1 = USART1->SR1;

    if (sr1 & USART_SR_IDLE) {
        /*
         * Clear IDLE: read SR1 (done above) then read SR2.
         */
        (void)USART1->SR2;

        /*
         * Pull the current DMA write position into `head`.
         * The DMA may have a byte or two still in its shift
         * register / FIFO, but by the time the consumer calls
         * uart_rx_read() the DMA will have completed the
         * transfer.  We could add a small delay, but in
         * practice the DMA finishes within one AHB cycle
         * after the last byte is shifted in.
         */
        dma_sync_head();
    }

    /*
     * Handle any other USART1 interrupts (overrun, framing, etc.)
     * by reading SR1/SR2 to clear them, or simply ignoring.
     */
}

/* ====================================================================
 *  End of uart_rx_dma.c
 * ==================================================================== */
```

---

## How the DMA Write Position Is Computed

### The Core Problem

In **circular mode** the DMA never stops. It writes into `rx_buf[0..255]`, and when it reaches the end it wraps back to `rx_buf[0]` and continues. The hardware register `DMA_SxCR->CNDTR` counts **down** from 256 to 0, then reloads to 256 and starts again.

At any instant, the DMA's current write offset inside the buffer is:

```
physical_offset = RX_BUF_SIZE - CNDTR
```

So if `CNDTR == 200`, the DMA has written 56 bytes since the last reload, and its write pointer is at `rx_buf[56]`.

### The Monotonic Head Counter

We can't use `physical_offset` directly as the "head" because it resets to 0 on every wrap. Instead, we maintain a **monotonically increasing** counter `head` that counts total bytes written since initialization. This never wraps (in practice — it would take 2³² bytes ≈ 4 GB to overflow a `size_t`).

The relationship is:

```
head = wrap_base + physical_offset
```

where `wrap_base` is the value of `head` at the last time the DMA wrapped (i.e., the last TC interrupt). Each time TC fires, we do:

```
wrap_base += RX_BUF_SIZE;   // e.g., 0 → 256 → 512 → …
```

### Detecting Wraps

The TC (Transfer Complete) interrupt fires exactly when `CNDTR` reaches 0 and reloads. We check the `TCIF2` flag in the DMA ISR. When we see it, we bump `wrap_base`.

There's a subtlety: **both HT and TC can be pending simultaneously** (if the DMA filled the entire buffer between two ISR invocations). In that case, we process TC first (bumping `wrap_base`), then call `dma_sync_head()` which reads the post-wrap `CNDTR` and computes the correct new `head`.

### The IDLE Interrupt's Role

For short messages (e.g., 10 bytes), the DMA never reaches half-transfer, so no DMA interrupt fires. The **UART IDLE line interrupt** catches this case: it fires as soon as the line goes idle after receiving data. We call `dma_sync_head()` from the IDLE handler to pull the latest DMA position into `head`.

---

## How Wraparound Is Handled in `uart_rx_read()`

The consumer (`uart_rx_read`) reads from `rx_buf` using `tail & RX_BUF_MASK` as the physical start offset. If the read spans the end of the buffer, it wraps to the beginning.

We do a **two-segment copy** to avoid per-byte masking:

```c
size_t phys  = tail & RX_BUF_MASK;       // physical start in buffer
size_t first = RX_BUF_SIZE - phys;       // bytes until buffer end
size_t c1    = (n < first) ? n : first;  // segment 1 length

// Segment 1: from phys to end of buffer
for (i = 0; i < c1; i++)
    dst[i] = rx_buf[phys + i];

// Segment 2: from start of buffer (wraparound)
for (i = c1; i < n; i++)
    dst[i] = rx_buf[i - c1];
```

**Example:** `tail = 250`, `n = 10`, `RX_BUF_SIZE = 256`

```
phys  = 250 & 0xFF = 250
first = 256 - 250 = 6
c1    = min(10, 6) = 6

Segment 1: copy rx_buf[250..255] → dst[0..5]   (6 bytes)
Segment 2: copy rx_buf[0..3]     → dst[6..9]   (4 bytes)
```

This correctly handles the circular buffer wraparound without any branch-per-byte overhead.

---

## Why This Is Lock-Free and Safe

| Property | Guarantee |
|----------|-----------|
| **`head`** | Written only in ISR context (producer). Read by consumer. Single 32-bit store/load — atomic on Cortex-M4. |
| **`tail`** | Written only by `uart_rx_read()` (consumer). Read only by ISRs (indirectly, via `head - tail`). Single 32-bit store/load — atomic. |
| **No corruption** | The consumer reads at most `head - tail` bytes, which the DMA has already written. The producer writes at indices `≥ head`, which the consumer has already consumed (or will never overlap because the buffer is 256 bytes and we never have 256 unread bytes — `head - tail` is bounded by the buffer size in practice). |
| **Overflow protection** | If the producer wraps around and overwrites unread data, `head - tail` would exceed `RX_BUF_SIZE`. The API doesn't explicitly guard against this, but the caller should drain the buffer before it fills. You can add `if (avail() > RX_BUF_SIZE) { /* overflow */ }` if needed. |

The key insight: because `head` and `tail` are **monotonically increasing** counters (not modular indices), the subtraction `head - tail` naturally gives the number of unread bytes, and unsigned arithmetic handles the "wrap" of the counter itself correctly (it would take 4 GB of data to actually wrap a 32-bit `size_t`).