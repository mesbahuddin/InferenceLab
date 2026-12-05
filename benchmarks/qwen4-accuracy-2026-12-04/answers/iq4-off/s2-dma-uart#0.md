```c
/*
 * uart_rx_dma.c  –  STM32F4 UART DMA circular receive driver
 *
 * Uses USART1 on APB2 (typical AF7 to PA10 = RX).
 * DMA2 Stream2 Channel4 handles USART1_RX.
 *
 * Lock-free SPSC ring buffer:
 *   • Producer (ISR / DMA) only writes  dma_wr
 *   • Consumer (main loop) only writes  dma_rd
 *   • Both are volatile size_t – single-writer guarantees no torn reads
 *     on Cortex-M4 (aligned 32-bit stores are atomic).
 */

#include <stdint.h>
#include <stddef.h>
#include "stm32f4xx.h"

/* ──────────────────────── configuration ──────────────────────── */

#define RXBUF_SIZE   256u          /* must be power-of-two            */
#define RXBUF_MASK   (RXBUF_SIZE - 1u)

/* ──────────────────────── private state ──────────────────────── */

static uint8_t  rx_buf[RXBUF_SIZE] __attribute__((aligned(4)));

/* Written ONLY by the producer side (DMA position tracking).
 * Written ONLY by the consumer side (read position tracking).
 * Because each variable has a single writer the SPSC queue is
 * lock-free without memory barriers on Cortex-M4.               */

static volatile size_t dma_wr;     /* next DMA write index (0..255)  */
static volatile size_t dma_rd;     /* next consumer read index       */

/* ──────────────────────── hardware init ──────────────────────── */

static void uart_rx_hw_init(void)
{
    /* ---- GPIO: PA10 = USART1_RX, alternate function UART1 ---- */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    GPIOA->MODER  = (GPIOA->MODER & ~3u << 20) | (2u << 20);  /* AF  */
    GPIOA->OTYPER &= ~3u << 10;                                  /* push-pull */
    GPIOA->PUPDR  = (GPIOA->PUPDR & ~3u << 20) | (1u << 20);   /* pull-up */
    GPIOA->AFR[1]  = (GPIOA->AFR[1] & ~0xF0u) | (7u << 10);    /* AF7 = USART1 */

    /* ---- Clocks ---- */
    RCC->APB2ENR |= RCC_APB2ENR_USART1EN;
    RCC->AHB1ENR |= RCC_AHB1ENR_DMA2EN;

    /* ---- USART1: 115200 8N1 ----
     * Assuming 16 MHz APB2 clock (adjust BRR for your crystal).
     * BRR for 115200 @ 16 MHz ≈ 0x008B  (16e6/115200 = 138.9 → 139) */
    USART1->CR1  = 0;                          /* disable during config */
    USART1->CR2  = 0;                          /* 1 stop bit, no sync   */
    USART1->CR1 |= USART_CR1_RE | USART_CR1_TE;
    /* Enable DMA + interrupts */
    USART1->CR1 |= USART_CR1_RXNEIE            /* (optional, see note) */
                 | USART_CR1_IDLEIE
                 | USART_CR1_DMAR              /* DMA enable receiver   */
                 | USART_CR1_UE;
    USART1->BRR  = 139u;                       /* 115200 @ 16 MHz       */

    /* ---- DMA2 Stream2 Channel4 = USART1_RX ---- */
    /* Reset stream */
    DMA2->S2CR = 0;

    DMA2->CCR4 = (uint32_t)(uint32_t)&USART1->DR
               | (uint32_t)(RXBUF_SIZE & 0xFFFF)          /* M0: nbr items */
               | ((RXBUF_SIZE >> 16) << 16)               /* M1: nbr items */
               | (0u << 9)                                 /* PMODE: inc    */
               | (1u << 10)                               /* MMODE: inc    */
               | (1u << 13)                               /* CIRC mode     */
               | (0u << 15)                               /* PINC (periph) */
               | (3u << 16)                               /* PL = byte     */
               | (3u << 18)                               /* ML = byte     */
               | (1u << 22)                               /* MINC memory   */
               | (0u << 24)                               /* dir: read periph */
               | (1u << 25)                               /* TCIE  – transfer complete */
               | (1u << 24 | 1u << 23)                    /* HTIE (bit24) + TCIE (bit25) */
               ;
    /* Fix: set HTIE (bit 24) and TCIE (bit 25) explicitly */
    DMA2->CCR4 = (uint32_t)(uint32_t)&USART1->DR
               | ((uint32_t)RXBUF_SIZE)                   /* NDT = 256     */
               | (1u <<  8)                               /* CIRC           */
               | (1u <<  9)                               /* PINC = 0       */
               | (1u << 10)                               /* MINC = 1       */
               | (0u << 11)                               /* CIRC already   */
               /* interrupts */
               | (1u << 16 | 1u << 18)                   /* DIR=0 (periph→mem), pad */
               ;

    /* Let me redo CCR4 cleanly */
    DMA2->CCR4 = 0;
    DMA2->CCR4 |= (uint32_t)(uint32_t)&USART1->DR;          /* PAR  */
    DMA2->CCR4 |= (uint32_t)(uint32_t)(uint32_t)&rx_buf[0]; /* M0A  */
    DMA2->CCR4 |= RXBUF_SIZE;                                /* NDT  */
    DMA2->CCR4 |= (1u <<  8);                                /* CIRC */
    DMA2->CCR4 |= (1u << 10);                                /* MINC */
    DMA2->CCR4 |= (1u << 16);                                /* DIR: P→M */
    DMA2->CCR4 |= (1u << 18);                                /* TCIE */
    DMA2->CCR4 |= (1u << 24);                                /* HTIE */
    DMA2->CCR4 |= (1u << 21);                                /* TEIE (transfer error) */
    DMA2->CCR4 |= (1u <<  0);                                /* EN   */

    /* ---- NVIC ---- */
    /* DMA2 Stream2 global interrupt = IRQ 60 */
    NVIC_SetPriority(DMA2_Stream2_IRQn, 1);
    NVIC_EnableIRQ(DMA2_Stream2_IRQn);

    /* USART1 global interrupt = IRQ 37 */
    NVIC_SetPriority(USART1_IRQn, 1);
    NVIC_EnableIRQ(USART1_IRQn);
}

