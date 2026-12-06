/*
 * STM32F4 UART DMA circular RX driver (register-level, no HAL)
 *
 * - USART1_RX driven by DMA2 Stream2 Channel4 in circular mode into a
 *   256-byte buffer.
 * - New data detected via:
 *     * DMA half-transfer (HT) interrupt  - half of the ring has moved in
 *     * DMA transfer-complete (TC) interrupt - ring is full / wrapped
 *     * UART IDLE-line interrupt - end of a received packet (gap on line)
 * - Lock-free single-producer / single-consumer API:
 *       size_t uart_rx_available(void);
 *       size_t uart_rx_read(uint8_t *dst, size_t max);
 *
 * Roles:
 *   Producer: the DMA hardware (and UART) writing into rx_buf. The DMA
 *             never stops; CNDTR counts down and reloads on wrap.
 *   Consumer: uart_rx_read(), called from the main loop. Only the consumer
 *             ever touches the read cursor rd_pos.
 *
 * No locks are needed because each variable has exactly one writer:
 *   - write position: derived from DMA->CNDTR (written only by hardware)
 *   - read position : written only by the consumer, never by an ISR
 */

#include <stdint.h>
#include <stddef.h>
#include "stm32f4xx.h"          /* CMSIS device header for STM32F4 */

/* ---------------- Configuration ---------------------------------------- */

#define RXBUF_SIZE    256u                 /* power of two -> cheap masking */
#define RXBUF_MASK    (RXBUF_SIZE - 1u)

/* Example wiring: USART1_RX on PA10, DMA2 Stream2 Channel4.
 * Adapt these to your actual UART / DMA stream / channel. */
#define RX_UART               USART1
#define RX_UART_CLK_EN        RCC_APB2ENR_USART1EN
#define RX_UART_IRQn          USART1_IRQn
#define RX_UART_IRQHandler    USART1_IRQHandler

#define RX_DMA                DMA2
#define RX_DMA_STREAM         2
#define RX_DMA_CHANNEL        4            /* Channel 4 = USART1_RX */
#define RX_DMA_IRQn           DMA2_Stream2_IRQn
#define RX_DMA_IRQHandler     DMA2_Stream2_IRQHandler

/* ---------------- Driver state ------------------------------------------ */

static uint8_t rx_buf[RXBUF_SIZE] __attribute__((aligned(4)));

/* Virtual (absolute, never wrapped) read cursor. Only the consumer writes
 * it. The real buffer index is rd_pos & RXBUF_MASK. Using a monotonically
 * increasing 32-bit cursor makes "available" a simple unsigned subtraction. */
static volatile uint32_t rd_pos = 0;

/* Optional diagnostics written by ISRs. */
volatile uint32_t uart_rx_idle_events = 0;
volatile uint32_t uart_rx_overflow    = 0;   /* consumer lagged a full lap */

/* ---------------- DMA write-position helpers ----------------------------- */

/* The DMA writes into rx_buf sequentially; its current offset inside the
 * buffer is (RXBUF_SIZE - CNDTR), because CNDTR counts down the remaining
 * bytes and is reloaded to RXBUF_SIZE by the DMA on every circular wrap.
 * This makes CNDTR the single source of truth for the write position:
 * there is no shadow variable that could race with hardware. */
static inline uint32_t dma_wr_pos(void)
{
    return RXBUF_SIZE - RX_DMA->CRXR[RX_DMA_STREAM].NDTR;
}

/* ---------------- Interrupt handlers -------------------------------------- */

/* DMA stream IRQ: fires on Half Transfer, Transfer Complete, and errors.
 * In this polling-consumer design we only clear the flags; data has already
 * landed in rx_buf, and uart_rx_available() will see it. This is the hook
 * for a design that pushes data to a queue/task on HT/TC instead. */
