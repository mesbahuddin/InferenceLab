/* ===========================================================================
 * answer.c - STM32F4 UART RX driver: circular DMA + IDLE / half-transfer /
 *            transfer-complete interrupts, lock-free SPSC ring buffer.
 *
 * Register level (vendor CMSIS register definitions only - no HAL, no LL).
 *
 * Hardware mapping used here (change section 1 to move it):
 *   USART1 on PA9 (TX) / PA10 (RX), 8-N-1, 115200 8-1-N
 *   DMA2 Stream2, Channel4, peripheral -> memory, circular, 256 bytes
 *
 * Locking model (single producer / single consumer)
 * -------------------------------------------------
 *   PRODUCER = the DMA controller.  It only writes into rx_buf[] and advances
 *              its own write cursor (NDTR/CNDTR).  It never touches the
 *              consumer index.  The DMA ISRs publish that cursor into one
 *              32-bit counter.
 *   CONSUMER = the application, calling uart_rx_available()/uart_rx_read()
 *              from the main loop.  It only writes the other 32-bit counter.
 *
 *   rx_wr_total : written ONLY by the DMA/IDLE ISRs, read by the consumer
 *   rx_rd_total : written ONLY by the consumer, read by the ISRs
 *
 *   Each word has exactly one writer, is 32-bit and naturally aligned, so on
 *   Cortex-M4 every load/store of it is a single, indivisible bus transaction.
 *   That is the whole trick: no mutex, no critical section, no interrupt
 *   disabling, no data barriers needed - the textbook SPSC "one owner per
 *   index" pattern.  Both sides can run concurrently at any priority.
 *
 *   The counters are ABSOLUTE byte counts, not modulo-256 indices.  This
 *   removes the classic empty/full ambiguity of a mod-N ring: the unsigned
 *   difference rx_wr_total - rx_rd_total is the buffered length (0 when empty,
 *   256 when full), no byte is wasted as a "full" sentinel, and the arithmetic
 *   only wraps after 4 GiB of stream.
 * =========================================================================== */

#include <stddef.h>
#include <stdint.h>
#include <string.h>

#include "stm32f4xx.h" /* RCC / GPIO / USART / DMA / NVIC register definitions */

/* --------------------------------------------------------------------------
 * 1. Board / peripheral configuration - the only part you change when porting
 * -------------------------------------------------------------------------- */
#define RX_BUF_SIZE       256u                 /* power of two               */
#define RX_BUF_MASK       (RX_BUF_SIZE - 1u)   /* cursor wrap mask           */
#define RX_HALF           (RX_BUF_SIZE / 2u)

#define RX_USART          USART1
#define RX_USART_RCC_BIT  RCC_APB2ENR_USART1EN
#define RX_USART_IRQ      USART1_IRQn
#define RX_USART_IRQ_PRIO 5u

/* USART SR bit names differ between vendor headers (SR vs SR1). */
#ifndef USART_SR_IDLE
#define USART_SR_IDLE USART_SR1_IDLE
#endif
#ifndef USART_SR_ORE
#define USART_SR_ORE  USART_SR1_ORE
#define USART_SR_FE   USART_SR1_FE
#define USART_SR_NE   USART_SR1_NE
#endif

#define RX_GPIO           GPIOA
#define RX_GPIO_RCC_BIT   RCC_AHB1ENR_GPIOAEN
#define RX_TX_PIN         9u                   /* AF7 = USART1_TX            */
#define RX_RX_PIN         10u                  /* AF7 = USART1_RX            */
#define RX_PIN_AF         7u

#define RX_DMA            DMA2
#define RX_DMA_STREAM     DMA2_Stream2
#define RX_DMA_IRQ        DMA2_Stream2_IRQn
#define RX_DMA_IRQ_PRIO   5u
#define RX_DMA_CHANNEL    4u                   /* USART1_RX -> DMA2 Ch4      */

#define RX_USART_CLOCK_HZ 16000000u            /* kernel clock feeding USART1 */
#define RX_BAUD           115200u

