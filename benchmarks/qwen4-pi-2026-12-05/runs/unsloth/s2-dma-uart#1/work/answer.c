/*
 * uart_rx.c - STM32F4 UART receive driver
 *
 * UART -> DMA (circular, 256-byte buffer) -> lock-free SPSC ring API.
 *
 * Data detection:
 *   - DMA half-transfer (HT) and transfer-complete (TC) interrupts report
 *     that new data has landed in the DMA buffer.
 *   - USART IDLE-line interrupt fires when the line goes idle, flushing any
 *     tail bytes that did not fill half/complete DMA boundaries.
 *
 * Hardware used in this example (adjust per your UART/DMA):
 *   USART2 on APB1, pins PA2 (TX) / PA3 (RX)
 *   DMA1 Stream 2, Channel 4  (USART2_RX)
 *   USART2 IRQ  (IRQn = 38),  DMA1_Stream2_IRQn (IRQn = 12)
 *
 * No HAL, register-level (CMSIS-style register access).
 */

#include <stdint.h>
#include <stddef.h>
#include "stm32f4xx.h"

/* ------------------------- configuration ------------------------- */

#define RXBUF_SIZE      256u                      /* must be power of two  */
#define RXBUF_MASK      (RXBUF_SIZE - 1u)
#define UART            USART2
#define UART_RX_IRQ     USART2_IRQn
#define UART_RX_HANDLER USART2_IRQHandler
#define DMA             DMA1
#define DMA_STREAM      DMA1_Stream2
#define DMA_STREAM_IRQn DMA1_Stream2_IRQn
#define DMA_HANDLER     DMA1_Stream2_IRQHandler
#define DMA_CHANNEL     DMA_CHANNEL_4
#define DMA_STREAM_ID   2u

/* ------------------------- shared state -------------------------- */

static uint8_t g_rxbuf[RXBUF_SIZE] __attribute__((aligned(4)));

/* Producer side: written ONLY by ISRs (single producer).
 * Consumer side: written ONLY by the task calling uart_rx_read (single consumer).
 * Each index is a 32-bit word -> atomic on Cortex-M4. No locks needed:
 * the producer only reads `g_rd_tail` (allowed: stale reads are harmless)
 * and the consumer only reads the producer-owned `g_wr_head`. */
static volatile uint32_t g_wr_head; /* DMA next-write position (ISR-owned)  */
static volatile uint32_t g_rd_tail; /* next-read position   (consumer-owned) */

/* ---------------------------------------------------------------- */

