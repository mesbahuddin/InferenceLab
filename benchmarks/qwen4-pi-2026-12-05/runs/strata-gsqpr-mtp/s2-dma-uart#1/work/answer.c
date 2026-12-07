/*
 * uart_rx_dma.c — STM32F4 UART receive driver
 *
 * - UARTx_RX (e.g. USART1) -> DMA stream, peripheral->memory, CIRCULAR mode
 * - 256-byte ring buffer, written by DMA, consumed by the main loop
 * - New-data detection: DMA half-transfer (HT), transfer-complete (TC),
 *   and UART IDLE-line interrupts
 * - Lock-free SPSC API: DMA/ISRs are the producer, main loop is the consumer.
 *
 * Wiring assumptions (USART1 on STM32F407 as an example):
 *   PA9  = USART1_TX (AF7)
 *   PA10 = USART1_RX (AF7)
 *   DMA2, Stream 2, Channel 4 = USART1_RX
 *
 * No HAL, register-level access only (direct register writes; LL-style
 * helpers are inlined so the file is self-contained).
 */

#include <stdint.h>
#include <stddef.h>
#include "stm32f4xx.h"   /* vendor register headers (CMSIS device header) */

/* ------------------------------------------------------------------ */
/* Configuration                                                       */
/* ------------------------------------------------------------------ */

#define RX_BUF_SIZE   256u                      /* must be power of two  */

#define USART_RX      USART1
#define USART_RX_IRQn USART1_IRQn
#define DMA           DMA2
#define DMA_STREAM    DMA2_Stream2
#define DMA_CH        DMA_CHANNEL_4             /* USART1_RX = ch 4      */
#define DMA_STREAM_IRQn DMA2_Stream2_IRQn
#define DMA_IT_FC     (DMA_IT_TCIF2 | DMA_IT_HTIF2 | DMA_IT_TEIF2)

static uint8_t  rx_buf[RX_BUF_SIZE] __attribute__((aligned(4)));

/* ------------------------------------------------------------------ */
/* SPSC indices                                                        */
/*                                                                     */
/* Producer index (write position) is NOT stored: it is derived from   */
/* the DMA NDTR register, which the hardware keeps current in real     */
/* time. Consumer keeps its own private cursor `rd_idx`.               */
/*                                                                     */
/*   wr_idx = (RX_BUF_SIZE - NDTR) & (RX_BUF_SIZE - 1)                */
/*   available = (wr_idx - rd_idx) & (RX_BUF_SIZE - 1)                */
/*                                                                     */
/* Because the buffer is a power of two, the mask implements the       */
/* modulo cheaply and correctly across wraparound (both 0 and 2^N      */
/* positions map to index 0).                                          */
/* ------------------------------------------------------------------ */

static volatile uint32_t rd_idx = 0;   /* consumer-private cursor       */
static uint32_t          wr_idx_cache = 0;

static inline uint32_t dma_ndtr(void)
{
    return DMA_STREAM->NDTR & 0xFFu;      /* 256-byte transfers fit in 16b */
}

/* Producer position computed straight from hardware — no shared state. */
static inline uint32_t wr_idx_from_hw(void)
{
    return (RX_BUF_SIZE - dma_ndtr()) & (RX_BUF_SIZE - 1u);
}

/* ------------------------------------------------------------------ */
/* Public SPSC API                                                     */
/* ------------------------------------------------------------------ */

/* Number of bytes available to the consumer. Safe to call from the
 * main loop while DMA and interrupts are active. */
size_t uart_rx_available(void)
{
    uint32_t wr = wr_idx_from_hw();
    wr_idx_cache = wr;
    return (size_t)((wr - rd_idx) & (RX_BUF_SIZE - 1u));
}

/* Copy up to `max` bytes into dst, consuming them from the ring.
 * Returns the number of bytes copied. Only the consumer touches rd_idx,
 * and the producer (DMA) never touches rd_idx, so this is lock-free. */
size_t uart_rx_read(uint8_t *dst, size_t max)
{
    uint32_t avail = (uint32_t)uart_rx_available();
    if (avail == 0 || max == 0)
        return 0;
    if (max > avail)
        max = avail;

    uint32_t rd   = rd_idx;
    uint32_t tail = RX_BUF_SIZE - rd;            /* bytes until wrap     */
    size_t   n1   = (max < tail) ? max : (size_t)tail;

    /* First segment: from rd_idx up to end of buffer. */
    for (size_t i = 0; i < n1; i++)
        dst[i] = rx_buf[rd + i];

    /* Second segment: wrapped part, if any. */
    for (size_t i = n1; i < max; i++)
        dst[i] = rx_buf[i - n1];                 /* rd + i - RX_BUF_SIZE */

    rd_idx = (rd + (uint32_t)max) & (RX_BUF_SIZE - 1u);
    return max;
}