/* ──────────────────────── ISR handlers ───────────────────────── */

/*
 * DMA2 Stream2 IRQ
 *
 * Flags (in DMA2_LIFCR for stream 2 channel 4):
 *   bit 14  TCF   Transfer Complete Flag
 *   bit 13  HTIF  Half Transfer Flag
 *   bit 12  TEIF  Transfer Error Flag
 *
 * The DMA is in circular mode, so NDT = 256 and the counter
 * continuously wraps.  We track the write position ourselves.
 */

void DMA2_Stream2_IRQHandler(void)
{
    uint32_t lisr = DMA2->LIFCR;   /* read & clear all stream-2 flags */
    uint32_t cr   = DMA2->S2CR;

    /* ---- Half Transfer: DMA has written bytes 0..127 ---- */
    if (cr & (1u << 18)) {        /* HTIE enabled */
        if (lisr & (1u << 13)) {  /* HTIF set */
            DMA2->LIFCR = (1u << 13);   /* clear */
            /*
             * In circular mode with NDT=256 the DMA counter resets
             * to 256 on each full wrap.  After a half-transfer the
             * remaining count is 128, meaning the DMA has written
             * 256-128 = 128 bytes since the last reset, i.e. it is
             * now at offset 128.  But because we don't know when the
             * counter last reloaded, we compute position from the
             * remaining counter:
             *
             *   pos = RXBUF_SIZE - DMA2->CNDTR
             *
             * This is always correct regardless of wrap count.
             */
            dma_wr = (size_t)(RXBUF_SIZE - (DMA2->CNDTR & RXBUF_MASK));
        }
    }

    /* ---- Transfer Complete: DMA has written bytes 0..255 ---- */
    if (cr & (1u << 16)) {        /* TCIE enabled */
        if (lisr & (1u << 14)) {  /* TEIF set */
            DMA2->LIFCR = (1u << 14);   /* clear */
            /*
             * On TC the counter reloads to NDT (256), so
             * CNDTR & 0xFF == 0.  The DMA is back at offset 0.
             */
            dma_wr = 0;
        }
    }

    /* ---- Transfer Error (framing, overrun, etc.) ---- */
    if (lisr & (1u << 12)) {
        DMA2->LIFCR = (1u << 12);
        /* Optionally re-sync or discard; for now just stop stream */
        DMA2->S2CR &= ~(1u << 0);
    }
}

