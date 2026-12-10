/*
 * answer.c - STM32F4 (Cortex-M4) USART RX driver, register-level (no HAL).
 *
 * Design:
 *   - USART streams bytes through DMA in circular mode into a 256-byte buffer.
 *   - DMA half-transfer (HT) and transfer-complete (TC) interrupts, plus the
 *     USART IDLE interrupt, detect new data and refresh the consumer-visible
 *     head position.
 *   - Lock-free single-producer / single-consumer API:
 *         size_t uart_rx_available(void);
 *         size_t uart_rx_read(uint8_t *dst, size_t max);
 *     uart_rx_read() may be called from the main loop while interrupts fire.
 *   - The DMA is halted when the usable buffer nearly fills (producer would
 *     overwrite unread data); it is restarted by uart_rx_read() once the
 *     consumer has drained enough room.
 *
 * Requires: C11 (stdatomic.h). No CMSIS/HAL dependency, but you must:
 *   1. Enable DMA and USART peripheral clocks in your reset/clock code
 *      (RCC AHB1ENR: DMAxEN; APB1ENR: USARTxEN -- check your device RM).
 *   2. Enable the USART IDLE interrupt and the DMA stream interrupt in the
 *      NVIC (see comments in uart_rx_init()).
 *   3. Wire/verify the exact DMA stream and NVIC IRQn for your device
 *      (tables below). Values are STM32F4-flavoured defaults.
 *
 * Register layout follows ST STM32F4xx reference manual (RM0090); the F4
 * DMA is stream-based (libopencm3 layout, same numbers). Please verify
 * against your specific device's datasheet.
 */

#include <stdint.h>
#include <stddef.h>
#include <stdbool.h>
#include <stdatomic.h>

/* -------------------- Configuration (edit for your board/device) ------- */

#define UART_RX_DMA_PORT        0x40020000UL   /* DMA1 base (DMA1 = 0x40020000, DMA2 = 0x40020400) */
#define UART_RX_DMA_STREAM      5U              /* DMA1 stream used for USART1_RX (check TRM table) */
#define UART_RX_USART_BASE      0x40011000UL    /* USART1 base (STM32F4) */

#define RX_BUF_SIZE            256U
#define RX_FULL_MARGIN         8U    /* stop DMA when fewer than this many bytes remain */

/* -------------------- Register access (raw MMIO) ----------------------- */

/* DMA stream registers (base + 0x10 + 24*n) */
#define DMA_STREAM(N)          (UART_RX_DMA_PORT + 0x10U + 24U * (N))
#define DMA_CR(N)              (*(volatile uint32_t *)(DMA_STREAM(N) + 0x00U))
#define DMA_NDTR(N)            (*(volatile uint32_t *)(DMA_STREAM(N) + 0x04U))
#define DMA_PAR(N)             (*(volatile uint32_t *)(DMA_STREAM(N) + 0x08U))
#define DMA_M0AR(N)            (*(volatile uint32_t *)(DMA_STREAM(N) + 0x0CU)) /* current memory addr */

#define DMA_LISR               (*(volatile uint32_t *)(UART_RX_DMA_PORT + 0x00U)) /* streams 0-3 */
#define DMA_HISR               (*(volatile uint32_t *)(UART_RX_DMA_PORT + 0x04U)) /* streams 4-7 */
#define DMA_LIFCR              (*(volatile uint32_t *)(UART_RX_DMA_PORT + 0x08U))
#define DMA_HIFCR              (*(volatile uint32_t *)(UART_RX_DMA_PORT + 0x0CU))

/* DMA_SxCR bits (STM32F4) */
#define DMA_CR_EN              (1U << 0U)
#define DMA_CR_HTIE            (1U << 3U)
#define DMA_CR_TCIE            (1U << 4U)
#define DMA_CR_DIR             (1U << 6U)   /* 0 = peripheral -> memory */
#define DMA_CR_CIRC            (1U << 8U)
#define DMA_CR_PINC            (1U << 9U)   /* NOT used: DR never increments */
#define DMA_CR_MINC            (1U << 10U)
#define DMA_CR_PSIZE_8BIT      (0U << 11U)
#define DMA_CR_MSIZE_8BIT      (0U << 13U)

