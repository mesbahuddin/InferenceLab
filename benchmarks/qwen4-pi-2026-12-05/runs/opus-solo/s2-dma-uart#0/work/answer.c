/*
 * uart_rx_dma.c - STM32F4 UART receive driver: circular DMA + IDLE/HT/TC
 *
 * Register-level (CMSIS device header only, no HAL / no LL).
 *
 * Default hardware mapping (valid for STM32F401/F405/F407/F411/F427/F429/F446):
 *   USART2_RX  -> PA3, AF7
 *   DMA1 Stream 5, Channel 4  (USART2_RX request)
 *
 * Public API (consumer side, call from main loop / one thread only):
 *   void     uart_rx_init(uint32_t pclk1_hz, uint32_t baud);
 *   size_t   uart_rx_available(void);
 *   size_t   uart_rx_read(uint8_t *dst, size_t max);
 *   uint32_t uart_rx_overruns(void);
 *   uint32_t uart_rx_line_errors(void);
 *
 * Concurrency model
 * -----------------
 *   Producer : the DMA engine writes bytes into rx_buf[]. The DMA ISR and the
 *              USART ISR (IDLE) are the only writers of `rx_head`, a free-running
 *              32-bit count of bytes received.
 *   Consumer : main loop. It is the only reader/writer of `rx_tail`, a
 *              free-running 32-bit count of bytes consumed.
 *
 *   The only shared variable is rx_head: one writer (ISR context, serialised),
 *   aligned 32-bit word => a single LDR/STR, atomic on Cortex-M4. The consumer
 *   never disables interrupts and never takes a lock.
 *
 *   The DMA cannot be throttled, so "buffer full" cannot be prevented, only
 *   detected. uart_rx_read() copies optimistically and then validates against
 *   the live DMA position (seqlock style); if the DMA lapped the reader during
 *   or before the copy the data is discarded and an overrun is counted.
 *
 * NOTE: rx_buf must be in DMA-accessible SRAM (NOT CCM RAM on F405/F407/F429).
 *       Cortex-M4 on STM32F4 has no data cache, so no cache maintenance needed.
 */

#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include "stm32f4xx.h"

/* ------------------------------------------------------------------------- */
/* Configuration                                                             */
/* ------------------------------------------------------------------------- */

#define RX_BUF_SIZE        256u                 /* must be a power of two     */
#define RX_BUF_MASK        (RX_BUF_SIZE - 1u)

/* Bytes of safety margin when validating a copy against the live DMA
 * position: covers a byte that has been written to SRAM but whose NDTR
 * decrement we have not observed yet. Consequence: the ring holds at most
 * RX_BUF_SIZE - RX_GUARD = 255 unread bytes before an overrun is declared. */
#define RX_GUARD           1u
#define RX_CAPACITY        (RX_BUF_SIZE - RX_GUARD)

#define RX_UART            USART2
#define RX_UART_IRQn       USART2_IRQn
#define RX_DMA             DMA1
#define RX_DMA_STREAM      DMA1_Stream5
#define RX_DMA_IRQn        DMA1_Stream5_IRQn
#define RX_DMA_CHSEL       (4u << DMA_SxCR_CHSEL_Pos)   /* channel 4          */

/* Stream 5 lives in the HIGH flag registers (HISR/HIFCR). */
#define RX_DMA_ISR         (RX_DMA->HISR)
#define RX_DMA_IFCR        (RX_DMA->HIFCR)
#define RX_DMA_FLAG_TC     DMA_HISR_TCIF5
#define RX_DMA_FLAG_HT     DMA_HISR_HTIF5
#define RX_DMA_FLAG_TE     DMA_HISR_TEIF5
#define RX_DMA_FLAG_DME    DMA_HISR_DMEIF5
#define RX_DMA_FLAG_FE     DMA_HISR_FEIF5
#define RX_DMA_FLAGS_ALL   (RX_DMA_FLAG_TC | RX_DMA_FLAG_HT | RX_DMA_FLAG_TE | \
                            RX_DMA_FLAG_DME | RX_DMA_FLAG_FE)
/* HIFCR clear bits are at the same positions as the HISR status bits. */

/* Both IRQs share one priority so they never pre-empt each other.
 * (The update routine is additionally made atomic, so this is belt and
 * braces.) */
