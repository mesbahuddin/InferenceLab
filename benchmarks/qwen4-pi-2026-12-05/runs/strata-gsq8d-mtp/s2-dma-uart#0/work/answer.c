/*
 * uart_rx_dma.c — STM32F4 UART RX driver (register-level, no HAL)
 *
 * USART1_RX  -> DMA1 Stream5, Channel 4 (circular, 256 bytes)
 *
 * Lock-free SPSC:
 *   "producer" = the DMA controller (hardware writes buf[write_pos])
 *   "consumer" = the main loop calling uart_rx_read()
 *
 * The DMA write position is never stored in a variable. It is derived
 * every time from the hardware remaining-count register DMA1_Stream5->NDTR,
 * so there is no shared index that can be updated by an ISR and read by the
 * main loop. uart_rx_available()/uart_rx_read() are therefore safe to call
 * with interrupts enabled.
 */

#include <stdint.h>
#include <stddef.h>
#include "stm32f4xx.h"   /* standard CMSIS device header for STM32F4 */

#define RX_BUF_SIZE 256u                    /* must be a power of two */
#define RX_BUF_MASK (RX_BUF_SIZE - 1u)

static uint8_t rx_buf[RX_BUF_SIZE] __attribute__((aligned(4)));

/* Consumer-private read index (only touched by uart_rx_read) */
static uint32_t rd_pos = 0;

/* ------------------------------------------------------------------ */
/* Write position helpers                                             */
/* ------------------------------------------------------------------ */

/* Current absolute DMA write index, derived from the hardware counter:
 * after N bytes written into a circular buffer of size S, NDTR = S - (N % S),
 * so write_pos % S = S - NDTR. */
static inline uint32_t dma_write_pos(void)
{
    return (RX_BUF_SIZE - DMA1_Stream5->NDTR) & RX_BUF_MASK;
}

/* ------------------------------------------------------------------ */
/* ISRs                                                               */
/* ------------------------------------------------------------------ */

void DMA1_Stream5_IRQHandler(void)
{
    uint32_t s = DMA1->LISR;

    if (s & (1u << 18)) {          /* HTIF18: half transfer (128 bytes in) */
        DMA1->IFCR = (1u << 18);
    }
    if (s & (1u << 19)) {          /* TCIF19: full transfer / wrap (256) */
        DMA1->IFCR = (1u << 19);
    }
    /* The ISRs do nothing else: the "write position" lives in NDTR,
     * which the consumer reads on demand. Clearing the flags just
     * re-arms the interrupts. */
}

void USART1_IRQHandler(void)
{
    uint32_t sr = USART1->SR;

    if (sr & USART_SR_IDLE) {
        USART1->ICR = USART_ICR_IDLECF;   /* clear IDLE (write 1) */
        /* On IDLE the DMA has written some whole bytes; the consumer will
         * pick them up via dma_write_pos(). Nothing else to do here. */
    }
    /* ORErrors etc. can be cleared here too if desired. */
}

/* ------------------------------------------------------------------ */
/* Public API                                                         */
/* ------------------------------------------------------------------ */

size_t uart_rx_available(void)
{
    uint32_t w = dma_write_pos();
    /* bytes between rd_pos and w, modulo 256 (range 0..255) */
    return (size_t)((w - rd_pos) & RX_BUF_MASK);
}

size_t uart_rx_read(uint8_t *dst, size_t max)
{
    if (max > RX_BUF_SIZE) max = RX_BUF_SIZE;

    uint32_t w = dma_write_pos();
    size_t avail = (size_t)((w - rd_pos) & RX_BUF_MASK);
    size_t n = (max < avail) ? max : avail;

    /* Copy, handling wraparound. rd_pos & w are in [0,256). */
    uint32_t first_chunk = RX_BUF_SIZE - rd_pos;   /* bytes until end of buffer */
    if (n <= first_chunk) {
        for (size_t i = 0; i < n; i++)
            dst[i] = rx_buf[rd_pos + i];
    } else {
        for (size_t i = 0; i < first_chunk; i++)
            dst[i] = rx_buf[rd_pos + i];
        size_t rest = n - first_chunk;
        for (size_t i = 0; i < rest; i++)
            dst[i + first_chunk] = rx_buf[i];      /* wrapped to index 0 */
    }

    rd_pos = (rd_pos + n) & RX_BUF_MASK;           /* consumer-side update */
    return n;
}

/* ------------------------------------------------------------------ */
/* Init                                                               */
/* ------------------------------------------------------------------ */

void uart_rx_init(uint32_t baud, uint8_t tx_pin, uint8_t rx_pin, GPIO_TypeDef *port)
{
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN | RCC_AHB1ENR_DMA1EN; /* adjust port */
    RCC->APB2ENR |= RCC_APB2ENR_USART1EN;

    /* TX = alternate function (AF7), RX = input; push-pull, 10 MHz, pudn */
    volatile uint32_t *mod  = &port->MODER;
    volatile uint32_t *otyr = &port->OTYPER;
    volatile uint32_t *pupd = &port->PUPDR;
    *mod  &= ~(3u << (rx_pin * 2));  *mod  |= 2u << (rx_pin * 2);  /* AF */
    *otyr &= ~(1u << tx_pin);                                     /* push-pull */
    *pupd &= ~(3u << (rx_pin * 2));                                /* no pull  */

    USART1->CR1 = USART_CR1_RE | USART_CR1_TE | USART_CR1_UE
                | USART_CR1_IDLEIE | USART_CR1_RXNEIE;
    USART1->BRR = (SystemCoreClock / baud) & 0xFFFFu;

    /* DMA1 Stream5, Channel 4 = USART1_RX, circular, byte transfers */
    DMA1->LISR = 0xFFFFFFFF;                    /* clear stale flags */
    DMA1_Stream5->CR = (4u << 25)               /* channel 4 */
                     | (0u << 11)               /* m2m (UART is peripheral) */
                     | (1u << 9)                /* circular mode */
                     | (0u << 8)                /* byte peripheral data */
                     | (0u << 7)                /* byte memory data */
                     | (1u << 5)                /* memory increment */
                     | (0u << 4)                /* peripheral increment off */
                     | (3u << 16);              /* high priority */
    DMA1_Stream5->PAR  = (uint32_t)&USART1->DR;
    DMA1_Stream5->M0AR = (uint32_t)rx_buf;
    DMA1_Stream5->NDTR = RX_BUF_SIZE;
    DMA1_Stream5->CR  |= DMA_SxCR_EN;

    NVIC_EnableIRQ(DMA1_Stream5_IRQn);
    NVIC_EnableIRQ(USART1_IRQn);
}