/* Interrupt flag bits for stream N (status/clear registers, write-1-to-clear) */
#define DMA_ISR_OFF(N)        (6U * ((N) & 1U) + 16U * (((N) & 2U) >> 1U))
#define DMA_HTIF(N)           (1U << (DMA_ISR_OFF(N) + 4U))
#define DMA_TCIF(N)           (1U << (DMA_ISR_OFF(N) + 5U))

/* USART registers (raw MMIO) */
#define USART_SR               (*(volatile uint32_t *)(UART_RX_USART_BASE + 0x00U))
#define USART_DR               (*(volatile uint32_t *)(UART_RX_USART_BASE + 0x04U))
#define USART_BRR              (*(volatile uint32_t *)(UART_RX_USART_BASE + 0x08U))
#define USART_CR1              (*(volatile uint32_t *)(UART_RX_USART_BASE + 0x0CU))
#define USART_ISR              (*(volatile uint32_t *)(UART_RX_USART_BASE + 0x20U))

/* USART CR1 bits (STM32F4) */
#define USART_CR1_UE           (1U << 0U)   /* USART enable */
#define USART_CR1_RE           (1U << 2U)   /* receiver enable */
#define USART_CR1_IDLE         (1U << 5U)   /* idle-line interrupt enable */

/* USART ISR bits (write-1-to-clear) */
#define USART_ISR_IDLE         (1U << 3U)

/* -------------------- Shared state (SPSC) ------------------------------- */

static uint8_t rx_buf[RX_BUF_SIZE] __attribute__((aligned(4)));

/* Producer side (ISRs only): absolute number of bytes written */
static _Atomic uint32_t head_abs = 0;
/* Mirror of the position seen at the last ISR (for diff computation) */
static uint32_t last_pos = 0;
/* Consumer side (main loop only): absolute number of bytes read */
static _Atomic uint32_t tail_abs = 0;
/* DMA halted because the buffer is nearly full (producer stops, consumer restarts) */
static _Atomic bool dma_halted = false;

/* -------------------- Internal helpers ---------------------------------- */

/* Read the DMA current memory address (M0AR) and publish the buffer write
 * position to the consumer; stop the DMA if the buffer is nearly full. */
static void dma_sync_head(void)
{
    uint32_t mmar = DMA_M0AR(UART_RX_DMA_STREAM);
    uint32_t pos  = (mmar - (uint32_t)rx_buf) & (RX_BUF_SIZE - 1U);

    /* The circular mode's write pointer can only lag or lead by < 256 bytes
     * between ISRs (HT/TC fire at least every half buffer), so the forward
     * distance from the last seen position is the number of bytes written
     * since then. This keeps the total count exact across wrap-arounds. */
    uint32_t diff = (pos - last_pos) & (RX_BUF_SIZE - 1U);
    last_pos = pos;
    atomic_store_explicit(&head_abs,
                          atomic_load_explicit(&head_abs, memory_order_relaxed) + diff,
                          memory_order_release);

    uint32_t head = atomic_load_explicit(&head_abs, memory_order_acquire);
    uint32_t tail = atomic_load_explicit(&tail_abs, memory_order_acquire);
    uint32_t avail = head - tail;   /* both absolute; wraps safely at 2^32 */

    if (avail >= (RX_BUF_SIZE - RX_FULL_MARGIN)) {
        /* Buffer is nearly full: halt DMA until the consumer drains it. */
        DMA_CR(UART_RX_DMA_STREAM) &= ~DMA_CR_EN;
        atomic_store_explicit(&dma_halted, true, memory_order_release);
    }
}

/* Resume the DMA, keeping the stream position where it was halted. */
static void dma_restart(void)
{
    /* Re-enable the stream in circular mode. M0AR still holds the write
     * position, so the DMA continues where it halted. NDTR is re-programmed
     * for a full buffer pass; circular mode re-initializes it at each wrap. */
    DMA_NDTR(UART_RX_DMA_STREAM) = RX_BUF_SIZE;
    DMA_CR(UART_RX_DMA_STREAM) |= DMA_CR_EN;
    atomic_store_explicit(&dma_halted, false, memory_order_release);
}

/* -------------------- Public API ---------------------------------------- */

size_t uart_rx_available(void)
{
    uint32_t h = atomic_load_explicit(&head_abs, memory_order_acquire);
    uint32_t t = atomic_load_explicit(&tail_abs, memory_order_acquire);
    return (size_t)(h - t);   /* unsigned subtraction; invariant: 0 <= h-t < 256 */
}

