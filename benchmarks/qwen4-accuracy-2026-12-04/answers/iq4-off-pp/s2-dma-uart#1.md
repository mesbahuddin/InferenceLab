# UART RX Driver — STM32F4, DMA Circular + IDLE Interrupt

## Architecture Overview

```
DMA (circular) ──writes──► rx_buf[256]
                              ▲       ▲
                              │       │
                          head ◄──── read_pos
                         (ISR)     (consumer)
```

The DMA hardware continuously writes into `rx_buf`. The ISRs advance a **head** index. The consumer advances a **read_pos** index. Wraparound is handled by masking with `(size - 1)` since the buffer is a power of two.

---

## Complete Source Code

### uart_rx.h

```c
#ifndef UART_RX_H
#define UART_RX_H

#include <stddef.h>
#include <stdint.h>

void uart_rx_init(void);
size_t uart_rx_available(void);
size_t uart_rx_read(uint8_t *dst, size_t max);

#endif /* UART_RX_H */
```

### uart_rx.c

```c
/* ====================================================================
 *  uart_rx.c  —  STM32F4 UART DMA-circular receive driver
 *
 *  Target: USART1 on APB2 (e.g. STM32F407), DMA2 Stream2 Channel4
 *  Clocks, GPIO, and NVIC must be configured before calling
 *  uart_rx_init(), or configure them inside init as shown below.
 * ==================================================================== */

#include "uart_rx.h"
#include "stm32f4xx.h"          /* CMSIS device header                  */

/* ------------------------------------------------------------------ */
/*  Configuration                                                      */
/* ------------------------------------------------------------------ */
#define RX_BUF_SIZE     256U    /* must be power of two                */
#define RX_BUF_MASK     (RX_BUF_SIZE - 1U)

/* ---------- tweak these for your board / peripheral --------------- */
#define USARTx          USART1
#define USARTx_IRQn     USART1_IRQn
#define USARTx_IRQHandler USART1_IRQHandler
#define USART_CLK_EN()  (RCC->APB2ENR |= RCC_APB2ENR_USART1EN)

/* DMA2 Stream 2, Channel 4 = USART1_RX */
#define DMAx            DMA2
#define DMA_STREAM      DMA2_Stream2
#define DMA_CHANNEL     DMA_CHANNEL_4
#define DMA_IRQn        DMA2_Stream2_IRQn
#define DMA_IRQHandler  DMA2_Stream2_IRQHandler
#define DMA_CLK_EN()    (RCC->AHB1ENR |= RCC_AHB1ENR_DMA2EN)

/* ------------------------------------------------------------------ */
/*  State shared between ISR (producer) and main-loop (consumer)      */
/*                                                                     */
/*  Each variable is written by exactly one context and read by the   */
/*  other, so no lock is needed — just volatile to prevent caching.   */
/*                                                                     */
/*    head     — DMA write position (written ONLY in ISRs)            */
/*    read_pos — consumer read position (written ONLY in uart_rx_read)*/
/* ------------------------------------------------------------------ */
static uint8_t  rx_buf[RX_BUF_SIZE] __attribute__((aligned(4)));
static volatile uint32_t head     = 0;   /* ISR-owned                 */
static uint32_t read_pos = 0;            /* consumer-owned             */

/* ================================================================== */
/*  Initialisation                                                     */
/* ================================================================== */
void uart_rx_init(void)
{
    /* ---- GPIO: USART1 TX/PX on PA9 / PA10 (AF7) ----------------- */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;

    /* PA9  — AF7, alt-func push-pull, very fast, pull-up            */
    GPIOA->MODER  = (GPIOA->MODER & ~GPIO_MODER_MODE9) | GPIO_MODER_MODE9_1;
    GPIOA->OTYPER &= ~GPIO_OTYPER_OT9;                /* push-pull     */
    GPIOA->OSPDRT = 0xFU;                              /* very high spd */
    GPIOA->AFR[1] = (GPIOA->AFR[1] & ~(0xFU << 4)) | (7U << 4);

    /* PA10 — AF7, input with pull-up                                */
    GPIOA->MODER  = (GPIOA->MODER & ~GPIO_MODER_MODE10) | GPIO_MODER_MODE10_1;
    GPIOA->PUPDR   = (GPIOA->PUPDR  & ~GPIO_PUPDR_PUPD10) | GPIO_PUPDR_PUPD10_1;
    GPIOA->AFR[1] = (GPIOA->AFR[1] & ~(0xFU << 28)) | (7U << 28);

    /* ---- Peripherals on ------------------------------------------ */
    DMA_CLK_EN();
    USART_CLK_EN();

    /* ---- DMA: circular, byte-level, peripheral→memory ------------ */
    DMA_STREAM->CCR  = 0;                    /* disable while configuring */
    DMA_STREAM->CR   = 0;

    DMA_STREAM->CCNP = 0;

    DMA_STREAM->CMAR = (uint32_t)rx_buf;     /* memory address            */
    DMA_STREAM->CNDTR = RX_BUF_SIZE;         /* transfer count             */

    DMA_STREAM->CCR  =
        DMA_SxCR_EN                 |
        DMA_SxCR_CIRC               |   /* ← circular mode                */
        DMA_SxCR_MINC              |   /* increment memory pointer        */
        (uint32_t)DMA_CHANNEL << 25 |   /* channel 4                     */
        DMA_SxCR_DIR_PIE           |   /* peripheral → memory            */
        (7U << 6)                  |   /* MBurst8 for FIFO threshold     */
        (3U << 0);                      /* FTHRF = full-3/4 (or adjust)  */

    DMA_CLK_EN();  /* redundant, kept for clarity */

    /* ---- NVIC: DMA stream interrupt ------------------------------ */
    NVIC_SetPriority(DMA_IRQn, 1);
    NVIC_EnableIRQ(DMA_IRQn);

    /* ---- USART ---------------------------------------------------- */
    /* 115200 baud @ 16 MHz APB2 (typical for many F4 boards)         */
    USARTx->BRR = 16000000U / 115200U;      /* adjust for your clock!   */

    USARTx->CR1 =
        USART_CR1_UE          |
        USART_CR1_RE          |
        USART_CR1_TE          |
        USART_CR1_RXNEIE      |
        USART_CR1_IDLEIE      |   /* ← idle-line interrupt             */
        (7U << 28);                /* 7 = oversampling (8n)            */

    USARTx->CR3 =
        USART_CR3_DMAR;         /* DMA requests enabled on RX          */

    /* ---- DMA half-transfer & transfer-complete interrupts --------- */
    DMA_STREAM->CCR |=
        DMA_SxCR_TCIE          |   /* Transfer Complete                 */
        DMA_SxCR_HTIE;             /* Half Transfer                     */

    head     = 0;
    read_pos = 0;
}

/* ================================================================== */
/*  Public API                                                         */
/* ================================================================== */

/**
 * @return Number of bytes available for reading (new data not yet consumed).
 *
 * Reads `head` once into a local so the arithmetic is consistent even if
 * an ISR fires between two loads.
 */
size_t uart_rx_available(void)
{
    uint32_t h = head;               /* single atomic load on Cortex-M4 */
    uint32_t diff = h - read_pos;   /* unsigned wrap handles rollover  */
    return (size_t)(diff & RX_BUF_MASK);   /* mask to valid range       */
}

/**
 * @brief Copy up to `max` received bytes into `dst`.
 * @return Number of bytes actually copied.
 *
 * Safe to call from main loop while ISRs may fire at any time because:
 *  - `head` is only written by the ISR (single producer)
 *  - `read_pos` is only written here   (single consumer)
 *  - On Cortex-M4 aligned 32-bit loads/stores are atomic
 */
size_t uart_rx_read(uint8_t *dst, size_t max)
{
    uint32_t h = head;                              /* snapshot          */
    uint32_t avail = (h - read_pos) & RX_BUF_MASK;

    if (max > avail) {
        max = avail;
    }

    for (size_t i = 0; i < max; i++) {
        dst[i] = rx_buf[(read_pos + i) & RX_BUF_MASK];
    }

    read_pos = (read_pos + (uint32_t)max) & RX_BUF_MASK;
    return max;
}

/* ================================================================== */
/*  Interrupt Handlers                                                 */
/* ================================================================== */

/**
 * DMA Stream 2 ISR — handles half-transfer and transfer-complete.
 *
 * In circular mode CNDTR keeps counting down from RX_BUF_SIZE.
 *   - HTIF fires when CNDTR reaches the half (128).
 *   - TCIF fires when CNDTR reaches 0 and reloads to RX_BUF_SIZE.
 *
 * The DMA write position is always:
 *      buf_size − CNDTR
 * which naturally gives 0..255 without needing any special wrap logic.
 */
void DMA_IRQHandler(void)
{
    uint32_t isr = DMA_STREAM->ISR;

    /* ---- Half-transfer complete ---------------------------------- */
    if (isr & DMA_LISR_HTIF) {
        DMA_STREAM->IFCR = DMA_LISR_HTIF;          /* clear flag         */

        /* CNDTR == 128 at this point → position = 256 − 128 = 128     */
        head = RX_BUF_SIZE - DMA_STREAM->CNDTR;
    }

    /* ---- Transfer complete (buffer full, wrapped) ---------------- */
    if (isr & DMA_LISR_TCIF) {
        DMA_STREAM->IFCR = DMA_LISR_TCIF;          /* clear flag         */

        /* CNDTR has just reloaded to RX_BUF_SIZE → position = 0        */
        head = 0;
    }
}

/**
 * USART1 ISR — handles IDLE line detection.
 *
 * When the line goes idle after receiving at least one byte, an IDLE
 * interrupt fires.  At that instant every byte DMA has transferred is
 * sitting in rx_buf, and CNDTR tells us exactly how many bytes remain
 * to be transferred (i.e. how far into the buffer we are).
 */
void USARTx_IRQHandler(void)
{
    if (USARTx->SR & USART_SR_IDLE) {
        /* Read DR to clear the IDLE flag (IDLE seq: read SR then DR) */
        (void)USARTx->DR;

        /* Update head from current DMA position                      */
        head = RX_BUF_SIZE - DMA_STREAM->CNDTR;
    }

    /* ORE / NE / FE — optional error handling can go here           */
}
```