/* ------------------------------------------------------------------ */
/* Interrupt service routines                                          */
/*                                                                     */
/* These do not parse data and do not touch rd_idx. They exist so the  */
/* application can be woken when "new data" events occur (HT/TC/IDLE). */
/* Reading nothing here is safe: in circular mode nothing is ever      */
/* overwritten as long as the consumer drains at least once per full   */
/* buffer period.                                                      */
/* ------------------------------------------------------------------ */

volatile uint32_t uart_rx_evt_half;      /* set on DMA half transfer     */
volatile uint32_t uart_rx_evt_full;      /* set on DMA transfer complete */
volatile uint32_t uart_rx_evt_idle;      /* set on UART IDLE line        */

void DMA2_Stream2_IRQHandler(void)
{
    uint32_t sta = DMA->LISR;             /* read once, then clear flags */

    if (sta & DMA_IT_TCIF2) {
        DMA->IFCR = DMA_IT_TCIF2;         /* write-1-to-clear            */
        uart_rx_evt_full++;               /* wrapped past position 256   */
    }
    if (sta & DMA_IT_HTIF2) {
        DMA->IFCR = DMA_IT_HTIF2;
        uart_rx_evt_half++;               /* crossed position 128        */
    }
    if (sta & DMA_IT_TEIF2) {             /* transfer error: never fatal */
        DMA->IFCR = DMA_IT_TEIF2;
    }
}

void USART1_IRQHandler(void)
{
    uint32_t sr = USART_RX->SR;

    if (sr & USART_SR_IDLE) {
        USART_RX->ICR = USART_ICR_IDLECF; /* clear IDLE flag             */
        uart_rx_evt_idle++;               /* line went idle: frame gap   */
    }
    (void)sr;                             /* OR / FE / NE handled by app */
}

/* ------------------------------------------------------------------ */
/* Initialization                                                      */
/* ------------------------------------------------------------------ */

void uart_rx_init(uint32_t baud)
{
    /* 1. Clocks: GPIOA, USART1, DMA2 */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN | RCC_AHB1ENR_DMA2EN;
    RCC->APB2ENR |= RCC_APB2ENR_USART1EN;

    /* 2. PA9/PA10 as USART alternate function, AF7, 50 MHz, pull-up */
    GPIOA->MODER |= (3u << 18) | (3u << 20);     /* AF mode for 9, 10    */
    GPIOA->OSPEEDR |= (2u << 18) | (2u << 20);
    GPIOA->PUPDR |= (1u << 18) | (1u << 20);     /* pull-up               */
    GPIOA->AFR[1] |= 7u << ((9 - 8) * 4) | 7u << ((10 - 8) * 4);

    /* 3. DMA stream: circular, P2M, 8-bit, peripheral->memory */
    DMA->LIFCR = DMA_LIFCR_CTCIF2 | DMA_LIFCR_CHTIF2 |
                 DMA_LIFCR_CTEIF2 | DMA_LIFCR_CFEIF2;

    DMA_STREAM->CCR = 0;                        /* disable while editing */
    DMA_STREAM->CCR = DMA_SxCR_CIRC             /* circular mode         */
                    | DMA_SxCR_MINC             /* memory incremented, peripheral fixed */
                    | (uint32_t)DMA_CH << 25    /* channel 4             */
                    | DMA_SxCR_DIR_P2M          /* peripheral -> memory  */
                    | (3u << 7)                 /* PSELECT: F4 needs this*/
                    | DMA_SxCR_MBURST_1
                    | DMA_SxCR_PBURST_SINGLE
                    | DMA_SxCR_PINCOS;

    DMA_STREAM->PAR  = (uint32_t)&USART_RX->DR;
    DMA_STREAM->M0AR = (uint32_t)rx_buf;
    DMA_STREAM->NDTR = RX_BUF_SIZE;

    DMA_STREAM->CR = DMA_SxCR_EN
                    | DMA_SxCR_TCIE            /* transfer complete      */
                    | DMA_SxCR_HTIE            /* half transfer          */
                    | DMA_SxCR_TEIE;

    /* 4. UART: 8N1, RX + IDLE interrupt enabled */
    /* BRR with OVER8=0: mantissa = BRR[15:4] = f/baud, fraction =
     * BRR[3:0] = round(16 * frac). The 16x-scaled integer below packs
     * both fields directly: div = 16*mantissa + fraction.
     * Example assumes an 84 MHz USART clock. */
    USART_RX->BRR = (uint32_t)((84000000u * 16u + baud / 2u) / baud);
    USART_RX->CR1 = USART_CR1_RE | USART_CR1_TE | USART_CR1_UE;
    USART_RX->CR2 = 0;
    USART_RX->CR3 = USART_CR3_IDLEIE | USART_CR3_DMAR; /* DMAR optional  */
    USART_RX->CR1 |= USART_CR1_RXNEIE;         /* keep DMA fed off FIFO  */

    /* 5. NVIC */
    NVIC_EnableIRQ(DMA_STREAM_IRQn);
    NVIC_EnableIRQ(USART_RX_IRQn);
}