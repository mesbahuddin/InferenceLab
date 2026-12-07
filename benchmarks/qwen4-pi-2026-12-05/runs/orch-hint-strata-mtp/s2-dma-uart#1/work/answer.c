/* ============================================================================
 * answer.c - STM32F4 UART receive driver (USART2, DMA1 Stream5 Ch4, circular)
 *
 * Register-level CMSIS (no HAL). USART2 RX on PA3 (AF7), 115200 8N1,
 * DMA1 Stream5 Channel4 in circular mode into a 256-byte ring buffer.
 *
 * Lock-free single-producer / single-consumer design:
 *   - Producer : the DMA engine (writes rx_buf, advances NDTR downwards)
 *   - Consumer : the main loop via uart_rx_read()
 *
 * Bit positions / register names follow ST's official CMSIS device header
 * for STM32F4 (verified against cmsis_device_f4 / RM0383):
 *   DMA_SxCR:  EN=bit0, HTIE=bit3, TCIE=bit4, DIR=bits7:6 (00=periph->mem),
 *              CIRC=bit8, MINC=bit10, PSIZE=bits12:11, MSIZE=bits14:13,
 *              CHSEL=bits27:25
 *   DMA HISR/HIFCR stream 5:  HTIF5/TCIF5 = bits 10/11
 *   USART SR: IDLE bit4, ORE bit3, NE bit2, FE bit1, PE bit0
 * ============================================================================
 */

#include "stm32f4xx.h"
#include <stddef.h>
#include <stdint.h>

/* ---------------------------------------------------------------------------
 * Configuration
 * ------------------------------------------------------------------------ */

/* APB1 (USART2) input clock in Hz. Override at compile time, e.g.:
 *   -DUART_RX_APB1_CLOCK_HZ=36000000UL  */
#ifndef UART_RX_APB1_CLOCK_HZ
#define UART_RX_APB1_CLOCK_HZ 42000000UL
#endif

#define UART_RX_BAUD          115200UL

/* Ring buffer size; MUST be a power of two so wraparound is a mask. */
#define RXBUF_SIZE            256U
#define RXBUF_MASK            (RXBUF_SIZE - 1U)

/* Fallbacks in case the device header predates the *_Msk style macros. */
#ifndef DMA_SxCR_CHSEL_Msk
#define DMA_SxCR_CHSEL_Msk    (0x7UL << 25)
#endif

/* ---------------------------------------------------------------------------
 * Driver state
 * ------------------------------------------------------------------------ */

/* DMA write region. The "head" (next write position) is never stored: it is
 * derived from the DMA's own NDTR counter (head = SIZE - NDTR), which is the
 * single source of truth and therefore cannot get out of sync. */
static uint8_t rx_buf[RXBUF_SIZE];

/* Consumer index. Only uart_rx_read() writes it; reads happen in the same
 * function only, so a plain volatile uint32_t is enough (single word,
 * atomically read/written on Cortex-M4; no torn access possible). */
static volatile uint32_t rx_tail;

/* Diagnostics */
static volatile uint32_t rx_idle_events;   /* IDLE-line interrupts seen     */
static volatile uint32_t rx_error_events; /* framing/noise/parity/ORE seen */

/* ---------------------------------------------------------------------------
 * Public API
 * ------------------------------------------------------------------------ */

/* Enable clocks, configure PA3 as AF7 (USART2_RX), USART2 115200 8N1 with
 * DMA receiver + IDLE interrupt, and DMA1 Stream5 Ch4 circular. */
