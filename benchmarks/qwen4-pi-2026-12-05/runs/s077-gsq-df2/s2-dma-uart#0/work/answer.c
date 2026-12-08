/* ============================================================================
 * UART DMA RX driver for STM32F4 (register level, no HAL)
 *
 * Configured instance: USART1 (PA9 = TX, PA10 = RX)
 *                      DMA2 Stream 2, Channel 4  (USART1_RX request)
 *
 * Design:
 *  - DMA circular mode fills a 256-byte buffer; the DMA is the *only* producer
 *    (single producer), uart_rx_read() is called only from the main loop
 *    (single consumer)  ->  lock-free SPSC ring buffer.
 *  - The DMA write position is *never* tracked in software: it is derived
 *    from the hardware CNDTR register at the instant of use.  CNDTR counts
 *    DOWN the remaining bytes until wrap, so
 *        write_pos = (RX_BUF_SIZE - CNDTR) & (RX_BUF_SIZE - 1)
 *    gives the current write index, race-free, because 32-bit register
 *    reads are atomic on Cortex-M4.
 *  - USART IDLE interrupt marks end-of-burst (used to notify a task / RTOS),
 *    DMA half-transfer + transfer-complete interrupts fire every 128 / 256
 *    bytes so the consumer can be woken without polling.
 *
 * Effective capacity is 255 bytes: with modular (mask) index arithmetic,
 * "full" (256 bytes pending) is indistinguishable from "empty".  The
 * consumer is expected to drain faster than the line delivers; if 256
 * bytes ever accumulate, the oldest byte is silently overwritten (documented
 * limitation, standard for this class of driver).
 * ==========================================================================*/

#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include "stm32f4xx.h"   /* CMSIS device header for STM32F4 */

/* ------------------------------------------------------------------ config */
#define RX_BUF_SIZE   256u
#define RX_BUF_MASK   (RX_BUF_SIZE - 1u)          /* 255: size is a power of 2 */

#define DMA_STREAM    DMA2_Stream2
#define DMA_STREAM_IRQn  DMA2_Stream2_IRQn
#define DMA_STREAM_HANDLERS DMA2_Stream2_IRQHandler
#define DMA_STREAM_CH_ID   4u                     /* DMAMUX: USART1_RX = ch 4 */

#define USART         USART1
#define USART_IRQn       USART1_IRQn
#define USART_HANDLER    USART1_IRQHandler

/* ------------------------------------------------------------------ state  */
/* Producer position is NOT stored in software (see dma_write_pos()). */
static uint8_t rx_buffer[RX_BUF_SIZE] __attribute__((aligned(4)));

/* Consumer index, written ONLY by the consumer (main loop).  Free-running
 * 32-bit counter; the low 8 bits (mask) are the buffer position.  A single
 * aligned 32-bit store/load is atomic on Cortex-M4, and only one writer
 * exists, so no critical section is required. */
static volatile uint32_t rx_cons_idx = 0;

/* Notification flags set from ISRs so the main loop (or an RTOS task) can
 * block on "new data" instead of polling.  Bit set = event occurred. */
#define RX_EVT_DATA   0x01u   /* DMA HT or TC: 128/256 bytes available  */
#define RX_EVT_IDLE   0x02u   /* UART line went idle: end of burst/frame */
#define RX_EVT_ERR    0x04u   /* DMA transfer error or UART overrun      */
static volatile uint32_t rx_events = 0;

/* Clear event flags (consumer side). Returns previous value. */
uint32_t uart_rx_take_events(void)
{
    return (uint32_t)__atomic_exchange_n(&rx_events, 0u); /* CMSIS atomic */
}

/* ---------------------------------------------------------------- helpers  */

/* Current DMA write index into rx_buffer.
 *
 * In circular mode CNDTR always holds "bytes remaining before wrap".
 * Every received byte decrements it, so at any instant:
 *     bytes written in current pass = RX_BUF_SIZE - CNDTR
 * The & RX_BUF_MASK maps CNDTR==0 (buffer just wrapped / completely full)
 * back to index 0.  This read is a single atomic 32-bit register access,
 * hence a consistent snapshot even while the DMA is actively writing. */
static inline uint32_t dma_write_pos(void)
{
    return (RX_BUF_SIZE - DMA_STREAM->CNDTR) & RX_BUF_MASK;
}

/* ---------------------------------------------------------------- public API */

/* Bytes currently available to the consumer: 0 .. 255. */
size_t uart_rx_available(void)
{
    /* write_pos is a fresh hardware snapshot; rx_cons_idx is ours alone.
     * Modular subtraction gives the number of unread bytes. */
    return (size_t)((dma_write_pos() - rx_cons_idx) & RX_BUF_MASK);
}

/* Copy up to `max` bytes out of the ring.  Returns number copied (0..max).
 * Safe to call from the main loop while DMA + interrupts run: the DMA only
 * ever writes AHEAD of the consumer's index, and rx_cons_idx is written
 * only by this function (single consumer), so there is no race. */
size_t uart_rx_read(uint8_t *dst, size_t max)
{
    uint32_t cons = rx_cons_idx;                  /* single consistent read */
    size_t   n    = (size_t)((dma_write_pos() - cons) & RX_BUF_MASK);
    if (n > max) n = max;
    if (n == 0u) return 0u;

    uint32_t pos   = cons & RX_BUF_MASK;          /* start position in buffer */
    size_t   first = RX_BUF_SIZE - pos;           /* bytes until wrap         */
    if (first > n) first = n;

    memcpy(dst, &rx_buffer[pos], first);          /* segment 1: pos .. 255   */
    if (n > first)
        memcpy(dst + first, &rx_buffer[0], n - first); /* segment 2: 0 .. wrap */

    rx_cons_idx = (cons + (uint32_t)n) & RX_BUF_MASK;  /* publish new index */
    return n;
}

