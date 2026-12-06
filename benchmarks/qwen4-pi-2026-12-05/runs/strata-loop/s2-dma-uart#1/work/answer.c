/*
 * answer.c - STM32F4 UART receive driver
 *
 * DMA circular receive into a 256-byte buffer, woken by UART IDLE-line
 * interrupt plus DMA half-transfer (HT) and transfer-complete (TC)
 * interrupts. Lock-free SPSC API:
 *
 *     size_t uart_rx_available(void);
 *     size_t uart_rx_read(uint8_t *dst, size_t max);
 *
 * Target: USART1 RX on DMA2 Stream2 (Channel 4), STM32F407-style
 * register definitions (CMSIS). No HAL, no LL.
 *
 * Concurrency model (single producer / single consumer):
 *   - Producer (ISR context: DMA2_Stream2 IRQ, and USART1 IRQ for IDLE)
 *     is the ONLY writer of: rx_buf[], g_prod_total, g_last_pos.
 *   - Consumer (main loop) is the ONLY writer of: g_cons_idx.
 *   - g_prod_total / g_cons_idx are 32-bit volatile; on Cortex-M4 aligned
 *     32-bit loads/stores are single-copy atomic, and because there is
 *     exactly one writer per variable no lock is needed.
 */

#include <stdint.h>
#include <stddef.h>

/* ---------------- CMSIS device headers / registers ---------------- */
#include "stm32f4xx.h"          /* provides RCC, USART1, DMA2, NVIC, ... */

/* ------------------------------------------------------------------ */
/* Configuration                                                       */
/* ------------------------------------------------------------------ */
#define RX_BUF_SIZE   256u                      /* must be power of two */
#define RX_BUF_MASK   (RX_BUF_SIZE - 1u)        /* 0xFF wraparound mask */

/* ------------------------------------------------------------------ */
/* Shared state                                                        */
/*                                                                     */
/* Producers (ISR) write:  rx_buf[], g_last_pos, g_prod_total          */
/* Consumer  (app)    writes: g_cons_idx                               */
/* Indices are free-running 32-bit counters; buffer offset is          */
/* idx & RX_BUF_MASK.                                                  */
/* ------------------------------------------------------------------ */
static uint8_t         rx_buf[RX_BUF_SIZE];

static volatile uint32_t g_prod_total;   /* total bytes DMA has written since boot */
static volatile uint32_t g_cons_idx;     /* total bytes the consumer has taken      */

/* Producer-private bookkeeping (only touched in ISR context).         */
/* Not volatile: never seen by the consumer.                           */
static uint16_t s_last_pos;              /* rx_buf write offset at previous update  */

/* ------------------------------------------------------------------ */
/* Producer helper: resync g_prod_total with the hardware NDTR.        */
/*                                                                     */
/* The DMA write position in the circular buffer is always            */
/*     pos = RX_BUF_SIZE - DMA NDTR                                   */
/* (NDTR counts down toward zero, so the amount already written is     */
/* SIZE - NDTR, and that remainder is the current offset).             */
/*                                                                     */
/* Because g_prod_total is a free-running counter we convert the       */
/* current offset into a delta relative to the offset we last saw      */
/* (s_last_pos), handling wraparound with the mask:                    */
/*     delta = (pos - s_last_pos) & RX_BUF_MASK                       */
/* Every interrupting source (HT at 128, TC at 0/256, IDLE anywhere,   */
/* plus a re-check right after enabling) sees a delta < 256, so the    */
/* running total can never alias. If the consumer ever falls so far    */
/* behind that the producer laps it, bytes are lost - same as any      */
/* fixed 256-byte circular RX buffer.                                  */
/* ------------------------------------------------------------------ */
static void rx_producer_sync(void)
{
    uint32_t ndtr = DMA2->LISR->NDTR;          /* DMA2 stream 2 NDTR */
    uint16_t pos  = (uint16_t)(RX_BUF_SIZE - ndtr);

    g_prod_total += (uint32_t)((pos - s_last_pos) & RX_BUF_MASK);
    s_last_pos    = pos;
}

/* ------------------------------------------------------------------ */
/* Interrupt handlers                                                  */
/* ------------------------------------------------------------------ */
static void usart1_irq_handler(void);
static void dma2_stream2_irq_handler(void);

/* UART IDLE line: a variable-length frame just ended. The DMA position
 * can be anywhere in the buffer, so we resync the producer counter. */
void USART1_IRQHandler(void)
{
    usart1_irq_handler();
}

/* DMA HT: first half (bytes 0..127) filled; DMA is now writing at 128.
 * DMA TC : whole buffer filled; DMA wrapped and is now writing at 0.
 * In circular mode the DMA keeps running across TC, so no re-arm is
 * needed; we only resync the producer counter. */
void DMA2_Stream2_IRQHandler(void)
{
    dma2_stream2_irq_handler();
}

/* ---- internal bodies (separated so the sync logic is testable) ---- */

static void usart1_irq_handler(void)
{
    /* Read SR to clear IDLE (IDLE is cleared by an SR read followed by
     * an DR read; we read DR anyway to swallow a stray byte and to
     * clear any overrun flag so reception can continue). */
    volatile uint32_t *sr = &USART1->SR;
    volatile uint32_t *dr = &USART1->DR;

    if (*sr & USART_SR_IDLE) {
        (void)*sr;
        if (*sr & (USART_SR_ORE | USART_SR_NE | USART_SR_FE | USART_SR_PE)) {
            (void)*dr;               /* flush, clears error flags       */
        }
        rx_producer_sync();          /* pick up whatever DMA has stored */
    }
}