#define RX_IRQ_PRIORITY    5u

#if (RX_BUF_SIZE & RX_BUF_MASK) != 0u
#error "RX_BUF_SIZE must be a power of two"
#endif
#if RX_BUF_SIZE > 65535u
#error "RX_BUF_SIZE must fit in DMA NDTR (16 bits)"
#endif

/* ------------------------------------------------------------------------- */
/* State                                                                     */
/* ------------------------------------------------------------------------- */

/* DMA target. Written by hardware only. */
static uint8_t rx_buf[RX_BUF_SIZE] __attribute__((aligned(4)));

/* Free-running count of bytes written by the DMA, as last observed by an ISR.
 * Invariant: (rx_head & RX_BUF_MASK) == DMA write index at the time of the
 * last update. Written only in ISR context; read by the consumer. */
static volatile uint32_t rx_head;

/* Free-running count of bytes consumed. Consumer-only (never touched by ISRs). */
static uint32_t rx_tail;

/* Statistics. Written by one context each, read by the other. */
static volatile uint32_t rx_overrun_count;  /* consumer-written */
static volatile uint32_t rx_line_err_count; /* ISR-written      */
static volatile uint32_t rx_dma_err_count;  /* ISR-written      */

/* ------------------------------------------------------------------------- */
/* DMA write position                                                        */
/* ------------------------------------------------------------------------- */

/* Index (0..RX_BUF_SIZE-1) of the slot the DMA will write NEXT.
 * NDTR counts DOWN from RX_BUF_SIZE to 1 and is auto-reloaded in circular
 * mode; the "& MASK" folds the transient/ reload value NDTR == RX_BUF_SIZE
 * (and a defensive NDTR == 0) onto index 0. */
static inline uint32_t dma_write_index(void)
{
    return (RX_BUF_SIZE - (uint32_t)RX_DMA_STREAM->NDTR) & RX_BUF_MASK;
}

/* Called from the DMA ISR (HT, TC) and the USART ISR (IDLE).
 * Advances rx_head by however many bytes the DMA wrote since the last call.
 * Which interrupt fired is irrelevant: the position always comes from NDTR. */
static void rx_update_from_isr(void)
{
    uint32_t primask = __get_PRIMASK();
    __disable_irq();                      /* a few cycles; ISR context only   */

    uint32_t head  = rx_head;
    uint32_t pos   = dma_write_index();
    uint32_t delta = (pos - head) & RX_BUF_MASK;   /* modular distance        */
    rx_head = head + delta;               /* single aligned STR = publication */

    __set_PRIMASK(primask);
}

/* Consumer-side estimate of the LIVE number of bytes written by the DMA
 * (more recent than rx_head). Lock-free.
 *
 * ORDER MATTERS: rx_head must be read BEFORE NDTR. If an ISR runs between
 * the two reads, rx_head is merely stale (<= true count) and the modular
 * delta from it to the newer NDTR is still correct. Reading NDTR first could
 * yield a head that is ahead of the NDTR snapshot, and the modular delta
 * would then be wrong by RX_BUF_SIZE. Both objects are volatile, so the
 * compiler preserves this order; Cortex-M4 does not reorder these loads. */
static uint32_t rx_live_count(void)
{
    uint32_t head = rx_head;
    uint32_t pos  = dma_write_index();
    return head + ((pos - head) & RX_BUF_MASK);
}

/* ------------------------------------------------------------------------- */
/* Initialisation                                                            */
/* ------------------------------------------------------------------------- */