---

## How the DMA Write Position Is Computed

### 1. Deriving position from CNDTR

In circular mode, `DMA_Streamx->CNDTR` counts **down** from `RX_BUF_SIZE` to 0, then reloads automatically. At any instant:

```
DMA write position = RX_BUF_SIZE − CNDTR
```

| CNDTR value | Position | Meaning                    |
|-------------|----------|----------------------------|
| 256         | 0        | just reloaded (start)      |
| 128         | 128      | half-transfer point        |
| 1           | 255      | last byte before wrap      |
| 256         | 0        | wrapped back to start      |

This formula is evaluated **inside the ISRs** and stored in `head`.

### 2. Why three interrupt sources?

| Interrupt | When it fires | Purpose |
|-----------|---------------|---------|
| **DMA HT** (half-transfer) | CNDTR reaches half (128 bytes transferred) | Updates head to midpoint so consumer can drain the first half before DMA overwrites it |
| **DMA TC** (transfer complete) | CNDTR reaches 0 and reloads | Updates head to 0 — buffer has fully wrapped |
| **UART IDLE** | RX line goes idle after ≥1 byte received | Captures *partial* transfers: if only 37 bytes arrived, neither DMA interrupt fires. IDLE tells us the latest valid data position |

The IDLE interrupt is the key to handling short / bursty messages. Without it you would only learn about new data at the 128-byte or 256-byte boundaries.

