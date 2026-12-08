/* =========================================================================
 * answer.c — STM32F4 UART receive driver:
 *   DMA circular mode (256 B) + IDLE / half-transfer / transfer-complete
 *   interrupts -> lock-free SPSC byte stream API for the main loop.
 *
 * Register-level code (CMSIS device header only, no HAL/LL library).
 *
 * Example wiring used here (any UART/DMA stream works the same way):
 *   USART1 RX  = PA10 (AF7)
 *   USART1 RX DMA request = DMA2, Channel 4  -> use DMA2 Stream 5
 *      (RM0390 DMA2 request map: USART1_RX = DMA2 Stream4 or Stream5, CH4)
 *
 * Data path:
 *   USART1->DR --(DMA circular)--> dma_buf[256]
 *        HT/TC/IDLE IRQ  -->  dma_rx_drain()  (copies new bytes into a
 *                                         512-byte software ring buffer)
 *   main loop            -->  uart_rx_read()  (consumes from the ring)
 *
 * The software ring is a classic single-producer / single-consumer queue:
 *   producer = the ISRs (one producer, pre-empts everything)
 *   consumer = uart_rx_read() in the main loop (single consumer)
 * Both sides own a monotonic 32-bit counter; publishing/reading those
 * counters is what makes the queue lock-free.
 * ========================================================================= */

#include <stddef.h>
#include <stdint.h>
#include "stm32f4xx.h"   /* CMSIS device header: register names only */

/* ------------------------- tunables ----------------------------------- */

#define RX_DMA_SIZE   256u                 /* DMA circular buffer (task) */
#define RX_RING_SIZE  512u                 /* software ring, power of 2  */
#define RX_RING_MASK  (RX_RING_SIZE - 1u)

/* ------------------------- state -------------------------------------- */

/* DMA target buffer. Producer (DMA) writes it; we only read it inside ISRs
 * that run to completion, so no locking is needed here. */
static volatile uint8_t dma_buf[RX_DMA_SIZE] __attribute__((aligned(4)));

/* Software SPSC ring: the actual queue handed to the application. */
static uint8_t ring[RX_RING_SIZE];

/* Monotonic byte counters (never wrap in practice: 2^32 bytes).
 * wr is written only by ISRs (producer).
 * rd is written only by uart_rx_read() (consumer).
 * Cross-side visibility is via the volatile qualifier; on Cortex-M4 a
 * 32-bit aligned load/store cannot tear, and the ISR cannot be nested
 * with itself, so a single producer + single consumer is safe with no
 * locks. See answer.md for the ordering discussion. */
static volatile size_t ring_wr;   /* bytes pushed by ISRs   */
static volatile size_t ring_rd;   /* bytes pulled by app    */

/* Last DMA write position observed by the ISRs (0..RX_DMA_SIZE-1). */
static uint32_t dma_last_pos;

/* Diagnostics (informational only). */
static volatile uint32_t overrun_bytes;    /* dropped due to ring full */

/* ------------------------- helpers ------------------------------------ */

/* Current DMA write position: the DMA decrements CNDTR, so
 *   position = RX_DMA_SIZE - CNDTR          (modulo RX_DMA_SIZE)
 * When CNDTR hits 0 the transfer-complete interrupt fires and the DMA
 * reloads CNDTR with RX_DMA_SIZE, i.e. position wraps back to 0. */
static inline uint32_t dma_write_pos(void)
{
    return RX_DMA_SIZE - (uint32_t)DMA2_Stream5->CNDTR;
}

/* Push n bytes into the software ring (ISR / producer side only).
 * If the ring would overflow, the *new* bytes are dropped and counted
 * (overrunning the consumer's unread data would corrupt it). */
static void ring_push(const volatile uint8_t *src, size_t n)
{
    size_t wr = ring_wr;              /* my own counter, private snapshot */
    size_t rd = ring_rd;              /* published by the consumer        */
    size_t free_bytes = RX_RING_SIZE - (wr - rd);

    if (n > free_bytes) {
        overrun_bytes += (uint32_t)(n - free_bytes);
        n = free_bytes;               /* drop what does not fit */
    }
    if (n == 0)
        return;

    /* Copy in up to two chunks; this handles the ring wraparound. */
    size_t tail = wr & RX_RING_MASK;
    size_t first = RX_RING_SIZE - tail;
    if (first > n)
        first = n;

    for (size_t i = 0; i < first; i++)
        ring[tail + i] = src[i];

    size_t rest = n - first;
    if (rest) {
        for (size_t i = 0; i < rest; i++)
            ring[i] = src[first + i];
    }

    __DSB();                 /* data stores complete before we publish wr */
    ring_wr = wr + n;        /* publish: consumer now sees the new bytes  */
}

/* Pull bytes from the DMA buffer between two logical positions into the
 * ring. Called from ISR context only (single producer). */
static void dma_rx_drain(void)
{
    uint32_t pos = dma_write_pos();
    uint32_t old = dma_last_pos;
    if (pos == old)
        return;

    uint32_t n = (pos > old) ? (pos - old)
                             : (RX_DMA_SIZE - old) + pos;   /* wrapped */

    /* Copy in up to two chunks: the DMA buffer itself wraps at 256. */
    uint32_t first = RX_DMA_SIZE - old;
    if (first > n)
        first = n;
    ring_push(&dma_buf[old], first);
    if (n > first)
        ring_push(&dma_buf[0], n - first);

    dma_last_pos = pos;
}

/* ------------------------- interrupts --------------------------------- */

