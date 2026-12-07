/* =============================================================================
 *  uart_rx_dma.c  --  STM32F4 UART receive driver
 *                     DMA circular buffer + IDLE / HT / TC interrupts
 *                     lock-free SPSC (single-producer / single-consumer) API
 *
 *  Target : STM32F4xx, CMSIS register level only (no HAL, no SPL)
 *  Default instance: USART1 / DMA2 Stream2 / Channel 4 (USART1_TX default ch.)
 *  Build: compile for Cortex-M4 (e.g. arm-none-eabi-gcc -mcpu=cortex-m4),
 *         link against your startup file + system_stm32f4xx.c.
 *
 *  Data path (zero copy, nothing is memcpy'd byte by byte):
 *        RX pin -> UART RDR -> DMA (circular, 256 B) -> g_rx_buf[]
 *
 *  Roles
 *      producer  : the DMA engine (it alone advances the write index, in
 *                  hardware, inside DMA_SxNDTR) plus the DMA/USART ISRs for
 *                  wrap events, overrun accounting and error recovery.
 *      consumer  : the application main loop (it alone advances the read
 *                  index g_rd_pos).
 *
 *  The write index is NOT maintained byte-by-byte in software.  It is derived
 *  on demand from the hardware remaining-count register:
 *
 *        wr_pos = UART_RX_BUF_SIZE - DMA_SxNDTR      ("bytes already filled")
 *
 *  so uart_rx_available() / uart_rx_read() are correct at every instant,
 *  including in the window between "DMA stored a byte" and "the ISR ran".
 * ========================================================================== */

#include <stddef.h>
#include <stdint.h>
#include <string.h>

#include "stm32f4xx.h"      /* CMSIS device header: USART/DMA/GPIO/RCC regs */

