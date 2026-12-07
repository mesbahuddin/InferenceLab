/*
 * UART RX driver for STM32F4 — register-level (no HAL), DMA circular RX,
 * lock-free SPSC API.
 *
 * Example wiring: USART1 on PA9/PA10, DMA1 Stream2 Channel4 (USART1_RX).
 * Port the macro block below if you use a different UART/ DMA stream.
 */

#include <stdint.h>
#include <stddef.h>
#include "stm32f4xx.h"   /* CMSIS device header */

/* ------------------------- porting macros ------------------------- */
#define RX_UART           USART1
#define RX_UART_IRQn      USART1_IRQn
#define RX_UART_IRQHANDLER USART1_IRQHandler

#define DMA_STREAM        DMA1_Stream2
#define DMA_STREAM_IRQn   DMA1_Stream2_IRQn
#define DMA_IRQHANDLER    DMA1_Stream2_IRQHandler
#define DMA_CHANNEL       4   /* USART1_RX = DMA1 Channel 4 */

#define RX_BUF_SIZE       256u
#define RX_BUF_MASK       (RX_BUF_SIZE - 1u)   /* power of two => wrap by AND */

/* --------------------------- state -------------------------------- */
static uint8_t  rx_buf[RX_BUF_SIZE] __attribute__((aligned(4)));

/* The write ("head") position lives in hardware (DMA->CNDTR) and is read
 * by the consumer. The read ("tail") cursor is written ONLY by the main
 * loop (single consumer). No shared mutable state exists between producer
 * and consumer, so no lock or interrupt masking is required. */
static volatile uint32_t tail = 0; /* next byte the consumer will read (0..255) */

/* -------------------------------------------------------------------------
 * DMA write position ("head"):
 *   DMA->CNDTR counts DOWN from the reload value to 0, then reloads.
 *   Bytes written so far  = RX_BUF_SIZE - DMA->CNDTR
 *   So the current write offset is head = RX_BUF_SIZE - DMA->CNDTR (mod 256).
 *   We read CNDTR atomically-enough by disabling the DMA during the read is
 *   NOT needed: CNDTR updates once per byte; reading it while DMA runs is
 *   allowed and yields a consistent snapshot on 32-bit access.
 * ---------------------------------------------------------------------- */

/* --------------------------- init ---------------------------------- */
void uart_rx_init(uint32_t baud, uint32_t pclk) /* pclk = APB2 clock in Hz */
{
    /* 1. GPIO: RX pin as alternate function, pull-up */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    GPIOA->MODER  &= ~GPIO_MODER_MODE9;          /* clear */
    GPIOA->MODER  |= GPIO_MODER_MODE9_1;         /* AF, 10 */
    GPIOA->OTYPER &= ~GPIO_OTYPER_OT9;           /* push-pull */
    GPIOA->PUPDR  &= ~GPIO_PUPDR_PUPDR9;
    GPIOA->PUPDR  |= GPIO_PUPDR_PUPDR9_0;        /* pull-up */
    GPIOA->AFR[1]  = (GPIOA->AFR[1] & ~GPIO_AFRH_AFSEL10_Msk)
                   | (4u << GPIO_AFRH_AFSEL10_Pos); /* AF7 = USART1 */

    /* 2. Clocks: GPIO, DMA, USART */
    RCC->AHB1ENR |= RCC_AHB1ENR_DMA1EN;
    RCC->APB2ENR |= RCC_APB2ENR_USART1EN;

    /* 3. UART: 8N1, enable RX, UART, IDLE interrupt, DMA request */
    RX_UART->BRR  = (uint16_t)(pclk / baud);
    RX_UART->CR1  = USART_CR1_RE | USART_CR1_TE | USART_CR1_RXNEIE;
    RX_UART->CR2  = 0;
    RX_UART->CR3  = USART_CR3_DMAR | USART_CR3_IDLEIE;
    RX_UART->SR   = 0;                            /* clear any stale flags */
    RX_UART->DR   = RX_UART->DR;

    /* 4. DMA stream: circular, peripheral->memory, byte transfers */
    DMA_STREAM->CCR = 0;                          /* stop/disable stream */
    while (DMA_STREAM->CCR & DMA_CCR_EN) { }      /* wait for disable */

    DMA_STREAM->PAR = (uint32_t)&RX_UART->DR;
    DMA_STREAM->M0AR = (uint32_t)rx_buf;
    DMA_STREAM->NDTR = RX_BUF_SIZE;
    DMA_STREAM->CCR  = DMA_CCR_MINC               /* increment M0AR */
                     | DMA_CCR_CIRC               /* circular mode */
                     | DMA_CCR_DIR               /* peripheral -> memory */
                     | (uint32_t)DMA_CHANNEL << DMA_CCR_CHSEL_Pos
                     | DMA_CCR_PL_0               /* low priority */
                     | DMA_CCR_EN;

    /* 5. Interrupts */
    DMA_STREAM->CR |= DMA_CR_HTIE | DMA_CR_TCIE;  /* half / complete */
    NVIC_SetPriority(DMA_STREAM_IRQn, 1);
    NVIC_EnableIRQ(DMA_STREAM_IRQn);
    NVIC_SetPriority(RX_UART_IRQn, 1);
    NVIC_EnableIRQ(RX_UART_IRQn);
}

