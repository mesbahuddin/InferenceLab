/*
 * stm32f4_uart_rx.c
 *
 * Lock-free single-producer / single-consumer UART receive driver for the
 * STM32F4 (register-level, no HAL).
 *
 *   USART1_RX -> DMA2 Stream2 Channel4, CIRCULAR mode, 256-byte buffer.
 *   DMA half-transfer (HT) and transfer-complete (TC) interrupts, plus the
 *   UART IDLE-line interrupt, report new data.
 *
 * Data-flow design
 * ----------------
 * Producer: the DMA hardware + the IDLE ISR.
 * Consumer: main loop, via uart_rx_available() / uart_rx_read().
 *
 * Two pieces of shared state:
 *   g_rd   logical read index (32-bit, monotonic). Written ONLY by the
 *          consumer.
 *   g_wr   logical write index (32-bit, monotonic). Written ONLY by the
 *          IDLE ISR and the DMA HT/TC ISR -- which never run simultaneously
 *          because they share one NVIC priority and Cortex-M ISRs of equal
 *          priority never preempt each other. So g_wr still has exactly one
 *          writer at a time and needs no lock.
 *
 * The logical index is "bytes written/read since boot", taken modulo 2^32.
 * The physical slot is (index & 255). The amount of data available is
 * simply the unsigned difference (g_wr - g_rd), which is correct across
 * every wraparound, with no full/empty ambiguity and no locks.
 *
 * How the write position is published (single source of truth: NDTR):
 *   Rather than incrementally tracking DMA events (which is fragile if an
 *   interrupt is ever missed or coalesced), every "new data" ISR -- IDLE,
 *   HT, or TC -- samples the DMA counter directly:
 *       phys = 256 - NDTR
 *   and advances g_wr by the number of bytes written since the last
 *   published position. IDLE catches the tail of every burst; HT/TC catch
 *   progress in the middle of long bursts that have no IDLE gap. Sampling
 *   NDTR means we can never lose track even if several boundaries were
 *   crossed (each crossing is just bytes in the modular difference), and a
 *   stale g_rd simply makes uart_rx_available() report overflow -- the
 *   classic SPSC keep-up contract.
 *
 * Assumes: USART1 on PA9/PA10 (AF7), 115200 8N1, PCLK2 = 84 MHz,
 *          DMA2 Stream2 Channel4 (standard USART1_RX mapping).
 * Build with CMSIS device headers (stm32f4xx.h) OR rely on the minimal
 * register definitions below when the headers are not present.
 */

#include <stdint.h>
#include <stddef.h>

#ifndef STM32F4XX_HAS_DEVICE_HEADER
/* --------------- minimal register definitions (no HAL/CMSIS) ------------- */
typedef struct { volatile uint32_t MODER, OTYPER, OSPEEDR, PUPDR, IDR, ODR,
                           BSRR, LCKR, AFR[2]; } GPIO_TypeDef;
typedef struct { volatile uint32_t SR, DR, BRR, CR1, CR2, CR3, GTPR; } USART_TypeDef;
typedef struct { volatile uint32_t CCR, CNDTR, PAR, M0AR, M1AR, FCR;
                 volatile uint32_t r0[58];                 /* pad to stream8 */
                 volatile uint32_t LISR, LIFCR, HISR, HIFCR; } DMA_TypeDef;

#define GPIOA   ((GPIO_TypeDef  *)0x40020000u)
#define DMA2    ((DMA_TypeDef   *)0x40020400u)
#define RCC     ((struct { volatile uint32_t AHB1ENR; volatile uint32_t pad[5];
                           volatile uint32_t APB2ENR; } *)0x40023800u)
#define USART1  ((USART_TypeDef *)0x40011000u)

#define RCC_AHB1ENR_GPIOAEN   (1u << 0)
#define RCC_AHB1ENR_DMA2EN    (1u << 17)
#define RCC_APB2ENR_USART1EN  (1u << 4)

#define USART_SR_IDLE         (1u << 4)
#define USART_CR1_UE          (1u << 0)
#define USART_CR1_RE          (1u << 2)
#define USART_CR1_TE          (1u << 3)
#define USART_CR1_IDLEIE      (1u << 4)
#define USART_CR2_IDLE_AC     (1u << 11)   /* IDLE generates an interrupt */