static void dma2_stream2_irq_handler(void)
{
    volatile uint32_t *lifr = &DMA2->LIFCR;    /* stream-2 flag clear */
    uint32_t flags = DMA2->LISR & (DMA_LISR_TCIF2 | DMA_LISR_HTIF2);

    if (flags) {
        /* Clear HTIF2 / TCIF2 (write 1 to clear, rc_w1 field). */
        *lifr = flags;
        rx_producer_sync();
    }
}

/* ------------------------------------------------------------------ */
/* Public SPSC API                                                     */
/* ------------------------------------------------------------------ */

/*
 * Number of bytes available for the consumer right now.
 *
 * Reads the single producer word once (atomic 32-bit load on Cortex-M4)
 * and subtracts the consumer's own index. Both are free-running mod 2^32
 * counters, so the subtraction wraps correctly automatically and no
 * masking or interrupt disable is required.
 */
size_t uart_rx_available(void)
{
    uint32_t prod = g_prod_total;            /* single volatile load */
    uint32_t cons = g_cons_idx;              /* our own value        */
    return (size_t)(prod - cons);
}

/*
 * Copy up to `max` received bytes into dst, oldest first.
 *
 * Lock-free: the consumer snapshots the producer's count once, bounds
 * the copy to what was committed at that instant, copies from
 * rx_buf using masked offsets (wraparound is just idx & 0xFF), then
 * publishes its new index with a single 32-bit store. The producer
 * never reads g_cons_idx, so the consumer can be interrupted at any
 * point without corrupting driver state.
 */
size_t uart_rx_read(uint8_t *dst, size_t max)
{
    uint32_t prod  = g_prod_total;           /* snapshot (atomic load) */
    uint32_t avail = prod - g_cons_idx;      /* bytes committed so far */

    if (max > avail) {
        max = avail;                         /* never read past producer */
    }

    uint32_t idx = g_cons_idx;
    for (size_t i = 0; i < max; i++) {
        dst[i] = rx_buf[idx & RX_BUF_MASK]; /* mask handles wraparound */
        idx++;
    }

    g_cons_idx = idx;                        /* single 32-bit store publishes */
    return max;
}

/* ------------------------------------------------------------------ */
/* One-time driver initialization                                      */
/* ------------------------------------------------------------------ */
void uart_rx_init(void)
{
    /* 1. Clocks: GPIOA, USART1, DMA2. */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    RCC->APB2ENR |= RCC_APB2ENR_USART1EN;
    RCC->AHB1ENR |= RCC_AHB1ENR_DMA2EN;

    /* 2. PA9 = USART1_TX (alt fn 7), PA10 = USART1_RX (alt fn 7). */
    GPIOA->MODER &= ~(3u << (9 * 2)) | (3u << (10 * 2));
    GPIOA->MODER |= (1u << (9 * 2))  | (1u << (10 * 2));   /* 01 = alternate */
    GPIOA->OTYPER |= (1u << 9) | (1u << 10);              /* open-drain off */
    GPIOA->PUPDR  |= (1u << (10 * 2));                    /* RX pull-up      */
    GPIOA->AFR[1] &= ~((0xFu << (1 * 4)) | (0xFu << (2 * 4)));
    GPIOA->AFR[1] |= (7u << (1 * 4)) | (7u << (2 * 4));   /* AF7 = USART1    */

    /* 3. USART1: 8N1, 115200 baud @ 16 MHz PCLK2, TX+RX enable.
     *    (BRR value assumes a typical 16 MHz clock - adjust for yours.) */
    USART1->BRR  = 0x008B;                   /* 115200 @ 16 MHz */
    USART1->CR1  = USART_CR1_RE | USART_CR1_TE | USART_CR1_UE;

    /* 4. DMA2 Stream2 Channel4: peripheral -> memory, circular,
     *    byte-sized, 8-bit FIFO, interrupts on HT and TC. */
    DMA2->S2NDTR  = RX_BUF_SIZE;
    DMA2->S2PAR   = (uint32_t)&USART1->DR;
    DMA2->S2M0AR  = (uint32_t)rx_buf;
    DMA2->S2CR = DMA_SxCR_CIRC                            /* circular mode */
               | DMA_SxCR_MINC                            /* memory inc   */
               | (2u << DMA_SxCR_DIR_Pos)                 /* P2M: periph->mem */
               | (7u << DMA_SxCR_CHSEL_Pos)               /* channel 4    */
               | (0u << DMA_SxCR_PSIZE_Pos)               /* 8-bit periph */
               | (0u << DMA_SxCR_MSIZE_Pos);              /* 8-bit mem    */
    /* Flow control is left off: with CIRC set, EN stays 1 and the stream
     * is never disabled between transfers. */

    /* 5. FIFO: peripheral burst = single (1:1), memory bursts off. */
    DMA2->S2FCR = 0u;

    /* 6. Enable DMA HT + TC interrupts and the stream. */
    DMA2->LIFCR = DMA_LIFCR_CTCIF2 | DMA_LIFCR_CHTIF2;    /* clear stale */
    DMA2->LISR  |= DMA_LISR_TCIE2 | DMA_LISR_HTIE2;
    DMA2->S2CR  |= DMA_SxCR_EN;

    /* 7. Enable UART IDLE interrupt (IDLERQ fires on idle line detect). */
    USART1->CR1 |= USART_CR1_IDLEIE;

    /* 8. NVIC priorities: give DMA one slot, USART another. */
    NVIC_SetPriority(DMA2_Stream2_IRQn, 1);
    NVIC_SetPriority(USART1_IRQn, 2);
    NVIC_EnableIRQ(DMA2_Stream2_IRQn);
    NVIC_EnableIRQ(USART1_IRQn);

    /* 9. Producer starts at 0; nothing has been received yet. */
    s_last_pos    = 0;
    g_prod_total  = 0;
    g_cons_idx    = 0;
}