### 3. Wraparound handling

**Buffer indexing** uses a bitmask:

```c
index = position & (RX_BUF_SIZE - 1);   // equivalent to % 256
```

Since `RX_BUF_SIZE` is a power of two, this compiles to a single AND instruction and naturally wraps from 255 → 0.

**Available-bytes computation** uses unsigned arithmetic:

```c
uint32_t diff = head - read_pos;    // unsigned subtraction
size_t avail = diff & RX_BUF_MASK;  // clamp to [0, 255]
```

On Cortex-M4, `uint32_t` subtraction wraps modulo 2³². If `head = 5` and `read_pos = 250`, the unsigned result is `5 - 250 = 0xFFFFFF0F`. Masking with `0xFF` gives **11** — exactly the number of bytes between position 250 and position 5, having wrapped through the buffer boundary.

```
Buffer:  [0] [1] ... [4] [5] ... [249] [250] [251] ... [255]
                          ▲                        ▲
                       head=5                  read_pos=250
                          
Available = (5 - 250) & 0xFF = 11 bytes  ✓
```

### 4. Lock-free safety

| Variable | Written by | Read by | Synchronization |
|----------|-----------|---------|-----------------|
| `head` | ISRs only | `uart_rx_available()`, `uart_rx_read()` | Single 32-bit aligned load is atomic on Cortex-M4; `volatile` prevents compiler caching |
| `read_pos` | `uart_rx_read()` only | ISRs do **not** read it | No race — consumer is the sole writer |

The driver follows the classic **single-producer / single-consumer ring buffer** pattern:

1. The ISR snapshots nothing from `read_pos`, so it never blocks or spins.
2. The consumer snapshots `head` once into a local variable, then copies data. Even if an ISR updates `head` mid-copy, the consumer's snapshot remains consistent and no bytes are corrupted (the DMA won't overwrite unread bytes until it wraps all the way around — 256 bytes of slack).
3. The only lossy scenario is **buffer overflow**: if more than 256 bytes arrive between two calls to `uart_rx_read()`, the DMA will overwrite unconsumed data and `head` will lap `read_pos`. Detect this by checking `(h - read_pos) > RX_BUF_SIZE` (though with the mask it wraps, so in practice you lose exactly the amount of over-write). For most applications a 256-byte buffer with prompt main-loop draining is sufficient; increase to 512 or 1024 if needed.