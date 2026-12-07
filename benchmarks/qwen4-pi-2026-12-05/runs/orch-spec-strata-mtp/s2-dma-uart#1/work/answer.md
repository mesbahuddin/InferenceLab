# UART RX driver — DMA circular ring buffer (STM32F4, USART2 / DMA1 Stream5 Ch4)

`answer.c` implements a lock-free, interrupt-driven UART RX driver for
**USART2 (PA3, AF7)** fed by **DMA1 Stream 5, Channel 4**, in circular mode
into a 256-byte buffer. Channel/stream choice verified against the RM0090
DMA-request table (DMA1, Channel 4 row, Stream 5 column = `USART2_RX`) and
the ST CMSIS `stm32f407xx.h` flag definitions (stream 5 uses the *high*
flag register `DMA1->HISR/HIFCR`, field bits [11:6]).

GPIO note (RM0090): PA3 is configured with `MODER[3] = 10b` — that is the
*alternate-function* encoding (`01b` would be general-purpose **output**, and
`AFR[0]` selects AF7 = USART2_TX/RX family). `uart_rx_init()` also resets
`s_wr_pos` / `s_rd_pos` / the overflow counter as its **first** action, before
the DMA stream and either NVIC line are enabled, so an interrupt arriving mid-
init cannot publish a position that is then wiped by the reset.

## 1. DMA write-position computation

The DMA free-runs in circular mode; its hardware state relevant to the write
position is just `NDTR` (bytes remaining in the current lap). The DMA's write
index inside the 256-byte buffer is therefore:

```
idx = 256 - DMA1_Stream5->NDTR        (0 .. 256)
```

`idx == 256` (NDTR just reloaded to 256, or transiently 0) is treated
uniformly: it is index 0 of the next lap.

The driver does **not** keep `idx` directly. Instead the ISR maintains a
single monotonic 32-bit counter `s_wr_pos` = "total bytes written by the DMA
since init"; its low 8 bits are the buffer index. On every publish event
(DMA HT, DMA TC, USART IDLE) `rx_sync_wr_pos()` recomputes:

```
m        = ceil((s_wr_pos - idx) / 256)   (clamped to 0)
s_wr_pos = m * 256 + idx
```

i.e. the smallest value of the form `m*256 + idx` that is ≥ the previous
counter. Because events are delivered in DMA order and (per the documented
limitation) the DMA never laps the bookkeeping by a full buffer between two
events, the smallest admissible `m` is always the true lap number, so the
counter lands exactly on the true byte count. The formula is also robust
against sampling `NDTR` a few cycles after the interrupt was taken: within a
lap NDTR only decreases, so a "late" sample yields a slightly larger — but
still valid and monotonic — position. A late sample can therefore never make
the consumer see data the DMA has not written.

The exact same expression is factored out as **`rx_hw_pos(p)`**: given a
current NDTR sample it lifts the buffer index onto the monotonic scale
relative to a reference counter `p`. The ISR uses it with the previous
`s_wr_pos` as reference (as above); the **consumer** uses it with a published
snapshot as reference to obtain the DMA's **live** position `hw` — the
counter's value *right now*, including bytes the DMA has written **past the
last publish event** (up to ~128 bytes before the next HT/TC, and more when
traffic is IDLE-only). §3 and §4 explain why the consumer must look at `hw`
and not only at `s_wr_pos`.

**2³²-wrap exactness of the lift.** `rx_hw_pos` stays exact when
`published` or the result crosses 2³² (≈12 h at 1 Mbaud of traffic). If
`(published - idx) + 255` overflows 32 bits, the computed `m` differs from
the true smallest `m` by exactly 2²⁴ — and `m*256 ≡ (m + 2²⁴)*256
(mod 2³²)` — so the returned 32-bit position is bit-identical either way.
The `published >= idx` clamp is also exact: `published < idx ≤ 256`
forces `published < 256`, whose true smallest lap is `m = 0`. The wrap
tests in §5 drive the driver across this boundary with ISR publishes on
both sides.

## 2. Wraparound handling