/* DMA half + full transfer: we have fresh data in the DMA buffer. */
void DMA2_Stream5_IRQHandler(void)
{
    uint32_t is = DMA2->ISR;   /* stream interrupt flags live here (GIF/TCIF/HTIF/TEIF per stream) */

    if (is & (DMA_ISR_HTIF5 | DMA_ISR_TCIF5 | DMA_ISR_TEIF5)) {
        /* Clear all flags for this stream (write-1-to-clear). */
        DMA2->LIFCR = DMA_LIFCR_CHTIF5 | DMA_LIFCR_CTCIF5 | DMA_LIFCR_CTEIF5;
        dma_rx_drain();          /* move everything not yet consumed */
    }
}

/* UART IDLE line: a short burst (< 128 bytes) arrived; DMA has already put
 * it in the circular buffer, but HT/TC won't fire until 128 bytes move, so
 * drain here to deliver small packets with low latency. */
void USART1_IRQHandler(void)
{
    uint32_t sr = USART1->SR;

    if (sr & USART_SR_IDLE) {
        /* Clearing IDLE requires reading SR followed by DR. The DR read is
         * normally a no-op because DMA continuously drains DR; if RXNE were
         * set at this instant we skip it to avoid stealing a byte from DMA. */
        if (!(sr & USART_SR_RXNE))
            (void)USART1->DR;
        dma_rx_drain();
    }
    /* (RXNE/ORE etc. are irrelevant here: DMA owns the data path.) */
}

/* ------------------------- public SPSC API ---------------------------- */

/* Number of bytes currently buffered and ready to read (main-loop side).
 * Reads a single 32-bit volatile word written only by ISRs => atomic here.
 * "New data" detection for polling callers; interrupt-driven callers can
 * simply call uart_rx_read() whenever convenient. */
size_t uart_rx_available(void)
{
    return ring_wr - ring_rd;
}

/* Consume up to `max` bytes into dst. Returns the number of bytes read.
 * Consumer-only function; safe to call while DMA/UART interrupts fire. */
size_t uart_rx_read(uint8_t *dst, size_t max)
{
    size_t rd  = ring_rd;               /* my private snapshot */
    size_t wr  = ring_wr;               /* published by producer */
    size_t avail = wr - rd;
    size_t n = (max < avail) ? max : avail;
    if (n == 0)
        return 0;

    /* Copy out in up to two chunks: handles the ring wraparound. */
    size_t head = rd & RX_RING_MASK;
    size_t first = RX_RING_SIZE - head;
    if (first > n)
        first = n;

    for (size_t i = 0; i < first; i++)
        dst[i] = ring[head + i];

    size_t rest = n - first;
    if (rest) {
        for (size_t i = 0; i < rest; i++)
            dst[first + i] = ring[i];
    }

    __DSB();                 /* data loads complete before we advance rd */
    ring_rd = rd + n;        /* publish: producer now sees the freed space */
    return n;
}

/* ------------------------- initialization ------------------------------ */

/* pclk = clock feeding USART1 (Hz), baud = desired line rate.
 * Configures PA10 as USART1_RX (AF7), DMA2 Stream5 CH4 circular, and
 * enables the IDLE / HT / TC interrupt sources. */
void uart_rx_init(uint32_t pclk, uint32_t baud)
{
    /* 1. Clocks: GPIOA, DMA2 (AHB1), USART1 (APB2) */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN | RCC_AHB1ENR_DMA2EN;
    RCC->APB2ENR |= RCC_APB2ENR_USART1EN;

    /* 2. PA10 = alternate function, AF7 = USART1 */
    GPIOA->MODER |= (2u << (2u * 10));          /* MODER10 = AF */
    GPIOA->PUPDR |= (1u << (2u * 10));          /* pull-up      */
    GPIOA->AFRH  |= (7u << (4u * 2));           /* AFRH: pin10 -> AF7 */

    /* 3. DMA2 Stream5: circular, peripheral->memory, byte-wide, CH4. */
    DMA2_Stream5->CR = 0;
    DMA2_Stream5->M0AR = (uint32_t)(uintptr_t)dma_buf;
    DMA2_Stream5->CNDTR = RX_DMA_SIZE;
    DMA2_Stream5->CR =
        DMA_SxCR_CHSEL_4        /* DMA2 request channel 4 = USART1_RX */
      | DMA_SxCR_CIRC           /* circular mode                      */
      | DMA_SxCR_MINC           /* memory pointer increments          */
      | (0u << DMA_SxCR_PSIZE_Pos)  /* peripheral: 8-bit              */
      | (0u << DMA_SxCR_MSIZE_Pos)  /* memory:    8-bit               */
      | DMA_SxCR_HTIE           /* half-transfer interrupt            */
      | DMA_SxCR_TCIE           /* transfer-complete (wrap) interrupt */
      /* DIR = 0 (peripheral->memory) is the reset value */
      | DMA_SxCR_EN;

    NVIC_ClearPendingIRQ(DMA2_Stream5_IRQn);
    NVIC_EnableIRQ(DMA2_Stream5_IRQn);

    /* 4. USART1: 8N1, oversampling 16, BRR = f_pclk / f_baud.
     *    (OVER8=0, so the 16x mantissa/fraction packing reduces to the
     *    plain quotient; round to nearest for accuracy.) */
    USART1->BRR  = (pclk + baud / 2u) / baud;
    USART1->CR1  = USART_CR1_RE | USART_CR1_TE;    /* receiver + transmitter */
    USART1->CR3 |= USART_CR3_DMAR;                 /* DR -> DMA on RX      */
    USART1->CR1 |= USART_CR1_IDLEIE;               /* IDLE-line interrupt  */
    USART1->CR1 |= USART_CR1_UE;                   /* enable peripheral    */

    NVIC_ClearPendingIRQ(USART1_IRQn);
    NVIC_EnableIRQ(USART1_IRQn);

    dma_last_pos = 0;
    ring_wr = ring_rd = 0;
}

uint32_t uart_rx_overrun_bytes(void) { return overrun_bytes; }