#ifdef __cplusplus
extern "C" {
#endif

/* ---------------------------------------------------------------------------
 * 1. Configuration
 * ------------------------------------------------------------------------ */
#ifndef UART_RX_BUF_SIZE
#define UART_RX_BUF_SIZE        256u                    /* must be 2^n       */
#endif
#define UART_RX_BUF_MASK        (UART_RX_BUF_SIZE - 1u)

/* One slot is deliberately sacrificed: with indices reduced to 8 bits,
 * "0 bytes pending" and "256 bytes pending" would both look like wr == rd.
 * Usable capacity is therefore UART_RX_BUF_SIZE - 1 = 255 bytes. */
#define UART_RX_CAPACITY        (UART_RX_BUF_SIZE - 1u)

#ifndef UART_RX_UART
#define UART_RX_UART            USART1
#endif
#ifndef UART_RX_UART_IRQn
#define UART_RX_UART_IRQn       USART1_IRQn
#endif
#ifndef UART_RX_UART_IRQ
#define UART_RX_UART_IRQ        USART1_IRQHandler
#endif
#ifndef UART_RX_UART_APB_REG
#define UART_RX_UART_APB_REG    RCC->APB2ENR        /* APB2ENR for USART1 */
#define UART_RX_UART_APB_EN     RCC_APB2ENR_USART1EN
#endif
/* clock feeding the USART core (PCLK1 for USART1/USART2/USART3/UART4/...) */
#ifndef UART_RX_PCLK_HZ
#define UART_RX_PCLK_HZ         16000000u
#endif

#ifndef UART_RX_STREAM
#define UART_RX_STREAM          DMA2_Stream2
#endif
#ifndef UART_RX_STREAM_IRQn
#define UART_RX_STREAM_IRQn     DMA2_Stream2_IRQn
#endif
#ifndef UART_RX_STREAM_IRQ
#define UART_RX_STREAM_IRQ      DMA2_Stream2_IRQHandler
#endif
/* DMA stream index inside DMA2 (0..7) -- used for LIFCR/LISR flag position */
/* Index of the stream inside its DMA controller (0..7).  0..3 -> LISR/LIFCR,
 * 4..7 -> HISR/HIFCR. */
#ifndef UART_RX_STREAM_IDX
#define UART_RX_STREAM_IDX      2u
#endif

/* DMA channel wired to this stream (DMA2_Stream2 <-> Channel4 for USART1_TX;
 * see the "DMA2 requests" table in RM0390 section 10.3) */
#ifndef UART_RX_DMA_CHANNEL
#define UART_RX_DMA_CHANNEL     4u                    /* CHSEL field value   */
#endif

/* GPIO pins carrying RX (TX brought up too, it is convenient) --------------- */
#ifndef UART_RX_GPIO_PORT
#define UART_RX_GPIO_PORT       GPIOA
#endif
#ifndef UART_RX_GPIO_AHB_EN
#define UART_RX_GPIO_AHB_EN     RCC_AHB1ENR_GPIOAEN
#endif
#ifndef UART_RX_RX_PIN
#define UART_RX_RX_PIN          10u                    /* PA10 = USART1_RX   */
#endif
#ifndef UART_RX_TX_PIN
#define UART_RX_TX_PIN          9u                     /* PA9  = USART1_TX   */
#endif
#ifndef UART_RX_AF
#define UART_RX_AF              7u                     /* AF7 = USART1       */
#endif

/* ---------------------------------------------------------------------------
 * 2. Register bit definitions that are not guaranteed to exist in every CMSIS
 *    version.  The #ifndef makes each one a no-op when the header already
 *    provides it, so this block is harmless (and self-documenting) either way.
 *    Values follow RM0390 (STM32F405/407 reference manual).
 * ------------------------------------------------------------------------ */
/* USART_SR: PE0 FE1 NE2 ORE3 IDLE4 RXNE5 TC6 TXE7 */
#ifndef USART_SR_PE
#define RX_SR_PE    (1u << 0)
#else
#define RX_SR_PE    USART_SR_PE
#endif
#ifndef USART_SR_FE
#define RX_SR_FE    (1u << 1)
#else
#define RX_SR_FE    USART_SR_FE
#endif
#ifndef USART_SR_NE
#define RX_SR_NE    (1u << 2)
#else
#define RX_SR_NE    USART_SR_NE
#endif
#ifndef USART_SR_ORE
#define RX_SR_ORE   (1u << 3)
#else
#define RX_SR_ORE   USART_SR_ORE
#endif
#ifndef USART_SR_IDLE
#define RX_SR_IDLE  (1u << 4)
#else
#define RX_SR_IDLE  USART_SR_IDLE
#endif

/* DMA LISR / LIFCR: the four streams of a DMA controller share one 32-bit
 * register.  The flag groups are NOT evenly spaced (verified against ST's own
 * STM32F407 CMSIS SVD, STMicroelectronics_CMSIS_SVD/STM32F407.svd):
 *
 *      stream%4 : FE  DME  TE  HT  TC   group base bit
 *         0     :  0   2   3   4   5    ->  0
 *         1     :  6   8   9  10  11    ->  6
 *         2     : 16  18  19  20  21    -> 16
 *         3     : 22  24  25  26  27    -> 22
 *
 * streams 4..7 use the same offsets inside HISR / HIFCR.  The flags are
 * read-only in LISR/HISR and write-1-to-clear in LIFCR/HIFCR at the very same
 * bit positions, so one set of masks serves both. */
static const uint8_t rx_flag_base[4] = { 0u, 6u, 16u, 22u };

#define RX_STREAM_HIGH   ((UART_RX_STREAM_IDX >> 2u) & 1u)   /* 0: L*, 1: H* */
#define RX_FLAG_BIT(which)                                                 \
    ((uint32_t)(1u << (rx_flag_base[UART_RX_STREAM_IDX & 3u] + (which))))

#define RX_IFE   RX_FLAG_BIT(0u)     /* frame error            */
#define RX_IDME  RX_FLAG_BIT(2u)     /* direct-mode error      */
#define RX_TE    RX_FLAG_BIT(3u)     /* transfer error         */
#define RX_HT    RX_FLAG_BIT(4u)     /* half transfer          */
#define RX_TC    RX_FLAG_BIT(5u)     /* transfer complete      */

/* DMA_SxCR bits (RM0390, SxCR @ stream base 0x10 + 0x18*n).
 * PSIZE/MSIZE/DIR/PL/CT/DBM stay 0 = default: byte transfers,
 * peripheral -> memory, low priority, single (non double-buffered) mode. */
#define RX_CR_EN      (1u << 0)      /* stream enable                          */
#define RX_CR_DMEIE   (1u << 1)      /* direct-mode error interrupt enable    */
#define RX_CR_TEIE    (1u << 2)      /* transfer error interrupt enable       */
#define RX_CR_HTIE    (1u << 3)      /* half transfer interrupt enable        */
#define RX_CR_TCIE    (1u << 4)      /* transfer complete interrupt enable    */
#define RX_CR_MINC    (1u << 10)     /* memory address increment              */
#define RX_CR_PINC    (1u << 9)      /* peripheral address increment (unused) */
#define RX_CR_CIRC    (1u << 8)      /* CIRCULAR mode: NDTR reloads at 0      */
#define RX_CR_CHSEL   (UART_RX_DMA_CHANNEL << 25)   /* DMA channel request    */

/* DMA_SxFCR */
#define RX_FCR_DMDIS  (1u << 2)      /* direct mode: bypass the FIFO          */

/* ---------------------------------------------------------------------------
 * 3. Shared state
 *
 *    g_wr_pos / g_wr_total : written only by DMA + ISR context
 *    g_rd_pos / g_rd_total : written only by consumer context
 *
 *    All indices are 32-bit and naturally aligned, so every load/store is
 *    single-copy atomic on Cortex-M4 (no tearing, no need for LDREX/STREX or
 *    interrupt masking).  Each variable has exactly one writer and at least
 *    one reader, which is the SPSC precondition: the producer never reads the
 *    consumer's index and the consumer never writes the producer's index, so
 *    no mutual exclusion is required -- only *store ordering*, which is made
 *    explicit with the __DSB() barriers below.
 * ------------------------------------------------------------------------ */
static uint8_t g_rx_buf[UART_RX_BUF_SIZE] __attribute__((aligned(4)));

static volatile uint32_t g_wr_pos;     /* DMA write index, modulo BUF_SIZE   */
static volatile uint32_t g_rd_pos;     /* consumer read index, mod BUF_SIZE  */

static volatile uint32_t g_wr_total;   /* ISR-acknowledged bytes produced    */
static volatile uint32_t g_rd_total;   /* bytes handed to the application    */

static volatile uint32_t g_overrun;    /* bytes lost: DMA lapped the consumer*/
static volatile uint32_t g_idle_cnt;   /* IDLE events (diagnostics)          */

/* Optional "a burst just ended" notification.  Called from INTERRUPT context:
 * do not block, do not malloc, keep it short. */
static void (*g_idle_cb)(const uint8_t *data, size_t len);

/* ---------------------------------------------------------------------------
 * 4. Write-position helper -- the heart of the driver
 * ------------------------------------------------------------------------ */
/* DMA_SxNDTR counts *down* the number of transfers still to do.  The number of
 * bytes the DMA has already filled in the current lap is therefore
 *
 *        wr_pos = BUF_SIZE - NDTR          ->  range 0..256
 *
 * wr_pos == 256 happens only in the instant before NDTR is reloaded at the
 * wrap point; masking it to 8 bits turns it into 0, which is exactly the value
 * the ring arithmetic needs, so no special case is required. */
static inline uint32_t hw_wr_pos(void)
{
    return (uint32_t)(UART_RX_BUF_SIZE - UART_RX_STREAM->NDTR);
}

/* ---------------------------------------------------------------------------
 * 5. Init
 * ------------------------------------------------------------------------ */
void uart_rx_init(uint32_t baudrate, void (*idle_cb)(const uint8_t *, size_t))
{
    DMA_Stream_TypeDef *s = UART_RX_STREAM;

    g_idle_cb  = idle_cb;
    g_wr_pos   = g_rd_pos = 0;
    g_wr_total = g_rd_total = 0;
    g_overrun  = g_idle_cnt = 0;
    (void)memset(g_rx_buf, 0, sizeof g_rx_buf);

    /* ---- clocks -------------------------------------------------------- */
    RCC->AHB1ENR |= RCC_AHB1ENR_DMA2EN | UART_RX_GPIO_AHB_EN;
    UART_RX_UART_APB_REG |= UART_RX_UART_APB_EN;

    /* ---- GPIO: alternate function 7, very-high speed, pull-up on RX ---- */
    {
        volatile uint32_t *moder   = &UART_RX_GPIO_PORT->MODER;
        volatile uint32_t *ospeedr = &UART_RX_GPIO_PORT->OSPEEDR;
        volatile uint32_t *pupdr   = &UART_RX_GPIO_PORT->PUPDR;
        volatile uint32_t *otyper  = &UART_RX_GPIO_PORT->OTYPER;
        volatile uint32_t *afr     = (UART_RX_TX_PIN < 8u || UART_RX_RX_PIN < 8u)
                                   ? &UART_RX_GPIO_PORT->AFR[0]
                                   : &UART_RX_GPIO_PORT->AFR[1];
        uint32_t tx_base = (UART_RX_TX_PIN < 8u) ? 0u : 8u;
        uint32_t rx_base = (UART_RX_RX_PIN < 8u) ? 0u : 8u;
        uint32_t tx_idx  = UART_RX_TX_PIN - tx_base;
        uint32_t rx_idx  = UART_RX_RX_PIN - rx_base;

        /* MODER: 2 bits/pin, 0b10 = alternate function */
        *moder   = (*moder   & ~(3u << (2u * UART_RX_TX_PIN)))
                 | (2u << (2u * UART_RX_TX_PIN));
        *moder   = (*moder   & ~(3u << (2u * UART_RX_RX_PIN)))
                 | (2u << (2u * UART_RX_RX_PIN));
        /* OSPEEDR: 0b10 = very high speed (50 MHz and above) */
        *ospeedr |= 2u << (2u * UART_RX_TX_PIN);
        *ospeedr |= 2u << (2u * UART_RX_RX_PIN);
        /* PUPDR: 0b01 = pull-up (RX must not float when the cable is absent) */
        *pupdr   |= 1u << (2u * UART_RX_TX_PIN);
        *pupdr   |= 1u << (2u * UART_RX_RX_PIN);
        /* OTYPER: 0 = push-pull (only meaningful for TX) */
        *otyper  &= ~(1u << UART_RX_TX_PIN);
        /* AFR: 4 bits/pin, AF7 */
        *afr     = (*afr & ~(0xFu << (4u * tx_idx))) | (UART_RX_AF << (4u * tx_idx));
        *afr     = (*afr & ~(0xFu << (4u * rx_idx))) | (UART_RX_AF << (4u * rx_idx));
    }

    /* ---- USART: 8 data bits, no parity, 1 stop bit, no flow control ---- */
    UART_RX_UART->CR1 = 0u;               /* UE = 0 while reprogramming      */
    UART_RX_UART->CR2 = 0u;               /* no multi-processor / LIN tricks */
    UART_RX_UART->CR3 = 0u;               /* no ERIO/DMAT/RTSE/CTSE          */
    UART_RX_UART->GTPR = 0u;

    /* OVER8 = 0 -> BRR = f_ck / f_baud  (11-bit mantissa + 4-bit fraction,
       the value written here is the scaled integer part only) */
    UART_RX_UART->BRR = (uint32_t)(UART_RX_PCLK_HZ / baudrate);

    /* CR1 = UE | RE | TE | IDLEIE.
       RXNEIE stays OFF on purpose: with the DMA armed, the CPU must not steal
       bytes out of RDR, otherwise the DMA would transfer garbage. */
    UART_RX_UART->CR1 = USART_CR1_UE | USART_CR1_RE | USART_CR1_TE
                      | USART_CR1_IDLEIE;

    /* ---- DMA stream: peripheral -> memory, circular, 8-bit ------------ */
    s->CR = 0u;                                        /* stop the stream   */
    while (s->CR & RX_CR_EN) { /* wait for the "stream disabled" ack bit  */ }

    s->FCR   = RX_FCR_DMDIS;   /* direct mode: RDR -> memory with no FIFO
                                  packing, so a partial burst is never left
                                  sitting inside the FIFO across a wrap */
    s->M0AR  = (uint32_t)g_rx_buf;                     /* memory base       */
    s->NDTR  = UART_RX_BUF_SIZE;                      /* 256 per lap       */
    s->PAR   = (uint32_t)(&UART_RX_UART->DR);         /* source            */

    /* Clear any flags left over from a previous session, otherwise the stream
       ISR fires immediately when it is enabled. */
    if (RX_STREAM_HIGH) {
        UART_RX_STREAM->HIFCR = RX_IFE | RX_IDME | RX_TE | RX_HT | RX_TC;
    } else {
        UART_RX_STREAM->LIFCR = RX_IFE | RX_IDME | RX_TE | RX_HT | RX_TC;
    }

    /* SxCR without EN: CHSEL | MINC | CIRC | DMEIE | TEIE | HTIE | TCIE.
       MINC=1 -> memory walks through the 256-byte buffer; PINC=0 -> always read
       the same DR address; CIRC=1 -> NDTR reloads to 256 at the wrap point, so
       the stream never stops; PSIZE=MSIZE=0 -> byte granularity; DIR=0 ->
       peripheral to memory; PL=00 -> low priority; CT/DBM=0 -> single buffer.
       HTIE/TCIE/TEIE/DMEIE arm the stream-level interrupts. */
    s->CR = RX_CR_CHSEL | RX_CR_MINC | RX_CR_CIRC
          | RX_CR_DMEIE | RX_CR_TEIE | RX_CR_HTIE | RX_CR_TCIE;

    /* ---- interrupts ---------------------------------------------------- */
    /* HT fires when NDTR reaches the half mark (after 128 bytes), TC when it
       reaches 0 (after 256 bytes).  In circular mode both repeat forever and
       therefore mark exactly the two wrap points of the ring. */
    NVIC_SetPriority(UART_RX_STREAM_IRQn, 1);   /* producer side: higher prio */
    NVIC_EnableIRQ(UART_RX_STREAM_IRQn);

    NVIC_SetPriority(UART_RX_UART_IRQn, 1);
    NVIC_EnableIRQ(UART_RX_UART_IRQn);          /* IDLEIE is already enabled */

    /* Arm the DMA last, so the ISRs are already live when the first transfer
       completes; the first RXNE is then serviced automatically. */
    s->CR |= RX_CR_EN;
}

/* ---------------------------------------------------------------------------
 * 6. Lock-free SPSC consumer API
 * ------------------------------------------------------------------------ */

/* Bytes held in g_rx_buf and not yet consumed.
 * Derived from the *live* hardware pointer, hence exact even between
 * interrupts; the cost is a single 32-bit APB read of DMA_SxNDTR. */
size_t uart_rx_available(void)
{
    uint32_t wr = hw_wr_pos();     /* producer index, from hardware   */
    uint32_t rd = g_rd_pos;        /* consumer index, our own         */

    /* Both indices are the same quantity modulo 256.  Masking the difference
       yields the number of bytes in the half-open range [rd, wr) walked
       forward around the ring -- wraparound handled by the arithmetic alone,
       with no branch and no copy. */
    return (size_t)((wr - rd) & UART_RX_BUF_MASK);
}

/* Copy at most `max` bytes, oldest byte first; return how many were copied.
 * Safe to call from the main loop while the DMA and the ISRs are running:
 * the consumer only ever touches g_rd_pos / g_rd_total, which no ISR writes. */
size_t uart_rx_read(uint8_t *dst, size_t max)
{
    uint32_t avail, rd, tail, n1;
    size_t   n2;

    if (dst == NULL || max == 0) {
        return 0;
    }

    avail = uart_rx_available();
    if (avail == 0) {
        return 0;
    }
    if (max > (size_t)avail) {
        max = (size_t)avail;      /* never read past what the DMA produced */
    }

    rd   = g_rd_pos & UART_RX_BUF_MASK;      /* 0..255 */
    tail = UART_RX_BUF_SIZE - rd;            /* bytes left in segment 1    */
    n1   = (tail < max) ? tail : (uint32_t)max;

    /* --- segment 1: [rd .. BUF_SIZE) --- */
    memcpy(dst, &g_rx_buf[rd], n1);

    /* Publish the advanced consumer index only *after* those bytes have been
       copied out: an ISR sampling g_rd_pos can then never observe an index
       ahead of what we really consumed (which would hide an overrun).
       __DSB() guarantees the store reaches the bus in this order.
       Note the mask: rd + n1 can be exactly BUF_SIZE (we stopped on the last
       slot), and BUF_SIZE & MASK == 0 is the correct wrapped index. */
    g_rd_pos = (rd + n1) & UART_RX_BUF_MASK;

    /* --- segment 2: wraparound remainder [0 .. ) --- */
    n2 = max - n1;
    if (n2 != 0) {
        memcpy(dst + n1, g_rx_buf, n2);
        /* Fold in the second segment as well; forgetting this term would move
           the read index *backwards* and desynchronise the whole stream. */
        g_rd_pos = (g_rd_pos + (uint32_t)n2) & UART_RX_BUF_MASK;
    }

    g_rd_total += (uint32_t)max;
    __DSB();                                /* consumer release barrier */
    return (size_t)max;
}

/* ---------------------------------------------------------------------------
 * 7. Housekeeping / diagnostics
 * ------------------------------------------------------------------------ */

/* Conservative overrun accounting.  g_wr_total advances only at ISR granularity
 * (+128 per event), so it lags the hardware by a bounded amount; anything beyond
 * one buffer plus one half-buffer of "pending" can only mean the consumer did
 * not run and the DMA overwrote unread data. */
static void rx_check_overrun(void)
{
    if ((g_wr_total - g_rd_total) > (UART_RX_BUF_SIZE + UART_RX_BUF_SIZE / 2u)) {
        g_overrun++;
    }
}

/* Bytes lost because the DMA wrapped onto unread data. */
uint32_t uart_rx_overrun_count(void) { return g_overrun; }
uint32_t uart_rx_idle_count(void)    { return g_idle_cnt;     }

/* Total bytes consumed since init (useful for 64-bit-ish statistics). */
uint32_t uart_rx_total_read(void)    { return g_rd_total;     }

/* Discard everything (protocol resync, framing error, mode switch).
 * g_rd_pos is only written here and by uart_rx_read(), both consumer context. */
void uart_rx_flush(void)
{
    uint32_t wr = hw_wr_pos();
    NVIC_DisableIRQ(UART_RX_UART_IRQn);
    g_rd_pos   = wr;
    g_rd_total = g_wr_total;
    __DSB();
    NVIC_EnableIRQ(UART_RX_UART_IRQn);
}

/* Blocking-ish helper for the main loop (polls; swap for an RTOS semaphore
 * signalled from the IDLE/HT/TC ISR if you have one). */
size_t uart_rx_wait_and_read(uint8_t *dst, size_t max, uint32_t spin_limit)
{
    while (uart_rx_available() == 0) {
        if (spin_limit-- == 0u) {
            return 0;
        }
    }
    return uart_rx_read(dst, max);
}

/* ---------------------------------------------------------------------------
 * 8. DMA ISR: half transfer + transfer complete
 *
 *    In circular mode the stream never terminates, so HT (at byte 128) and TC
 *    (at byte 256, i.e. the wrap) are simply the two "the DMA passed this point"
 *    markers.  They are *not* needed to compute availability -- NDTR gives that
 *    exactly -- they are used for overrun accounting, for statistics and for
 *    error recovery.  If you have an RTOS you can pend a semaphore here to get
 *    an interrupt-driven consumer with bounded latency of at most 128 bytes.
 * ------------------------------------------------------------------------ */
void UART_RX_STREAM_IRQ(void)
{
    /* Same bit positions in HISR/HIFCR for streams 4..7. */
    volatile uint32_t *isr  = RX_STREAM_HIGH ? &UART_RX_STREAM->HISR
                                             : &UART_RX_STREAM->LISR;
    volatile uint32_t *ifcr = RX_STREAM_HIGH ? &UART_RX_STREAM->HIFCR
                                             : &UART_RX_STREAM->LIFCR;
    uint32_t flags = *isr;                      /* which flags are pending   */

    if (flags & RX_HT) {                        /* half of the buffer done   */
        *ifcr = RX_HT;                          /* write-1-to-clear          */
        g_wr_pos   = UART_RX_BUF_SIZE / 2u;     /* mirror, for debugging    */
        g_wr_total += UART_RX_BUF_SIZE / 2u;    /* +128 bytes acknowledged  */
        rx_check_overrun();
    }

    if (flags & RX_TC) {                        /* whole buffer done: wrap   */
        *ifcr = RX_TC;
        g_wr_pos   = 0u;                        /* NDTR reloaded to 256     */
        g_wr_total += UART_RX_BUF_SIZE / 2u;
        rx_check_overrun();
    }

    /* Direct-mode misalignment / transfer error: if not cleared, the stream
       stops for good.  Restart it from the buffer base. */
    if (flags & (RX_TE | RX_IDME | RX_IFE)) {
        *ifcr = RX_TE | RX_IDME | RX_IFE;
        UART_RX_STREAM->CR   &= ~RX_CR_EN;
        while (UART_RX_STREAM->CR & RX_CR_EN) { }
        UART_RX_STREAM->M0AR  = (uint32_t)g_rx_buf;
        UART_RX_STREAM->NDTR  = UART_RX_BUF_SIZE;
        UART_RX_STREAM->CR   |= RX_CR_EN;
        g_overrun++;
    }
}

/* ---------------------------------------------------------------------------
 * 9. USART ISR: IDLE line detected (+ line error handling)
 *
 *    IDLE carries no position information in this design (NDTR does).  Its job
 *    is to tell the consumer "the current burst of characters just ended", so a
 *    short command such as a 3-byte request is delivered after ~1 character
 *    time instead of waiting for the next 128-byte half-transfer boundary.
 *    This is why both mechanisms are needed: IDLE gives low latency for short
 *    messages, HT/TC guarantee that long streams are never left unattended.
 * ------------------------------------------------------------------------ */
void UART_RX_UART_IRQ(void)
{
    uint32_t sr = UART_RX_UART->SR;

    /* Overrun: a new character replaced the previous one before it could be
       read.  Cleared by the SR-then-DR read sequence; the byte is lost anyway. */
    if (sr & RX_SR_ORE) {
        (void)UART_RX_UART->DR;
        g_overrun++;
    }

    /* Framing / noise error: drop the corrupted character. */
    if (sr & (RX_SR_FE | RX_SR_NE)) {
        (void)UART_RX_UART->DR;
    }

    if (sr & RX_SR_IDLE) {
        /* IDLE is cleared by the "read SR (already done above), then read DR"
           sequence.  With the DMA armed the freshly received character has
           already been copied into g_rx_buf, so DR still holds the previous
           character; reading it here returns that harmless duplicate into the
           void and loses nothing from the ring buffer.  (Never read DR when
           RXNE is set and the DMA is not running -- that would steal a byte.) */
        (void)UART_RX_UART->DR;
        g_idle_cnt++;

        if (g_idle_cb != NULL) {
            size_t n = uart_rx_available();
            if (n != 0) {
                /* Note: the pointer is a snapshot into the circular buffer and
                 * the length may span the wrap; the callback should treat it as
                 * "at least n bytes starting here", or call uart_rx_read(). */
                g_idle_cb(&g_rx_buf[g_rd_pos & UART_RX_BUF_MASK], n);
            }
        }
    }
}

#ifdef __cplusplus
}
#endif

/* ============================ end of file ================================ */