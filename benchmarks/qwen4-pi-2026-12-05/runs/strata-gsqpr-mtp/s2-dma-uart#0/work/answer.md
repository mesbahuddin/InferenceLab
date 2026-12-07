# UART DMA RX driver — design notes

## Setup

- USART1 (configurable via macros) with `CR3` bits `DMAR` + `IDLEIE`, plus `RXNEIE`.
- DMA1 Stream 2, Channel 4 (`USART1_RX`), configured in **circular** mode,
  peripheral→memory, memory increment on, 256-byte buffer `rx_buf`.
- DMA interrupts enabled: **HT** (half transfer, 128 bytes) and **TC**
  (transfer complete, buffer wrapped). NVIC also enables the UART IRQ for **IDLE**.

## Computing the DMA write position (the "head")

The DMA counter `DMA->CNDTR` counts **down** from the reload value (256) to 0,
then reloads because of circular mode. Therefore, at any moment the number of
bytes the DMA has written into the buffer since it started is:

```
bytes_written = 256 - DMA->CNDTR
head (current write offset) = (256 - DMA->CNDTR) & 255
```

Reading `CNDTR` is a single 32-bit load; on Cortex-M4 aligned 32-bit loads are
atomic, so the snapshot is consistent even while the DMA is writing. That is
the key to the lock-free design: **the head is not stored in software at all —
it is derived from hardware state.** The only software-owned variable is `tail`,
the consumer's read cursor, which is written exclusively by `uart_rx_read()`
called from the main loop (single consumer). No other writer exists, so no
lock or critical section is needed.

## Wraparound handling

Two wraparound mechanisms are used:

1. **Hardware wrap**: circular mode means when `CNDTR` hits 0 it reloads with
   256 and the DMA continues at offset 0, overwriting the oldest data.
2. **Software wrap**: because the buffer size is a power of two, offsets are
   computed with an AND mask instead of a modulo:

```
pos = (pos + 1) & 255;          // advance, wrapping 255 -> 0
avail = head - tail;            // unsigned modular subtraction
```

`head` and `tail` are kept as full-range counters masked with `RX_BUF_MASK`
(255), so `head - tail` in unsigned arithmetic gives the exact number of
readable bytes even when `head < tail` (i.e., the read cursor has wrapped past
the write cursor). This subtraction is correct as long as fewer than 256
bytes are unread at once; if the consumer falls a full buffer behind, the DMA
has overwritten old data and the difference saturates gracefully (it can't go
negative — it just reports less data, losing the oldest bytes, which is the
standard SPSC drop-oldest policy).

## Role of the interrupts

The **data path does not depend on any interrupt** — the DMA writes the buffer
and the consumer derives availability from `CNDTR`. The interrupts serve as
"new data" notifications:

- **IDLE-line interrupt (USART)**: fires when the line goes idle after at least
  one byte, signaling the tail end of a received frame. Handler clears IDLE by
  the standard `read SR, read DR` sequence and also drains any RXNE/ORE bytes
  into the DR so framing/overrun flags don't latch.
- **DMA HT / TC (stream)**: HT fires when half the buffer (128 bytes) has been
  written; TC fires each time the circular buffer wraps. Both handlers just
  acknowledge (`IFCR`) the flags; in a low-power design these would wake the
  CPU from Sleep/Stop and trigger a read.

## Safety of `uart_rx_read()` while interrupts fire

- The ISR handlers never touch `rx_buf`, `head`, or `tail`; they only clear
  flags. So there is no shared-state race between main loop and ISRs.
- `tail` is only ever written by `uart_rx_read()` (single consumer) and read
  only via the same single consumer. `head` comes from hardware `CNDTR`.
- Worst-case race: the DMA may advance while we compute `avail`; that only
  makes the reported count slightly stale-conservative, never over-reports,
  so `uart_rx_read()` can never read un-written bytes.
- On overflow (consumer more than 256 bytes behind), the DMA silently
  overwrites the oldest bytes — memory-safe because the consumer never
  indexes outside the 256-byte mask window.

## API

```c
size_t uart_rx_available(void);              /* bytes readable now */
size_t uart_rx_read(uint8_t *dst, size_t max); /* copies up to max bytes, returns count */
```

Both are O(n) simple copies, callable from the main loop with interrupts on.