**ISR side (producer):** there is no separate "wrap detection". Each event
re-derives the position from `NDTR` as above, which is inherently wrap-safe:
when the DMA reloads NDTR at 256, `idx` becomes 0 and the monotonic counter
simply rolls into the next `m*256` block (e.g. 256→512). The TC interrupt
(NDTR-reload case, `idx == 0`/`256`) is handled by the same code path.

**Consumer side (`uart_rx_available` / `uart_rx_read`):** both indices are
monotonic counters; `available = s_wr_pos - s_rd_pos` is computed with
unsigned modular arithmetic (wrap-safe for any distance < 2³²; the one case
where the snapshot can lie *below* `s_rd_pos` — a full unpublished DMA lap,
LIMITATIONS item 3 — is explicitly clamped to 0). Only inside
`uart_rx_read()` is the monotonic position mapped back into the buffer:

```
start = s_rd_pos & 255
first = min(256 - start, n)     /* bytes up to the buffer end   */
...                          then n - first bytes from index 0
```

so a read spanning the end of the buffer is served by two sequential copies,
correct for every possible alignment (including `start == 0`, `n == 255`
after a conservative resync, and `max == 0`, which copies nothing and leaves
`s_rd_pos` untouched).

**Ordering comparisons across the 2³² counter wrap.** Both counters are
32-bit and wrap after 2³² bytes (≈12 h at 1 Mbaud). Every *ordering*
decision between positions — the availability clamp in
`uart_rx_available()` / `uart_rx_read()` (`wr` vs `s_rd_pos`) and the
mid-copy resync target (`safe = hw - 255` vs `s_rd_pos`) — uses the
**signed modular difference** `(int32_t)(a - b) > 0`, the standard correct
ordering test for counters whose true distance is < 2³¹. A plain magnitude
comparison (`a > b`) silently breaks when the two counters sit on opposite
sides of 2³² (e.g. `s_rd_pos = 0xFFFFFFF0`, `s_wr_pos = 0x10`: 32 valid
bytes would read as zero available). All *differences* (`wr - s_rd_pos`,
`hw - s_rd_pos`, `hw - rd_start`) are plain unsigned modular arithmetic and
wrap-correct by themselves. LIMITATIONS item 5 of `answer.c` states the
resulting bound: the wrap is benign as long as fewer than 2³¹ bytes are
unread at any instant.

## 3. Safety with concurrent interrupts (lock-free SPSC)

Single-producer / single-consumer with one shared variable in each direction:

- `s_wr_pos` is `volatile uint32_t`, written **only** in ISR context
  (`DMA1_Stream5_IRQHandler` / `USART2_IRQHandler` via `rx_sync_wr_pos`),
  read by the consumer. A single aligned 32-bit word load/store is atomic on
  Cortex-M4, so the consumer can never see a torn counter value.
- `s_rd_pos` is written **only** by the main-loop context that calls
  `uart_rx_read()` (the API contract: one consumer task). The ISR never
  touches it, so there is no race on the consumer index either.
- **One snapshot per call.** `uart_rx_available()` and `uart_rx_read()` each
  call `rx_consumer_sync()` exactly once and use its returned value — the
  single snapshot of `s_wr_pos` *and* the resync decision it made — for the
  **entire** call. Re-loading `s_wr_pos` after the sync would let an ISR
  advance the counter between the resync decision and the availability
  computation, which could report more than a full buffer (and serve lapped
  bytes); the design deliberately never does that. A data memory barrier
  (`__DMB()`) after the snapshot prevents the compiler/CPU from hoisting the
  buffer reads above the counter load.
- **Live position, not just published position.** The published `s_wr_pos`
  only reflects the last ISR's NDTR sample while the DMA keeps writing past
  it. Both API functions therefore also derive `hw` from NDTR
  (`rx_hw_pos`), so unpublished DMA progress — which may already have
  overwritten the oldest part of the consumer's window — is taken into
  account before any byte is declared valid (§4.1).
- Everything actually copied by `uart_rx_read()` lies in
  `[max(s_rd_pos_after_sync, hw - 255), s_wr_pos)`: below the published
  counter (never unpublished data) and above the conservative resync point
  (never a byte the DMA can have overwritten, including the in-flight write).
  Hence no torn data and no need to disable interrupts anywhere in the read
  path.
