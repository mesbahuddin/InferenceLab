# STM32F4 UART DMA RX driver — design notes

`answer.c` implements a lock-free, DMA-driven UART receiver for **USART2 (PA3, AF7)**
using **DMA1 Stream5, Channel4** in circular mode, 115200 8N1, register-level CMSIS
only. The APB1 clock used for the baud-rate divisor defaults to 42 MHz and can be
overridden at compile time with `-DUART_RX_APB1_CLOCK_HZ=...`.

## 1. Where the DMA write position lives — and how wraparound is handled

The driver **never stores a write index**. The DMA's own `NDTR` (number of data
items still to transfer) is the single source of truth for the producer position:

```
head = RXBUF_SIZE - DMA1_Stream5->NDTR;   /* next byte DMA will write */
tail = rx_tail;                              /* next byte consumer reads */
```

Because the stream is circular with `NDTR` reloaded to 256 on transfer complete,
`NDTR` counts 256→0 forever and `head` therefore advances 0→255→0→… automatically.
The buffer size is a power of two (256), so both indices are kept as free-running
32-bit counters and reduced with a mask (`idx & 255`) only when touching memory.

### Available count

```
available = (head - tail) & RXBUF_MASK;     /* 0 … 255 */
```

Unsigned 32-bit modular arithmetic makes this correct in **all** relative
positions — no branch on wrap. If `head < tail` (producer has lapped past the
buffer edge), the subtraction still yields the right unsigned distance.

### The copy

`uart_rx_read()` snapshots `head` once, clamps `avail` to the caller's `max`, then
copies byte-by-byte with `idx = (idx + 1) & RXBUF_MASK`, which walks across the
255→0 boundary seamlessly. `rx_tail` is advanced by the number of bytes copied,
not reset — so consecutive reads may start anywhere, including mid-buffer, and a
single read may straddle the wrap point.

### Why NDTR-based head beats a stored index

A software `head` maintained in the HT/TC ISRs could be missed or double-applied if
an ISR is delayed; NDTR is updated by the DMA hardware itself on every transferred
item, so the consumer can never see a stale or inconsistent producer position. The
HT/TC interrupts are therefore *not* used for bookkeeping at all (see §4).

## 2. Why the API is safe without locks (single producer / single consumer)

- **Single producer:** only the DMA engine writes `rx_buf` (and `NDTR`).
- **Single consumer:** only `uart_rx_read()` reads `rx_buf` and is the *only*
  writer of `rx_tail`; no other code reads it, so there is no read-modify-write
  race on it.
- **No torn reads/writes:** `rx_tail` is a single aligned 32-bit word; on
  Cortex-M4 all aligned 32-bit loads/stores are atomic. The buffer indices are
  only ever accessed as whole words.
- **Immutable region:** bytes below `head` cannot be modified by the DMA until it
  completes a full lap; the consumer only copies bytes below its snapshot of
  `head`, so it never reads a cell being written.
- **Snapshot discipline:** if the DMA advances `NDTR` *during* the copy, the copy
  simply transfers fewer bytes than "currently available"; the newer bytes are
  picked up on the next call. Re-reading `NDTR` mid-loop could only ever *grow*
  `head`, which we deliberately ignore.
- **Memory visibility / barriers:** `rx_buf` is written behind the compiler's back by
  the DMA, so with inlining/LTO the compiler could legitimately cache or hoist `rx_buf`
  loads across the `NDTR` snapshot, or sink them below the `rx_tail` publish. `uart_rx_read()`
  therefore inserts `__DMB()` (CMSIS data-memory barrier) **after the `NDTR` snapshot** —
  pinning the buffer loads after the head snapshot — and a second `__DMB()` **before the
  `rx_tail` store**, so the reads are ordered before the tail is published. Hardware-wise
  no cache maintenance is needed on Cortex-M4: it has no D-cache and the DMA writes through
  the same AHB bus as the CPU loads. On a cached core (e.g. Cortex-M7) the buffer would
  need to live in a non-cacheable region or be invalidated first — this is the one
  portability caveat. (`volatile` on `rx_tail` keeps it from being cached across calls;
  `rx_buf` itself stays non-`volatile` — the explicit barriers are the cheaper, sufficient
  fix.)
- **Order of operations in `uart_rx_read`:** `NDTR` is read first, the barrier fixes the
  buffer loads after that snapshot, and the `rx_tail` publish is ordered last. Since only
  this function moves `tail`, publishing it last is trivially safe.

## 3. UART error flags (ORE etc.)

With `DMAR` enabled the DMA drains `DR` continuously, so framing/noise/parity/
overrun errors are unusual. `USART2_IRQHandler` still checks `SR` for
`ORE | NE | FE | PE` and counts them in `rx_error_events`. An `ORE` means a byte
was dropped (the previous one sat in the shift register too long — with DMA this
normally implies the DMA was stalled); the driver does not try to recover, it just
keeps the ring consistent. All of these flags share the RM0383 clearing sequence:
**read `SR`, then read `DR`** — implemented once for `IDLE` and the error flags.

## 4. Role of the three interrupts

