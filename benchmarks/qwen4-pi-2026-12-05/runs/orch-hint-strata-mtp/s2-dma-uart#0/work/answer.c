/* ===========================================================================
 * answer.c — UART receive driver for STM32F4 (register-level CMSIS, no HAL)
 * ===========================================================================
 *
 * Hardware mapping (verified against RM0090 Rev 23 and the ST CMSIS device
 * header stm32f407xx.h):
 *
 *   USART2 RX  = PA3, alternate function 7 (AFRL pin 3 = 0111b).
 *   DMA        = DMA1 Stream 5, Channel 4.
 *                RM0090 Rev 23, Table 43 "DMA1 request mapping":
 *                Stream 5 / Channel 4 = USART2_RX  (Stream 5 / Channel 5
 *                is USART2_TX).  CHSEL[2:0] = 100b (bits 27:25 of DMA_SxCR)
 *                selects channel 4.
 *   Baud       = 115200, 8N1 (USART reset state: M=00, no parity, 1 stop).
 *
 * Clock assumption
 * ----------------
 *   This driver assumes USART2 is clocked from PCLK1 = 16 MHz, i.e. the
 *   system runs from the 16 MHz HSI with no PLL (a very common bare-metal
 *   starting point) and APB1 prescaler = 1.  The baud divider is computed
 *   from UART_RX_PCLK1_HZ below; override that macro if your system clock
 *   differs (any PCLK1 for which round(PCLK1/115200) fits in 16 bits and
 *   the baud error stays below ~2% works — e.g. 42 MHz gives BRR=365,
 *   -0.11% error; 16 MHz gives BRR=139 (0x8B), -0.08% error).
 *
 *   With OVER8 = 0 (reset state) the divider is  USARTDIV = M + F/16 and
 *   BRR = (M<<4)|F = round(f_CK / baud), which is what uart_rx_init()
 *   programs.
 *
 * DMA flow control (PFCTRL = 0)
 * -----------------------------
 *   DMA_SxCR.PFCTRL stays at its reset value 0 (DMA flow control).
 *   Peripheral flow control (PFCTRL=1) is for SDIO only: per RM0090, when
 *   PFCTRL=1 the DMA ignores the programmed NDTR (it behaves as 0xFFFF)
 *   and circular mode is not allowed.  A USART must therefore use DMA
 *   flow control so that NDTR is honoured and auto-reloads in circular
 *   mode — that is what the whole position-derivation scheme relies on.
 *
 * Architecture — lock-free single-producer / single-consumer ring
 * ----------------------------------------------------------------
 *   Producer : DMA1 Stream5 writes bytes into rx_buf[] in circular mode.
 *              The absolute "bytes produced" count is derived, never
 *              stored as a single variable:
 *                  produced = g_laps * RX_BUF_SIZE + (RX_BUF_SIZE - NDTR)
 *              where g_laps counts completed laps (transfer-complete ISR
 *              only) and NDTR counts DOWN the remaining transfers of the
 *              current lap, reloading automatically in circular mode
 *              (RM0090: NDTR is post-decremented after each transfer).
 *              producer_count() samples g_laps/NDTR/TCIF5 consistently
 *              (retry until stable, accounting for the window where TC
 *              has fired but the ISR has not incremented g_laps yet), so
 *              the count is never torn across a lap boundary.
 *
 *   Consumer : the main loop.  uart_rx_read() is the ONLY writer of the
 *              consumer index g_head, which is an absolute (never masked)
 *              32-bit counter; the buffer index is g_head & mask.  Because
 *              RX_BUF_SIZE (256) divides 2^32, the counter wrapping at
 *              2^32 is harmless.  The consumer also performs overrun
 *              resynchronization: if the producer has lapped it, g_head is
 *              skipped forward to the oldest still-valid byte and the
 *              overwritten amount is added to g_lost — done here, in the
 *              consumer, so g_head keeps exactly one writer.
 *
 *   Concurrency: a single-producer/single-consumer ring needs no critical
 *   section when (a) each index has exactly one writer, (b) indices are
 *   aligned 32-bit (atomic on Cortex-M4), (c) the shared buffer is volatile
 *   so the compiler never caches it, and (d) a DMB orders buffer reads
 *   before the consumer index store.  Interrupts never need disabling:
 *   the producer (DMA/ISRs) never blocks on the consumer — it simply
 *   overwrites when it laps it (see overrun policy below).
 *
 * Interrupts
 * ----------
 *   USART2 IDLE-line interrupt (CR1.IDLEIE): marks the end of a received
 *   burst.  IDLE is cleared by the documented software sequence: read SR,
 *   then read DR (RM0090, USART_SR.IDLE).  The same SR+DR sequence also
 *   clears the FE/NE/ORE error flags, so servicing IDLE cleans those up
 *   too.
 *
 *   DMA1 Stream5 half-transfer (HTIF5) and transfer-complete (TCIF5)
 *   interrupts: the TC handler only increments the lap counter g_laps
 *   (overrun accounting happens in the consumer, see below); both provide
 *   a hook point if you want to post an RTOS semaphore instead of polling
 *   uart_rx_available().  On a transfer error (TEIF5) the hardware clears
 *   the stream EN bit — the DMA STOPS — so the handler clears the flag
 *   and re-enables the stream.  Stream 5 flags live in the DMA "high"
 *   registers (DMA1->HISR/HIFCR, streams 4..7).
 *
 * Overrun policy (producer lapping the consumer)
 * ----------------------------------------------
 *   If the consumer falls more than RX_BUF_SIZE bytes behind, the DMA
 *   silently overwrites the oldest unread bytes — the standard, safe
 *   behaviour for a circular RX DMA (the alternative, stopping the DMA,
 *   loses the incoming stream instead).  Consequences, handled as follows:
 *
 *   - uart_rx_available() can never OVER-report (it would hand out bytes
 *     the DMA has not written yet) and it never reports more than the
 *     ring capacity.  In the exactly-full case (a full 256-byte lap
 *     produced, nothing consumed) it reports the full 256.
 *   - The first read after an overrun resynchronizes: uart_rx_read()
 *     detects produced - g_head > RX_BUF_SIZE, skips g_head forward to
 *     (produced - RX_BUF_SIZE) and adds the skipped amount to g_lost
 *     (readable via uart_rx_lost()).  Every overwritten byte is counted
 *     exactly once, at the moment the consumer notices — the count is
 *     exact, not approximate.
 *
 * Limitations: single consumer context only; no flow control back-pressure;
 * see answer.md for the full discussion.
 * =========================================================================== */

