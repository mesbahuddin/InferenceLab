# UART DMA Circular RX Driver — Design Notes

The code is in `answer.c`. It targets STM32F4 at register level (CMSIS +
device header only, no HAL), wiring USART1_RX to DMA2 Stream2 Channel4 into
a 256-byte buffer running in **circular mode**.

## Architecture

- **Producer:** the DMA hardware. It is enabled once at init and *never
  stopped*. It copies bytes from `USART1->DR` to `rx_buf`, incrementing the
  memory address, and in circular mode reloads `NDTR` with 256 on every wrap.
- **Consumer:** `uart_rx_read()`, called from the main loop.

Interrupts:
- **DMA HT (half transfer):** fires when the DMA has written 128 bytes since
  the last reload — i.e. the write pointer has crossed the halfway mark.
- **DMA TC (transfer complete):** fires on each wrap (buffer full).
- **UART IDLE:** fires when the RX line has been idle for one character time
  after at least one byte — the classic "end of packet" signal.

In this polling design the ISR handlers only clear flags/count events; the
application notices new data by calling `uart_rx_available()`. The IDLE
interrupt is the hook where you would instead signal "a complete frame has
arrived" (e.g. set a flag, wake a task).

## Computing the DMA write position

The DMA's write offset inside the buffer is derived directly from hardware:

```
wr_pos = RXBUF_SIZE - DMA->NDTR
```

`NDTR` is the *remaining* transfer count. It counts down from 256 to 0 and,
in circular mode, is reloaded to 256 by the DMA at each wrap. So:

- `NDTR == 256` → nothing written yet → `wr_pos = 0`
- `NDTR == 128` → halfway filled (HT just fired) → `wr_pos = 128`
- `NDTR == 0`   → just wrapped → `wr_pos = 256`, i.e. physically index 0

Because `wr_pos` is computed on the fly from `NDTR` rather than kept as a
shadow variable updated in ISRs, there is exactly **one writer** (the DMA)
and no cached copy that could be stale or race.

## Wraparound handling

Two mechanisms make wraparound trivial:

1. **Power-of-two size.** With 256 bytes, the physical index is just
   `pos & 255` (a mask, no modulo/division). The consumer loop copies in
   chunks bounded by the physical buffer end:
   ```c
   chunk = RXBUF_SIZE - idx;            /* bytes until physical end */
   ...
   idx = (idx + chunk) & RXBUF_MASK;    /* wraps to 0 automatically */
   ```
   so a read that straddles the buffer end is handled by simply continuing
   at index 0 — no special case.

2. **Virtual (unbounded) read cursor.** `rd_pos` is a monotonically increasing
   32-bit counter; the physical index is `rd_pos & RXBUF_MASK`. "Available"
   bytes is then a plain unsigned subtraction:
   ```c
   avail = (uint32_t)(wr_pos - rd_pos);   /* wrap-safe by definition */
   ```
   This is the standard SPSC trick: if the producer and consumer counters are
   allowed to wrap independently (2^32 range) and only differ by < 2^31, the
   subtraction gives the exact distance even across the ring boundary.

   Overflow case: if the consumer lags a *full* 256-byte lap, `wr_pos -
   rd_pos` under-wraps to a huge value (> 256). The driver detects this,
   increments `uart_rx_overflow`, and resynchronizes `rd_pos = wr_pos`
   (discarding the overwritten bytes) so the API stays consistent.

## Why it is lock-free and interrupt-safe

- Exactly one writer per variable:
  - write position: hardware (`NDTR`), read only by the consumer;
  - read cursor `rd_pos`: written only by the consumer, never by any ISR.
- The consumer reads bytes in the region `[rd_pos, wr_pos)` — bytes the DMA
  has *already* written and will not touch again until the producer laps a
  full buffer ahead (detected by the overflow guard).
- `uart_rx_read()` snapshots `NDTR` once at entry, so the write position
  cannot change underneath the copy loop in a harmful way (the DMA only ever
  appends beyond `wr_pos`).
- On Cortex-M4 all 32-bit loads/stores are atomic; the `dmb` before the final
  `rd_pos` store is defensive ordering insurance so the data copies are
  published before the cursor advances.
- ISRs do not touch `rd_pos`, so there is no shared mutable state between
  interrupt context and the main loop other than the single-producer/single-
  consumer positions above.

## Using the IDLE / HT / TC interrupts

If you want event-driven instead of polling consumption, move the copying
into the handlers:

- **HT/TC** tell you a contiguous half or the whole ring has been filled;
  with the virtual-cursor scheme above you can still just compute the
  distance and copy.
- **IDLE** tells you a packet boundary: after IDLE, everything in
  `[rd_pos, wr_pos)` is one complete message (typical for AT-style commands,
  protocol frames terminated by gaps).

Keeping handlers minimal (clear flags + counters) and letting the main loop
poll `uart_rx_available()` is the most robust choice, because it avoids
re-entrancy questions entirely; the interrupts then serve as latency
reducers / packet-boundary signals rather than data movers.

## Notes / adaptation points

- Change the UART, DMA stream, channel, and pin defines at the top of
  `answer.c` for USART2/3/6 etc.
- `uart_rx_init(pclk, baud)` computes `BRR = pclk / baud`; use your actual
  APB clock and, for exact baud rates, the oversampling-16 fractional
  encoding if needed.
- The driver assumes only one consumer (the main loop). If multiple consumers
  are added, replace the cursor with a proper MPMC queue or protect it.