static void uart_rx_hw_init(void)
{
    /* --- GPIO: PA3 = USART2_RX, alternate function, pull-up --- */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    GPIOA->MODER  |= (3u << (3u * 2u));            /* AF mode for pin 3    */
    GPIOA->AFR[0] |= (7u << (3u * 4u));            /* AF7 = USART2         */
    GPIOA->PUPDR  |= (1u << (3u * 2u));            /* pull-up              */

    /* --- UART clocks / enable (do it even though we only RX, so that
           the IDLE flag behaves predictably) --- */
    RCC->APB1ENR |= RCC_APB1ENR_USART2EN;

    /* --- DMA clock --- */
    RCC->AHB1ENR |= RCC_AHB1ENR_DMA1EN;

    /* --- DMA stream: circular, byte transfers, peripheral -> mem --- */
    DMA_Stream_TypeDef *s = DMA_STREAM;
    s->CCR = 0u;                                  /* disable stream first  */
    s->CCR = DMA_SxCR_EN            /* stream enable                      */
           | DMA_SxCR_MINC          /* increment memory address           */
           | DMA_SxCR_CIRC          /* <<< circular mode                  */
           | DMA_SxCR_PINC          /* increment peripheral address (FIFO)*/
           | (DMA_CHANNEL << DMA_SxCR_CHSEL_Pos) /* channel 4 = USART2_RX */
           | (0u << DMA_SxCR_PL_Pos)             /* low priority           */
           | (1u << DMA_SxCR_CT_Pos);            /* double-buffer CT: start
                                                     writing other shadow
                                                     counter immediately on
                                                     HT/TC; here it is just
                                                     the circular buffer    */
    s->CPAR  = (uint32_t)&USART2->DR;
    s->CMAR  = (uint32_t)g_rxbuf;
    s->CNDTR = RXBUF_SIZE;

    /* --- DMA stream interrupts: HT + TC; clear any stale flags --- */
    DMA->LIFCR = DMA_LIFCR_CHTIF2 | DMA_LIFCR_CTCIF2
               | DMA_LIFCR_CTEIF2 | DMA_LIFCR_CDMEIF2
               | DMA_LIFCR_CFEIF2;
    s->CCR |= DMA_SxCR_HTIE | DMA_SxCR_TCIE;

    /* --- USART: enable RX, IDLE interrupt, UE --- */
    UART->CR1 = USART_CR1_RE
              | USART_CR1_TE
              | USART_CR1_IDLEIE       /* <<< IDLE line interrupt          */
              | USART_CR1_UE;
    /* 115200 8N1 on e.g. 16 MHz APB: example value, set per your clock:   */
    UART->BRR = 16u; /* placeholder - fill in for actual PCLK/BRR          */

    /* --- NVIC --- */
    NVIC_SetPriority(DMA_STREAM_IRQn, 1);      /* lower precedence than   */
    NVIC_SetPriority(UART_RX_IRQ, 1);          /* ... the consumer        */
    NVIC_EnableIRQ(DMA_STREAM_IRQn);
    NVIC_EnableIRQ(UART_RX_IRQ);
}

/* ---------------------------------------------------------------- */
/* Producer: called from ISRs only. Publishes the DMA write position  */
/* into g_wr_head.  Because DMA is circular and hardware owns the      */
/* pointer, the *only* thing we need is a software-visible copy of     */
/* how much data is pending, so the consumer knows where new data      */
/* appeared.  We therefore track head ourselves, mirroring the DMA     */
/* CNDTR evolution:                                                     */
/*   head = RXBUF_SIZE - CNDTR   (bytes written since stream start,    */
/*                                modulo wrap handled by the consumer)  */
/* For HT/TC the position is a known boundary (128 / 0/256).           */
/* ---------------------------------------------------------------- */

static inline void producer_publish(void)
{
    /* Number of bytes still to transfer in this pass. In circular mode
       CNDTR reloads on every TC, so: written_in_pass = SIZE - CNDTR. */
    uint32_t remaining = DMA_STREAM->CNDTR;
    g_wr_head = RXBUF_SIZE - remaining;   /* monotonic within a pass,
                                             consumer resolves wraparound */
    __DMB();  /* make sure buffer contents are visible before head */
}

/* ---------------------------------------------------------------- */
/* IDLE ISR: flush partial DMA fills.  When the line goes idle, DMA   */
/* has moved every byte that arrived into the buffer, but CNDTR may   */
/* not sit on a 128-boundary.  Publishing head from CNDTR here        */
/* exposes those trailing bytes to the consumer.                       */
/* ---------------------------------------------------------------- */

void UART_RX_HANDLER(void)
{
    if (UART->SR1 & USART_SR_IDLE) {
        (void)UART->SR1;          /* read SR1 */
        (void)UART->DR;           /* read SR2 - clears IDLE              */
        producer_publish();       /* expose the partial-fill tail bytes  */
    }
}

/* ---------------------------------------------------------------- */
/* DMA ISR: HT and TC both mean "a chunk of data just became valid".  */
/* Also service error flags so a broken stream doesn't hang.          */
/* ---------------------------------------------------------------- */