#include <stddef.h>
#include "stm32f4xx.h"   /* ST CMSIS device header (pulls in core_cm4.h) */

/* ------------------------------------------------------------------ config */

#ifndef UART_RX_PCLK1_HZ
#define UART_RX_PCLK1_HZ    16000000UL  /* USART2 kernel clock — see note above */
#endif

#define UART_RX_BAUD         115200UL

#define RX_BUF_SIZE          256u       /* must be a power of two            */
#define RX_BUF_MASK          (RX_BUF_SIZE - 1u)

/* --------------------------------------------------------------- state ---- */

/* Producer (DMA) writes, consumer reads.  Volatile: the buffer is owned by
 * another bus master, so the compiler must never cache its contents. */
static volatile uint8_t rx_buf[RX_BUF_SIZE] __attribute__((aligned(4)));

/* SPSC ring bookkeeping.
 *
 * g_head — absolute number of bytes consumed.  Written ONLY by
 *          uart_rx_read() (the single consumer, including the overrun
 *          resync store).  32-bit aligned => atomic on Cortex-M4.  ISRs
 *          may read it for diagnostics; that is safe (a stale read only
 *          delays the resync by one call).
 * g_laps — completed DMA laps.  Written ONLY by the transfer-complete ISR.
 * g_lost — bytes overwritten because the consumer fell a full buffer
 *          behind.  Written ONLY by uart_rx_read() (the consumer), so it
 *          shares g_head's single-writer discipline.
 */
static volatile uint32_t g_head;
static volatile uint32_t g_laps;
static volatile uint32_t g_lost;

/* Absolute number of bytes produced since init, derived from the
 * ISR-maintained lap counter and NDTR, sampled CONSISTENTLY:
 *
 *   - g_laps is re-read until stable, so laps and NDTR always come from
 *     the same epoch;
 *   - the window where TC has already fired (NDTR reloaded) but the TC
 *     ISR has not yet incremented g_laps is closed by checking TCIF5 in
 *     DMA1->HISR: a set flag means one more completed lap on top of
 *     g_laps.  The flag is re-checked after the samples and a change
 *     (in either direction — ISR ran in between) forces a retry, which
 *     also covers the ISR's internal ordering (g_laps++ happens BEFORE
 *     the TCIF clear);
 *   - (RX_BUF_SIZE - NDTR) is masked so the transient NDTR==0 reading at
 *     the reload instant maps to "0 bytes into the new lap".
 *
 * The loop is bounded in practice: only an actual lap boundary can make
 * it retry, and TC interrupts fire at most once per 256 bytes. */
static uint32_t producer_count(void)
{
    for (;;) {
        uint32_t tc0  = ((DMA1->HISR & DMA_HISR_TCIF5) != 0u) ? 1u : 0u;
        uint32_t laps = g_laps;
        uint32_t ndtr = DMA1_Stream5->NDTR;
        uint32_t tc1  = ((DMA1->HISR & DMA_HISR_TCIF5) != 0u) ? 1u : 0u;

        if (g_laps == laps && tc1 == tc0) {
            uint32_t within = (RX_BUF_SIZE - ndtr) & RX_BUF_MASK;
            return laps * RX_BUF_SIZE + within + (tc0 ? RX_BUF_SIZE : 0u);
        }
    }
}

