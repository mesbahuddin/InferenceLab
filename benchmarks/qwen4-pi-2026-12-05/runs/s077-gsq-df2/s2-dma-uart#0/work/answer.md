# UART DMA RX driver (STM32F4, register-level) — explanation

See `answer.c` for the full implementation. Configuration used: **USART1**
(PA9/PA10), **DMA2 Stream 2, Channel 4** (the fixed DMAMUX request line for
`USART1_RX`), buffer = 256 bytes.

## 1. Data path

`USART1->CR3 |= USART_CR3_DMAR` makes the RX data register feed the DMA
directly, so **every received byte lands in `rx_buffer` immediately** — no
byte is ever held in the UART's single RDR slot. The DMA stream is set to
**circular mode** with `NDTR = 256`, so it fills the buffer, wraps, and keeps
going forever.

## 2. How the DMA write position is computed

The key idea: **never shadow the write pointer in software.** The DMA
hardware itself is the authoritative write index, exposed as `CNDTR`
(current data number = bytes remaining before wrap). In circular mode
`CNDTR` counts down on every received byte, so at any instant:

```
write_pos = (RX_BUF_SIZE - DMA2_Stream2->CNDTR) & 255
```

- `CNDTR = 256` (nothing received yet) → `write_pos = 0`
- `CNDTR = 128` (half a buffer received) → `write_pos = 128`
- `CNDTR = 0` (buffer just wrapped) → `(256 - 0) & 255 = 0`

Why this is race-free:

- A 32-bit register read on Cortex-M4 is a single atomic load, so even while
  the DMA is writing bytes, `dma_write_pos()` returns a *consistent snapshot*
  of one instant in time.
- The consumer only ever copies bytes **behind** that snapshot, and the DMA
  only ever writes **ahead** of it. The two never touch the same byte during
  one read, so no critical section and no interrupt masking is needed.
- The consumer index `rx_cons_idx` has exactly one writer (`uart_rx_read`,
  called from the main loop), exactly one reader context, and is a
  naturally-atomic 32-bit aligned word — the textbook lock-free SPSC pattern.

If instead you tracked the write position in the DMA HT/TC interrupts, you
would have a window between "hardware wrote byte N" and "ISR ran" where the
software pointer is stale; deriving it from hardware removes that class of bug
entirely. (The HT/TC ISRs are still used as *notifications*, per the task.)

## 3. Available-bytes computation and wraparound

`uart_rx_available()` = `(write_pos - cons_idx) & 255` — a modular
subtraction that is correct regardless of how many times either index has
wrapped, because the buffer size is a power of two and both indices are kept
mod 256.

Effective capacity is **255 bytes**, not 256: with mask arithmetic, a full
ring (256 pending) is indistinguishable from an empty one. The API therefore
guarantees at most 255 bytes pending; the consumer must drain faster than the
line delivers. (If the consumer stalls long enough for 256 bytes to arrive,
the DMA silently overwrites the oldest byte — the standard, documented
trade-off for this design; the UART ORE flag / event bits give a hint if it
happens.)

`uart_rx_read(dst, max)` handles wraparound with a **two-segment copy**:

```c
pos   = cons & 255;              /* start index              */
first = min(n, 256 - pos);       /* bytes until end of buffer */
memcpy(dst,     &rx_buffer[pos], first);       /* segment 1 */
memcpy(dst+first, &rx_buffer[0], n - first);   /* segment 2, if it wrapped */
```

Then the consumer index is published with one store:
`rx_cons_idx = (cons + n) & 255`.

## 4. Interrupts

- **DMA HT / TC (Stream 2 ISR):** in circular mode they fire every 128 / 256
  bytes. They carry no data-state responsibility — they just set a `rx_events`
  bit (`RX_EVT_DATA`) so the main loop or an RTOS task can block/wake instead
  of polling. Flags are cleared via `LIFCR`; a `__DMB()` before exiting makes
  the flag visible.
- **UART IDLE (USART1 ISR):** fires when the line goes quiet after ≥1 byte.
  Because DMA already stored everything, IDLE is purely a **burst/frame
  boundary** signal (wake-up, protocol framing). Cleared with the reference
  sequence: read `SR`, then read `DR`. The ISR also catches `ORE`
  (overrun) and reports it as an error event.

## 5. Init order

Configure the DMA stream (disabled while programming it: `CR = 0`, set
`PAR`/`M0AR`/`NDTR`, then `CR` with `CHSEL=4 | MINC | CIRC | DIR_P2M | HTIE |
TCIE | EN`) **before** setting `UE` on the UART, so the first received byte
already has a DMA home. `DMAR` is set together with `RE/TE/IDLEIE/UE` in
`CR1`/`CR3`. `BRR = (pclk + baud/2)/baud` for 8N1.

## 6. Why the API is safe from the main loop

- Producer: DMA hardware only — writes at the hardware-determined position,
  always ahead of the consumer.
- Consumer: `uart_rx_read()` only — sole writer of `rx_cons_idx`.
- No shared mutable state besides the two indices; both accesses are single
  atomic 32-bit loads/stores. ISRs never touch `rx_cons_idx`, so they cannot
  corrupt the ring; `rx_events` is set-or-only, so even lost wake-ups cannot
  corrupt data (the next poll still sees bytes via `uart_rx_available()`).