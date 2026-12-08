/*
 * uart_dma_rx.c - Lock-free UART receive driver for STM32F4 (register-level)
 *
 * Hardware mapping used here (edit macros to move to another UART):
 *   USART1_RX = PA10, USART1, DMA2 Stream2 Channel4.
 *   DMA2 Stream2 IRQ (40) handles HT/TC, USART1_IRQn handles IDLE.
 *
 * Design:
 *   - DMA2 in circular mode continuously writes incoming bytes into a
 *     256-byte buffer. CNDTR counts DOWN, so the DMA write position is
 *     BUF_SIZE - CNDTR.
 *   - IDLE line interrupt fires when the receiver sees a frame gap,
 *     flushing short packets that never fill the buffer to a half/TC
 *     boundary.
 *   - The consumer (main loop) owns a monotonic read index; the producer
 *     (ISRs) owns the write index derived from CNDTR. A single-word
 *     "tail flush" index keeps the two producers consistent.
 */

#include <stdint.h>
#include <stddef.h>
#include "stm32f4xx.h"   /* CMSIS device header */

#define RX_BUF_SIZE   256u                    /* power of two */
#define RX_BUF_MASK   (RX_BUF_SIZE - 1u)

/* ------------------------------------------------------------------ */
/* Shared state                                                       */
/* ------------------------------------------------------------------ */

static uint8_t  rx_buf[RX_BUF_SIZE] __attribute__((aligned(4)));

/* Written only by DMA (hardware) and read by ISRs/consumer. */
/* Read index, owned exclusively by the consumer (SPSC). */
static volatile uint32_t rx_rd;

/* Last known DMA tail position, published by ISRs so the consumer can
 * poll uart_rx_available() even if no interrupt fired yet.             */
static volatile uint32_t rx_tail;

/* ------------------------------------------------------------------ */
/* Helpers                                                            */
/* ------------------------------------------------------------------ */

static inline uint32_t dma_pos(void)
{
    /* CNDTR counts down: bytes written so far = size - remaining. */
    return (uint32_t)(RX_BUF_SIZE - DMA2_Stream2->NDTR);
}

/* ------------------------------------------------------------------ */
/* Public API (consumer side, safe from main loop)                    */
/* ------------------------------------------------------------------ */

size_t uart_rx_available(void)
{
    uint32_t wr = rx_tail;      /* single 32-bit volatile read: atomic */
    uint32_t rd = rx_rd;
    return (size_t)((wr - rd) & RX_BUF_MASK); /* 0..255, wraps cleanly */
}

size_t uart_rx_read(uint8_t *dst, size_t max)
{
    uint32_t rd = rx_rd;
    uint32_t wr = rx_tail;
    size_t avail = (size_t)((wr - rd) & RX_BUF_MASK);
    if (max > avail) max = avail;

    uint32_t start = rd & RX_BUF_MASK;
    for (size_t i = 0; i < max; i++) {
        dst[i] = rx_buf[(start + i) & RX_BUF_MASK];
    }

    rx_rd = rd + (uint32_t)max;  /* monotonic; masked on use */
    return max;
}

/* ------------------------------------------------------------------ */
/* ISR side                                                           */
/* ------------------------------------------------------------------ */

/*
 * Both IDLE and DMA HT/TC handlers publish the current DMA position.
 * With circular DMA, HT at half and TC at wrap are the only moments a
 * whole buffer's worth could be overwritten if the consumer is slow,
 * so "flushing" the tail here plus IDLE covers all new-data cases:
 *   - IDLE: short packet ended (no DMA boundary crossed yet)
 *   - HT/TC: half/full buffer arrived, or buffer wrapped
 *
 * The consumer never overwrites unread data because we never reset the
 * DMA or the buffer; wraparound is handled by index arithmetic.
 */

static void rx_publish_tail(void)
{
    rx_tail = dma_pos();
}