/* ------------------------------------------------------------------ API ---- */

void uart_rx_init(void)
{
    /* Ring state first — interrupts must never see stale indices. */
    g_head = 0u;
    g_laps = 0u;
    g_lost = 0u;

    /* Clocks: GPIOA (PA3) and USART2 (APB1).  DMA1 has no enable bit. */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    RCC->APB1ENR |= RCC_APB1ENR_USART2EN;

    /* PA3 = USART2_RX: alternate-function mode (MODER3=10b), AF7, pull-up
     * (the line idles high; a pull-up keeps it defined if the driver is
     * absent). */
    GPIOA->MODER = (GPIOA->MODER & ~GPIO_MODER_MODE3_Msk) | GPIO_MODER_MODE3_1;
    GPIOA->AFR[0] = (GPIOA->AFR[0] & ~GPIO_AFRL_AFSEL3_Msk)  /* AFR[0]=AFRL */
                                    | (0x7UL << GPIO_AFRL_AFSEL3_Pos); /* AF7 */
    GPIOA->PUPDR = (GPIOA->PUPDR & ~GPIO_PUPDR_PUPD3_Msk) | GPIO_PUPDR_PUPD3_0;

    /* ---- DMA1 Stream5: peripheral->memory, byte-wise, circular -------- */
    DMA1_Stream5->CR   = 0u;                       /* EN=0: fields writable  */
    DMA1_Stream5->PAR  = (uint32_t)(uintptr_t)&USART2->DR;  /* source: USART2 data reg */
    DMA1_Stream5->M0AR = (uint32_t)(uintptr_t)rx_buf;       /* destination ring buffer */
    DMA1_Stream5->NDTR = RX_BUF_SIZE;
    DMA1_Stream5->FCR  = 0u;                      /* FIFO direct mode (reset) */

    uint32_t cr = (0x4UL << DMA_SxCR_CHSEL_Pos)   /* CHSEL=100b: channel 4   */
                | (0x1UL << DMA_SxCR_PL_Pos)      /* PL=01b: medium priority */
                | DMA_SxCR_MINC                   /* increment memory addr   */
                | DMA_SxCR_CIRC                   /* circular: reload NDTR   */
                | DMA_SxCR_HTIE                   /* half-transfer  IRQ      */
                | DMA_SxCR_TCIE                   /* transfer-complete IRQ   */
                | DMA_SxCR_TEIE;                  /* transfer-error   IRQ    */
    /* PSIZE=MSIZE=00b (byte transfers) and DIR=00b (peripheral-to-memory)
     * are the reset values and are deliberately left at zero.  PFCTRL also
     * stays 0: DMA flow control — peripheral flow control is SDIO-only and
     * would make the DMA ignore NDTR (see header comment). */
    DMA1_Stream5->CR = cr;

    /* Clear any stale stream-5 flags, then allow the interrupt. */
    DMA1->HIFCR = DMA_HIFCR_CTCIF5 | DMA_HIFCR_CHTIF5 | DMA_HIFCR_CTEIF5;
    NVIC_ClearPendingIRQ(DMA1_Stream5_IRQn);
    NVIC_SetPriority(DMA1_Stream5_IRQn, 1u);
    NVIC_EnableIRQ(DMA1_Stream5_IRQn);

    DMA1_Stream5->CR |= DMA_SxCR_EN;              /* start receiving         */

    /* ---- USART2: 115200 8N1, receiver on, IDLE irq, DMA requests ------- */
    USART2->BRR = (UART_RX_PCLK1_HZ + (UART_RX_BAUD / 2u)) / UART_RX_BAUD;
    USART2->CR1 = USART_CR1_RE | USART_CR1_IDLEIE;
    USART2->CR3 = USART_CR3_DMAR;
    USART2->CR1 |= USART_CR1_UE;

    NVIC_SetPriority(USART2_IRQn, 2u);
    NVIC_EnableIRQ(USART2_IRQn);
}

/* Number of bytes currently readable.  Computed purely from hardware state
 * (g_laps + NDTR, sampled consistently) and the consumer's own index — no
 * shared mutable counter, hence no locking.  Unsigned wraparound arithmetic
 * makes it correct for any relative position of the counters; it never
 * over-reports (never more than the ring capacity, and in the exactly-full
 * case it reports the full RX_BUF_SIZE). */
size_t uart_rx_available(void)
{
    uint32_t produced = producer_count();
    uint32_t avail = produced - g_head;           /* 32-bit wrap-safe       */
    if (avail > RX_BUF_SIZE) {
        avail = RX_BUF_SIZE;                      /* never over-report      */
    }
    return (size_t)avail;
}