/* ---------------------------------------------------------------- ISRs     */

/* DMA stream 2: HT every 128 bytes, TC every 256 (wrap).  In circular mode
 * these fire forever; we only use them as "new data" notifications. */
void DMA_STREAM_HANDLERS(void)
{
    uint32_t lis = DMA_STREAM->LISR;
    if (lis & DMA_LISR_HTIF2)
        rx_events |= RX_EVT_DATA;                 /* 128+ bytes pending */
    if (lis & DMA_LISR_TCIF2)
        rx_events |= RX_EVT_DATA;                 /* buffer wrapped     */
    if (lis & DMA_LISR_DMEIF2) {                  /* direct-mode error  */
        rx_events |= RX_EVT_ERR;
    }
    if (lis & DMA_LISR_FEIF2) {                   /* FIFO error          */
        rx_events |= RX_EVT_ERR;
    }
    if (lis & (DMA_LISR_HTIF2 | DMA_LISR_TCIF2 |
               DMA_LISR_DMEIF2 | DMA_LISR_FEIF2))
        DMA_STREAM->LIFCR = DMA_LIFCR_CHTIF2 | DMA_LIFCR_CTCIF2 |
                            DMA_LIFCR_CDMEIF2 | DMA_LIFCR_CFEIF2;
    __DMB();  /* make the flag visible to the main loop before exiting ISR */
}

/* USART1: IDLE line interrupt = a burst of bytes just ended.  With DMA the
 * bytes are already in rx_buffer, so IDLE is a frame-boundary notification
 * (e.g. wake a task, or frame a fixed-protocol packet). */
void USART_HANDLER(void)
{
    uint32_t sr = USART->SR;

    if (sr & USART_SR_IDLE) {
        (void)USART->SR;            /* IDLE clear sequence: read SR ...  */
        (void)USART->DR;            /* ... then read DR                  */
        rx_events |= RX_EVT_IDLE;   /* end-of-burst boundary              */
        __DMB();
    }
    if (sr & USART_SR_ORE) {
        /* Overrun: consumer too slow or two consecutive bytes lost. */
        (void)USART->SR;
        (void)USART->DR;
        rx_events |= RX_EVT_ERR;
        __DMB();
    }
}

/* ---------------------------------------------------------------- init     */

/* pclk_usart = clock feeding USART1 (APB2 on F4, e.g. 84 or 16 MHz). */
void uart_rx_dma_init(uint32_t pclk_usart, uint32_t baud)
{
    /* ---- clocks: GPIOA, DMA2, USART1 ---- */
    RCC->AHB1ENR  |= RCC_AHB1ENR_GPIOAEN | RCC_AHB1ENR_DMA2EN;
    RCC->APB2ENR  |= RCC_APB2ENR_USART1EN;

    /* ---- pins: PA10 = RX (input, pull-up), PA9 = TX (AF7) ---- */
    GPIOA->MODER = (GPIOA->MODER & ~(3u << 18)) | (2u << 18);   /* PA9 AF   */
    GPIOA->MODER &= ~(3u << 20);                                /* PA10 in  */
    GPIOA->PUPDR  = (GPIOA->PUPDR & ~(3u << 20)) | (1u << 20);  /* PA10 up  */
    GPIOA->AFR[1] = (GPIOA->AFR[1] & ~(0xFu << 8)) | (7u << 8); /* AF7      */

    /* ---- DMA2 stream 2: circular, peripheral -> memory ---- */
    DMA_STREAM->CR = 0u;                       /* must be disabled to configure */
    DMA_STREAM->PAR  = (uint32_t)&USART->DR;
    DMA_STREAM->M0AR = (uint32_t)rx_buffer;
    DMA_STREAM->NDTR = RX_BUF_SIZE;
    DMA_STREAM->CR =
          (DMA_STREAM_CH_ID << DMA_SxCR_CHSEL_Pos) /* DMAMUX channel 4 */
        | DMA_SxCR_MINC        /* memory increment        */
        | DMA_SxCR_CIRC        /* circular mode           */
        | DMA_SxCR_DIR_P2M     /* peripheral -> memory    */
        | DMA_SxCR_PSIZE_8BITS
        | DMA_SxCR_MSIZE_8BITS
        | DMA_SxCR_HTIE        /* half-transfer  interrupt */
        | DMA_SxCR_TCIE        /* transfer-complete interrupt */
        | DMA_SxCR_EN;

    NVIC_ClearPendingIRQ(DMA_STREAM_IRQn);
    NVIC_SetPriority(DMA_STREAM_IRQn, 1);       /* below UART in principle   */
    NVIC_EnableIRQ(DMA_STREAM_IRQn);

    /* ---- USART1: 8N1 @ baud, DMA receiver + IDLE interrupt ---- */
    USART->BRR = (pclk_usart + baud / 2u) / baud;
    USART->SR  = 0u;                            /* clear stale flags          */
    USART->CR1 = USART_CR1_RE | USART_CR1_TE |
                 USART_CR1_IDLEIE | USART_CR1_UE;
    USART->CR3 = USART_CR3_DMAR;                /* DMA mode: RX feeds DMA     */

    NVIC_ClearPendingIRQ(USART_IRQn);
    NVIC_SetPriority(USART_IRQn, 1);
    NVIC_EnableIRQ(USART_IRQn);

    rx_cons_idx  = 0u;
    rx_events    = 0u;
}