/*
 * uart_rx_dma.c — STM32F4 UART receive driver
 *
 * - DMA circular mode into a 256-byte buffer
 * - USART IDLE-line interrupt + DMA half-transfer / transfer-complete
 *   interrupts used as "new data" notifications
 * - Lock-free SPSC API:
 *       size_t uart_rx_available(void);   (consumer: main loop)
 *       size_t uart_rx_read(uint8_t *dst, size_t max);
 *
 * Target example: STM32F407, USART1 on DMA2 Stream2 (channel 4).
 * Register-level (CMSIS), no HAL.
 *
 * Buffer size is fixed at 256 (power of two) so index arithmetic uses a
 * mask instead of modulo. The DMA write position is *derived from
 * hardware* at call time:
 *
 *      write_pos = BUF_SIZE - DMA_Stream->CNDTR
 *
 * CNDTR is the number of bytes the DMA has *left* to write before it
 * wraps, and in circular mode it reloads with BUF_SIZE automatically,
 * so (BUF_SIZE - CNDTR) is always the current write index, 0..255.
 * Both producer (ISR) and consumer read it live; the consumer only
 * keeps its own monotonically advancing read index `head`.
 */

#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include "stm32f4xx.h"   /* CMSIS device header */

/* ------------------------------------------------------------------ */
/* Configuration                                                       */
/* ------------------------------------------------------------------ */

#define RX_BUF_SIZE     256u                    /* power of two! */
#define RX_BUF_MASK     (RX_BUF_SIZE - 1u)

#define UART            USART1
#define UART_IRQn       USART1_IRQn
#define UART_RX_BUF     ALIGN(8) static uint8_t rx_buf[RX_BUF_SIZE];

/* DMA for USART1_RX: DMA2 Stream2, channel 4 (F4 mapping) */
#define DMA             DMA2
#define DMA_STREAM      DMA2_Stream2
#define DMA_CHANNEL     4u
#define DMA_IRQn        DMA2_Stream2_IRQn
#define DMA_IRQ_POS     6u                      /* stream2 IRQ position in 6..10 */

/* ------------------------------------------------------------------ */
/* Driver state                                                        */
/*                                                                     */
/* SPSC discipline:                                                    */
/*  - `head` is written ONLY by the consumer (uart_rx_read)           */
/*  - the write (tail) index is never stored; it is recomputed        */
/*    from the hardware CNDTR register on every access, so there is   */
/*    no shared mutable word between producer and consumer at all.    */
/* `head` is only ever read/written from one context, and every       */
/* published value is 0..255. CNDTR is a 32-bit register, read        */
/* atomically on Cortex-M4. No locks needed.                          */
/* ------------------------------------------------------------------ */

static volatile uint16_t head;                  /* consumer read index */

/* Optional "new data" notification hook, called from ISR context.     */
static void (*volatile rx_event_cb)(void);

void uart_rx_set_event_cb(void (*cb)(void)) { rx_event_cb = cb; }

/* ------------------------------------------------------------------ */
/* Hardware bring-up                                                   */
/* ------------------------------------------------------------------ */

static void uart_rx_gpio_init(void)
{
    /* PA9 = USART1_TX (optional, for echo/debug), PA10 = USART1_RX.
     * RX pin in alternate-function mode, no pull-up needed on a
     * well-driven line, but push-pull AF with 1 pull-up is common. */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;

    GPIOA->MODER |= (3u << (10 * 2));           /* PA10: alternate fn */
    GPIOA->MODER |= (3u << (9  * 2));           /* PA9:  alternate fn */
    GPIOA->AFR[1] |= (7u << ((10 - 8) * 4));    /* AF7 = USART1 */
    GPIOA->AFR[1] |= (7u << ((9  - 8) * 4));
}