/* Copy up to `max` received bytes into dst[] and advance the consumer index.
 * Safe to call from the main loop while all interrupts fire: no interrupt
 * disabling, no critical section.  Returns the number of bytes copied.
 *
 * If the producer lapped the consumer since the last read, the stale range
 * is skipped here (single writer of g_head) and accounted in g_lost; the
 * bytes handed out are then always the newest ones still in the ring. */
size_t uart_rx_read(uint8_t *dst, size_t max)
{
    if (max == 0u) {
        return 0u;
    }

    uint32_t produced = producer_count();
    uint32_t head = g_head;                 /* private snapshot             */

    /* Overrun resync: skip forward to the oldest still-valid byte. */
    if (produced - head > RX_BUF_SIZE) {
        g_lost += produced - head - RX_BUF_SIZE;   /* exactly-once accounting */
        head    = produced - RX_BUF_SIZE;
        g_head  = head;                           /* consumer: single writer */
    }

    uint32_t n = produced - head;
    if (n > max) {
        n = (uint32_t)max;
    }

    uint32_t idx = head & RX_BUF_MASK;    /* wraparound handled by mask   */
    for (uint32_t i = 0; i < n; i++) {
        dst[i] = rx_buf[idx];              /* volatile read: DMA-owned data */
        idx = (idx + 1u) & RX_BUF_MASK;
    }

    /* All buffer loads retire before the new index becomes visible
     * (release semantics for the single store below; also prevents the
     * compiler from hoisting loads across the volatile buffer). */
    __DMB();
    g_head = head + n;                    /* single atomic store           */

    return (size_t)n;
}

/* Diagnostic: bytes lost to overrun since init (written by the consumer in
 * uart_rx_read(); exact — every overwritten byte is counted exactly once,
 * at the moment the consumer notices the lap). */
uint32_t uart_rx_lost(void)
{
    return g_lost;
}

/* ------------------------------------------------------------- ISRs ------- */

void USART2_IRQHandler(void)
{
    uint32_t sr = USART2->SR;              /* step 1 of the clear sequence  */

    if (sr & USART_SR_IDLE) {
        /* Step 2: read DR.  The SR-then-DR sequence clears IDLE (RM0090).
         * The received bytes are already in rx_buf (DMA moved them), and
         * ring positions derive from g_laps/NDTR/g_head, so nothing else
         * to do.  IDLE marks a packet boundary — hook framing logic in
         * here if needed (e.g. post a semaphore to wake a blocking
         * consumer). */
        (void)USART2->DR;
    }

    /* Note: FE/NE/ORE share the same SR+DR clear sequence, so an IDLE
     * event also cleans up error flags set alongside it.  We deliberately
     * do NOT read DR when IDLE is not set: a bare DR read would steal a
     * byte the DMA is waiting for.  (Only IDLEIE is enabled, so this
     * handler is only entered on IDLE anyway.) */
}

void DMA1_Stream5_IRQHandler(void)
{
    /* Stream 5 lives in the DMA "high" register block (streams 4..7). */
    uint32_t isr = DMA1->HISR;

    if (isr & DMA_HISR_HTIF5) {
        DMA1->HIFCR = DMA_HIFCR_CHTIF5;    /* write-1-to-clear              */
        /* Half of the ring received.  In this polled SPSC design no state
         * update is required; use this hook for RTOS wakeups if desired. */
    }

    if (isr & DMA_HISR_TCIF5) {
        /* Transfer complete: NDTR reloaded, the DMA is about to overwrite
         * byte 0.  The ONLY bookkeeping here is the lap count — overrun
         * accounting lives in uart_rx_read() so that g_head and g_lost
         * keep a single writer (the consumer).  g_laps is incremented
         * BEFORE the TCIF clear: producer_count() samples laps and TCIF5
         * together and retries on any change, so with this ordering the
         * laps/NDTR/TCIF window (TC fired, ISR not done yet) is never
         * misread. */
        g_laps++;
        DMA1->HIFCR = DMA_HIFCR_CTCIF5;
    }

    if (isr & DMA_HISR_TEIF5) {
        /* Bus/FIFO error.  Per RM0090 the hardware CLEARS the stream EN
         * bit on a transfer error — the stream does NOT keep running, it
         * is halted.  Clear the flag and re-enable the stream; it resumes
         * from the current M0AR/NDTR (circular mode keeps them pointing
         * at the correct ring position, and NDTR still holds the number
         * of remaining transfers in the lap, so position derivation stays
         * consistent).  A recurring TEIF points at a bus problem —
         * surface it if you need to. */
        DMA1->HIFCR = DMA_HIFCR_CTEIF5;
        DMA1_Stream5->CR |= DMA_SxCR_EN;
    }
}