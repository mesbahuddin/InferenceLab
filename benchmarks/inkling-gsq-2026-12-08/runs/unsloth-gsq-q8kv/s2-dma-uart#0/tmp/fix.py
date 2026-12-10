import io
s = open('answer.md','r',encoding='utf-8').read()

old_pos_start = s.index('## How the DMA write position is computed')
old_pos_end = s.index('## How wraparound')
old_pos = s[old_pos_start:old_pos_end]
new_pos = '''## How the DMA write position is computed

The USART itself does not expose "how many bytes arrived"; only the DMA stream
does (`M0AR`, the Memory Address register). In circular mode the DMA hardware
advances an address pointer into `rx_buf` and auto-wraps it at the end of the
buffer. The ISR uses the address register to reconstruct the absolute byte
count:

```c
uint32_t pos  = (DMA_M0AR(stream) - (uint32_t)rx_buf) & (RX_BUF_SIZE - 1U);
uint32_t diff = (pos - last_pos) & (RX_BUF_SIZE - 1U);   /* bytes since last ISR */
last_pos = pos;
head_abs += diff;                                        /* absolute total */
```

* `pos` is the index of the **next byte to be written**, valid in 0-255,
  wrapping at the buffer end.
* `diff` is the *forward distance* from the position seen at the previous
  interrupt to the position now. DMA half-transfer and transfer-complete
  interrupts fire at least every half buffer, so no more than 128 bytes can be
  written between two interrupts; `diff` is therefore always a correct count,
  never ambiguous, never wrapping past 256.
* `head_abs` is the producer's **absolute** total bytes written. It is
  monotonic and wraps safely at 2^32 with modular arithmetic, as long as
  `head_abs - tail_abs < 256` -- which the full-stop logic guarantees. This is
  what makes wraparound unambiguous and lets the driver detect a genuinely
  full buffer. A naive modular "current position - tail position" cannot:
  once the DMA wraps, it cannot tell an empty buffer from a full one.
* Every ISR calls `dma_sync_head()` and re-reads `M0AR`, so the published head
  always reflects the freshest observation made by the last fired interrupt.
  Bytes between that observation and the current instant are not visible yet --
  the visible window grows at each interrupt, which is exactly the
  "interrupt-driven detection" the task asks for. This is bounded and
  monotonic: no bytes are ever published twice, and none are published before
  they are written.
* Software producer state is just `head_abs` (atomic) and `last_pos` (ISR
  local); hardware state is just the `M0AR` register.

'''
s = s.replace(old_pos, new_pos)

old_wrap_start = s.index('## How wraparound')
old_wrap_end = s.index('## Lock-free SPSC API')
old_wrap = s[old_wrap_start:old_wrap_end]
new_wrap = '''## How wraparound and full-versus-empty are handled

Positions are kept **modular** - always in `[0, 256)` - while the producer/
consumer byte counts are kept **absolute**. The visible window is then a plain
difference of absolute counters:

```c
available = head_abs - tail_abs;       /* never wraps ambiguously */
```

which is only unambiguous when `available < 256` -- guaranteed by the driver
**halting the DMA when the window fills up** (`avail >= 256 - RX_FULL_MARGIN`,
margin 8 by default, i.e. 248):

```c
if (avail >= RX_BUF_SIZE - RX_FULL_MARGIN) halt DMA;
```

Once halted, the stream writes nothing, so the window never exceeds 255 -- the
full/empty distinction can never be ambiguous. The consumer drains via
`uart_rx_read()`; after each read it checks whether the window is comfortably
below the threshold and calls `dma_restart()` -- which simply re-programs
`NDTR` and re-enables `EN`. In circular mode the hardware resumes from the
current memory address, so no position state is re-entered or re-guessed.

Copying is modular and transparently wraps at the end of the buffer:

```c
dst[i] = rx_buf[(tail_abs + i) & (RX_BUF_SIZE - 1U)];
```

Two-part consequence of the full-stop:

* No unread data is overwritten -- this is the price of not dropping bytes.
* While halted, new UART bytes simply arrive and are NOT consumed by DMA
  (the stream is off); they are lost by the hardware (overrun) rather than
  silently overwritten. That is a deliberate, documented trade-off. The fix
  for loss is a faster/larger consumer -- not a bigger window.

'''
s = s.replace(old_wrap, new_wrap)

old_lock_start = s.index('## Lock-free SPSC API')
old_lock_end = s.index('## Interrupt timing')
old_lock = s[old_lock_start:old_lock_end]
new_lock = '''## Lock-free SPSC API

* Producer (ISRs): atomically stores `head_abs`; may store `dma_halted` and
  write `M0AR`-driven `DMA_CR`. Never touches `tail_abs`.
* Consumer (main loop): atomically loads `head_abs`/`tail_abs`/`dma_halted`,
  writes only `tail_abs`, calls `dma_restart()` (writes `NDTR`/`DMA_CR`, a
  thread-side write -- safe, since ISRs preempt rather than run concurrently
  on a single-core Cortex-M).
* No spinlocks, no critical sections, no memcpy of shared state. `head_abs`
  and `tail_abs` are single-word `_Atomic` stores with release/acquire
  ordering, so tear-free reads/writes. `uart_rx_available()` is one subtract --
  O(1), no hardware access.
* The only producer/consumer hand-offs are `tail_abs` (consumer -> producer)
  and `head_abs` (producer -> consumer), both atomic with proper ordering.
  Reads always copy from positions in `[tail_abs, head_abs)`, all of which
  were fully written -- bytes are never published before they exist.

'''
s = s.replace(old_lock, new_lock)
open('answer.md','w',encoding='utf-8').write(s)
print("done")
