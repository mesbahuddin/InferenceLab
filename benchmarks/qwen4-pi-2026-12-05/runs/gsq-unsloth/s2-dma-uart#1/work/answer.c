/* ==========================================================================
 * uart_rx_dma.c - STM32F4 UART DMA receive driver (register-level, no HAL)
 *
 * Example: USART1 on a STM32F407 (PA10 = RX, AF7), DMA2 Stream2 Channel4.
 *
 * Design:
 *   - 256-byte DMA buffer, DMA in CIRCULAR mode (peripheral->memory).
 *   - DMA transfers are 16-bit (DMA has no 8-bit transfers), so the 256-byte
 *     buffer = 128 half-words; CNDTR counts down 128 -> 0 and reloads.
 *   - DMA half-transfer (HT) / transfer-complete (TC) interrupts and the
 *     USART IDLE-line interrupt fire on new data.
 *   - Lock-free SPSC: the "producer" is the DMA hardware, which owns the
 *     write index (derived from the CNDTR register). The "consumer" is the
 *     main loop, which owns a private read index (g_rx_tail). Neither side
 *     ever writes the other's variable, so no locks are needed.
 *
 * The buffer size is a power of two, so modular wraparound is a cheap
 * bitmask instead of a modulo.
 * ========================================================================== */

#include "stm32f4xx.h"

#define RXBUF_SIZE   256u                  /* bytes                          */
#define RXBUF_WORDS  (RXBUF_SIZE / 2u)     /* half-word DMA transfers        */
#define RXBUF_MASK   (RXBUF_SIZE - 1u)     /* 0xFF - wraparound mask         */

/* Ring buffer. Only the DMA (producer) writes it; only uart_rx_read()
 * (consumer) reads it. The DMA may write concurrently with reads - this is
 * safe because the consumer only ever reads bytes the DMA has already
 * committed (bounded by uart_rx_available()). */
static uint8_t g_rx_buf[RXBUF_SIZE] __attribute__((aligned(4)));

/* Consumer-private write pointer, monotonically increasing (uint32_t will
 * not wrap in any realistic run). Only the consumer touches it. */
static uint32_t g_rx_tail = 0;

/* Diagnostics: bumped by the DMA/USART ISRs. */
static volatile uint32_t g_rx_dma_events   = 0;  /* HT + TC events           */
static volatile uint32_t g_rx_idle_events  = 0;  /* IDLE-line events         */

/* Optional hook called from ISR context (may be NULL). */
static void (*g_rx_new_data_cb)(void);

/* --------------------------------------------------------------------------
 * Current DMA write index (0..255).
 * CNDTR holds the number of half-words still to be written, so the number of
 * bytes written in the current lap is (128 - CNDTR) * 2. This register read
 * is atomic w.r.t. the DMA: it is the hardware's own position counter.
 * ------------------------------------------------------------------------ */
static inline uint32_t rx_write_index(void)
{
    uint32_t rem = (uint32_t)(DMA2->streams[2].ndtr & 0xFFFFu);
    return (RXBUF_WORDS - rem) * 2u;          /* 0..256; caller masks       */
}

/* --------------------------------------------------------------------------
 * Public API
 * ------------------------------------------------------------------------ */

/* Number of bytes currently available to read (0..255).
 * Caller: any context that is the single consumer (main loop).
 * Note: like every fixed-size SPSC ring buffer that keeps one index, a fully
 * full buffer is indistinguishable from empty; with 256 bytes the maximum
 * outstanding data is 255 bytes. */
size_t uart_rx_available(void)
{
    uint32_t head = rx_write_index() & RXBUF_MASK;      /* DMA write pos   */
    uint32_t tail = g_rx_tail & RXBUF_MASK;             /* consumer read   */
    return (size_t)((head - tail) & RXBUF_MASK);        /* 0..255          */
}

/* Copy up to `max` received bytes into dst. Safe to call from the main loop
 * while DMA/UART interrupts fire: we snapshot the head first, then copy at
 * most `avail` bytes, so we never touch bytes the DMA has not written yet.
 * Returns the number of bytes copied. */
size_t uart_rx_read(uint8_t *dst, size_t max)
{
    uint32_t head = rx_write_index() & RXBUF_MASK;
    uint32_t tail = g_rx_tail & RXBUF_MASK;

    size_t avail = (size_t)((head - tail) & RXBUF_MASK);
    if (max > avail)
        max = avail;

    for (size_t i = 0; i < max; i++)
        dst[i] = g_rx_buf[(tail + i) & RXBUF_MASK];

    g_rx_tail += (uint32_t)max;         /* producer index untouched by us */
    return max;
}

/* Optional: was the DMA overwritten before we drained it?
 * Every DMA event covers 128 bytes, so g_rx_dma_events*128 is a lower bound
 * on total bytes received. If the consumer has fallen more than one buffer
 * behind, bytes were lost. */
int uart_rx_overflowed(void)
{
    uint32_t produced_min = g_rx_dma_events * 128u;
    return (g_rx_tail + RXBUF_SIZE) < produced_min;
}