- **IDLE line (`USART2_IRQHandler`)** — fires when the RX line has been idle for
  one frame time after received data. It is the natural *frame boundary* marker:
  applications can treat "IDLE + `uart_rx_available() > 0`" as "a complete message
  arrived". It is also the vehicle for the SR/DR clear sequence for IDLE/error
  flags. It is *not* required for data accounting (DMA/NDTR handles that), which
  is exactly why losing or delaying it cannot corrupt the stream.
- **DMA half-transfer (HTIF5)** — fires when the DMA has filled the first half
  (NDTR crosses 128). Provides an early "half buffer fresh" tick; useful as a
  low-rate keep-alive / early-drain signal for very high baud rates.
- **DMA transfer complete (TCIF5)** — fires when the buffer wraps (NDTR hits 0 and
  reloads). Marks each completed lap; in circular mode this is also the moment an
  overrun *would* begin clobbering unread data if the consumer hasn't drained.

Both DMA flags live in `DMA1->HISR` (stream 5 is in the *high* status register;
streams 0–3 are in `LISR`) and are cleared **write-1-to-clear** via `DMA1->HIFCR`
(`DMA_HIFCR_CHTIF5` = bit 10, `DMA_HIFCR_CTCIF5` = bit 11, per ST's CMSIS header).
The handler ORs the pending bits into one `HIFCR` write. Since the driver derives
state from NDTR on demand, these ISRs contain no bookkeeping — they clear flags
and nothing else, minimizing ISR latency.

## 5. Limitations

- **Overrun (producer lapping consumer):** if more than 256 bytes arrive between
  consumer calls, the DMA overwrites the oldest unread data. The ring keeps
  working and returns the most recent ≤255 bytes, but the lapped bytes are lost
  **silently** — `uart_rx_available()` cannot distinguish "empty" from "exactly
  one full lap ago". A lap counter (incremented in the TC ISR) compared against
  `tail` would allow exact overrun detection; it's omitted here to keep the ISR
  minimal, and the counter approach is noted as the standard extension. Note the
  hardware `ORE` flag only detects *UART-level* overrun (DMA stalled), not
  ring-buffer overrun.
- **Maximum reliable drain rate:** the consumer must empty the buffer faster than
  115200 baud × (bytes/10 µs) ≈ 11.5 kB/s on average; bursts up to 255 bytes are
  absorbed.
- **IDLE clear sequence reads `DR`:** with `DMAR` on, a CPU read of `DR` in theory
  steals a byte the DMA hadn't moved yet. At IDLE time the DMA has normally
  already drained `DR` (IDLE implies no byte has arrived for a full frame), and
  SR-read+DR-read is the documented RM0383 sequence, so this is accepted; an
  alternative is to simply not clear IDLE-dependent state and mask the source.
- **RX-only, fixed config:** 8N1, no parity, no TX; changing word length/parity
  or adding TX would need CR1/CR2 updates. BRR uses the standard OVER8=0 formula
  `round(f_baud / baud)`; at 42 MHz/115200 the resulting error is ~0.1 %.
- **Init-time assumptions:** the stream must be disabled while CR/PAR/M0AR/NDTR are
  programmed — on real hardware those registers are read-only/ignored while `EN`=1 — so
  `uart_rx_init()` configures everything with `EN` clear (asserting it defensively),
  clears the stale stream-5 status flags, and writes `EN` as the very last stream
  register write. The USART is left with `CR1 = 0` until the DMA stream and both NVIC
  sources are armed, and `UE/RE` are enabled only at the end, so no byte can arrive
  before the DMA is ready. The clocks and pins must not be shared with another user of
  DMA1 Stream5 / USART2.

## 6. Verification performed

No STM32 hardware/toolchain was available, so the ring-buffer logic was tested on
the host (MSVC `cl`, `/W4`, C11 mode) with a mock `stm32f4xx.h` that emulates the
registers using the real CMSIS names and layout (`DMA1_Stream5` as a `DMA_Stream_TypeDef*`,
`GPIOA->AFR[0]`, a no-op `__DMB()` stub) (`scratch/stm32f4xx.h`, `scratch/test_host.c`). The test simulates the
DMA writing bytes while decrementing `NDTR`, reloads it on TC exactly as circular
mode does, fires the HT/TC/IDLE ISRs at the right moments, and reads with varying
chunk sizes. Results:

- Init sanity: clocks, PA3 AF7, BRR = 365 (42 MHz/115200), CR fields (circular,
  HT/TC IE, channel 4, periph→mem direction), NDTR/PAR, NVIC enables — all pass.
- Randomised run (40 rounds, bursts 1–200 capped at 255 unread, random read
  chunks 1–137, IDLE between rounds): **2921 bytes produced, 2921 consumed,
  exact arrival order across many buffer wraparounds**.
- Deterministic 512-byte double-lap with 10-byte reads: order exact, all bytes
  received.
- Read straddling the 255→0 wrap boundary: exact.
- Overrun scenario (300 pushes, no reads): 44 bytes remain and they are exactly
  bytes 256–299 — confirming the documented lapping behaviour.

**Result: ALL TESTS PASSED** (exit code 0).