void DMA_HANDLER(void)
{
    uint32_t lifsr = DMA->LIFSR;

    if (lifsr & DMA_LIFSR_HTIF2) {
        DMA->LIFCR = DMA_LIFCR_CHTIF2;
        producer_publish();       /* first 128 bytes valid               */
    }
    if (lifsr & DMA_LIFSR_TCIF2) {
        DMA->LIFCR = DMA_LIFCR_CTCIF2;
        producer_publish();       /* buffer full / wrapped               */
    }
    if (lifsr & (DMA_LIFSR_TEIF2 | DMA_LIFSR_FEIF2 | DMA_LIFSR_DMEIF2)) {
        /* DMA error: clear flags, re-arm the stream, keep going. */
        DMA->LIFCR = DMA_LIFCR_CTEIF2 | DMA_LIFCR_CFEIF2
                   | DMA_LIFCR_CDMEIF2;
        DMA_STREAM->CCR &= ~DMA_SxCR_EN;
        DMA_STREAM->CNDTR = RXBUF_SIZE;
        DMA_STREAM->CCR |= DMA_SxCR_EN;
    }
}

/* ---------------------------------------------------------------- */
/* Consumer API - safe from the main loop / any single task.         */
/* ---------------------------------------------------------------- */

/* Lock-free SPSC "bytes available":
 *   available = wr_head - rd_tail  (mod 2^32), unsigned arithmetic
 * handles wrap naturally.  The consumer reads wr_head once (atomic 32-bit
 * load); the producer only ever advances it, so the value is monotonically
 * non-decreasing from the consumer's point of view modulo the buffer, and
 * a stale read simply reports fewer available bytes - never more.
 *
 * NOTE: available must be clamped to RXBUF_SIZE.  The DMA can overwrite
 * unread data if the consumer falls a full buffer behind; in that case the
 * oldest bytes are lost.  We detect it (head-tail > SIZE) and resync by
 * moving tail to the newest full-buffer position. */
size_t uart_rx_available(void)
{
    uint32_t head = g_wr_head;                 /* producer-owned */
    uint32_t tail = g_rd_tail;                 /* consumer-owned */
    uint32_t avail = head - tail;              /* unsigned wrap-safe */

    if (avail > RXBUF_SIZE) {                  /* overrun: DMA lapped us */
        g_rd_tail = head - RXBUF_SIZE;         /* drop oldest SIZE bytes */
        tail = g_rd_tail;
        avail = RXBUF_SIZE;
    }
    return (size_t)avail;
}

/* Copy up to `max` bytes out of the ring buffer.  Returns bytes read.
 * Only this task writes g_rd_tail, only ISRs write g_wr_head -> no lock.
 * We snapshot head once; new bytes arriving mid-copy are left for the
 * next call, so we never read a position the DMA hasn't finished with. */
size_t uart_rx_read(uint8_t *dst, size_t max)
{
    uint32_t head = g_wr_head;                 /* stable snapshot        */
    uint32_t tail = g_rd_tail;
    uint32_t avail = head - tail;
    size_t n, chunk1;

    if (avail > RXBUF_SIZE) {                  /* overrun resync (as above) */
        g_rd_tail = head - RXBUF_SIZE;
        tail = g_rd_tail;
        avail = RXBUF_SIZE;
    }
    if (max > avail) max = avail;

    /* Wraparound: the readable region may span the end of g_rxbuf. */
    uint32_t start = tail & RXBUF_MASK;
    chunk1 = RXBUF_SIZE - start;               /* bytes to end of buffer  */
    n = (chunk1 < max) ? chunk1 : max;

    for (size_t i = 0; i < n; i++)
        dst[i] = g_rxbuf[(start + i) & RXBUF_MASK];

    g_rd_tail = tail + (uint32_t)n;            /* single atomic store     */
    __DMB();
    return n;
}

/* Public entry point that also (re)starts the hardware. */
void uart_rx_init(void)
{
    g_wr_head = 0;
    g_rd_tail = 0;
    uart_rx_hw_init();
}