void uart_rx_set_callback(void (*cb)(void)) { g_rx_new_data_cb = cb; }

/* --------------------------------------------------------------------------
 * Interrupt service routines
 * ------------------------------------------------------------------------ */

/* DMA2 Stream2: HT (buffer half full) and TC (buffer wrapped). Both mean
 * "new data arrived". Circular mode auto-reloads CNDTR, so nothing has to be
 * re-armed here - just clear the flags and notify. */
void DMA2_Stream2_IRQHandler(void)
{
    uint32_t lsr = DMA2->streams[2].lifr;

    if (lsr & DMA_LISR_IFCR-HTIF3) {          /* half transfer  */
        DMA2->streams[2].lifcr = DMA_LIFCR_CHTIF3;
        g_rx_dma_events++;
        if (g_rx_new_data_cb) g_rx_new_data_cb();
    }
    if (lsr & DMA_LISR_IFCR-TCIF3) {          /* transfer complete (wrap) */
        DMA2->streams[2].lifcr = DMA_LIFCR_CTCIF3;
        g_rx_dma_events++;
        if (g_rx_new_data_cb) g_rx_new_data_cb();
    }
}

/* USART1: IDLE line detected = end of a frame / burst of data.
 * IDLE is cleared by the SR-then-DR read sequence; DR reads are harmless
 * here because the DMA drains RXNE itself. */
void USART1_IRQHandler(void)
{
    uint32_t sr = USART1->SR;

    if (sr & USART_SR_IDLE) {
        (void)USART1->DR;                     /* clears IDLE (SR read + DR read) */
        g_rx_idle_events++;
        if (g_rx_new_data_cb) g_rx_new_data_cb();
    }
    /* Overrun: DMA keeps draining, so ORE is transient; clear it if seen. */
    if (sr & USART_SR_ORE) {
        (void)USART1->DR;
    }
}

/* --------------------------------------------------------------------------
 * One-time bring-up. Call before using the API.
 * ------------------------------------------------------------------------ */
void uart_rx_init(uint32_t usart_clk_hz, uint32_t baud)
{
    /* 1. Clocks: GPIOA, USART1, DMA2. */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN
                   | RCC_AHB1ENR_DMA2EN;
    RCC->APB2ENR |= RCC_APB2ENR_USART1EN;

    /* 2. PA10 = USART1_RX, alternate function 7.
     *    MODER=10 (AF), speed=11, PUPDR=01 (pull-up), AFR[1]=7. */
    GPIOA->MODER |= (2u << (10u * 2));
    GPIOA->OTYPER |= (0u << 10);
    GPIOA->PUPDR  |= (1u << (10u * 2));
    GPIOA->AFR[1] |= (7u << ((10u - 8u) * 4));

    /* 3. USART1: 8 data bits, no parity, 1 stop bit, enable RX + IDLE IRQ. */
    USART1->CR1 = 0;
    USART1->CR2 = 0;                          /* 1 stop bit */
    USART1->CR1 |= USART_CR1_RE
                 | USART_CR1_TE
                 | USART_CR1_IDLEIE;
    USART1->BRR  = (usart_clk_hz + baud / 2) / baud;
    USART1->CR1 |= USART_CR1_UE;

    /* 4. DMA2 Stream2, Channel 4 (USART1_RX). */
    DMA2->streams[2].ifcr  = 0;
    DMA2->streams[2].scr   = 0;               /* stream disabled while configuring */
    DMA2->streams[2].s0cr  = DMA_SxCR_CHSEL_4     /* channel 4 */
                           | DMA_SxCR_DIR_P2M     /* peripheral -> memory */
                           | DMA_SxCR_CIRC        /* circular mode */
                           | DMA_SxCR_MINC        /* increment memory pointer */
                           /* no PINC: USART1->DR is a fixed address */
                           | DMA_SxCR_PSIZE_0     /* half-word */
                           | DMA_SxCR_MSIZE_0;    /* half-word */
    DMA2->streams[2].fcnar = (uint32_t)&USART1->DR;
    DMA2->streams[2].m0par = (uint32_t)g_rx_buf;
    DMA2->streams[2].ndtr  = RXBUF_WORDS;      /* 128 half-words = 256 bytes */

    DMA2->streams[2].scr |= DMA_SxCR_EN;

    /* 5. Interrupts: DMA HT/TC (and transfer error), USART IDLE. */
    DMA2->streams[2].htiocrl = DMA_SxCR_HTIE
                             | DMA_SxCR_TCIE
                             | DMA_SxCR_TEIE;
    NVIC_EnableIRQ(DMA2_Stream2_IRQn);
    NVIC_EnableIRQ(USART1_IRQn);
}

/* ==========================================================================
 * Usage example (main loop):
 *
 *   uart_rx_init(16000000, 115200);
 *   for (;;) {
 *       size_t n = uart_rx_available();
 *       if (n) {
 *           uint8_t tmp[64];
 *           size_t got = uart_rx_read(tmp, sizeof tmp);
 *           // process tmp[0..got)
 *       }
 *       // ... other work; interrupts keep feeding the DMA buffer meanwhile
 *   }
 * ========================================================================== */