# STM32F4 UART + DMA Circular Receive Driver — Design Notes

`answer.c` implements a register-level (no HAL) receive driver for USART1 on an
STM32F4: a 256-byte DMA buffer in **circular mode**, new-data detection via the
**DMA half-transfer (HT)** and **transfer-complete (TC)** interrupts plus the
**UART IDLE-line interrupt**, and a **lock-free SPSC API**:

```c
size_t uart_rx_available(void);
size_t uart_rx_read(uint8_t *dst, size_t max);
```

Configuration assumed: USART1 (PA9/PA10, AF7), 115200 8N1, DMA2 Stream2
Channel4 (the standard USART1_RX mapping), 84 MHz PCLK2. Change the pin/clock
init for other boards.

## Computing the DMA write position

The DMA's remaining-count register (`NDTR`) counts **down** from 256 to 0 and
then reloads (circular mode). So at any instant the hardware write position is:

```
phys = RXBUF_SIZE - NDTR        /* 0..255: index DMA will write next */
```

Every "new data" ISR — IDLE, HT, or TC — takes this snapshot via
`producer_publish()`:

```c
uint32_t phys = RXBUF_SIZE - DMA_S2NDTR;
uint32_t advanced = (uint32_t)(phys - last_phys) & 0xFF;   /* wrap-safe delta */
g_wr += advanced;                                           /* logical index */
```

Rather than incrementally tracking *which* boundary was crossed (fragile if an
interrupt is coalesced or delayed), the ISR asks the hardware directly where
the DMA is. HT and TC fire twice per lap (at byte 128 and at the wrap point),
so they deliver data promptly **in the middle of long bursts that never raise
the IDLE line**; IDLE fires after every reception burst and publishes the
tail bytes DMA'd since the last HT/TC event. Together they guarantee that any
byte is published within one buffer-half or one idle gap.

`g_wr` is a **logical** (free-running) 32-bit byte counter: "how many bytes
have been written since init", modulo 2³². The physical slot is always
`g_wr & 255`.

## Handling wraparound — two levels

**1. Buffer wrap (inside the 256-byte ring).** The consumer maps logical
indices to buffer slots with a mask:

```c
dst[i] = g_buf[(rd + i) & 255];
```

Because 256 is a power of two, the masking folds the logical index back into
the window; when the DMA wraps from byte 255 to byte 0, reads continue
seamlessly. No special case is needed for the copy spanning the end of the
buffer. The producer's wrap-safe delta `(phys - last_phys) & 0xFF` uses the
same trick one level up.

**2. Index wrap (the 32-bit counters).** `g_wr` and `g_rd` are monotonic and
simply wrap mod 2³². "Bytes available" is the unsigned difference:

```c
avail = (uint32_t)(g_wr - g_rd);
```

Unsigned subtraction is correct across every wrap boundary — even when
`g_wr` has passed 2³²−1 relative to `g_rd` — and it has **no full/empty
ambiguity** (unlike a modular head/tail pair that must sacrifice one slot).
The 32-bit counters won't wrap in practice for ~10 TB of data at 115200 baud,
and even if they do, the arithmetic is unaffected.

## Why it is lock-free and ISR-safe

- `g_wr` is written **only in interrupt context**; `g_rd` is written **only in
  `uart_rx_read()`**. Each word has exactly one writer, so no lock is needed.
- The IDLE ISR and the DMA ISR both write `g_wr`, so they are configured at
  the **same NVIC priority**: on Cortex-M, equal-priority ISRs never preempt
  each other, so their read-modify-write of `g_wr` (and of the ISR-private
  `last_phys`) cannot interleave.
- Each shared variable is a single aligned 32-bit word, so loads/stores are
  atomic on Cortex-M4. `uart_rx_available()` and `uart_rx_read()` take one
  snapshot of `g_wr`, copy data, and only then advance `g_rd` — the producer
  never reads `g_rd`, so the consumer is never disturbed by an interrupt
  firing mid-call.
- Memory-ordering caution: on this microcontroller all memory is
  single-issue/strongly observable for normal (non-Device, non-buffered)
  SRAM, so the data copied before `g_rd` is published is visible in order; a
  `__DMB()` before the `g_rd` store can be added defensively if desired.

## Overflow contract

If the consumer fails to drain the buffer within one lap (256 bytes ≈ 22 ms at
115200 baud), the DMA silently overwrites unread data and the availability
count can saturate/wrap — the classic SPSC producer-must-keep-up contract.
No software scheme can recover bytes the hardware overwrote; the fix is a
bigger buffer or a faster consumer.

## Interrupt summary

| Source | Flag | Role |
|---|---|---|
| DMA2 Stream2 | HT (mid-buffer) | publish new data mid-burst; wakes consumer |
| DMA2 Stream2 | TC (buffer wrapped) | publish across the wrap point |
| USART1 | IDLE (`CR2.IDLEIE`) | publish tail of burst; end-of-frame detection |

Flags are cleared by writing 1 to `DMA_LIFCR` (DMA) and by the standard
read-SR-then-DR sequence (USART). The stream is programmed only while
disabled (`EN=0`), stale flags are cleared before enabling, and RXNE is never
enabled — the DMA exclusively services `USART->DR`.