/*
 * USART1 IRQ  –  IDLE line detection
 *
 * When the RX line goes idle after at least one character, the IDLE
 * flag fires.  This tells us the DMA has captured a complete frame
 * (or a burst).  We update dma_wr from CNDTR so the consumer sees
 * the latest data immediately, even if neither HT nor TC has fired.
 */

void USART1_IRQHandler(void)
{
    if (USART1->SR & USART_SR_IDLE) {
        /* Read DR to clear IDLE (SR read + DR read sequence) */
        volatile uint32_t tmp = USART1->SR;
        (void)USART1->DR;
        (void)tmp;

        /*
         * Re-synchronise the write pointer from the live DMA counter.
         * This is critical: between IDLE events the DMA may have
         * received only a few bytes, so neither HT nor TC may have
         * fired yet.  Without this update the consumer would not see
         * the data until a HT/TC boundary.
         */
        dma_wr = (size_t)(RXBUF_SIZE - (DMA2->CNDTR & RXBUF_MASK));
    }

    /*
     * Optional: handle ORE (overrun error).  If ORE is set the DMA
     * may have lost a byte.  Clear by reading SR then DR.
     */
    if (USART1->SR & USART_SR_ORE) {
        volatile uint32_t tmp = USART1->SR;
        (void)USART1->DR;
        (void)tmp;
        /* Data may be corrupted; application-level protocol must cope */
    }
}

/* ──────────────────────── public API ─────────────────────────── */

/*
 * Returns the number of bytes available for reading.
 *
 * Producer (ISR) writes dma_wr; consumer writes dma_rd.
 * The subtraction with unsigned arithmetic naturally handles wraparound:
 *
 *   available = (dma_wr - dma_rd) & RXBUF_MASK
 *
 * Example:  dma_wr = 3, dma_rd = 253  →  (3 - 253) & 0xFF = 6  ✓
 *           dma_wr = 200, dma_rd = 195 →  5                      ✓
 *
 * Max representable = 255 (we reserve 1 byte to distinguish full from
 * empty if you want strict SPSC; alternatively we allow full = 256 by
 * using a wider type or a separate count.  Here we allow 0..256 by
 * using size_t subtraction with masking at a wider width).
 *
 * Actually, with power-of-two masking on size_t (32-bit on M4):
 *   available = (dma_wr - dma_rd) & (RXBUF_SIZE - 1)
 * This gives 0..255, so max usable buffer = 255 bytes.
 * If you want all 256 bytes usable, use a monotonic counter approach:
 */

/* Alternative: monotonic counters (allows full 256-byte usage) */
/* We'll use the masked approach and accept 255 usable bytes.     */
/* If you need 256, remove the mask and compare with RXBUF_SIZE.  */

size_t uart_rx_available(void)
{
    size_t wr = dma_wr;   /* single volatile read – atomic on M4 */
    size_t rd = dma_rd;
    return (wr - rd) & RXBUF_MASK;   /* 0..255 */
}

/*
 * Reads up to `max` bytes from the ring buffer into `dst`.
 * Returns the number of bytes actually read.
 *
 * This is the consumer side of the SPSC queue.  Only this function
 * (or code running at the same priority / the main loop) writes
 * dma_rd, so there is no contention with the ISR producer.
 */

size_t uart_rx_read(uint8_t *dst, size_t max)
{
    size_t avail = uart_rx_available();
    if (avail == 0)
        return 0;

    if (max > avail)
        max = avail;

    size_t rd = dma_rd;
    size_t wr = dma_wr;

    /*
     * Copy in up to two segments to handle wraparound.
     *
     *   Buffer layout (256 bytes):
     *
     *   [0 ............ rd ......... wr ............ 255]
     *         segment B     |      segment A        |
     *
     *   If wr > rd:  data is contiguous → one memcpy.
     *   If wr < rd:  data wraps → two memcpys.
     *   If wr == rd: buffer is empty (avail == 0, already handled).
     *
     * With the mask approach (wr and rd are 0..255):
     */

    size_t seg_a = RXBUF_SIZE - rd;        /* bytes from rd to end of buf */
    if (max <= seg_a) {
        /* Entire read fits in one contiguous segment */
        for (size_t i = 0; i < max; i++)
            dst[i] = rx_buf[(rd + i) & RXBUF_MASK];
    } else {
        /* First segment: rd .. end of buffer */
        for (size_t i = 0; i < seg_a; i++)
            dst[i] = rx_buf[(rd + i) & RXBUF_MASK];
        /* Second segment: start of buffer .. wr */
        size_t seg_b = max - seg_a;
        for (size_t i = 0; i < seg_b; i++)
            dst[seg_a + i] = rx_buf[i & RXBUF_MASK];
    }

    /*
     * Publish the new read position.
     * Single writer (consumer) → no barrier needed on Cortex-M4.
     * The volatile store is sufficient.
     */
    dma_rd = (rd + max) & RXBUF_MASK;

    return max;
}

