# UART RX driver — design explanation

## Overview

`answer.c` implements a register-level (no HAL) STM32F4 USART1 receive driver
using **DMA2 Stream 5 / Channel 4** in **circular mode** into a **256-byte**
static buffer. Detection of new data uses the DMA **half-transfer (HT)** and
**transfer-complete (TC)** interrupts plus the USART **IDLE-line** interrupt.
The consumer API (`uart_rx_available()` / `uart_rx_read()`) is lock-free and
safe to call from the main loop while all interrupts and the DMA are active.

## Computing the DMA write position

The key trick: **the write position is never maintained in software.** The DMA
hardware owns a down-counter register, `NDTR`, which decrements by 1 for every
byte transferred. Since the stream runs in circular mode with `NDTR` initialized
to 256, the current write index inside the buffer is always derivable:

```c
uint32_t ndtr = DMA2_Stream5->NDTR;
uint32_t widx = (RX_BUF_SIZE - ndtr) & 0xFF;   /* DMA write position */
```

- If `NDTR == 256`, the DMA is about to write at offset 0 (start or just after a wrap).
- If `NDTR == 128`, the DMA has written 128 bytes; offset 128 (HT flag fires here).
- If `NDTR == 1`, the DMA is one byte away from wrapping (TC flag fires on the wrap).

Because `NDTR` is a single 32-bit register written by the DMA unit itself,
reading it is an atomic, coherent snapshot — no lock, no critical section, no
memcpy of a "write index" variable. This is what makes the queue genuinely
SPSC lock-free.

The consumer keeps its own private cursor, `rx_read_idx` (0..255), which only
`uart_rx_read()` ever writes. Available bytes:

```c
avail = (widx - ridx) & 0xFF;   /* correct modulo 256 for both wrap cases */
```

This expression is correct for both `widx >= ridx` (normal case) and
`widx < ridx` (consumer lagging behind a wrapped producer), because the mask
turns the 32-bit unsigned subtraction into modulo-256 arithmetic. The maximum
reported availability is 255 in steady state; a true full-buffer (256 unread)
collapses to 0 — the classic SPSC convention of sacrificing one slot to
distinguish full from empty. (Here we can't lose one slot since the DMA owns
the write side, so overflow is handled by the DMA overwriting the oldest data
instead: the consumer then sees the distance wrap and reads the newest data,
dropping stale bytes rather than corrupting them.)

## Handling wraparound

Because 256 is a power of two, indexing wraps with a cheap mask instead of a
branch. Two mechanisms make wraparound invisible to the API caller:

1. **Modular arithmetic on indices.** `rx_read_idx` and `widx` are kept in
   0..255 via `& 0xFF`. Availability uses `(widx - ridx) & 0xFF`, which is
   wrap-invariant.

2. **Two-segment copy inside `uart_rx_read()`.** A read may straddle the
   physical end of the buffer. We copy `min(first, max)` bytes from
   `rx_buf[ridx .. 255]` where `first = 256 - ridx`, then continue from offset 0
   for the remainder. (The code masks every index, which also handles this, but
   the explicit split documents the wrap.) After the copy, the consumer cursor
   advances modulo 256.

3. **The DMA never stops at the end.** In circular mode, on TC the DMA reloads
   `NDTR` to 256 and resumes at offset 0. Nothing needs re-arming — no
   "restart DMA" code, no pause, no lost bytes (as long as the consumer drains
   faster than the UART fills 256 bytes).

## Role of each interrupt

None of the ISRs copy data; they only **notify** the consumer (via a
`rx_notify` flag / semaphore / RTOS wakeup) so it knows work may be pending:

- **DMA HT (half transfer):** DMA is 128 bytes ahead of the start; the consumer
  should drain so it doesn't get lapped. This keeps latency bounded to at most
  half a buffer.
- **DMA TC (transfer complete):** the DMA just wrapped to offset 0. If the
  consumer was slow, some old bytes have already been overwritten; the modular
  arithmetic above tolerates this transparently.
- **USART IDLE:** fires when the RX line goes idle for one character time. This
  catches **short trailing messages** — e.g. a 6-byte burst never triggers HT or
  TC, but IDLE fires ~1 char-time later, so the last fragment is delivered
  promptly instead of waiting for the buffer to fill. The handler clears the
  IDLE flag via `ICR` and sets the notify bit.

We deliberately do **not** enable RXNE in the USART: byte transfer is the DMA's
job, and a software RXNE handler would steal bytes from the DMA.

## Why it is safe from the main loop

- The producer is the DMA hardware; its only shared state is `NDTR` (single-word
  hardware register, atomically updated) and the buffer contents.
- The consumer only reads bytes that `NDTR` shows have already been committed,
  so it never reads a byte mid-DMA-write in a way that matters — and even if a
  byte is being shifted in while read, the availability computation and the
  cursor update remain consistent; the DMA cursor always strictly moves forward.
- `rx_read_idx` is written only by the single consumer (main loop), so no
  read-modify-write races exist. `rx_notify` is a single-word volatile flag —
  a lost wakeup is harmless because availability is always recomputed from
  `NDTR` on demand (the ISR is only an optimization, never the source of truth).
- No mutex, no `__disable_irq()` needed anywhere in the data path.