size_t uart_rx_read(uint8_t *dst, size_t max)
{
    if (dst == NULL) {
        return 0;
    }

    uint32_t h = atomic_load_explicit(&head_abs, memory_order_acquire);
    uint32_t t = atomic_load_explicit(&tail_abs, memory_order_acquire);
    uint32_t avail = h - t;
    uint32_t n = (uint32_t)max;

    if (n > avail) {
        n = avail;
    }

    for (uint32_t i = 0; i < n; ++i) {
        dst[i] = rx_buf[(t + i) & (RX_BUF_SIZE - 1U)];
    }

    uint32_t new_tail = t + n;
    atomic_store_explicit(&tail_abs, new_tail, memory_order_release);

    /* If the DMA was halted because the buffer was full, restart it once
     * enough room is available again. */
    if (atomic_load_explicit(&dma_halted, memory_order_acquire)) {
        uint32_t avail2 = h - new_tail;
        if (avail2 < (RX_BUF_SIZE - RX_FULL_MARGIN)) {
            dma_restart();
        }
    }

    return (size_t)n;
}

/* -------------------- Initialization ------------------------------------ */

void uart_rx_init(void)
{
    /* Clear any pending IDLE flag, then configure the USART:
     * UE (USART enable) | RE (receiver enable) | IDLE (idle-line IRQ).
     * Note: set BRR (baud rate) and enable the USART clock in your init code. */
    USART_ISR = USART_ISR_IDLE;
    USART_CR1 = USART_CR1_UE | USART_CR1_RE | USART_CR1_IDLE;

    /* DMA stream: circular, byte-size, peripheral-to-memory, memory increment.
     * PINC is deliberately clear (peripheral address is the DR, which does
     * not increment). */
    DMA_CR(UART_RX_DMA_STREAM)  = 0;              /* halt DMA while reconfiguring */
    DMA_NDTR(UART_RX_DMA_STREAM) = RX_BUF_SIZE;
    DMA_PAR(UART_RX_DMA_STREAM)  = (uint32_t)(UART_RX_USART_BASE + 0x04U); /* &USART_DR */
    DMA_M0AR(UART_RX_DMA_STREAM) = (uint32_t)rx_buf;

    atomic_store_explicit(&head_abs, 0, memory_order_relaxed);
    atomic_store_explicit(&tail_abs, 0, memory_order_relaxed);
    last_pos = 0;
    atomic_store_explicit(&dma_halted, false, memory_order_relaxed);

    DMA_CR(UART_RX_DMA_STREAM) =
        DMA_CR_EN | DMA_CR_HTIE | DMA_CR_TCIE | DMA_CR_MINC |
        DMA_CR_PSIZE_8BIT | DMA_CR_MSIZE_8BIT | DMA_CR_CIRC;

    /* Enable the DMA stream interrupt and the USART IDLE interrupt in the
     * NVIC. This code is intentionally not tied to a specific device; the
     * equivalents are e.g. USART1_IRQn and DMA1_Stream5_IRQn. Example:
     *
     *   NVIC_EnableIRQ(USART1_IRQn);
     *   NVIC_EnableIRQ(DMA1_Stream5_IRQn);
     */
}

/* -------------------- Interrupt handlers -------------------------------- */
/* Rename these to the entry points in your device's startup vector table
 * (e.g. USART1_IRQHandler and DMA1_Stream5_IRQHandler). */

void DMA1_Stream5_IRQHandler(void)  /* TODO: rename to your device's DMA stream IRQ handler entry point */
{
    /* Clear the HT/TC flags (write-1-to-clear), then publish the new head. */
    if (UART_RX_DMA_STREAM < 4U) {
        DMA_LIFCR = DMA_HTIF(UART_RX_DMA_STREAM) | DMA_TCIF(UART_RX_DMA_STREAM);
    } else {
        DMA_HIFCR = DMA_HTIF(UART_RX_DMA_STREAM) | DMA_TCIF(UART_RX_DMA_STREAM);
    }
    dma_sync_head();
}

void USART1_IRQHandler(void)
{
    /* Clear the IDLE flag first, then publish the new head. The IDLE
     * interrupt detects the end of a burst of bytes (line went idle),
     * i.e. new data. */
    if (USART_ISR & USART_ISR_IDLE) {
        USART_ISR = USART_ISR_IDLE;
        dma_sync_head();
    }
}