void uart_rx_init(uint32_t baud, uint32_t pclk /* Hz of USART clock */)
{
    /* 1. Clocks */
    RCC->AHB1ENR  |= RCC_AHB1ENR_DMA2EN;
    RCC->APB2ENR  |= RCC_APB2ENR_USART1EN;
    uart_rx_gpio_init();

    /* 2. UART: TX enable, RX enable, IDLE interrupt enable */
    UART->CR1 = USART_CR1_TE
               | USART_CR1_RE
               | USART_CR1_IDLEIE;

    /* 115200 baud at 16 MHz example: BRR computed from pclk */
    UART->BRR = (pclk + baud / 2u) / baud;

    /* No need to touch CR1 further: IDLEIE alone arms the IDLE interrupt.
     * NOTE: do NOT read UART->DR in the IDLE ISR — while the DMA is
     * enabled the DMA is the only legal reader of DR; a software read
     * would steal the next received byte.  A read of SR is sufficient to
     * acknowledge IDLE because the DMA keeps draining DR. */

    /* 3. DMA stream: circular, peripheral->memory, byte-wise */
    DMA_Stream->CR = (3u << DMA_CHANNEL)        /* channel 4 */
                   | (0u << 7)                  /* normal priority */
                   | (0u << 9)                  /* flow control: none */
                   | (1u << 10)                 /* memory increment */
                   | (0u << 11)                 /* peripheral not incremented */
                   | (0u << 13)                 /* psize: byte */
                   | (0u << 15)                 /* msize: byte */
                   | (1u << 18)                 /* circular mode */
                   | (0u << 19)                 /* data dir: read from periph */
                   | (1u << 22);                /* DMA enable (set last) */

    DMA_Stream->PAR  = (uint32_t)&UART->DR;
    DMA_Stream->M0AR = (uint32_t)rx_buf;
    DMA_Stream->NDTR = RX_BUF_SIZE;

    /* 4. DMA interrupts: half transfer (bit 24) + transfer complete (bit 25)
     * in DMA_SxCR.  They fire at the buffer midpoint and at full wrap. */
    DMA_Stream->CR |= DMA_SxCR_HTIE | DMA_SxCR_TCIE;

    /* 5. NVIC */
    NVIC_SetPriority(DMA_IRQn, 2);   /* DMA below IDLE-critical code */
    NVIC_EnableIRQ(DMA_IRQn);

    NVIC_SetPriority(UART_IRQn, 1);  /* IDLE first: time-sensitive */
    NVIC_EnableIRQ(UART_IRQn);
}

/* ------------------------------------------------------------------ */
/* Interrupt handlers                                                  */
/* ------------------------------------------------------------------ */

/*
 * The ISRs do NOT copy data — the DMA has already placed every byte in
 * the circular buffer. They only clear flags and optionally signal the
 * application that "new data may be available".  Keeping the ISR body
 * minimal matters: with a 256-byte buffer at high baud the data can
 * wrap around in ~220 us at 115200 baud, so any slow ISR risks
 * overrun.  Overrun detection is handled by the hardware (ORE flag),
 * and the consumer tolerates wrap because it only trusts CNDTR.
 */

void USART1_IRQHandler(void)
{
    if (UART->SR & USART_SR_IDLE) {
        /* Reading SR acknowledges IDLE (the DMA continuously drains DR,
         * which is the other half of the reference-manual clear sequence;
         * we must not read DR ourselves or we would eat a byte). */
        (void)UART->SR;
        if (rx_event_cb) rx_event_cb();
    }
}

void DMA2_Stream2_IRQHandler(void)
{
    uint32_t masked = DMA_TCIF | DMA_HTIF;

    if (DMA_STREAM->LISR & masked) {
        DMA_STREAM->LIFCR = masked;   /* clear HTIF / TCIF */
        if (rx_event_cb) rx_event_cb();
    }
}

/* ------------------------------------------------------------------ */
/* Lock-free SPSC API                                                  */
/* ------------------------------------------------------------------ */

/* Current DMA write index, derived from hardware.  Safe to call from
 * either context. */
static inline uint16_t rx_write_pos(void)
{
    return (uint16_t)((RX_BUF_SIZE - DMA_STREAM->CNDTR) & RX_BUF_MASK);
}

size_t uart_rx_available(void)
{
    /* SPSC snapshot semantics: read the hardware counter first, then
     * our own head.  The write position can only move forward (or wrap
     * the full circle) between the two reads; since the producer never
     * rewinds `head`, this ordering guarantees available never exceeds
     * the number of bytes actually in the buffer. */
    uint16_t w = rx_write_pos();
    uint16_t h = head;

    if (w >= h) return (size_t)(w - h);
    return (size_t)(RX_BUF_SIZE - h + w);   /* consumer wrapped past end */
}

size_t uart_rx_read(uint8_t *dst, size_t max)
{
    if (max == 0) return 0;

    uint16_t h = head;
    size_t avail = uart_rx_available();
    size_t n = (avail < max) ? avail : max;

    /* Copy, splitting at the buffer wrap point if needed. */
    size_t first = RX_BUF_SIZE - h;         /* bytes from h to end of buf */
    if (n <= first) {
        memcpy(dst, &rx_buf[h], n);
    } else {
        memcpy(dst, &rx_buf[h], first);
        memcpy(dst + first, &rx_buf[0], n - first);
    }

    /* Publish the new consumer position.  Only the consumer writes
     * `head`, so a single store is atomic on Cortex-M4; the producer
     * never reads it, hence no memory barrier is required. */
    head = (uint16_t)((h + n) & RX_BUF_MASK);

    return n;
}

/* ------------------------------------------------------------------ */
/* Utilities                                                           */
/* ------------------------------------------------------------------ */

/* Number of bytes currently held by the producer but not yet copied —
 * handy for high-water-mark / overflow monitoring from the main loop. */
size_t uart_rx_free(void)
{
    return RX_BUF_SIZE - uart_rx_available();
}