/* Stream2 registers (explicit addresses within the DMA2 frame) */
#define DMA_S2CR              (*(volatile uint32_t *)(0x40020400u + 0x28u))
#define DMA_S2NDTR            (*(volatile uint32_t *)(0x40020400u + 0x2Cu))
#define DMA_S2PAR             (*(volatile uint32_t *)(0x40020400u + 0x30u))
#define DMA_S2M0AR            (*(volatile uint32_t *)(0x40020400u + 0x34u))
#define DMA2_LISR             (*(volatile uint32_t *)(0x40020400u + 0x88u))
#define DMA2_LIFCR            (*(volatile uint32_t *)(0x40020400u + 0x90u))

#define DMA_SxCR_MINC         (1u << 7)    /* memory increment enable */
#define DMA_SxCR_PINC         (1u << 6)    /* (left clear: fixed UART side) */
#define DMA_SxCR_CIRC         (1u << 8)    /* circular mode */
#define DMA_SxCR_HTIE         (1u << 5)    /* half-transfer interrupt */
#define DMA_SxCR_TCIE         (1u << 6)    /* transfer-complete interrupt */
#define DMA_SxCR_EN           (1u << 0)

#define DMA_LISR_TCIF2        (1u << 21)   /* stream 2 TC flag  */
#define DMA_LISR_HTIF2        (1u << 13)   /* stream 2 HT flag  */

void NVIC_EnableIRQ(int IRQn);            /* provided by CMSIS device support */
void NVIC_SetPriority(int IRQn, int priority);
#define DMA2_STREAM2_IRQn     60
#define USART1_IRQn           37
/* -------------------------------------------------------------------------- */
#else
#include "stm32f4xx.h"
#endif

/* ============================ driver state ============================== */

#define RXBUF_SIZE 256u                       /* power of two */
#define RXBUF_MASK (RXBUF_SIZE - 1u)

static uint8_t g_buf[RXBUF_SIZE] __attribute__((aligned(32)));

/* Consumer-private: only uart_rx_read() writes it. */
static volatile uint32_t g_rd;

/* Producer-private: written only by the IDLE / DMA HT / DMA TC ISRs, which
 * run at the same NVIC priority and therefore never preempt one another.
 * Logical byte index of the next DMA write, taken mod 2^32. */
static volatile uint32_t g_wr;

/* ISR-private bookkeeping: physical position at the last publish. */
static uint16_t last_phys;

/* Current DMA physical write position (0..255) read from hardware. */
static inline uint16_t dma_phys(void)
{
    return (uint16_t)(RXBUF_SIZE - (uint16_t)DMA2_S2NDTR);
}

/*
 * Publish the DMA's current write position into g_wr.
 * Call ONLY from ISR context (IDLE, DMA HT, DMA TC). All callers share the
 * same NVIC priority so they cannot nest; the read-modify-write of g_wr is
 * therefore safe without locks.
 */
static void producer_publish(void)
{
    uint32_t phys = dma_phys();
    /* Bytes written since the last published position. The 8-bit mask makes
     * the unsigned subtraction wrap-safe within one lap. This is only exact
     * if the DMA has not lapped the buffer between two publishes (256 bytes
     * = ~22 ms at 115200 baud); that is the standard SPSC keep-up contract,
     * and exceeding it means data was already lost in hardware. */
    uint32_t advanced = (uint32_t)(phys - last_phys) & RXBUF_MASK;
    last_phys = (uint16_t)phys;
    g_wr += advanced;
}

/* ============================ interrupt handlers ======================== */

/*
 * DMA half / transfer-complete ISR.
 *
 * HT fires when the DMA crosses the buffer midpoint, TC when it wraps to 0.
 * Either event means new bytes were written somewhere in the buffer, so we
 * republish the write position (sampled live from NDTR, so it is correct no
 * matter where the DMA currently is). These are what deliver data during a
 * long, continuous stream in which the IDLE line never rises.
 */
void DMA2_Stream2_IRQHandler(void)
{
    uint32_t sr = DMA2_LISR;
    if (sr & DMA_LISR_TCIF2) {
        DMA2_LIFCR = DMA_LISR_TCIF2;      /* write-1-to-clear */
        producer_publish();
    }
    if (sr & DMA_LISR_HTIF2) {
        DMA2_LIFCR = DMA_LISR_HTIF2;
        producer_publish();
    }
}

/*
 * USART1 ISR: IDLE line detected => a reception burst just ended.
 * Publish any bytes DMA'd in since the last event (typically the tail of
 * the burst that arrived after the most recent HT/TC boundary).
 */