void uart_rx_init(uint32_t pclk1_hz, uint32_t baud)
{
    /* Clocks */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN | RCC_AHB1ENR_DMA1EN;
    RCC->APB1ENR |= RCC_APB1ENR_USART2EN;
    (void)RCC->APB1ENR;                    /* ensure clock is up before use   */

    /* PA3 = USART2_RX: alternate function 7, pull-up (idle line is high) */
    GPIOA->MODER   = (GPIOA->MODER   & ~(3u << (3u * 2u))) | (2u << (3u * 2u));
    GPIOA->PUPDR   = (GPIOA->PUPDR   & ~(3u << (3u * 2u))) | (1u << (3u * 2u));
    GPIOA->OSPEEDR = (GPIOA->OSPEEDR & ~(3u << (3u * 2u))) | (2u << (3u * 2u));
    GPIOA->AFR[0]  = (GPIOA->AFR[0]  & ~(0xFu << (3u * 4u))) | (7u << (3u * 4u));

    /* Make sure everything is stopped */
    NVIC_DisableIRQ(RX_UART_IRQn);
    NVIC_DisableIRQ(RX_DMA_IRQn);
    RX_UART->CR1 = 0;
    RX_UART->CR3 = 0;
    RX_DMA_STREAM->CR &= ~DMA_SxCR_EN;
    while (RX_DMA_STREAM->CR & DMA_SxCR_EN) { /* wait for stream to stop */ }
    RX_DMA_IFCR = RX_DMA_FLAGS_ALL;

    /* Software state */
    rx_head = 0;
    rx_tail = 0;
    rx_overrun_count = 0;
    rx_line_err_count = 0;
    rx_dma_err_count = 0;

    /* DMA: peripheral -> memory, byte/byte, memory increment, circular,
     * direct mode (no FIFO), HT + TC + error interrupts. */
    RX_DMA_STREAM->PAR  = (uint32_t)&RX_UART->DR;
    RX_DMA_STREAM->M0AR = (uint32_t)rx_buf;
    RX_DMA_STREAM->NDTR = RX_BUF_SIZE;
    RX_DMA_STREAM->FCR  = 0;               /* direct mode                     */
    RX_DMA_STREAM->CR   = RX_DMA_CHSEL
                        | DMA_SxCR_PL_1          /* priority high             */
                        | DMA_SxCR_MINC
                        | DMA_SxCR_CIRC
                        /* DIR = 00 periph->mem, PSIZE = MSIZE = 00 (byte) */
                        | DMA_SxCR_HTIE
                        | DMA_SxCR_TCIE
                        | DMA_SxCR_TEIE
                        | DMA_SxCR_DMEIE;
    RX_DMA_STREAM->CR  |= DMA_SxCR_EN;

    /* USART: 8N1, oversampling by 16 */
    RX_UART->BRR = (pclk1_hz + baud / 2u) / baud;
    RX_UART->CR3 = USART_CR3_DMAR | USART_CR3_EIE;      /* DMA RX + error IRQ */
    RX_UART->CR1 = USART_CR1_RE | USART_CR1_IDLEIE;
    (void)RX_UART->SR;                     /* clear any stale IDLE/err flags  */
    (void)RX_UART->DR;

    NVIC_SetPriority(RX_DMA_IRQn,  RX_IRQ_PRIORITY);
    NVIC_SetPriority(RX_UART_IRQn, RX_IRQ_PRIORITY);
    NVIC_ClearPendingIRQ(RX_DMA_IRQn);
    NVIC_ClearPendingIRQ(RX_UART_IRQn);
    NVIC_EnableIRQ(RX_DMA_IRQn);
    NVIC_EnableIRQ(RX_UART_IRQn);

    RX_UART->CR1 |= USART_CR1_UE;          /* go                              */
}

/* ------------------------------------------------------------------------- */
/* Interrupt handlers                                                        */
/* ------------------------------------------------------------------------- */

void DMA1_Stream5_IRQHandler(void)
{
    uint32_t isr = RX_DMA_ISR & RX_DMA_FLAGS_ALL;

    /* Clear BEFORE sampling NDTR: if another HT/TC happens after our NDTR
     * read, its flag is set again and the IRQ re-enters, so nothing is lost. */
    RX_DMA_IFCR = isr;

    if (isr & RX_DMA_FLAG_TE) {
        /* Transfer error: hardware has disabled the stream. Restart it at
         * index 0 and report the event to the consumer as an overrun by
         * pushing rx_head more than one buffer ahead of any possible tail,
         * keeping the invariant (rx_head & MASK) == DMA index (0). */
        rx_dma_err_count++;
        uint32_t primask = __get_PRIMASK();
        __disable_irq();
        while (RX_DMA_STREAM->CR & DMA_SxCR_EN) { }
        RX_DMA_IFCR = RX_DMA_FLAGS_ALL;
        RX_DMA_STREAM->NDTR = RX_BUF_SIZE;
        rx_head = ((rx_head + 1u + RX_BUF_MASK) & ~RX_BUF_MASK) + RX_BUF_SIZE;
        RX_DMA_STREAM->CR |= DMA_SxCR_EN;
        __set_PRIMASK(primask);
        return;
    }
    if (isr & RX_DMA_FLAG_DME) {
        rx_dma_err_count++;                /* direct-mode error: non-fatal    */
    }

    if (isr & (RX_DMA_FLAG_HT | RX_DMA_FLAG_TC)) {
        rx_update_from_isr();
    }
}