void uart_rx_init(void)
{
    /* 1. Clocks: GPIOA + DMA1 on AHB1, USART2 on APB1 */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN | RCC_AHB1ENR_DMA1EN;
    RCC->APB1ENR |= RCC_APB1ENR_USART2EN;

    /* 2. PA3 -> alternate function 7 (USART2_TX/RX pin; here RX is used)
     *    MODER : 2 bits per pin, PA3 = bits[7:6] = 0b10 (AF)
     *    AFR[0]: covers pins 0..7, 4 bits per pin; pin3 = bits[15:12]
     *            = 0b0111 (AF7) */
    GPIOA->MODER  = (GPIOA->MODER & ~(0x3UL << (2U * 3U))) | (0x2UL << (2U * 3U));
    GPIOA->AFR[0] = (GPIOA->AFR[0] & ~(0xFUL << (4U * 3U))) | (0x7UL << (4U * 3U));

    /* 3. USART2: 115200 baud, 8N1 (M=0, no parity), RX only.
     *    With OVER8=0: BRR = USARTDIV encoded as 16*mantissa + fraction,
     *    so BRR = round(f / baud). */
    USART2->BRR = (uint32_t)((UART_RX_APB1_CLOCK_HZ + UART_RX_BAUD / 2U)
                             / UART_RX_BAUD);
    /* DMAR arms DMA requests only; the receiver itself (UE/RE) stays off
     * until step 6, i.e. until the DMA stream is fully programmed and
     * enabled - so no byte can arrive before the DMA is ready. */
    USART2->CR3 = USART_CR3_DMAR;                     /* DMA requests on RX  */
    USART2->CR1 = 0U;                                /* USART off for now    */
    USART2->SR  = 0U;                                /* clear stale flags    */

    /* 4. DMA1 Stream5, Channel4, memory <- peripheral, circular.
     *    The stream must be DISABLED while programming CR/PAR/M0AR/NDTR;
     *    after a fresh reset it is, but assert it defensively. */
    DMA_Stream_TypeDef *s = DMA1_Stream5;
    s->CR = 0U;
    while (s->CR & DMA_SxCR_EN) { /* wait for any in-flight disable */ }

    /* 5. Clear any stale stream-5 status flags BEFORE enabling, so a stale
     *    TC/HT cannot cause an immediate spurious interrupt. */
    DMA1->HIFCR = DMA_HIFCR_CTCIF5 | DMA_HIFCR_CHTIF5;

    /* PAR/M0AR/NDTR are read-only / ignored while EN=1, so program them
     * now, with the stream disabled. */
    s->PAR   = (uint32_t)&USART2->DR;
    s->M0AR  = (uint32_t)rx_buf;
    s->NDTR  = RXBUF_SIZE;

    /* Build CR field-by-field (clearer than one magic constant); EN is
     * OR-ed in as the VERY LAST register write, after everything else. */
    s->CR = DMA_SxCR_TCIE
          | DMA_SxCR_HTIE
          | ((4UL << 25) & DMA_SxCR_CHSEL_Msk)   /* channel 4            */
          | 0x00UL                               /* DIR=00: periph -> mem */
          | DMA_SxCR_CIRC                        /* circular mode         */
          | (0x1UL << 11)                        /* PSIZE = 8 bits        */
          | (0x1UL << 13)                        /* MSIZE = 8 bits        */
          | DMA_SxCR_MINC                        /* memory inc, pin fixed */
          | DMA_SxCR_EN;                         /* enable: strictly last */

    /* 6. Unmask the NVIC sources - the stream is armed, so nothing is lost. */
    NVIC_ClearPendingIRQ(DMA1_Stream5_IRQn);
    NVIC_ClearPendingIRQ(USART2_IRQn);
    NVIC_EnableIRQ(DMA1_Stream5_IRQn);
    NVIC_EnableIRQ(USART2_IRQn);

    /* 7. Only now let bytes in: DMA and ISRs are ready, so enable the
     *    peripheral and receiver. */
    USART2->CR1 = USART_CR1_UE                      /* enable peripheral  */
                | USART_CR1_RE                      /* receiver enable    */
                | USART_CR1_IDLEIE;                 /* IDLE-line interrupt */
}

/* Number of bytes currently readable by the consumer (never > 255). */
size_t uart_rx_available(void)
{
    /* Snapshot NDTR first: it only counts down within one lap, so reading it
     * once gives a consistent head position relative to rx_tail. */
    uint32_t head = RXBUF_SIZE - DMA1_Stream5->NDTR;
    return (size_t)((head - rx_tail) & RXBUF_MASK);
}