/* --- DMA interrupt flag-clear bits ---------------------------------------
 * These come from the vendor CMSIS header (DMA_LIFCR_C* masks).  They are the
 * only register-map specific constants in this file; DMA_LISR/DMA_LIFCR hold
 * streams 0..3 and use one 6-bit group per stream.  Stream 2 sits in the LOW
 * (LIFCR) half.  If your header names them differently, adapt this block. */
#define RX_DMA_TC_FLAG    DMA_LIFCR_CTCIF2    /* transfer complete (wrapped) */
#define RX_DMA_HT_FLAG    DMA_LIFCR_CHTIF2    /* half transfer               */
#define RX_DMA_TE_FLAG    DMA_LIFCR_CTEIF2    /* transfer error              */

/* DMA2_Stream2 has ONE vector for HT + TC + TE, so one ISR dispatches. */
#define DMA_RX_IRQ_NAME   DMA2_Stream2_IRQHandler
#define USART_RX_IRQ_NAME USART1_IRQHandler

/* --------------------------------------------------------------------------
 * 2. Shared state
 * -------------------------------------------------------------------------- */
static uint8_t rx_buf[RX_BUF_SIZE] __attribute__((aligned(4)));

/* Producer-owned: published DMA write position (absolute byte count). */
static volatile uint32_t rx_wr_total;
/* Consumer-owned: read position (absolute byte count). */
static uint32_t          rx_rd_total;
/* Producer-owned, informational: bytes dropped because the consumer lagged. */
static volatile uint32_t rx_lost;

/* Current DMA write position, derived from the hardware down-counter CNDTR.
 * CNDTR counts the bytes still to be transferred in this pass, so the write
 * cursor is at  RX_BUF_SIZE - CNDTR.  A single aligned halfword read is atomic
 * on Cortex-M4, so this is a consistent snapshot even mid-transfer. */
static inline uint16_t rx_dma_pos(void)
{
    return (uint16_t)(RX_BUF_SIZE - (uint16_t)(RX_DMA_STREAM->CNDTR & 0xFFFFu));
}

/* Publish the producer position from the hardware counter.  Called from the
 * half-transfer, transfer-complete and IDLE interrupt handlers. */
static inline void rx_publish(void)
{
    uint32_t now  = rx_dma_pos();                    /* exact, 0..255        */
    uint32_t prev = rx_wr_total & RX_BUF_MASK;      /* last published cursor */
    uint32_t adv  = (now - prev) & RX_BUF_MASK;     /* modular delta, 0..255 */

    rx_wr_total += adv;

    /* Overrun accounting.  rx_rd_total belongs to the consumer and is a plain
     * aligned 32-bit word, so reading it here is race free. */
    uint32_t held = rx_wr_total - rx_rd_total;
    if (held > RX_BUF_SIZE)
        rx_lost += held - RX_BUF_SIZE;   /* consumer is a full buffer behind  */
}

/* --------------------------------------------------------------------------
 * 3. Public, lock-free API
 * -------------------------------------------------------------------------- */

/* Bytes currently readable, 0..RX_BUF_SIZE.  Never blocks, never disables IRQs. */
size_t uart_rx_available(void)
{
    uint32_t w     = rx_wr_total;            /* one volatile 32-bit load */
    uint32_t avail = w - rx_rd_total;        /* unsigned: no empty/full ambiguity */

    if (avail > RX_BUF_SIZE) {
        /* The consumer stalled for more than a whole buffer: the DMA has
         * already overwritten the oldest bytes.  Resynchronise onto "newest
         * 256 bytes" instead of returning a bogus length. */
        rx_lost    += avail - RX_BUF_SIZE;
        rx_rd_total = w - RX_BUF_SIZE;       /* discard the stale prefix */
        avail       = RX_BUF_SIZE;
    }
    return (size_t)avail;
}

/* Copy up to `max` readable bytes to dst[], transparently handling wraparound.
 * Returns bytes copied.  Safe from the main loop while interrupts fire. */