void USART2_IRQHandler(void)
{
    uint32_t sr = RX_UART->SR;

    if (sr & (USART_SR_IDLE | USART_SR_ORE | USART_SR_NE | USART_SR_FE)) {
        /* Clear sequence = read SR (done) then read DR.
         * If RXNE is set the DMA has not fetched the byte yet; let the DMA's
         * own DR read complete the sequence instead of stealing the byte. */
        if (!(sr & USART_SR_RXNE)) {
            (void)RX_UART->DR;
        }
        if (sr & (USART_SR_ORE | USART_SR_NE | USART_SR_FE)) {
            rx_line_err_count++;
        }
    }

    if (sr & USART_SR_IDLE) {
        /* Line went idle: a burst ended. Publish the partial chunk that is
         * not yet covered by an HT/TC event. */
        rx_update_from_isr();
    }
}

/* ------------------------------------------------------------------------- */
/* Consumer API (main loop only)                                             */
/* ------------------------------------------------------------------------- */

/* If the producer is more than a full buffer ahead, unread data has been
 * overwritten: drop it and resynchronise. Returns current head. */
static uint32_t consumer_sync(void)
{
    uint32_t head = rx_head;
    if ((uint32_t)(head - rx_tail) > RX_CAPACITY) {
        rx_overrun_count++;
        rx_tail = head;
    }
    return head;
}

size_t uart_rx_available(void)
{
    uint32_t head = consumer_sync();
    return (size_t)(head - rx_tail);       /* 0 .. RX_CAPACITY                */
}

size_t uart_rx_read(uint8_t *dst, size_t max)
{
    if (dst == NULL || max == 0u) {
        return 0u;
    }

    uint32_t head  = consumer_sync();
    uint32_t tail  = rx_tail;              /* read after possible resync      */
    uint32_t avail = head - tail;
    if (avail == 0u) {
        return 0u;
    }

    uint32_t n     = (avail < max) ? avail : (uint32_t)max;
    uint32_t idx   = tail & RX_BUF_MASK;
    uint32_t first = RX_BUF_SIZE - idx;    /* contiguous bytes up to the end  */
    if (first > n) {
        first = n;
    }

    /* Wraparound: at most two contiguous copies. */
    memcpy(dst, &rx_buf[idx], first);
    if (n > first) {
        memcpy(dst + first, &rx_buf[0], n - first);
    }

    /* Make sure the copies are complete before sampling the DMA position. */
    __DMB();

    /* Validate: byte with absolute index k is overwritten once the DMA has
     * written k + RX_BUF_SIZE. Our oldest copied byte is `tail`. */
    uint32_t live = rx_live_count();
    if ((uint32_t)(live - tail) > RX_CAPACITY) {
        rx_overrun_count++;
        rx_tail = rx_head;                 /* drop everything stale           */
        return 0u;
    }

    rx_tail = tail + n;                    /* commit (consumer-private)       */
    return (size_t)n;
}

uint32_t uart_rx_overruns(void)    { return rx_overrun_count; }
uint32_t uart_rx_line_errors(void) { return rx_line_err_count + rx_dma_err_count; }

/* ------------------------------------------------------------------------- */
/* Example usage                                                             */
/* ------------------------------------------------------------------------- */
#ifdef UART_RX_EXAMPLE
extern void process(const uint8_t *p, size_t n);

int main(void)
{
    SystemInit();
    uart_rx_init(SystemCoreClock / 2u /* APB1 = HCLK/2, adjust to your tree */,
                 115200u);
    uint8_t chunk[64];
    for (;;) {
        size_t n = uart_rx_read(chunk, sizeof chunk);
        if (n) {
            process(chunk, n);
        } else {
            __WFI();                       /* IDLE/HT/TC IRQ wakes us         */
        }
    }
}
#endif
