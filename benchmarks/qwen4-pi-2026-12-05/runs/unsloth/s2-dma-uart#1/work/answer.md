# UART RX driver design notes (see `answer.c`)

## Architecture

USART2 RX → DMA1 Stream 2 Ch 4 in **circular** mode → 256-byte buffer
`g_rxbuf`. The DMA hardware continuously overwrites the buffer and its own
write pointer lives in `DMA_Stream->CNDTR` (bytes *remaining*). The driver
never touches the buffer from ISR code except to publish positions; the
consumer copies data out via the SPSC API.

Two interrupt sources decide **when** new data is available:

- **DMA HT / TC interrupts** — fire at byte 128 and byte 256 (which, in
  circular mode, reloads back to 0). These are the "bulk arrived" events.
- **USART IDLE interrupt** — fires when the RX line has been idle for one
  character time. This catches the *tail* of a transmission: bytes that
  arrived but didn't fill up to a 128/256 boundary. Without IDLE, short
  messages would sit invisible in the buffer until enough bytes accumulated.

## Computing the DMA write position

The DMA owns the real write pointer, exposed as `CNDTR` = bytes still to
transfer in the current pass of the circular buffer. Since the buffer is
256 bytes and `CNDTR` reloads to 256 on every TC:

```
written_in_this_pass = RXBUF_SIZE - CNDTR
```

That value (0…256) *is* the hardware's write offset within `g_rxbuf`.
On every HT/TC/IDLE interrupt the producer ISR does:

```c
g_wr_head = RXBUF_SIZE - DMA_STREAM->CNDTR;
```

So `g_wr_head` is the software-visible producer index. I use **monotonic
unbounded counters** internally rather than wrapped buffer indices:
`g_wr_head` (producer/ISR-owned) and `g_rd_tail` (consumer-owned) are
`uint32_t` and only ever increase; the buffer position is derived with
`index & 255`.

## Wraparound handling

1. **Buffer indexing:** all reads/writes into `g_rxbuf` use
   `(tail & RXBUF_MASK)` and copy in up to two runs — from `start` to the
   end of the buffer, then from 0 — because a read may straddle the wrap
   point. The mask works because the buffer size is a power of two.

2. **Available-bytes arithmetic:** `avail = g_wr_head - g_rd_tail` using
   unsigned 32-bit subtraction. This is wrap-safe by C semantics: even if
   the counters wrap past 2³², the difference is correct as long as fewer
   than 2³² bytes are in flight.

3. **Producer/consumer ordering (lock-free correctness):** the producer
   only *writes* `g_wr_head` and only *reads* `g_rd_tail`; the consumer
   only writes `g_rd_tail`. Both are 32-bit aligned words, so each load
   and store is atomic on Cortex-M4 — no critical sections. A stale read
   of the *other* side's index is always conservative: the consumer may
   see an older `g_wr_head` (reports fewer bytes than actually available,
   fixed on the next call) but never a newer one, so it can never copy
   bytes the DMA hasn't committed yet. On the producer side, a stale read
   of `g_rd_tail` only affects overrun detection, which is inherently
   best-effort. A `__DMB()` after publishing `g_wr_head` / after copying
   out prevents the head store from being observed before the buffer
   contents it protects.

4. **Overrun (DMA laps the consumer):** if the consumer is slower than
   115200×N baud and doesn't drain a full 256 bytes, the DMA overwrites
   unread data. `uart_rx_available()`/`uart_rx_read()` detect
   `avail > RXBUF_SIZE` and resynchronize by advancing `g_rd_tail` to
   `head - RXBUF_SIZE`, dropping the oldest data — the consumer always
   sees the newest bytes rather than torn/stale ones.

## ISR flow

- `DMA1_Stream2_IRQHandler`: on HT → publish head (first 128 B valid);
  on TC → publish head (buffer wrapped/full); error flags are cleared and
  the stream is re-armed.
- `USART2_IRQHandler`: on `IDLE` → clear via SR1/SR2 reads and publish
  head so the partial-fill tail becomes visible immediately.

## Usage

```c
uart_rx_init();
while (1) {
    uint8_t tmp[64];
    size_t n = uart_rx_read(tmp, sizeof tmp);
    if (n) process(tmp, n);
}
```

`uart_rx_available()` is provided for callers that want to size their
reads first; `uart_rx_read()` is safe to call from the main loop at any
time while ISRs fire.