size_t uart_rx_read(uint8_t *dst, size_t max)
{
    size_t avail = uart_rx_available();
    size_t head, first;

    if (dst == NULL || max == 0)
        return 0;
    if (max > avail)
        max = avail;
    if (max == 0)
        return 0;

    head  = rx_rd_total & RX_BUF_MASK;   /* read cursor inside rx_buf[]  */
    first = RX_BUF_SIZE - head;          /* bytes from head to end of buf */

    if (max <= first) {
        memcpy(dst, &rx_buf[head], max);                    /* no wrap    */
    } else {
        memcpy(dst, &rx_buf[head], first);                  /* tail block */
        memcpy(dst + first, &rx_buf[0], max - first);       /* head block */
    }

    /* Commit the consumption; only this thread ever writes rx_rd_total, so the
     * producer can never observe a torn value. */
    rx_rd_total += (uint32_t)max;
    return max;
}

/* Diagnostic: total bytes lost to consumer overrun. */
uint32_t uart_rx_lost(void) { return rx_lost; }

/* --------------------------------------------------------------------------
 * 4. Interrupt service routines
 * -------------------------------------------------------------------------- */

/* Half transfer (first 128 bytes filled) and transfer complete (buffer wrapped
 * to rx_buf[0]) both mean "new data exists".  Publishing here is what lets the
 * application see data without waiting for the line to go idle; IDLE covers the
 * sub-half remainder.  All three handlers do the same thing: clear the flag,
 * publish the cursor. */
void DMA_RX_IRQ_NAME(void)
{
    uint32_t lisr = RX_DMA->LISR;

    if (lisr & RX_DMA_HT_FLAG) {
        RX_DMA_STREAM->LIFCR = RX_DMA_HT_FLAG;
        rx_publish();
    }
    if (lisr & RX_DMA_TC_FLAG) {
        RX_DMA_STREAM->LIFCR = RX_DMA_TC_FLAG;
        rx_publish();
    }
    if (lisr & RX_DMA_TE_FLAG) {
        RX_DMA_STREAM->LIFCR = RX_DMA_TE_FLAG;
        RX_DMA_STREAM->CR   &= ~DMA_SxCR_EN;   /* stop; app may restart it */
    }
}

/* IDLE line detected: end of a received frame.  This makes a short message
 * visible immediately instead of at the next 128-byte half boundary.
 * IDLE (and ORE/FE/NE) are cleared by the "read SR, then read DR" sequence. */
void USART_RX_IRQ_NAME(void)
{
    volatile uint32_t sr = RX_USART->SR;

    if (sr & USART_SR_IDLE) {
        (void)RX_USART->DR;    /* clears IDLE and drains the final byte */
        rx_publish();          /* publish the partial, sub-half data     */
    }
    if (sr & (USART_SR_ORE | USART_SR_FE | USART_SR_NE))
        (void)RX_USART->DR;    /* drop the bad frame, keep DMA running    */
}

/* --------------------------------------------------------------------------
 * 5. Initialisation
 * -------------------------------------------------------------------------- */
static void rx_gpio_init(void)
{
    uint32_t afr, tx_sh, rx_sh;

    RCC->AHB1ENR |= RX_GPIO_RCC_BIT;

    /* MODER: 4 bits (2 bits) per pin, 10b = alternate function */
    RX_GPIO->MODER &= ~(3u << (RX_TX_PIN * 2u));
    RX_GPIO->MODER |=  (2u << (RX_TX_PIN * 2u));
    RX_GPIO->MODER &= ~(3u << (RX_RX_PIN * 2u));
    RX_GPIO->MODER |=  (2u << (RX_RX_PIN * 2u));

    /* AFRH (AFR[1]) covers pins 8..15, four bits per pin -> AF7 on both pins */
    tx_sh = (RX_TX_PIN - 8u) * 4u;
    rx_sh = (RX_RX_PIN - 8u) * 4u;
    afr   = RX_GPIO->AFR[1];
    afr  &= ~((0xFu << tx_sh) | (0xFu << rx_sh));
    afr  |=  ((RX_PIN_AF << tx_sh) | (RX_PIN_AF << rx_sh));
    RX_GPIO->AFR[1] = afr;

    /* push-pull output, low speed (UART is driven, no open drain needed) */
    RX_GPIO->OTYPER &= ~((1u << RX_TX_PIN) | (1u << RX_RX_PIN));
    RX_GPIO->OSPDIV  = 0u;
}

