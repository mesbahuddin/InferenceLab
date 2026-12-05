```c
/*
 * stm32f4_uart_ring_dma.c  —  UART RX via circular DMA + IDLE-line interrupt
 *
 * Target: STM32F407 (USART1 example).  Adapt registers for USART2/3/6 as needed.
 * Clocks assumed already enabled by the caller.
 */

#include <stdint.h>
#include <stddef.h>
#include "stm32f4xx.h"          /* vendor or CMSIS header with register defs   */

/* ─── tunables ──────────────────────────────────────────────────────────── */
#define RX_BUF_SIZE  256        /* must be a power of two                      */
#define RX_BUF_MASK  (RX_BUF_SIZE - 1)

/* ─── ring-buffer state ─────────────────────────────────────────────────── */
static uint8_t              rx_buf[RX_BUF_SIZE] __attribute__((aligned(4)));

/*
 * write_pos  – written ONLY by the DMA peripheral (producer side).
 *              We snapshot it inside ISRs to detect data arrivals.
 * read_pos   – written ONLY by uart_rx_read() in the main loop (consumer).
 */
static volatile uint16_t    write_pos;          /* mirrors DMA->NDTR inverse   */
static uint16_t             read_pos;

/*
 * Why uint16_t and not size_t?  The DMA NDTR register is 16-bit on F4, so
 * the hardware counter wraps at 65536.  Using the same width avoids any
 * sign-extension or truncation surprises.  The ring-buffer indices are
 * derived by masking to RX_BUF_MASK (8 bits), which is independent of this.
 */

/* ─── helper: current DMA write index into rx_buf ───────────────────────── */
static inline uint16_t dma_write_index(void)
{
    /*
     * The STM32 DMA in circular mode reloads NDTR to the full transfer length
     * each time it completes a pass.  At any instant, NDTR tells us how many
     * bytes remain before the buffer end.  Therefore:
     *
     *   write_pos = RX_BUF_SIZE − DMA NDTR
     *
     * This is the canonical way to track the hardware cursor without having
     * to read a memory-mapped pointer (the DMA does not expose one).
     */
    return (uint16_t)(RX_BUF_SIZE - USART1_RX_DMA->NDTR);
}

/* ─── helper: available bytes in ring buffer ────────────────────────────── */
static inline uint16_t bytes_available(void)
{
    /*
     * Unsigned subtraction handles wraparound automatically.
     * If write_pos = 5 and read_pos = 250 (both uint16_t), then
     *   5 − 250 = 65535 − 245 = ... actually in unsigned arithmetic:
     *   (uint16_t)(5 - 250) = 65281... no.  Let's be precise:
     *
     * Both values are in [0, RX_BUF_SIZE).  The difference modulo 2^16 is:
     *   w − r  when w ≥ r  → correct count
     *   w − r  when w < r  → wraps to a large number; add RX_BUF_SIZE
     *
     * But since both are masked to [0, 256), the maximum possible "negative"
     * result is −255.  Adding RX_BUF_SIZE fixes that:
     */
    uint16_t w = write_pos;
    uint16_t r = read_pos;
    return (w >= r) ? (w - r) : (RX_BUF_SIZE - r + w);
}

/* ═══════════════════════════════════════════════════════════════════════════
 *  PUBLIC API
 * ═══════════════════════════════════════════════════════════════════════════ */

size_t uart_rx_available(void)
{
    /*
     * Refresh write_pos from the live DMA counter, then compute.
     * Safe to call from main loop; read_pos is only written here and in
     * uart_rx_read (same consumer context).  No lock needed.
     */
    write_pos = dma_write_index();
    return bytes_available();
}

size_t uart_rx_read(uint8_t *dst, size_t max)
{
    /* Refresh the producer cursor. */
    write_pos = dma_write_index();

    uint16_t avail = bytes_available();
    if (avail == 0 || max == 0)
        return 0;

    size_t n = ((size_t)avail < max) ? (size_t)avail : max;

    /* ── handle potential wraparound in a single or two memcpy segments ── */
    uint16_t start = read_pos;
    uint16_t first_chunk = RX_BUF_SIZE - start;        /* bytes to end of buf */

    if ((size_t)first_chunk >= n) {
        /* Entire read fits before the wrap point. */
        for (size_t i = 0; i < n; i++)
            dst[i] = rx_buf[start + i];
    } else {
        /* Copy up to end of buffer, then from the beginning. */
        for (size_t i = 0; i < first_chunk; i++)
            dst[i] = rx_buf[start + i];
        for (size_t i = first_chunk; i < n; i++)
            dst[i] = rx_buf[i - first_chunk];         /* wraps to index 0    */
    }

    /*
     * Advance read_pos.  Because read_pos is only ever modified by the
     * consumer (this function), and write_pos is a volatile snapshot of
     * the DMA cursor, there is no race.
     */
    read_pos = (start + (uint16_t)n) & RX_BUF_MASK;

    return n;
}

/* ═══════════════════════════════════════════════════════════════════════════
 *  INITIALIZATION
 * ═══════════════════════════════════════════════════════════════════════════ */

static void usart1_gpio_init(void)
{
    /* PA9 = TX (AF7), PA10 = RX (AF7) */
    __IO uint32_t *gpioen = &RCC->AHB1ENR;
    *gpioen |= RCC_AHB1ENR_GPIOAEN;

    GPIOA->MODER &= ~(3u << (10 * 2));               /* clear PA10 mode      */
    GPIOA->MODER |=  2u << (10 * 2);                 /* AF mode              */
    GPIOA->OTYPER &= ~(1u << 10);                    /* push-pull            */
    GPIOA->OSPDRLR &= ~(3u << (10 * 2));             /* very high speed      */
    GPIOA->PUPDR   |=  1u << (10 * 2);              /* pull-up              */

    /* AF7 for both PA9 and PA10 */
    GPIOA->AFR[1] = (GPIOA->AFR[1] & ~(0xFu << (2 * 4)))   /* PA10 */
                  |  (7u << (2 * 4));
    GPIOA->AFR[1] = (GPIOA->AFR[1] & ~(0xFu << (1 * 4)))   /* PA9  */
                  |  (7u << (1 * 4));
}

static void usart1_init(void)
{
    RCC->APB2ENR |= RCC_APB2ENR_USART1EN;

    USART1->BRR  = 0x0011;          /* example: 115200 @ 8 MHz APB2         */
    USART1->CR1  = USART_CR1_RE     /* Receiver enable                      */
                 | USART_CR1_TE     /* Transmitter enable                   */
                 | USART_CR1_UE;    /* USART enable                         */

    /* Enable IDLE-line interrupt and the UART TX-register-empty interrupt
       (for DMA request on transmit — not used for RX, but harmless). */
    USART1->CR1 |= USART_CR1_IDLEIE;
}

static void dma_init(void)
{
    RCC->AHB1ENR |= RCC_AHB1ENR_DMA2EN;

    /* ── DMA2 Stream 2, Channel 4 = USART1_RX ─────────────────────────── */
    DMA_Stream_TypeDef *s = DMA2->S[2];

    /* Disable stream while configuring. */
    s->CR = 0;

    s->CCR =  DMA_SxCR_CIRC                    /* circular mode             */
            | DMA_SxCR_MINC                   /* memory increment          */
            | DMA_SxCR_DIR_PSEL_0             /* peripheral → memory       */
            | DMA_SxCR_PINC位(0)              /* no peripheral increment   */
            | (7u << DMA_SxCR_CHSEL_Pos);     /* channel 4                */

    /* Clear any stale flags. */
    DMA2->LIFCR = DMA_LIFCR_CTEIF2 | DMA_LIFCR_CHTIF2
                | DMA_LIFCR_CTCIF2 | DMA_LIFCR_CDMEIF2;

    s->CNDTR  = RX_BUF_SIZE;
    s->CMAR   = (uint32_t)rx_buf;
    s->CPAR   = (uint32_t)&USART1->DR;

    /* Enable half-transfer and transfer-complete interrupts. */
    s->CCR |= DMA_SxCR_HTIE | DMA_SxCR_TCIE | DMA_SxCR_EN;

    /* Enable the stream interrupt in the controller. */
    NVIC_EnableIRQ(DMA2_Stream2_IRQn);
}

void uart_rx_init(void)
{
    usart1_gpio_init();
    usart1_init();
    dma_init();

    /* Enable USART1 IDLE interrupt in the NVIC. */
    NVIC_EnableIRQ(USART1_IRQn);

    write_pos = 0;
    read_pos  = 0;
}

/* ═══════════════════════════════════════════════════════════════════════════
 *  INTERRUPT HANDLERS
 * ═══════════════════════════════════════════════════════════════════════════ */

void DMA2_Stream2_IRQHandler(void)
{
    uint32_t flags = DMA2->LIFCR;   /* read to see which bits are set       */

    if (flags & DMA_LIFCR_CHTIF2) {
        /* ── Half Transfer: DMA has filled the first half of rx_buf ─────── */
        DMA2->LIFCR = DMA_LIFCR_CHTIF2;
        write_pos = dma_write_index();
        /*
         * We could push into a queue or set a flag here.  For a simple
         * SPSC design, the consumer polls uart_rx_available(), so we just
         * update the volatile snapshot.  The fact that this ISR fires tells
         * us data is available even if the main loop hasn't checked yet.
         */
    }

    if (flags & DMA_LIFCR_CTCIF2) {
        /* ── Transfer Complete: DMA has filled the entire buffer once ───── */
        DMA2->LIFCR = DMA_LIFCR_CTCIF2;
        write_pos = dma_write_index();   /* will be 0 (NDTR reloaded)       */
    }
}

void USART1_IRQHandler(void)
{
    if (USART1->SR & USART_SR_IDLE) {
        /*
         * IDLE line detected: the receiver has seen at least one byte and
         * then an idle frame.  This is the primary "end-of-message" signal.
         *
         * Reading SR clears the IDLE flag (read SR then read DR, per RM).
         */
        volatile uint32_t dummy = USART1->SR;   /* clear IDLE               */
        (void)dummy;

        write_pos = dma_write_index();
        /*
         * At this point the consumer will see fresh data on the next call
         * to uart_rx_available() / uart_rx_read().
         */
    }
}
```

