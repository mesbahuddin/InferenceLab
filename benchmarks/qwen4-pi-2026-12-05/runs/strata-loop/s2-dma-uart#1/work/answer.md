# UART DMA RX driver — design explanation

See `answer.c` for the complete implementation (STM32F4, register-level CMSIS,
USART1 on DMA2 Stream2 Channel 4, 256-byte circular buffer).

## 1. Buffer and DMA setup

- A 256-byte (power-of-two) static buffer `rx_buf[256]` is the DMA memory
  target (`M0AR`), configured **circular** (`CIRC`), memory-increment,
  peripheral-to-memory, 8-bit/8-bit, channel 4.
- With circular mode the DMA never stops: after a transfer-complete it
  automatically reloads `NDTR = 256` and resumes writing at offset 0.
- DMA interrupts enabled: **HT** (half transfer, fires when `NDTR` hits 128,
  i.e. write position reaches byte 128) and **TC** (full transfer, fires when
  `NDTR` hits 0, i.e. the buffer wrapped and position returns to 0).
- The UART **IDLE** interrupt (`IDLEIE`) fires when the line has been idle for
  one frame time, which tells the driver that a variable-length message has
  just finished even though HT/TC may not have fired yet.

## 2. How the DMA write position is computed

The DMA always knows how many bytes remain to be written before it wraps, in
the stream's `NDTR` register. `NDTR` counts **down** from 256 toward 0, so the
current write position inside the buffer is simply:

```c
pos = RX_BUF_SIZE - DMA2->LISR->NDTR;    /* 0..255 */
```

- Right after (re)load: `NDTR = 256` → `pos = 0` (writing at the start).
- At the half-transfer interrupt: `NDTR = 128` → `pos = 128`.
- At the transfer-complete interrupt: `NDTR = 0` → `pos = 256 - 256 = 0`…
  more precisely, at the instant TC fires `NDTR` is still readable as 0, which
  the expression maps to 0 — the wrap point.
- At an IDLE interrupt: `NDTR` holds whatever is left mid-message, so `pos`
  can be anywhere in `[0, 255]`.

Reading `NDTR` at ISR time is the authoritative source of the DMA position —
the driver never tries to "count" DMA bytes itself, so it can't drift.

## 3. Handling wraparound

Two layers of wraparound handling:

### a) Producer bookkeeping (ISR side)

The driver keeps a **free-running 32-bit producer counter** `g_prod_total`
(total bytes DMA has ever stored since boot) plus a producer-private
`s_last_pos` (the position at the previous ISR update). On every interrupt:

```c
pos  = RX_BUF_SIZE - NDTR;
g_prod_total += (pos - s_last_pos) & 0xFF;   /* masked delta */
s_last_pos    = pos;
```

The masked difference `(pos - s_last_pos) & 0xFF` converts a possibly-wrapping
pair of offsets into a forward delta of `0..255` bytes:

- No wrap: e.g. `last=200`, `pos=40` cannot happen for HT/TC (jumps are
  exactly 128), but for IDLE small forward moves work: `last=200,pos=230`
  → delta 30.
- Wrap: `last=230` (TC fires, `pos=0`) → `(0 - 230) & 0xFF = 26`? — note TC
  fires when the DMA passes through 0, and since the last ISR-updated position
  before a wrap was 128 (HT), the sequence is always `last=128 → pos=0` at TC
  → delta `(0-128)&0xFF = 128`. Correct.

Because **every** data-producing event (HT, TC, IDLE) updates `s_last_pos`,
the maximum delta ever seen between consecutive updates is one full buffer, so
the running 32-bit total never aliases with the consumer index. Using a 32-bit
monotonic total instead of raw offsets also removes the classic "consumer reads
a full 256-byte buffer and can't distinguish full from empty" ambiguity.

### b) Consumer read path (main loop side)

The consumer keeps its own free-running index `g_cons_idx`. Buffer offsets for
reads are obtained by masking:

```c
dst[i] = rx_buf[idx & 0xFF];
```

Masking with `RX_BUF_SIZE - 1` is valid because 256 is a power of two, so
`idx = 200, 201, ..., 255, 256` maps to buffer offsets `200..255, 0` —
the physical wrap is invisible. Available bytes are:

```c
avail = g_prod_total - g_cons_idx;   /* unsigned 32-bit subtraction */
```

Unsigned wraparound arithmetic makes this correct even across 2^32 rollover.

## 4. Why the SPSC API is lock-free and interrupt-safe

- **Single writer per variable.** The ISR context (producer) is the only writer
  of `rx_buf[]`, `g_prod_total`, and `s_last_pos`. The main-loop context
  (consumer) is the only writer of `g_cons_idx`. No two contexts ever write the
  same word, so no mutual exclusion is needed.
- **Atomic single-word exchanges.** On Cortex-M4, aligned 32-bit loads and
  stores are single-copy atomic, and `g_prod_total` is a single aligned 32-bit
  volatile word. The consumer snapshots it once; the producer's updates are
  therefore observed all-at-or-after — never torn.
- **Producer can't be corrupted by the consumer.** `uart_rx_read()` snapshots
  `prod = g_prod_total`, caps `max` at `prod - cons`, copies exactly that many
  bytes, and only then publishes the new `g_cons_idx`. An interrupt firing
  mid-copy only advances `g_prod_total`/`rx_buf` *ahead* of the consumer's
  window, which the consumer never reads in this pass. Even if the ISR preempts
  the copy, it writes only bytes the consumer hasn't claimed yet.
- **Data-loss condition is inherent, not a race.** If the producer laps the
  consumer (fills 256 bytes while the consumer holds back), oldest bytes are
  silently overwritten — the standard, documented behavior of any fixed
  circular RX ring.

## 5. Why both IDLE and HT/TC interrupts

- **HT + TC** guarantee the consumer is woken promptly in two places per
  256-byte cycle even for a continuous stream with no idle gaps — bounded
  latency (at most 128 bytes of buffering before a wakeup) and the producer
  counter stays in sync continuously.
- **IDLE** guarantees low latency for short/bursty messages (the common case:
  a 12-byte sensor frame never triggers HT/TC, so without IDLE it would sit in
  the buffer until the next unrelated event). The IDLE handler re-reads `NDTR`
  so bytes already moved into `rx_buf` by DMA are published immediately.
- ISR ordering (NVIC priority 1 for DMA, 2 for USART) plus the resync-from-
  `NDTR` approach makes any interleaving safe: whichever ISR runs, it just
  recomputes the delta from hardware state; no flags can be lost because the
  counters are edge-counted from `NDTR`, not incremented by assumption.

## 6. Notes

- `ORE` (overrun) is cleared in the IDLE path by reading `SR`/`DR` so reception
  recovers after bursts.
- No re-arm logic is needed: circular mode keeps the stream enabled across TC.
- The USART baud prescaler in `uart_rx_init()` assumes 16 MHz PCLK2; adjust
  `BRR` for the actual clock tree.