# UART RX driver design notes (see `answer.c`)

## Architecture

Two buffers, two roles:

1. **DMA circular buffer (256 B, hardware-written).** USART1_RX (DMA2 Stream5,
   channel 4) continuously writes received bytes into `dma_buf` in circular
   mode. The DMA decrements `CNDTR` as it fills; at half and full it fires an
   interrupt and reloads `CNDTR` to 256, seamlessly restarting at offset 0.

2. **Software SPSC ring buffer (512 B, app-visible).** On every DMA
   half/transfer-complete interrupt and every UART **IDLE** interrupt, the ISR
   copies the not-yet-drained region of `dma_buf` into a software ring queue.
   `uart_rx_available()` / `uart_rx_read()` operate only on this software ring.

Why the extra software ring? The DMA buffer is overwritten as the circular
pointer laps. If the application is slow, the DMA would silently clobber
unread data. The ISR-side drain decouples "DMA keep filling" from "app keep
up", and when the app falls too far behind (512 B) we **drop the new bytes
and count them** (`uart_rx_overrun_bytes()`) instead of corrupting old ones.

Why the IDLE interrupt? Half/TC only fire every 128 bytes. A 10-byte burst
would sit in `dma_buf` until the next byte arrives. The IDLE-line interrupt
fires ~1 character time after the line goes quiet, letting the ISR drain the
partial packet immediately. All three sources funnel into the same
idempotent `dma_rx_drain()`.

## Computing the DMA write position

The DMA writes forward through memory while counting **down** in `CNDTR`
(remaining items). Therefore:

```
write_position = RX_DMA_SIZE - DMA2_Stream5->CNDTR;   /* 0..256 */
```

When `CNDTR` reaches 0 (transfer complete), the DMA reloads it with 256 in
circular mode, so the position naturally wraps from "256" back to 0. We
normalize by treating the position as a value in `[0, 256)` read *after* the
interrupt flag is set — the byte that triggered TC was the last one written,
so `CNDTR == 0` is a transient reading and the next observation always gives
a small position again.

The ISR keeps `dma_last_pos` — the position drained last time. New data is
always the interval `(dma_last_pos, pos)` in circular order. This "logical
sequence number vs physical slot" view is what makes wraparound arithmetic
simple and race-free.

## Handling wraparound

Wraparound is handled in two places, both with **chunked copies of at most
two `memcpy`-style loops**:

1. **DMA buffer wrap (position math).** Given `old = dma_last_pos` and
   `pos = SIZE - CNDTR`, the number of new bytes is:

   ```c
   n = (pos > old) ? pos - old : SIZE - old + pos;   /* wrapped case */
   ```

   The copy is split at the buffer end: first `min(n, SIZE - old)` bytes from
   `dma_buf[old]`, then the remainder from `dma_buf[0]`.

2. **Software ring wrap (index masking).** The ring is a power-of-two size,
   and the counters `ring_wr` (producer/ISR) and `ring_rd` (consumer/main)
   are **monotonic**, never reset. The physical slot is `index & (SIZE-1)`.
   Available bytes = `ring_wr - ring_rd` (unsigned subtraction is correct
   even across counter wrap in principle). Every push/pop copies at most two
   chunks split at `SIZE - (index & MASK)`.

## Why `uart_rx_read()` is safe without locks (SPSC)

- **Single producer, single consumer, disjoint ownership.** Only ISRs write
  `ring_wr` and the ring's tail region; only `uart_rx_read()` writes `ring_rd`
  and the head region. No two contexts ever write the same variable, so there
  is no lost-update hazard — the classic requirement for a lock-free SPSC
  queue.
- **Atomic indices on Cortex-M4.** `size_t` is 32-bit and aligned, so a load
  or store of `ring_wr`/`ring_rd` is single-copy atomic. The consumer's
  `ring_wr - ring_rd` read observes a consistent snapshot.
- **Publish-after-data ordering.** Producers copy data first, then execute
  `__DSB()` and publish the new counter; consumers likewise load data before
  advancing their counter (`__DSB()`). This prevents the compiler/CPU from
  reordering "I've seen the new index" ahead of "I've seen the data", which
  is the one memory-ordering subtlety in an SPSC queue. (On a single-core
  M4 with no speculative stores in practice, `volatile` + `__DSB()` is
  sufficient and portable.)
- **ISR pre-emption is fine.** `uart_rx_read()` runs in the main loop and may
  be pre-empted by an ISR. The ISR reads `ring_rd` (the consumer's published
  value) to compute free space; since the consumer only ever advances it,
  the ISR's snapshot is conservative — it can under-use space, never
  over-use it. Conversely, the consumer's snapshot of `ring_wr` is also
  conservative. Overshoot is impossible, so no data is corrupted and at worst
  a byte is reported "not yet available" until the next call.
- **DMA buffer needs no locking:** it is only read inside ISRs, and the two
  DMA IRQ and the USART IRQ all run at the same priority level on the same
  core, so drains are serialized.

## Overflow policy

If the app doesn't drain for >512 bytes, `ring_push()` drops the *incoming*
bytes beyond what fits and increments an overrun counter — the unread data
already queued is never overwritten. (The alternative, overwriting oldest
data, is a valid policy too if newest-data-wins is preferred; it just needs
the consumer to be told data was lost.)

## Initialization summary (`uart_rx_init`)

- Enable GPIOA/DMA2/USART1 clocks; PA10 → AF7, pull-up.
- DMA2 Stream5: `M0AR = dma_buf`, `NDTR = 256`, `CR = CHSEL_4 | CIRC | MINC |
  8-bit peripheral/memory sizes | HTIE | TCIE | EN` (DIR=0 is P2M by reset).
- USART1: `BRR = f_pclk / f_baud` (OVER8 = 0), `CR3 |= DMAR`,
  `CR1 |= RE | TE | IDLEIE | UE`.
- Enable `DMA2_Stream5_IRQn` and `USART1_IRQn`.

Each ISR clears its flags (DMA via `LIFCR`, UART IDLE via the read-SR-then-DR
sequence — the DR read is skipped if `RXNE` is set so DMA never loses a byte)
and calls `dma_rx_drain()`, so the whole driver reduces to: *wherever new data
appears, move it into the SPSC ring; the app pops from the ring whenever it
wants.*