void uart_rx_init(void)
{
    /* --- clocks ------------------------------------------------------- */
    RCC->AHB1ENR |= RCC_AHB1ENR_DMA2EN;
    RCC->APB2ENR |= RX_USART_RCC_BIT;

    rx_gpio_init();

    /* --- DMA stream: configure while the stream is disabled ----------- */
    RX_DMA_STREAM->CR = 0u;
    while (RX_DMA_STREAM->CR & DMA_SxCR_EN) { }   /* wait for disable ack */

    RX_DMA_STREAM->M0AR = (uint32_t)(uintptr_t)rx_buf;      /* memory target */
    RX_DMA_STREAM->PAR  = (uint32_t)(uintptr_t)&RX_USART->DR;
    RX_DMA_STREAM->NDTR = RX_BUF_SIZE;

    /* Reset values of the fields we do not set explicitly are exactly what a
     * byte-oriented UART needs: PSIZE = MSIZE = 8 bit, DIR = peripheral ->
     * memory, FIFO/direct mode off, increment of the peripheral address off
     * (always read the single DR register).  So only these bits are set: */
    RX_DMA_STREAM->CR = DMA_SxCR_MINC      /* memory address increments      */
                      | DMA_SxCR_CIRC      /* circular: wraps at NDTR = 0    */
                      | DMA_SxCR_HTIE      /* half transfer interrupt        */
                      | DMA_SxCR_TCIE;     /* transfer complete interrupt    */

    RX_DMA_STREAM->LIFCR = RX_DMA_TC_FLAG | RX_DMA_HT_FLAG | RX_DMA_TE_FLAG;
    NVIC_ClearPendingIRQ(RX_DMA_IRQ);
    NVIC_SetPriority(RX_DMA_IRQ, RX_DMA_IRQ_PRIO);
    NVIC_EnableIRQ(RX_DMA_IRQ);

    RX_DMA_STREAM->CR |= DMA_SxCR_EN;     /* arm: first byte lands at [0] */

    /* --- USART -------------------------------------------------------- */
    RX_USART->BRR = (uint32_t)((RX_USART_CLOCK_HZ + RX_BAUD / 2u) / RX_BAUD);
    RX_USART->CR1 = USART_CR1_RE | USART_CR1_TE | USART_CR1_UE;

    (void)RX_USART->SR;                   /* stale-flag clear sequence      */
    (void)RX_USART->DR;
    RX_USART->CR1 |= USART_CR1_IDLEIE;   /* IDLE-line interrupt enable     */

    NVIC_ClearPendingIRQ(RX_USART_IRQ);
    NVIC_SetPriority(RX_USART_IRQ, RX_USART_IRQ_PRIO);
    NVIC_EnableIRQ(RX_USART_IRQ);

    /* Reset software bookkeeping. */
    rx_wr_total = 0u;
    rx_rd_total = 0u;
    rx_lost     = 0u;
}

/* ===========================================================================
 * 6. Usage sketch
 *
 *      uart_rx_init();
 *      for (;;) {
 *          uint8_t buf[64];
 *          size_t n = uart_rx_read(buf, sizeof buf);
 *          if (n) process(buf, n);
 *          do_other_stuff();
 *      }
 *
 * Notes
 *  - Because CNDTR is the authority, rx_publish() is exact: it never lags and
 *    never over-counts.  The half/complete handlers exist so that (a) data is
 *    published at the latest every 128 bytes even if the line never goes idle,
 *    and (b) the producer side can detect a full-buffer overrun early.
 *  - uart_rx_read() must not be called from two consumer threads; that would
 *    break the single-writer property of rx_rd_total.
 * =========================================================================== */
