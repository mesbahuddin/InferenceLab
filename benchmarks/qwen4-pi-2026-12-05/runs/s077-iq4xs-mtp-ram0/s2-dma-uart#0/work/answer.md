# UART DMA Circular Receive Driver — Design Notes

## Architecture

- **USART1 → DMA2 Stream2 Channel4**, peripheral→memory, **circular mode**,
  byte-wide on both sides, into a **256-byte** buffer `rx_buf`.
- The DMA runs forever; it is never stopped or reprogrammed, so the buffer
  is a true circular ring shared between one producer (DMA hardware) and
  one consumer (`uart_rx_read`, called from the main loop).
- Interrupt sources that signal "new data":
  - **DMA HT (half transfer)** — 128 bytes since init/last wrap
  - **DMA TC (transfer complete)** — buffer wrapped (or a second 128 B)
  - **USART IDLE** — receiver saw a silence gap, so a short packet has
    fully arrived even though no DMA boundary was crossed

## Computing the DMA write position

`DMA_Stream->NDTR` counts **down** from the reload value as bytes are
transferred. Therefore at any instant:

```
write_pos = RX_BUF_SIZE - DMA2_Stream2->NDTR      // 0..256, i.e. bytes
                                                      written since stream start
```

Since the stream is never reloaded/restarted, `write_pos` is a **monotonic
unbounded-ish counter modulo 256**: it counts total bytes ever written and
only wraps every 256 bytes.

To make this usable cheaply in the consumer, the ISRs snapshot it:

```c
static volatile uint32_t rx_tail;   // published by IDLE/HT/TC ISRs
static inline uint32_t dma_pos(void) {
    return RX_BUF_SIZE - DMA2_Stream2->NDTR;
}
```

Each interrupt handler only does `rx_tail = dma_pos();`. The consumer never
reads `NDTR` itself — it trusts the last published snapshot. This is fine
for two reasons:

1. A 32-bit aligned volatile word read/write is atomic on Cortex-M4, so
   `rx_tail` can be read from the main loop with torn-read immunity.
2. If new data arrived but no interrupt fired yet, `uart_rx_available()`
   simply reports the older snapshot — data is still safely in the ring
   and will be picked up (the IDLE interrupt guarantees it eventually fires).

## Ring indices and wraparound

Both sides keep **monotonic 32-bit counters** (`rx_rd` for the consumer,
`rx_tail`/`dma_pos` for the producer side). The actual buffer offset is
always `counter & 255` (RX_BUF_SIZE is a power of two, so masking = modulo).

Available bytes:

```c
avail = (uint32_t)(wr - rd);      // unsigned subtraction handles
                                  // counter wraparound automatically
```

Because unsigned 32-bit arithmetic is modulo 2³², `wr - rd` yields the
correct byte count even when `rd` or the DMA counter rolled over — the same
technique as Linux kfifo. (Strictly, the counter can differ by up to 2³²
before ambiguity, versus 256 for the masked form; the mask `& RX_BUF_MASK`
is applied where needed. In practice ISRs publish at least every half
buffer, so skew is bounded by ring size.)

Consumption:

```c
start = rd & RX_BUF_MASK;
for (i = 0; i < max; i++)
    dst[i] = rx_buf[(start + i) & RX_BUF_MASK];
rx_rd += max;                     // monotonic
```

The `& RX_BUF_MASK` inside the loop makes wraparound seamless — reading
across the end of the buffer continues at index 0.

## Why this is lock-free and race-safe

Single-producer / single-consumer queue invariants:

- **Consumer owns `rx_rd`** — only `uart_rx_read()` writes it; ISRs never
  touch it.
- **Producers own `rx_tail`** — only ISRs write it (they may race each
  other, but they only write the *same* value: the current DMA position,
  which is monotonically non-decreasing between wraps, so last-writer-wins
  is harmless).
- The consumer reads the producer index once at entry, copies at most
  `avail` bytes, then advances `rx_rd`. It never overwrites the producer's
  region because `avail` bounds it.
- **Overflow policy**: if the main loop stalls longer than one full buffer,
  the DMA wraps and silently overwrites the oldest unread data. The
  `avail` computation saturates at 255 (masked difference), so the consumer
  detects data loss but memory safety is preserved — no torn or OOB reads.
- No interrupts are disabled, no critical sections, no `volatile` misuse:
  each shared variable is a single 32-bit aligned word, accessed by exactly
  one writer.

## Why all three interrupts?

- **HT + TC (circular)**: detect bulk arrivals and buffer wrap, keeping
  `rx_tail` fresh so the consumer can drain fast streams.
- **IDLE**: essential for short messages. If a 5-byte burst arrives, no HT
  or TC fires, but the line goes idle and the IDLE ISR fires, publishing
  the tail so `uart_rx_available()` sees the bytes. Clearing IDLE requires
  the `SR` read + `DR` read sequence done in the handler.

The DMA keeps writing after IDLE (circular mode continues), so no data is
lost while the consumer processes a completed packet.