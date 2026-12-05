# UART RX driver — DMA circular + IDLE, lock-free SPSC

See `answer.c` for the implementation (STM32F4, USART1 / DMA2 Stream2,
register-level, no HAL).

## DMA write position and wraparound

### The write index is derived from hardware, never cached

The DMA runs in **circular mode** over a fixed 256-byte buffer. On an
STM32F4 DMA stream, `CNDTR` (DMA2_Stream2->CNDTR) always holds the
number of bytes **remaining** until the stream wraps back to address 0
of the buffer (in circular mode it auto-reloads with the initial value
on every complete wrap). Therefore the current DMA write position is:

```
write_pos = (BUF_SIZE - CNDTR) & 255      /* BUF_SIZE = 256 */
```

Key consequences:

- The write index is **always available and always correct**, whether
  read from the main loop or an ISR — no producer-side bookkeeping can
  get lost or race.
- The buffer size is a **power of two**, so masking (`& 255`) replaces
  modulo; `head` is a `uint16_t` kept in `0..255`.

### Wraparound handling for the reader

The consumer keeps a single index `head` (its next unread byte). The
classic circular-buffer relation gives the amount of data:

```
avail = (uint16_t)(write_pos - head)      /* unsigned 16-bit arithmetic
                                              handles the wrap for free:
                                              3 - 250 == 9 mod 65536, and
                                              masking to 8 bits later is
                                              the same as mod 256 */
```

Because the producer never writes `head` and the consumer never reads
`CNDTR`-derived *stored* state, the SPSC "single writer / single reader,
monotonic indices" invariant holds with **no locks and no atomics**:

- `head` is written only by `uart_rx_read()` (main loop).
- `write_pos` is a live hardware read (16 bits → single LDR on M4, atomic).
- The consumer reads `write_pos` **before** `head`, so it can only ever
  see *more* data than a moment ago, never less — `avail` never
  over-counts, it can only be momentarily stale-low, which is safe.

When a `uart_rx_read()` spans the end of the buffer, the copy is split:

```
first = 256 - head;                    /* bytes up to the wrap point   */
if (n <= first)  memcpy(dst, &buf[head], n);
else { memcpy(dst, &buf[head], first);
       memcpy(dst + first, &buf[0], n - first); }
head = (head + n) & 255;               /* may have wrapped — fine */
```

An `avail` value larger than 255 (possible only if more than a full
buffer arrived since the last read, i.e. the DMA lapped the consumer)
simply yields the whole buffer; the driver detects this case by noting
`avail >= 256` — overruns are also flagged by hardware `ORE`, and the
256-byte buffer at 115200 baud gives ~22 ms of slack, so the consumer
just needs to keep up (or the buffer can be enlarged, keeping it a
power of two).

## Role of the interrupts

The ISRs do **not** copy data — the DMA has already deposited every
byte in the circular buffer. They are *data-arrival notifications*:

- **DMA HT / TC interrupts** (`DMA_SxCR.HTIE/TCIE`): fire at the
  buffer midpoint and at each wrap. They tell the app "half/full of
  the buffer has turned over" — useful for high-rate flow control or
  for triggering a batch callback, and they guarantee that even if the
  line never goes idle, wrap events are still observed.
- **USART IDLE interrupt** (`CR1.IDLEIE`): fires when the RX line has
  been idle for one character time after reception — the natural
  "end of frame/burst" signal for variable-length messages.

Each handler just clears its flag (write-1-to-clear `LIFCR` / read of
`SR`) and optionally invokes a user callback. Keeping ISRs minimal is
deliberate: at 115200 baud the buffer wraps in ~22 ms, so any slow ISR
code would eat into the overrun margin. Note the IDLE handler must
**not** read `UART->DR` — with DMA enabled, DR is the DMA's to read; a
software read would steal the next byte.

## API

```c
size_t uart_rx_available(void);              /* bytes ready to read */
size_t uart_rx_read(uint8_t *dst, size_t max); /* consumes up to max */
```

`uart_rx_read()` may be called from the main loop at any time while
the DMA and both interrupt sources are live; it is safe because it only
reads hardware state plus its own private index.