void RX_DMA_IRQHandler(void)
{
    /* CIFCR channel 4 flag bits (CMSIS naming). */
    const uint32_t ctif  = DMA_CIFCR_CTCIF4;  /* TC clear */
    const uint32_t chtif = DMA_CIFCR_CHTIF4;  /* HT clear */
    const uint32_t cfeif = DMA_CIFCR_CTEIF4;  /* TE clear */

    uint32_t cr = RX_DMA->CCR[RX_DMA_STREAM];

    if (cr & DMA_CCR_HTIE) RX_DMA->CIFCR[RX_DMA_STREAM] = chtif;
    if (cr & DMA_CCR_TCIE) RX_DMA->CIFCR[RX_DMA_STREAM] = ctif;
    /* Errors (TEIF): clear; the DMA stops in error mode, re-enable here if
     * desired. UART errors (ORE/FE/NE) are handled on the UART side. */

    /* Nothing else to do: the consumer polls uart_rx_available(). */
}

/* UART IRQ: IDLE-line interrupt marks the end of a packet (bus idle for one
 * character time after the last byte). Data is already in the DMA buffer,
 * so here you would typically just notify the application / set a flag /
 * wake a task. */
void RX_UART_IRQHandler(void)
{
    uint32_t sr = RX_UART->SR;

    if (sr & USART_SR_IDLE) {
        RX_UART->ICR = USART_ICR_IDLECF;    /* write-1-to-clear */
        uart_rx_idle_events++;
    }

    /* Overrun / framing / noise errors: read DR to clear (also drains any
     * stray byte). Kept minimal here. */
    if (sr & (USART_SR_ORE | USART_SR_FE | USART_SR_NE)) {
        (void)RX_UART->DR;
    }
}

/* ---------------- Initialization ------------------------------------------ */

/* pclk1 for BRR: caller must have set up RCC clocks; here we assume the
 * classic 168 MHz SYSCLK / PCLK2 = APB2 = 84 MHz... adjust BRR accordingly.
 * The function takes pclk (Hz of the UART's clock domain) and baud. */
void uart_rx_init(uint32_t pclk, uint32_t baud)
{
    /* 1. Enable clocks: GPIOA, DMA2, USART1. */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN | RCC_AHB1ENR_DMA2EN;
    RCC->APB2ENR |= RX_UART_CLK_EN;

    /* 2. PA10 = USART1_RX: alternate function, mode AF7. */
    GPIOA->MODER &= ~(3u << (2u * 10));
    GPIOA->MODER |=  (2u << (2u * 10));            /* 0b10 = alternate */
    GPIOA->AFR[1] &= ~(0xFu << (4u * (10u - 8u)));
    GPIOA->AFR[1] |=  (7u << (4u * (10u - 8u)));   /* AF7 = USART1 */

    /* 3. UART: 8 data bits, no parity, 1 stop bit, TX+RX+UE enable. */
    RX_UART->CR1 = USART_CR1_RE | USART_CR1_TE | USART_CR1_UE;
    RX_UART->CR2 = 0;                              /* 1 stop bit */
    RX_UART->CR3 = 0;
    /* BRR = pclk / baud with oversampling 16 (mantissaissa<<4 | fraction):
     * div = pclk/baud; BRR = div for the common (approx) case, or exactly:
     * BRR = (2*pclk + 8*baud) / (16*baud) style rounding. Simple integer
     * value is fine for typical baud rates with small error. */
    RX_UART->BRR = pclk / baud;

    /* 4. DMA stream: circular, peripheral->memory, byte transactions. */
    RX_DMA->LIFCR = 0xFFFFFFFFu;                   /* clear any stale flags */
    RX_DMA->CCR[RX_DMA_STREAM] = 0;                /* stream must be off */

    RX_DMA->PAR[RX_DMA_STREAM] = (uint32_t)&RX_UART->DR;
    RX_DMA->M0AR[RX_DMA_STREAM] = (uint32_t)rx_buf;
    RX_DMA->NDTR[RX_DMA_STREAM] = RXBUF_SIZE;
    RX_DMA->CCR[RX_DMA_STREAM] =
        DMA_CCR_EN        |   /* enable stream */
        DMA_CCR_MINC      |   /* memory address increments */
        DMA_CCR_CIRC      |   /* CIRCULAR MODE: DMA never stops, wraps */
        DMA_CCR_DIR       |   /* peripheral -> memory */
        DMA_CCR_HTIE      |   /* half-transfer interrupt enable */
        DMA_CCR_TCIE      |   /* transfer-complete interrupt enable */
        ((uint32_t)RX_DMA_CHANNEL << 25);

    /* 5. Interrupts: DMA stream (HT/TC) and UART (IDLE). */
    NVIC_SetPriority(RX_DMA_IRQn, 1);
    NVIC_EnableIRQ(RX_DMA_IRQn);
    NVIC_SetPriority(RX_UART_IRQn, 2);
    NVIC_EnableIRQ(RX_UART_IRQn);

    /* 6. UART: enable IDLE interrupt and DMA RX requests. */
    RX_UART->CR1 |= USART_CR1_IDLEIE;              /* IDLE-line interrupt */
    RX_UART->CR3 |= USART_CR3_DMAR;                /* DMA requests on RX  */
}

