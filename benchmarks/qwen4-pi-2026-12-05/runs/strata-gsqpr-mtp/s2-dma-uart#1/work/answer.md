# UART RX driver design notes (STM32F4, register-level)

See `answer.c` for the full implementation. Key design points:

## Architecture

- USART1 RX is wired to **DMA2 Stream 2, channel 4**, peripheral→memory,
  **circular mode**, 256-byte buffer, 8-bit peripherals. The DMA writes
  bytes continuously; nothing in the interrupt path ever touches the
  application data.
- The 256-byte buffer is a power of two, so all modulo arithmetic reduces
  to `& (RX_BUF_SIZE - 1)`, which is exact across wraparound.

## Computing the DMA write position

In circular mode, the DMA `NDTR` register is decremented by the hardware
on every written byte and reloads with 256 when it reaches 0. Therefore
the current **write position** is derivable at any instant from hardware
state alone:

```
wr_idx = (256 - NDTR) & 255
```

This is the core of the lock-free design: the producer's cursor is never
stored in a variable, so there is nothing to race with the consumer. The
consumer keeps one private cursor `rd_idx`; the producer only "writes" the
NDTR register (via hardware). Each side reads only what the other side
does not modify:

- Consumer reads `wr` (from NDTR), writes `rd_idx`.
- DMA writes memory/NDTR, never reads `rd_idx`.

## Wraparound handling

1. **Ring indexing:** with a power-of-two size, `idx & 255` maps both 0
   and 256 to index 0, so incrementing `rd_idx` with the same mask keeps
   it in range forever — no branch, no overflow concern.

2. **Available-bytes computation:**
   `avail = (wr_idx - rd_idx) & 255`. Unsigned subtraction wraps
   naturally; since the producer can never legitimately overtake the
   consumer by a full buffer (the consumer must drain before DMA laps it —
   guaranteed because circular DMA overwrites the oldest data and the API
   never lets `max > avail`), `avail` is always in `[0, 255]`. A full
   256-byte occupancy is reported as 0 by the mask, but with an SPSC
   drain-per-call API the consumer calls `uart_rx_read()` whenever
   `uart_rx_available() > 0`, so the "full" case never needs to be
   distinguished. (If you needed to distinguish full from empty you would
   use a size+1 ring or keep a snapshot NDTR.)

3. **Split reads:** if the read window crosses the end of the buffer,
   `uart_rx_read()` copies in two contiguous segments — `[rd_idx, 256)`
   then `[0, remaining)` — so no byte-wise modulo is needed in the copy
   loop.

4. **Snapshot consistency:** NDTR is read exactly once per
   `uart_rx_available()` call. Since NDTR only decreases (DMA writes
   forward) and the consumer only consumes bytes that DMA has already
   written, the value read can only get *more* bytes available between
   the snapshot and the copy — it can never lose bytes or read past the
   producer. The worst case is reading a stale (slightly smaller) count,
   which is always safe; the next call picks up the rest.

## New-data detection

- **DMA half-transfer (HT)** fires when NDTR crosses 128, **transfer
  complete (TC)** when it wraps 256→256. In circular mode these fire
  forever and mark "the producer moved across the midpoint / lapped the
  buffer" — classic RTOS-style wakeups (`uart_rx_evt_half`,
  `uart_rx_evt_full`).
- **UART IDLE line interrupt** fires when the RX line has been idle for
  one character time, meaning a variable-length frame just finished. The
  ISR clears `ICR.IDLECF` and bumps `uart_rx_evt_idle`.
- The ISRs do not consume or copy data; they only signal events. The main
  loop calls `uart_rx_read()` and the hardware NDTR does the bookkeeping.

## Safety / correctness points

- Single producer (DMA hardware), single consumer (main loop), no shared
  mutable variables besides `rd_idx` (consumer-only) — hence lock-free
  and safe while interrupts fire.
- `stm32f4xx.h` register names shown are ST's standard CMSIS names; the
  `BRR` example assumes an 84 MHz APB2/USART clock — adjust for your
  clock tree.
- No cache coherency issue on F4 (no D-cache); on an M7/H7 part you would
  place the buffer in a non-cacheable region or invalidate DCache before
  reading.
- DMA FIFO in direct mode (threshold "normal") gives 1-byte granularity;
  `uart_rx_available()` stays byte-exact.
- TE (transfer error) interrupt is cleared but otherwise ignored: in
  circular mode a spurious error must not stop the stream.