void USART1_IRQHandler(void)
{
    uint32_t sr = USART1->SR;

    if (sr & USART_SR_IDLE) {
        /* Reading SR followed by DR clears IDLE (DR read is harmless:
         * RXNE is owned by DMA and is normally clear here). */
        (void)USART1->DR;
        producer_publish();
    }
}

/* ============================ public SPSC API =========================== */

/*
 * Number of bytes available to read. Safe to call from the main loop at
 * any time: g_wr is a single 32-bit volatile word (atomic load on
 * Cortex-M4), and the unsigned difference is correct across 32-bit wraps.
 */
size_t uart_rx_available(void)
{
    uint32_t wr = g_wr;                   /* snapshot producer position */
    return (size_t)(wr - g_rd);
}

/*
 * Copy up to `max` newly received bytes into dst. Returns bytes copied.
 * Safe from the main loop while ISRs fire: we only ever read g_wr once,
 * copy, and then advance our own read index. The producer never touches
 * g_rd, so there is no race and no lock.
 */
size_t uart_rx_read(uint8_t *dst, size_t max)
{
    uint32_t wr    = g_wr;               /* single atomic snapshot */
    uint32_t rd    = g_rd;
    uint32_t avail = wr - rd;            /* unsigned: wrap-safe */

    if (avail == 0)
        return 0;
    if ((uint32_t)max > avail)
        max = (size_t)avail;

    /* Copy byte-by-byte through the circular buffer. Physical slot of a
     * logical index is (logical & RXBUF_MASK): this is where wraparound is
     * handled -- the logical index is free-running, the masking folds it
     * back into the 256-byte window, and a partially-filled tail of the
     * buffer continues seamlessly into index 0. */
    for (size_t i = 0; i < max; i++) {
        uint32_t logical = rd + (uint32_t)i;
        dst[i] = g_buf[logical & RXBUF_MASK];
    }

    g_rd = rd + (uint32_t)max;           /* publish only after copying */
    return max;
}

/* ============================ initialization ============================ */

static void board_init(void)
{
    /* Clocks: GPIOA, DMA2, USART1 */
    RCC->AHB1ENR  |= RCC_AHB1ENR_GPIOAEN | RCC_AHB1ENR_DMA2EN;
    RCC->APB2ENR  |= RCC_APB2ENR_USART1EN;

    /* PA9 (TX) and PA10 (RX) -> alternate function 7 (USART1) */
    GPIOA->MODER  |= (3u << 18) | (3u << 20);
    GPIOA->AFR[1] |= (7u << 2)  | (7u << 6);
    GPIOA->PUPDR  |= (1u << 20);          /* pull-up on RX */

    /* USART1: 8N1 @ 115200 from 84 MHz PCLK2; enable RX + IDLE interrupt */
    USART1->BRR  = 84000000u / 115200u;
    USART1->CR1  = USART_CR1_UE | USART_CR1_RE | USART_CR1_TE
                 | USART_CR1_IDLEIE;
    USART1->CR2 |= USART_CR2_IDLE_AC;    /* IDLE -> interrupt */

    /* DMA2 stream 2: circular, fixed peripheral / incrementing memory */
    DMA_S2CR  = 0;                       /* stream disabled while programming */
    DMA_S2NDTR = RXBUF_SIZE;
    DMA_S2PAR  = (uint32_t)&USART1->DR;
    DMA_S2M0AR = (uint32_t)g_buf;
    DMA_S2CR   = DMA_SxCR_CIRC | DMA_SxCR_MINC | DMA_SxCR_HTIE | DMA_SxCR_TCIE;

    DMA2_LIFCR = DMA_LISR_TCIF2 | DMA_LISR_HTIF2;   /* clear stale flags */
    DMA_S2CR  |= DMA_SxCR_EN;                       /* start the stream */
}

void uart_rx_init(void)
{
    g_rd = 0;
    g_wr = 0;
    last_phys = 0;

    board_init();

    /* Both producer ISRs at the SAME priority so they can never preempt
     * each other (keeps g_wr's single-writer property). Consumer runs at
     * lower priority (or plain thread mode). */
    NVIC_SetPriority(DMA2_STREAM2_IRQn, 2);
    NVIC_SetPriority(USART1_IRQn, 2);
    NVIC_EnableIRQ(DMA2_STREAM2_IRQn);   /* DMA2 Stream2 global IRQ */
    NVIC_EnableIRQ(USART1_IRQn);         /* USART1 global IRQ */
}