- An interrupt arriving *during* `uart_rx_read()` can only advance
  `s_wr_pos`, which never invalidates the in-progress copy — **except** in
  the overrun scenario of §4.2, where a lapse occurring *mid-copy* is
  detected by re-sampling NDTR afterwards and reported via the overflow
  counter in the very same call.

IDLE is cleared with the required SR-then-DR read sequence; DMA flags are
cleared by writing the stream-5 bits of `DMA1->HIFCR` (write-1-to-clear;
F4 has no GIF bit). ORE and the DMA error flags are also cleared so neither
the USART nor the stream wedges.

## 4. Overflow handling (consumer overrun)

The hardware gives the DMA a write pointer but no knowledge of the
consumer's read pointer, so **if more than ~255 bytes are received while the
consumer has not drained the buffer, the producer laps the consumer and the
oldest unread bytes are overwritten — that data is lost.** The driver
nevertheless **detects** this in two places and never returns lapped/stale
bytes as valid.

### 4.1 Before serving: live-position check (`rx_consumer_sync`)

Deciding lapping from the published counter alone is unsound: `s_wr_pos`
lags the DMA by up to ~128 bytes (or more with IDLE-only traffic), and the
DMA may already have rewritten the oldest part of the consumer's window with
those **unpublished** bytes. Lapping is therefore decided from the DMA's
**live** position `hw` (current NDTR sample via `rx_hw_pos`):

- a byte at position `p` is overwritten — or being overwritten *right now*,
  since the in-flight DMA write targets exactly that buffer index — as soon
  as the live position reaches `p + 256`;
- so `rx_consumer_sync()` declares a lapse when `hw - s_rd_pos >= 256`.

**Defined behaviour on overrun:** the suspect bytes are **discarded**, one
overflow event is counted, and the read index is resynchronised
**conservatively**:

```
s_rd_pos = hw - 255
```

The index jumps *past* the byte the DMA is writing at this very instant, so
every byte from `s_rd_pos` on is fully written and cannot be touched again
before the DMA completes another 255 bytes. Consequences:

- **`uart_rx_available()` never reports more than 255**, regardless of how
  far behind the consumer fell and regardless of how far the DMA runs ahead
  of the publisher (the one-byte margin covers the in-flight write). Note
  that an earlier design resynced to `s_wr_pos - 256` and claimed that
  window would stay untouched until 256 more DMA bytes arrive; that is false
  while the DMA runs past the published counter, so the resync is now
  anchored to `hw` instead.
- If the DMA has run a **full unpublished lap** ahead of the publisher
  (HT/TC masked for > 256 bytes — LIMITATIONS item 3), the snapshot can even
  lie below the new `s_rd_pos`; both API functions then clamp availability
  to zero instead of wrapping.

The counter is exposed through the additional function
`uint32_t uart_rx_overflow_count(void)`; the two required API signatures are
unchanged.

### 4.2 During a copy: mid-copy lapse detection (`uart_rx_read`)

If unread data approaches 256 bytes, a lapse may occur *while* a
`uart_rx_read()` call is mid-copy: bytes copied early can be overwritten by
the DMA before the copy finishes. The driver cannot prevent that without
stopping the DMA, and it does **not** claim the *next* call could compensate
— corrupted bytes may already have been returned. Instead the event is
**detected in the same call**: after the copy, `uart_rx_read()` re-samples
NDTR (lifted relative to the *current* published counter, since an ISR may
have published during the copy) and, if the live position has reached
`rd_start + 256`, the copied window was overlapped by the DMA during the
copy. It then

1. **increments the overflow counter**, and
2. **resynchronises `s_rd_pos` to `hw - 255`**, so no later call can serve
   the suspect region either.

**Application contract:** compare `uart_rx_overflow_count()` before and
after a `uart_rx_read()` call; if it changed, the bytes *this* call returned
must be discarded (the driver cannot un-copy them, but it tells the caller
exactly when that happened). The detection is exact for the sampled
hardware state: any lapse that overwrote part of the copied window makes
`hw ≥ rd_start + 256` true at re-sample time, so corruption is never
reported silently as good data. As always, the application should keep
unread data well below 256 bytes so this never triggers in practice.