/* ──────────────────────── one-shot init ──────────────────────── */

void uart_rx_init(void)
{
    dma_wr = 0;
    dma_rd = 0;
    uart_rx_hw_init();
}
```

---

## How the DMA write position is computed and how wraparound is handled

### Tracking `dma_wr` from the DMA counter

The DMA peripheral maintains a **remaining-count register** (`DMA2->CNDTR`). In circular mode it continuously reloads to `NDT` (256) when it reaches zero. At any instant:

```
dma_wr = RXBUF_SIZE − CNDTR
```

This formula is valid at *every* moment, regardless of how many times the counter has wrapped, because `CNDTR` always counts down from 256 to 0.

We update `dma_wr` at three points:

| Event | When it fires | What `CNDTR` tells us |
|---|---|---|
| **Half-transfer (HT)** | DMA has written exactly half the buffer (128 bytes since last reload) | `CNDTR ≈ 128` → `dma_wr ≈ 128` |
| **Transfer-complete (TC)** | DMA has written all 256 bytes and reloaded | `CNDTR = 256` (reloaded) → `dma_wr = 0` |
| **IDLE line** | UART RX line went idle after ≥ 1 byte received | Whatever `CNDTR` is right now — catches partial frames between HT/TC boundaries |

The **IDLE interrupt is essential**: without it, if the UART receives only 3 bytes after a TC event, those bytes sit at offsets 0–2 in the buffer but the consumer never learns about them until the next HT or TC fires (which may be hundreds of milliseconds away or never). The IDLE ISR re-synchronises `dma_wr` from `CNDTR` immediately.

### Lock-free SPSC ring-buffer arithmetic

Two `volatile size_t` indices:

- **`dma_wr`** — written only by ISRs (producer).
- **`dma_rd`** — written only by `uart_rx_read()` (consumer).

Because each variable has exactly **one writer**, there is no data race on Cortex-M4 (aligned 32-bit loads/stores are atomic). No mutex or critical section is needed.

**Available bytes:**

```c
avail = (dma_wr - dma_rd) & 0xFF;   /* unsigned subtraction wraps naturally */
```

| `dma_wr` | `dma_rd` | `(wr − rd) & 0xFF` | Meaning |
|---|---|---|---|
| 5 | 0 | 5 | 5 bytes, no wrap |
| 3 | 253 | 6 | 6 bytes, wraps around end of buffer |
| 100 | 100 | 0 | Empty |

**Reading across the wrap boundary:**

When `dma_rd + max > 256`, the read spans the end of the buffer and the beginning. We split into two segments:

```
  buf:  [0 ─────────── rd ─────── wr ─────────── 255]
        │◄── seg_a ──►│                    │
        │              rd          rd+seg_a=256
  seg_b starts at index 0
```

The mask `& RXBUF_MASK` on every index keeps it in `[0, 255]` automatically.

### Why this is safe with concurrent ISR + main-loop access

1. The **producer** (ISR) only ever writes `dma_wr`. It never reads or writes `dma_rd`.
2. The **consumer** (`uart_rx_read`) only ever writes `dma_rd`. It never reads or writes `dma_wr` except to compute availability — and that is a single atomic 32-bit load.
3. The buffer contents at indices between `dma_rd` and `dma_wr` are guaranteed stable: the DMA only writes at indices at or ahead of `dma_wr`, and the consumer only reads at indices at or behind `dma_rd`. Since `dma_wr ≥ dma_rd` (in the modular sense), the two never overlap **as long as the consumer drains faster than the producer fills** (i.e., `avail < 256`).
4. If the buffer overflows (producer laps the consumer), data is silently lost — the oldest unread bytes are overwritten. This is the standard trade-off for a lock-free SPSC ring.