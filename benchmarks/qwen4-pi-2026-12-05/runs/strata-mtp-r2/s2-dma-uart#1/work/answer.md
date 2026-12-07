# STM32F4 UART RX: circular DMA + IDLE/HT/TC, lock-free SPSC API

See `answer.c` for the complete driver (register-level, no HAL; compiles
clean with `arm-none-eabi-gcc -Wall -Wextra -Werror -mcpu=cortex-m4`).

## Architecture

- **USART1** on PA10 (AF7), 8N1, `CR1.UE|RE|TE|IDLEIE`, `CR3.DMAR` so the
  UART raises DMA requests per received byte.
- **DMA1 Stream 2, Channel 4** (the F4 request-map channel for USART1_RX),
  configured **circular**: peripheral address fixed (`USART1->DR`), memory
  address incrementing, byte/byte sizes, `NDTR = 256`, `M0AR = s_rxbuf`.
  The stream is never re-armed — DMA writes forever, wrapping at 256.
- **Interrupts** that signal "new data may exist":
  - `DMA HT` — the write cursor crossed byte 128 (NDTR hit 128).
  - `DMA TC` — the cursor wrapped 255 → 0 (NDTR hit 0 and reloaded).
  - `USART IDLE` — the line went quiet, so the last partial DMA block is
    final. IDLEIE lives in **CR1** on the F4 (not CR3), and the flag is
    cleared by writing 0 to `SR` (or by an SR read followed by DR read).
  RXNE is deliberately *not* enabled: the DMA already services every byte,
  and a per-byte interrupt would add overhead and overrun risk.

The three sources are just *wake-up hints*; the actual byte accounting is
derived from hardware state, so missed or extra interrupt edges can never
corrupt the count.

## Computing the DMA write position

The DMA decrements `NDTR` on every received byte. Therefore the index of
the next byte the DMA will write is always:

```c
write_pos = BUFSZ - DMA_STREAM->NDTR;   /* 0..256 */
```

This is read in the ISRs (`dma_shadow_tail()`) and stored in the software
shadow `s_tail`, masked to `BUFSZ-1` so the TC case (where NDTR momentarily
reads 0 and `write_pos` would be 256) maps to 0.

Why a shadow at all, when the consumer could read `NDTR` directly?

1. The consumer then does no peripheral bus access (cheaper, and safe even
   if called from a context where DMA reads are undesirable).
2. The wrap handling lives in exactly one place.
3. Both producer and consumer indices are then plain aligned 32-bit words,
   which makes the SPSC argument trivial.

Reading NDTR at ISR top is race-free in practice: the ISR completes in
well under one byte-time at any realistic baud rate, and even if a byte
arrives between the flag check and the NDTR read, the next HT/TC/IDLE
event recomputes the shadow from hardware and corrects it. Hardware is the
source of truth; the shadow is a cache.

## Wraparound handling

The buffer size **256 is a power of two**, which buys two things:

**Index wrap** — all indices/counters are `uint32_t` masked with
`& 0xFF`:

```c
s_tail = (BUFSZ - NDTR) & BUFMASK;      /* 256 -> 0 at the wrap      */
s_head = (s_head + n)     & BUFMASK;   /* read cursor wraps at 255   */
```

**Count via modular subtraction** — the number of bytes in the buffer is:

```c
avail = (s_tail - s_head) & 0xFF;
```

Unsigned arithmetic makes this correct *modulo 256* no matter how many
times either cursor has wrapped: if `head = 250` and `tail = 5`, then
`(5 - 250) & 0xFF = 11`, the true byte count straddling the wrap. No
`if (tail < head)` branch, no separate "full/empty" state, no lost-byte
ambiguity for counts < 256.

**Reading across the wrap** — `uart_rx_read()` splits the copy into at most
two contiguous runs:

```
first_chunk = 256 - head;               /* bytes up to the buffer end */
if n <= first_chunk:  copy buf[head .. head+n)
else:                 copy buf[head .. 256), then buf[0 .. n-first_chunk)
```

The shadow `s_tail` is snapshotted once per call; since the DMA only ever
writes *at* `s_tail` (which is ahead of `s_head`), and we only read in
`[head, tail)`, the bytes we copy cannot be overwritten mid-call under the
overrun condition below.

## Why it is lock-free and ISR-safe

Single-producer/single-consumer discipline with **one writer per variable**:

| variable | writer | reader |
|----------|--------|--------|
| `s_tail` | the two ISRs (producer side) | main loop |
| `s_head` | main loop (consumer) | ISRs |
| `s_rxbuf[i]` | DMA (producer) | main loop |

On a single-core Cortex-M4, aligned 32-bit volatile loads/stores are
atomic, and ISRs *preempt* the main loop rather than run concurrently with
it. So:

- `uart_rx_available()` reads `s_tail`, then `s_head` (its own). Each read
  sees a consistent value; a concurrent ISR update of `s_tail` can only
  make the result newer, never torn.
- `uart_rx_read()` snapshots `head`/`tail`, copies, and only then commits
  `s_head`. An ISR firing mid-copy updates `s_tail` and appends bytes at
  the *tail*, which the consumer never reads in that call (it uses its
  snapshot), so no torn data is returned.

No critical sections, no `__disable_irq()`, no barriers needed. (On a
multi-core or DMA-read-visible-from-cache system you'd add acquire/release
semantics; on this single-core register-mapped setup they're unnecessary.)

## Known limitation (documented, by design)

A masked 8-bit count space cannot distinguish "255 bytes waiting" from
"255 bytes waiting + 256 bytes overwritten" — the classic circular-buffer
overrun. If the consumer starves for more than 256 byte-times, bytes are
silently dropped and `avail` aliases. At 115200 baud that is ~22 ms of
zero polling. The comment block at the end of `answer.c` shows the standard
hardening: keep a free-running 32-bit (or 64-bit) byte counter and compute
`avail = counter - head` in wide arithmetic, so the count never aliases and
overrun is *detectable*.

## Interrupt priority note

The DMA stream IRQ is given higher priority than the USART IRQ in the
example NVIC setup; both are leaf handlers doing only flag-clear + shadow
update (a few microseconds), so priority mostly matters for latency
sensitivity if you later post to an RTOS queue from these handlers.