Related, equally inherent limitations:

- USART **overrun (ORE)**: if a byte arrives before the previous one was
  picked up (interrupt latency too high), the USART drops it; the handler
  clears ORE and reception continues, but the byte is lost.
- If DMA TC/HT interrupts are masked for longer than one full 256-byte lap,
  the same lapping occurs — now *detected* and resynchronised as above, at
  the cost of the intervening bytes (IDLE interrupts still publish, so short
  masked windows are tolerable as long as IDLE fires between bursts).

## 5. Verification performed

1. **Syntax/type check, no warnings:**
   - `gcc -fsyntax-only -Wall -Wextra -std=c11 -Itest answer.c`
     (GCC 15.2.0, Ubuntu/WSL, mock header `test/stm32f4xx.h`, production
     build i.e. **without** `UART_RX_TEST_HOOKS`) — **no output, no
     warnings**.
   - `arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -Wall -Wextra -std=c11
     -fsyntax-only -Itest/real answer.c` (GNU Tools for STM32 14.3.rel1,
     GCC 14.3.1) against the **real** ST CMSIS `stm32f407xx.h` + ARM CMSIS
     core headers — **no output, no warnings**.
2. **Host-side test** (`test/test_uart_rx.c`, built with
   `gcc -Wall -Wextra -std=c11 -O{0,2} -DUART_RX_TEST_HOOKS -Itest
   test/test_uart_rx.c test/mock_hw.c`, script `run_tests.sh`):
   compiles `answer.c` against the mock header, simulates the DMA writing
   bytes and decrementing NDTR with reload to 256 on wrap (setting HT/TC
   flags exactly when hardware would — and, crucially, being able to run
   **ahead of the last published position** with the flags left pending and
   no ISR delivered), invokes the real
   `DMA1_Stream5_IRQHandler`/`USART2_IRQHandler` at the right moments
   (idle, half, complete, injected ORE and TEIF), and verifies via
   `uart_rx_available()`/`uart_rx_read()` that the byte stream comes out
   exactly in order. Covered: 400 randomized bursts × 9 seeds (~62 000
   bytes checked), reads spanning the buffer end, `max == 0` reads, reads
   larger than available, the NDTR-reload (position == buffer size) case,
   multi-lap runs, partial laps delivered by IDLE only, init register values
   (CHSEL=4, MINC/CIRC, byte sizes, DMAR, IDLEIE, BRR, **PA3 MODER = 10b
   alternate function**, AF7), a directed **overflow test** (consumer lapped
   by 800 bytes: availability capped, overflow counted once, served bytes
   exactly the newest 255 intact window, stream continues), plus six new
   targeted tests driven through compile-time-only seams
   (`UART_RX_TEST_HOOKS`, absent from both production builds) — three for
   the concurrency/overrun behaviour and three for the 2³² counter wrap:
   - **`snapshot_interleaving_test`** — the mock raises a producer advance
     (real IRQ handlers run) *inside* `uart_rx_available()`/`uart_rx_read()`
     right after the consumer's snapshot; the reported/copied amount must
     stay consistent with that one snapshot (`available == 200`, never 500).
   - **`unpublished_dma_test`** — the DMA writes 200 bytes **past** the
     published position with no ISR delivered; with the consumer holding
     `s_rd_pos = 0`, the live position (450) proves bytes `[0, 195)` are
     already overwritten even though published-available (250) looked
     innocent. Only the intact window `[195, 250)` may be served; after the
     pending interrupts are delivered the stream continues cleanly.
   - **`mid_copy_test`** — inside the copy loop the DMA writes and publishes
     a full 256-byte buffer, overwriting bytes mid-copy; the driver must
     **detect** it in the same call (overflow counter fires, read index
     resynchronised past the suspect region), not return it silently.
   - **`counter_wrap_test`** — a test-only hook (`rx_test_set_counters()`,
     compile-time-only like the two above) places **both counters and the
     DMA's NDTR** at 2³² − 272 (index 240), then streams >2 600 bytes over
     several laps **across the 2³² boundary** with mixed read sizes —
     including one read whose window spans **both** the 256-byte buffer end
     *and* the counter wrap itself. Verifies the exact byte stream on both
     sides of the boundary and **zero spurious overflow counts**.
   - **`counter_wrap_overflow_test`** — the same directed overflow/resync
     scenario repeated with the lapse running **across** 2³²: resync
     exposes exactly the newest 255 intact bytes (verified byte-exact),
     the overflow is counted once, and the stream continues cleanly with no
     further overflow.
   - **`counter_wrap_mid_copy_test`** — mid-copy the DMA writes 768 bytes
     across the boundary, so the resync target `hw - 255` wraps to a **small**
     value while `s_rd_pos` is still a **large** pre-wrap value: the modular
     comparison must still apply the resync (old magnitude test would skip
     it and then serve/claim lapped bytes). Detection, exact resync target
     and the following 255-byte window are all verified.

   The host harness tracks `consumed_total` as an absolute 64-bit byte