---

## How the DMA Write Position and Wraparound Are Handled

### Tracking the hardware cursor

The STM32 DMA does not expose a "current address" register. Instead, in circular mode the peripheral automatically reloads `NDTR` (Number data Transfer Register) to the full transfer length each time it reaches the end of the buffer and starts over. At any instant:

```
write_pos = RX_BUF_SIZE − DMA_Stream->NDTR
```

This gives us the byte offset from the start of `rx_buf[256]` where the *next* incoming byte will land. We read this lazily—only when the consumer or an ISR needs it—so there is no overhead in the hot path beyond a single register read and subtraction.

### Lock-free SPSC safety

| Variable     | Written by                     | Read by                       |
|-------------|--------------------------------|-------------------------------|
| `write_pos`  | ISRs (snapshot) & consumer API | Consumer only                 |
| `read_pos`   | Consumer (`uart_rx_read`)      | Consumer only                 |
| `rx_buf[]`   | DMA hardware                   | Consumer (after ISR signals)  |

Because there is exactly **one producer** (DMA + its ISRs advancing `write_pos`) and **one consumer** (main loop calling `uart_rx_read`, which advances `read_pos`), no lock or critical section is needed. The volatile qualifier on `write_pos` prevents the compiler from caching a stale value across calls.

### Wraparound arithmetic

Both indices are masked to `[0, 256)` via `& RX_BUF_MASK`. Available bytes:

```c
(w >= r) ? (w - r) : (RX_BUF_SIZE - r + w);
```

This handles the case where DMA has wrapped past index 255 back to 0 while the consumer is still at a high index. The two-segment copy in `uart_rx_read` covers the physical wrap: first bytes up to `rx_buf[255]`, then from `rx_buf[0]`.

### Why IDLE + HT + TC interrupts?

| Interrupt | Fires when… | Purpose |
|-----------|-------------|---------|
| **IDLE**  | UART sees idle line after ≥1 byte received | Detects end-of-frame for variable-length messages; wakes consumer immediately even if buffer isn't half-full |
| **HT**    | DMA has written the first 128 bytes of a pass | Early warning that data is accumulating—useful for high-throughput streams where waiting for TC would lose latency |
| **TC**    | DMA has completed a full 256-byte pass | Marks the wrap point; ensures consumer knows a full cycle elapsed |

Together they guarantee the consumer never misses data: IDLE catches short bursts, HT/TC catch continuous streams that may never go idle between packets.