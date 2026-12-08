/*
 * uart_rx_dma.c — STM32F4 UART RX driver (register-level, no HAL)
 *
 * Architecture
 * ------------
 * USARTx_RX  <-  DMA stream, CIRCULAR mode, 256-byte buffer, byte/byte,
 *                address-increment on memory only.
 *
 * The DMA hardware is the producer: it writes rx_buf[] and maintains its own
 * write pointer implicitly in CNDTR (remaining-bytes counter, counting down,
 * auto-reloaded on wrap). We never store a producer index — we *derive* it:
 *
 *      head_index = RX_BUF_SIZE - DMA_Stream->CNDTR        (0..255)
 *
 * The consumer (main loop) keeps the only software index, `rx_tail`, in the
 * same 0..255 coordinate system. Because both indices live in one 256-slot
 * coordinate space and the producer only ever moves "forward" by one byte per
 * received byte, the number of buffered bytes is simply the modular distance:
 *
 *      available = (head_index - rx_tail) mod 256
 *
 * One byte of capacity is deliberately sacrificed (usable = 255) so that
 * "empty" (head == tail) and "full" are never ambiguous — the standard
 * lock-free SPSC trick. A consumer that falls a full buffer behind loses
 * data, which is unavoidable with a circular DMA buffer anyway.
 *
 * Interrupts (HT, TC, IDLE) are used for *notification/wakeup*, not for data
 * movement:
 *   - DMA half transfer  (HTIF): first 128 bytes filled.
 *   - DMA transfer complete (TCIF): buffer wrapped, second 128 bytes filled.
 *   - USART IDLE: line went idle — guarantees a partial frame (< 128 bytes)
 *     is noticed without waiting for a DMA half/full event.
 * Data visibility never depends on an ISR ever running: the consumer can
 * poll uart_rx_available() against CNDTR at any time, which also makes the
 * driver correct if an interrupt is ever missed.
 */

#include <stdint.h>
#include <stddef.h>
#include "stm32f4xx.h"

/* ---------------------------------------------------------- configuration */
/* Move the driver to another UART by changing these defines.
 * Default: USART1_RX = DMA2_Stream2, Channel 4 (F4 reference manual).      */

#define RX_USART        USART1
#define RX_USART_IRQn_  USART1_IRQn
#define RX_USART_IRQ_N  USART1_IRQHandler

#define RX_DMA_STREAM   DMA2_Stream2
#define RX_DMA_CH       DMA_CHANNEL_4

#define RX_DMA_IRQn_    DMA2_Stream2_IRQn
#define RX_DMA_IRQ_N    DMA2_Stream2_IRQHandler

/* Stream-2 interrupt-status bits inside DMA_LISR */
#define RX_LISR_TC      DMA_LISR_TCIF2
#define RX_LISR_HT      DMA_LISR_HTIF2
#define RX_LISR_TE      DMA_LISR_TEIF2
#define RX_LISR_FE      DMA_LISR_FEIF2
#define RX_LISR_DME     DMA_LISR_DMEIF2
#define RX_ALL_FLAGS    (RX_LISR_TC | RX_LISR_HT | RX_LISR_TE | \
                         RX_LISR_FE | RX_LISR_DME)

#define RX_BUF_SIZE     256u                   /* power of two */
#define RX_BUF_MASK     (RX_BUF_SIZE - 1u)

/* ------------------------------------------------------------- producer */

/* The buffer itself. Producer = DMA hardware; consumer = main loop.
 * No software producer index exists — see header comment. */
static uint8_t rx_buf[RX_BUF_SIZE] __attribute__((aligned(4)));

/* Consumer-owned state. Only uart_rx_read()/uart_rx_available() touch this,
 * so it needs no volatile for correctness across ISRs — but mark it volatile
 * anyway in case a debugger/tool inspects it. */
static volatile uint32_t rx_tail = 0;          /* 0..255 */

/* ------------------------------------------------------------- init API */

/* Call once. apb_clock_hz is the clock feeding the USART (APB2 = 16 MHz on
 * a typical F4 DISCOVERY; check your clock tree). */