/* ---------------- Lock-free SPSC API -------------------------------------- */

/*
 * available = wr - rd, unsigned 32-bit subtraction (wrap-safe).
 * wr comes from hardware (CNDTR), rd only from the consumer.
 * If the consumer lags by a full buffer the difference under-wraps to a
 * huge value; we detect that, count an overflow, and resynchronize the
 * cursor to the oldest byte still in the ring.
 */
size_t uart_rx_available(void)
{
    uint32_t wr = dma_wr_pos();          /* snapshot: DMA write offset 0..255 */
    uint32_t rd = rd_pos;                /* our cursor (virtual, unbounded) */

    size_t avail = (size_t)(wr - rd);

    if (avail > RXBUF_SIZE) {
        /* Consumer fell a full lap behind: oldest bytes were overwritten.
         * Resync: pretend we have consumed everything up to just before the
         * current write position, then keep the (now empty) ring clean. */
        uart_rx_overflow++;
        rd_pos = wr;                     /* discard everything (option A) */
        avail = 0;
        /* Option B (keep the last full lap minus one byte, so the "empty"
         * state wr==rd stays unambiguous):
         *   rd_pos = wr - 1; avail = 0;  -- not used here for simplicity.
         */
    }
    return avail;
}

size_t uart_rx_read(uint8_t *dst, size_t max)
{
    size_t avail = uart_rx_available();
    if (max > avail) max = avail;
    if (max == 0) return 0;

    /* Snapshot the write position: because the DMA only appends *after* the
     * bytes we are about to copy (it is ahead of rd by definition), the
     * snapshot cannot shrink underneath us mid-loop. */
    uint32_t wr = dma_wr_pos();

    uint32_t idx = rd_pos & RXBUF_MASK;  /* physical index in rx_buf */
    size_t   i   = 0;

    while (i < max) {
        /* Copy up to the physical end of the buffer; the index masks back
         * to 0 on the next iteration -- that is the wraparound. */
        size_t chunk = RXBUF_SIZE - idx;
        if (chunk > max - i) chunk = max - i;

        for (size_t j = 0; j < chunk; j++)
            dst[i + j] = rx_buf[idx + j];

        i   += chunk;
        idx  = (idx + chunk) & RXBUF_MASK;
    }

    /* Order the buffer copies before publishing the new cursor, then store
     * it. On Cortex-M4 plain stores are atomic and this runs single-threaded
     * with respect to rd_pos, so this is safe without any lock. The DMB is
     * defensive ordering insurance. */
    __ASM volatile("dmb" ::: "memory");
    rd_pos += (uint32_t)max;
    return max;
}