count, and computes expected availability as the 32-bit unsigned distance
`(uint32_t)s_wr_pos - (uint32_t)consumed_total`, so the checks themselves
stay correct once the driver counters wrap.

   **Fails-before / passes-after:** run against the previous driver revision
   (seams added, logic unchanged) the three new tests fail with 17 failures,
   including `available() <= 256 despite mid-call producer advance`
   (reported 500), `overwritten byte returned while DMA unpublished!` and
   `mid-copy overwrite DETECTED via overflow counter`; against the fixed
   driver all pass.

   **Fails-before / passes-after (2³² wrap):** with the wrap tests added,
   the same suite rebuilt against the driver revision that still used the
   three magnitude comparisons (`wr > s_rd_pos` in `uart_rx_available()`
   and `uart_rx_read()`, `safe > s_rd_pos` in the mid-copy resync — the
   only lines changed) fails with:

   ```
   FAIL (line 726): wrap: 200 available across the 2^32 boundary
   FAIL: wrap: end+counter-crossing read: available=0 expected=200
   FAIL (line 861): wrap-mc: read index resynced to hw-255 across the wrap
   FAIL (line 878): wrap-mc: no further overflow
   FAILURES: 4
   exit=1
   ```

   i.e. availability collapses to 0 the moment the counters cross 2³², and
   the mid-copy resync is silently skipped exactly when the resync target
   wraps. Against the fixed driver (signed modular comparisons) all of them
   pass. (`counter_wrap_overflow_test` passes on the old comparisons too —
   its resync target `hw - 255` happens to stay on the post-wrap side of
   the boundary; it exists to prove the overflow/resync scenario is
   wrap-clean end-to-end, not to catch this bug.)

   Actual output (`bash run_tests.sh`, fixed driver):

   ```
   === build+run -O0 ===
   PASS: all tests OK (62109 bytes verified, 3684 more across the 2^32 counter wrap, 272 reads spanned buffer end, 1748 zero-length reads, overflow/resync verified)
   === build+run -O2 ===
   PASS: all tests OK (62109 bytes verified, 3684 more across the 2^32 counter wrap, 272 reads spanned buffer end, 1748 zero-length reads, overflow/resync verified)
   ALL_OK
   ```

3. **Mutation check (tests actually catch the bugs):** four mutants, each
   built and run, all rejected:
   - `MODER = 01b` (the original GPIO bug) → `PA3 MODER = 10b (alternate
     function, not 01b output)`;
   - pre-copy resync disabled in `rx_consumer_sync()` → overflow/unpublished
     tests fail (`available capped at 256 after lapping`,
     `resync exposes the newest 255 intact bytes`, …, abort);
   - mid-copy detection disabled → `mid-copy overwrite DETECTED via
     overflow counter`, `read index resynchronised past the overwritten
     region`;
   - double-load snapshot bug reintroduced (`s_wr_pos` re-loaded after the
     sync) → `available() <= 256 despite mid-call producer advance`,
     `available() computed from the single snapshot (200), not 500`.
   All mutants exit non-zero; the unmodified driver passes.