/* Copy up to `max` received bytes into dst, in arrival order.
 * Returns the number of bytes copied (0 if nothing available).
 *
 * Safe from the main loop without disabling interrupts:
 *  - rx_tail is written only here (single consumer) and is a single 32-bit
 *    word, so reads/writes are atomic on Cortex-M4 (no torn values).
 *  - rx_buf bytes below `head` are immutable from the consumer's point of
 *    view: the DMA only writes at positions >= head until it wraps around.
 *  - We clamp the copy to the bytes available at snapshot time; if the DMA
 *    advances during the copy it only appends newer data we simply pick up
 *    on the next call.
 *  - Compiler/memory barriers: rx_buf is written behind the compiler's back
 *    by the DMA, so with inlining/LTO the compiler could legitimately cache
 *    or hoist rx_buf loads across the NDTR snapshot or sink them below the
 *    rx_tail publish. __DMB() right after the NDTR snapshot orders the
 *    buffer loads after the head snapshot; a second __DMB() before the
 *    rx_tail store orders the reads before the tail is published.
 *    Hardware-wise no cache maintenance is needed: Cortex-M4 has no
 *    D-cache and the DMA writes through the same AHB as the CPU loads.
 *    (On a cached core such as Cortex-M7 the buffer region would need to
 *    be non-cacheable or invalidated before reading.)
 */
size_t uart_rx_read(uint8_t *dst, size_t max)
{
    uint32_t head  = RXBUF_SIZE - DMA1_Stream5->NDTR; /* producer pos */
    uint32_t tail  = rx_tail;                         /* consumer pos */

    /* Memory barrier: keep the rx_buf loads below after the NDTR/head
     * snapshot so the compiler cannot hoist or cache buffer reads. */
    __DMB();

    size_t avail = (size_t)((head - tail) & RXBUF_MASK);

    if (avail > max) {
        avail = max;
    }

    uint32_t idx = tail & RXBUF_MASK;
    for (size_t i = 0; i < avail; i++) {
        dst[i] = rx_buf[idx];
        idx = (idx + 1U) & RXBUF_MASK;   /* wrap at 256 without a branch */
    }

    /* Order the buffer reads above before publishing the new tail. */
    __DMB();
    rx_tail = tail + (uint32_t)avail;    /* single 32-bit volatile store */
    return avail;
}

/* ---------------------------------------------------------------------------
 * Interrupt handlers
 * ------------------------------------------------------------------------ */

/* USART2: fires on IDLE line detection. With DMAR enabled the DMA keeps the
 * buffer topped up, so the IDLE ISR is mainly a "frame boundary / line went
 * quiet" notification plus error-flag housekeeping.
 *
 * IDLE clear sequence per RM0383: read SR (with IDLE set), then read DR.
 * Note: with DMAR enabled a CPU read of DR can steal a byte that DMA had not
 * yet moved; at IDLE time the DMA has normally already drained DR, and this
 * is the documented clearing sequence, so we accept it. */
void USART2_IRQHandler(void)
{
    uint32_t sr = USART2->SR;   /* first half of the clear sequence */

    if (sr & USART_SR_IDLE) {
        rx_idle_events++;
    }

    /* Error flags (ORE/NE/FE/PE) share the same SR-read + DR-read clearing
     * sequence. ORE means the receiver was overrun: a byte was lost because
     * the previous one was not removed from the shift register in time
     * (with DMA this should not normally happen; it can occur if the DMA is
     * stalled). Count and move on - the ring buffer stays consistent. */
    if (sr & (USART_SR_ORE | USART_SR_NE | USART_SR_FE | USART_SR_PE)) {
        rx_error_events++;
    }

    if (sr & (USART_SR_IDLE | USART_SR_ORE | USART_SR_NE
              | USART_SR_FE  | USART_SR_PE)) {
        volatile uint32_t dummy = USART2->DR;  /* second half of clear seq */
        (void)dummy;
    }
}

/* DMA1 Stream5: half-transfer (buffer half full) and transfer-complete
 * (buffer wrapped) interrupts. Because the driver derives the write position
 * from NDTR on demand, these ISR do not have to update any bookkeeping -
 * they exist to (a) give software a periodic "new data" tick and (b) prove
 * the stream is alive. Flags are cleared by writing 1 to the matching
 * HISR-clear bit in DMA_HIFCR (write-1-to-clear; bits 10/11 = HTIF5/TCIF5). */
void DMA1_Stream5_IRQHandler(void)
{
    uint32_t hisr  = DMA1->HISR;
    uint32_t clear = 0U;

    if (hisr & DMA_HISR_HTIF5) {
        clear |= DMA_HIFCR_CHTIF5;
    }
    if (hisr & DMA_HISR_TCIF5) {
        clear |= DMA_HIFCR_CTCIF5;
    }
    if (clear != 0U) {
        DMA1->HIFCR = clear;   /* write-1-to-clear */
    }
}