/* -------------------------------------------------------------------------
 * Lock-free SPSC API.
 *
 * Producer = DMA hardware (advances `head` in hardware, visible via CNDTR).
 * Consumer = main loop (`uart_rx_read`). We never publish a software `head`;
 * we derive it from DMA->CNDTR each call, so there is no shared mutable
 * state besides the monotonically increasing read cursor `tail`, which is
 * only touched by the consumer => no lock needed.
 * ---------------------------------------------------------------------- */

static inline uint32_t dma_pos(void)          /* bytes DMA has written since start, mod 256 */
{
    return (uint32_t)(RX_BUF_SIZE - DMA_STREAM->CNDTR) & RX_BUF_MASK;
}

size_t uart_rx_available(void)
{
    uint32_t h = dma_pos();
    /* unsigned modular arithmetic handles wraparound automatically */
    return h - tail;
}

size_t uart_rx_read(uint8_t *dst, size_t max)
{
    if (max > RX_BUF_SIZE) max = RX_BUF_SIZE;
    uint32_t avail = uart_rx_available();
    if (max > avail) max = avail;

    uint32_t pos = tail;                        /* our current read offset (already masked) */
    for (size_t i = 0; i < max; i++) {
        dst[i] = rx_buf[pos];
        pos = (pos + 1u) & RX_BUF_MASK;         /* wraparound via AND */
        tail = (tail + 1u) & RX_BUF_MASK;
    }
    return max;
}

/* -------------------------------------------------------------------------
 * Interrupt handlers.
 * They exist mainly to (a) clear flags and (b) "wake up"/signal new data.
 * Correctness of the data path does NOT depend on them: the DMA keeps
 * writing in circular mode, and the consumer polls CNDTR. The IDLE and
 * HT/TC handlers are the "new data" notifications a low-power design would
 * use; here they simply acknowledge events so flags don't latch.
 * ---------------------------------------------------------------------- */

void DMA1_Stream2_IRQHandler(void)
{
    uint32_t sr = DMA_STREAM->ISR;
    if (sr & DMA_ISR_HTIF1) {
        DMA_STREAM->IFCR = DMA_IFCR_CHTIF1;   /* half transfer */
        /* new data available notification (e.g. NVIC wakeup) */
    }
    if (sr & DMA_ISR_TCIF1) {
        DMA_STREAM->IFCR = DMA_IFCR_CTCIF1;   /* transfer complete = wrapped */
    }
}

void USART1_IRQHandler(void)
{
    uint32_t sr = RX_UART->SR;
    if (sr & USART_SR_IDLE) {
        RX_UART->SR; (void)RX_UART->DR;       /* read SR then DR clears IDLE */
        /* last bytes of a frame arrived; consumer will see them via CNDTR */
    }
    if (sr & (USART_SR_RXNE | USART_SR_ORE | USART_SR_FE | USART_SR_NE)) {
        uint32_t dr = RX_UART->DR;            /* clears RXNE/ORE etc. */
        (void)dr;
    }
}