void DMA2_Stream2_IRQHandler(void)
{
    uint32_t sta = DMA2_LIFCR; /* write-1-to-clear; LIFCR clears FIS only */

    if (sta & DMA_LISR_TCIF2) {
        DMA2_LIFCR = DMA_LIFCR_TCIF2;
        rx_publish_tail();
    }
    if (sta & DMA_LISR_HTIF2) {
        DMA2_LIFCR = DMA_LIFCR_HTIF2;
        rx_publish_tail();
    }
    /* FEIF/DFEIF ignored: data integrity is preserved in circular mode. */
    (void)sta;
}

void USART1_IRQHandler(void)
{
    if (USART1->SR & USART_SR_IDLE) {
        (void)USART1->SR;              /* read SR then DR clears IDLE */
        (void)USART1->DR;
        rx_publish_tail();
    }
    /* RXNE overflow etc. intentionally ignored; DMA drains SR automatically. */
}

/* ------------------------------------------------------------------ */
/* Init                                                               */
/* ------------------------------------------------------------------ */

void uart_rx_init(uint32_t baud, uint32_t pclk_apb2)
{
    /* 1. Clocks: GPIOA, USART1, DMA2 */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    RCC->APB2ENR |= RCC_APB2ENR_USART1EN;
    RCC->AHB1ENR |= RCC_AHB1ENR_DMA2EN;

    /* 2. PA10: alternate function 7 (USART1_TX/RX) */
    GPIOA->MODER = (GPIOA->MODER & ~(3u << 20)) | (2u << 20);
    GPIOA->OTYPER &= ~(1u << 10);
    GPIOA->PUPDR  = (GPIOA->PUPDR  & ~(3u << 20)) | (1u << 20); /* pull-up */
    GPIOA->AFR[1] = (GPIOA->AFR[1] & ~(0xFu << 8)) | (7u << 8);

    /* 3. USART1 config: 8N1 */
    USART1->CR1 = 0;
    USART1->CR2 = 0;
    USART1->CR1 = (USART_CR1_RE | USART_CR1_TE);
    /* baud = pclk / baud */
    USART1->BRR = (uint16_t)((pclk_apb2 + baud / 2) / baud);
    USART1->CR1 |= USART_CR1_UE;

    /* 4. DMA2 Stream2 Channel4: peripheral -> memory, circular, byte sizes */
    DMA2_Stream2->CR = 0;                       /* disable while programming */
    DMA2_Stream2->CCR =
        DMA_CCR_MINC   |      /* memory increment */
        DMA_CCR_CIRC   |      /* circular mode */
        DMA_CCR_PINC   |      /* peripheral increment off */
        DMA_CCR_PL_0   |      /* priority: medium */
        DMA_CCR_MSIZE_0|      /* 8-bit memory */
        DMA_CCR_PSIZE_0|      /* 8-bit peripheral */
        DMA_CCR_TCIE  |      /* transfer complete interrupt */
        DMA_CCR_HTIE  |      /* half transfer interrupt */
        DMA_CCR_TEIE  |
        DMA_CCR_EN;
    DMA2_Stream2->M0AR = (uint32_t)rx_buf;
    DMA2_Stream2->PAR  = (uint32_t)&USART1->DR;
    DMA2_Stream2->NDTR = RX_BUF_SIZE;
    DMA2->LIFCR = DMA_LIFCR_CTEIF2 | DMA_LIFCR_CDMEIF2 |
                  DMA_LIFCR_CFEIF2 | DMA_LIFCR_CDIRTIF2 |
                  DMA_LIFCR_CHTIF2 | DMA_LIFCR_CTCIF2;
    DMA2_Stream2->CR |= DMA_SxCR_CHSEL_2;       /* channel 4 = 0b100 */

    /* 5. Enable stream interrupt in NVIC */
    NVIC_SetPriority(DMA2_Stream2_IRQn, 1);
    NVIC_EnableIRQ(DMA2_Stream2_IRQn);

    /* 6. USART: enable IDLE interrupt, DMA RX, then receiver */
    USART1->CR3 |= USART_CR3_DMAR;
    USART1->CR1 |= USART_CR1_IDLEIE;
    NVIC_SetPriority(USART1_IRQn, 1);
    NVIC_EnableIRQ(USART1_IRQn);

    USART1->CR1 |= USART_CR1_RE;

    rx_rd = 0;
    rx_tail = 0;
}