void uart_rx_init(uint32_t baud, uint32_t apb_clock_hz)
{
    /* ---- GPIO: PA10 = USART1_RX, AF7, pull-up ---- */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    GPIOA->MODER   = (GPIOA->MODER   & ~(3u << 20)) | (2u << 20); /* AF   */
    GPIOA->OSPEEDR = (GPIOA->OSPEEDR & ~(3u << 20)) | (1u << 20); /* fast */
    GPIOA->PUPDR   = (GPIOA->PUPDR   & ~(3u << 20)) | (1u << 20); /* pull */
    GPIOA->AFR[1]  = (GPIOA->AFR[1]  & ~(0xFu << 8)) | (7u << 8); /* AF7  */

    /* ---- DMA stream ---- */
    RCC->AHB1ENR |= RCC_AHB1ENR_DMA2EN;

    DMA_Stream_TypeDef *s = RX_DMA_STREAM;
    s->CCR = 0;                              /* disable before configuring */
    while (s->CCR & DMA_CCR_EN) { /* ... and wait for it to really stop  */ }

    s->CCR = DMA_CCR_MINC          /* memory address increments           */
           | DMA_CCR_PINC          /* peripheral address fixed (USART DR) */
           | DMA_CCR_CIRC          /* circular: reload on wrap            */
           | DMA_CCR_DIR           /* peripheral -> memory                */
           | DMA_CCR_HTIE          /* half-transfer interrupt enable      */
           | DMA_CCR_TCIE          /* transfer-complete interrupt enable  */
           | DMA_SxFCR_DMDIS       /* FIFO off: direct mode               */
           | (0u << 25)            /* FTH level irrelevant in direct mode */
           | (0u << 7)             /* PSIZE = 8-bit                      */
           | (0u << 11);            /* MSIZE = 8-bit                      */

    s->PAR   = (uint32_t)&RX_USART->DR;
    s->M0AR  = (uint32_t)rx_buf;
    s->NDTR  = RX_BUF_SIZE;

    s->IFCR = RX_ALL_FLAGS;                   /* clear stale flags */

    NVIC_SetPriority(RX_DMA_IRQn_, 1);
    NVIC_EnableIRQ(RX_DMA_IRQn_);

    /* ---- USART ---- */
    RCC->APB2ENR |= RCC_APB2ENR_USART1EN;

    RX_USART->BRR = (uint16_t)(apb_clock_hz / baud);
    RX_USART->CR1 = USART_CR1_RE
                  | USART_CR1_TE
                  | USART_CR1_IDLEIE          /* IDLE-line interrupt       */
                  | USART_CR1_UE;

    NVIC_SetPriority(RX_USART_IRQn_, 1);
    NVIC_EnableIRQ(RX_USART_IRQn_);
}

/* -------------------------------------------------------- ISRs (producer)
 * The ISRs do NO data movement. Their jobs:
 *   1. clear DMA interrupt flags (otherwise they re-fire forever),
 *   2. recover from DMA errors so the stream keeps running,
 *   3. acknowledge the USART IDLE sequence (SR read + DR read).
 * They may set an application flag / release an RTOS semaphore here if the
 * main loop needs event-driven wakeup; the bytes are always recovered via
 * uart_rx_read().                                                         */

void RX_DMA_IRQ_N(void)
{
    DMA_Stream_TypeDef *s = RX_DMA_STREAM;
    uint32_t flags = s->LIFR;                /* stream 2-7 live in LIFR   */

    if (flags != 0) {
        s->IFCR = flags & RX_ALL_FLAGS;      /* clear exactly what fired  */

        if (flags & RX_LISR_TE) {
            /* Transfer error (e.g. FIFO write timeout). Re-arm the stream. */
            uint32_t ndtr = s->NDTR;
            s->CCR &= ~DMA_CCR_EN;
            while (s->CCR & DMA_CCR_EN) { }
            s->NDTR = ndtr ? ndtr : RX_BUF_SIZE;
            s->CCR |= DMA_CCR_EN;
        }
        /* HTIF -> first half filled; TCIF -> buffer wrapped.
         * Pure notifications; nothing to compute. */
    }
}

void RX_USART_IRQ_N(void)
{
    if (RX_USART->SR & USART_SR_IDLE) {
        (void)RX_USART->SR;                 /* IDLE ack: read SR ...       */
        (void)RX_USART->DR;                /* ... then DR (discarded)     */
        /* Any bytes received since the last event are now complete in
         * rx_buf[] and visible through CNDTR — no copying needed here.   */
    }
    /* RXNE is never set: DMA drains DR automatically whenever RE is on.   */
}

/* ------------------------------------------------------------ consumer API */

/* Producer write index in the 0..255 coordinate system, straight from the
 * hardware. CNDTR counts *down*; it is reloaded with 256 at each wrap, so
 * bytes-since-start-of-current-pass == 256 - CNDTR, which is exactly the
 * current write index. */
static inline uint32_t rx_head_index(void)
{
    return (uint32_t)(RX_BUF_SIZE - RX_DMA_STREAM->CNDTR) & RX_BUF_MASK;
}

size_t uart_rx_available(void)
{
    uint32_t head = rx_head_index();
    uint32_t tail = rx_tail;

    /* Modular distance. Range is 0..255; capacity is deliberately 255 so
     * head==tail unambiguously means "empty". The subtraction wraps
     * correctly in unsigned arithmetic across the buffer boundary. */
    return (size_t)((head - tail) & RX_BUF_MASK);
}

size_t uart_rx_read(uint8_t *dst, size_t max)
{
    /* Snapshot the producer index ONCE, then only consume bytes below it.
     * New bytes DMA'd in after this snapshot stay in the buffer for the
     * next call, so there is no race with interrupts. */
    uint32_t head = rx_head_index();
    size_t avail = (size_t)((head - rx_tail) & RX_BUF_MASK);

    if (max > avail)
        max = avail;

    uint32_t tail = rx_tail;
    for (size_t i = 0; i < max; i++) {
        dst[i] = rx_buf[tail];       /* tail is 0..255, always in range */
        tail++;
        if (tail == RX_BUF_SIZE)     /* explicit wraparound handling    */
            tail = 0;
    }

    rx_tail = tail;                  /* publish after copying           */
    return max;
}