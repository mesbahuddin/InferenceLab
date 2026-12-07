# Lock-free UART RX driver (STM32F4, USART2 + DMA1 Stream 5, Channel 4)

`answer.c` implements a register-level (CMSIS, no HAL) UART receive driver for
STM32F411/F407 using **USART2** (pin PA3 = RX, AF7) with **DMA1 Stream 5,
Channel 4**, and adds working HT/TC/IDLE/error interrupts plus a lock-free,
overrun-reporting consumer API.

## Public API

```c
void     uart_rx_init(uint32_t baud);        /* clocks, GPIO, USART, DMA ring   */
size_t   uart_rx_available(void);            /* bytes ready to consume          */
size_t   uart_rx_read(uint8_t *dst, size_t max); /* copy <= max bytes; returns n */
uint32_t uart_rx_event_count(void);          /* monotonic IDLE+HT/TC wakeups    */
size_t   uart_rx_overrun(void);              /* boolean: overrun since last clear */
void     uart_rx_clear_overrun(void);        /* acknowledge overrun events      */
```

## DMA mapping — why Stream 5 / Channel 4 (not Stream 2 / Channel 4)

RM0090 Rev 23, **Table 43 "DMA1 request mapping"** (and RM0383 Rev 4,
**Table 27**, the STM32F411xC/E edition) list, for **Channel 4**:

| Stream | 0 | 1 | 2 | 3 | 4 | **5** | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| Ch 4 request | UART5_RX | USART3_RX | **UART4_RX** | USART3_TX | UART4_TX | **USART2_RX** | USART2_TX | UART5_TX |

So `USART2_RX` is **Stream 5, CHSEL = 4 (100b)**. Stream 2 / Channel 4 is
`UART4_RX` — a different peripheral — which is what the original code used.
Channel numbers are *peripheral-side* selectors; the same CHSEL value on a
different stream selects a different request, hence the mismatch.

Two consequences used consistently in code, comments and handler names:

- The stream registers are `DMA1_Stream5`, the IRQ is `DMA1_Stream5_IRQn`
  (= 16 on both F411 and F407) and the handler is `DMA1_Stream5_IRQHandler`.
- DMA1 splits its flag registers in half: **`LISR`/`LIFCR` cover streams
  0–3 only; streams 4–7 (including stream 5) use `HISR`/`HIFCR`.** The
  handler therefore reads status from `DMA1->HISR` (`DMA_HISR_TCIF5/HTIF5/
  TEIF5/DMEIF5`, bits 11/10/9/8) and clears by writing 1 to the matching
  `DMA1->HIFCR` bits. Writing `LIFCR` would not even reach stream 5's flags.

## DMA configuration (all macros exist in the real ST headers)

```c
DMA1_Stream5->CR = DMA_SxCR_CHSEL_2   /* CHSEL field (bits 25..27) = 4 -> Channel 4  */
                 | DMA_SxCR_CIRC      /* circular                                   */
                 | DMA_SxCR_MINC      /* memory increment on (bit 10)               */
                 | DMA_SxCR_HTIE      /* half-transfer interrupt  (bit 3)           */
                 | DMA_SxCR_TCIE      /* transfer-complete interrupt (bit 4)        */
                 | DMA_SxCR_TEIE      /* transfer-error interrupt (bit 2)           */
                 | DMA_SxCR_EN;
DMA1_Stream5->PAR  = (uintptr_t)&USART2->DR;  /* peripheral source address  */
DMA1_Stream5->M0AR = (uintptr_t)g_rxbuf;
DMA1_Stream5->NDTR = 256;
```

- `PINC` is **not set**: it is a single bit (bit 9), "fixed peripheral
  address" is the zero value, and the byte source is always USART2->DR.
  (There are no `DMA_SxCR_PINC(0)`-style parameterised macros on STM32F4 —
  those exist only on some other families' headers.)
- `DIR` stays 00 (`peripheral -> memory`), `PSIZE`/`MSIZE` stay 00 (8-bit),
  `PL` stays 00 (low priority; RM0090: 00=low, 01=medium, 10=high,
  11=very high). The original `DMA_SxCR_DIR_P2M`/`_MSIZE(0)`/`_PL(0)`/
  `CHSEL(4)` macros do not exist; field constants are used instead.
- `PAR` is now actually programmed — the DMA cannot fetch from a reset
  (zero) peripheral address without it.
- USART side: `CR3 = DMAR | EIE`. `DMAR` lets RX requests start transfers;
  `EIE` enables the error interrupts (ORE/NE/FE/PE) so `USART2_IRQHandler`
  actually runs on framing/noise/parity/overrun errors, not only on IDLE.

## How the DMA write position is computed (NDTR)

The DMA runs **circular** into a 256-byte buffer. The hardware decrements
`DMA1_Stream5->NDTR` (bytes remaining in the current lap) and auto-reloads at
each end. Bytes written since the start of the current lap:

```
written = (RXBUF_SIZE - NDTR) & 255        /* ring write index */
```

Edge cases:

- **NDTR == 256** (nothing written this lap): index 0. Correct.
- **NDTR == 0**: cannot persist in circular mode (auto-reload), but a load
  may transiently see 0. The `& 255` mask normalises `256 - 0` to 0 — the
  same value as a fresh lap — with no special casing.

Software **never stores** a write index; it is re-derived from hardware every
call. The DMA is the single producer; there is no second writer to keep
consistent.

## Wraparound handling

- `uart_rx_available()` / `uart_rx_read()` derive `wr` from one NDTR load;
  the copy is split at the buffer end (`first = 256 - rd`, remainder from
  offset 0), so reads spanning the wrap are two `memcpy`s.
- The consumer advances `g_rd = (rd + n) & 255` — a single masked 32-bit
  store; unsigned modular arithmetic makes wrap implicit.
- `read()` takes the availability snapshot **before** copying; bytes DMAed
  into slots behind `rd + n` during the copy simply appear next call.

## Beyond NDTR: laps, the exactly-256 case, and overrun detection

NDTR + a ring index cannot distinguish *empty* from *exactly 256 pending*
(`wr == rd` both ways) — the original code resolved that to "empty", i.e. a
full buffer of data was reported lost. This driver removes the ambiguity:

- The **TC interrupt** increments `g_laps` once per completed 256-byte lap,
  so the consumer can compute the absolute bytes produced:
  `produced = g_laps*256 + ((256 - NDTR) & 255)`, and the true unread count
  `U = produced - g_ctot` (`g_ctot` = monotonic bytes the consumer has read).
  `U` covers the whole range 0..256 — **exactly 256 pending reports 256**.
- `U > 256` means the DMA has overwritten ≥ `U - 256` unread bytes: a
  consumer overrun. It is detected in two places:
  - **DMA ISR**: at every HT/TC checkpoint it compares production against
    `g_ctot` and increments `g_ovr` — this catches overruns even if the
    application never calls the read API. The TC checkpoint is always exact;
    the HT checkpoint is skipped when TC is pending in the same status word
    (folded flags ⇒ the lap count at HT time is ambiguous), the exact TC
    check still covers that case.
  - **`uart_rx_read()`**: on `U > 256` it latches a sticky flag, advances
    `g_ctot` past the lost bytes and resynchronises `g_rd` to the oldest
    surviving byte (`(produced - 256) & 255`), so the stream stays aligned
    and subsequent reads return valid, contiguous data.
- Reporting: `uart_rx_overrun()` returns a **boolean** — 1 if at least one
  overrun happened since the last `uart_rx_clear_overrun()`, else 0.
  Events **coalesce**: N laps-lost ISR events, or a single episode seen by
  both the ISR and the read-side resync, all report exactly 1 — one event
  never reports 2. `uart_rx_clear_overrun()` acknowledges everything pending:
  it snapshots the ISR counter into the consumer-owned watermark `g_ovr_ack`
  (single writer; an ISR increment landing during the call simply stays
  unacknowledged) and clears the read-side sticky flag.
- Sampling order in `rx_unread()`: `g_laps` is loaded **before** NDTR — the
  only safe order. `g_laps` is incremented by the TC ISR only *after* the DMA
  has finished writing the lap and reloaded NDTR, so for any two samples
  with `t(g_laps) ≤ t(NDTR)`:
  - no wrap between the loads → both samples describe the same lap → the
    count is **exact**;
  - a wrap — TC ISR run *or not* — between the loads → NDTR is already
    reloaded (small offset) while the lap snapshot is the pre-wrap count →
    `produced` **under-reports** by up to one lap.

  In every case `produced ≤ bytes actually written`: the estimate can only
  **lag, never lead**. That makes both race windows safe:
  - **Window A — TC ISR preempts between the two loads.** The lap snapshot
    was taken before the ISR ran, so a pre-wrap NDTR offset can never be
    paired with the post-wrap lap count: no over-report, no unwritten bytes
    handed out, no false overrun. (The reverse order — NDTR first — pairs
    exactly those two stale values and over-reports `produced` by a full
    lap: unwritten slots delivered to the application, a bogus resync of
    `g_rd`/`g_ctot`, and a false overrun flag.)
  - **Window B — DMA has wrapped, TC ISR still pending** (flag set, IRQ
    latency, or masked elsewhere). The lap count is one lap stale, so
    `produced` can transiently fall *below* `g_ctot`; the unsigned
    difference is interpreted as signed and clamped to 0 — never negative,
    never garbage, never a false overrun. The bytes reappear, exact, as soon
    as the ISR is serviced.

  Under-reporting is always safe: the bytes are still in the buffer, and the
  wrap completes within one DMA cycle, so the next call sees everything. The
  two windows are pinned by deterministic tests — `[race-a]` and `[race-b]`
  in `test/test_uart.c` (see *Verification* below).

### Hard limit of lap counting

`g_laps` counts laps only at TC **interrupt service** time, which bounds what
the scheme can guarantee:

- **TC delayed more than one full lap (256 byte-times).** If the DMA finishes
  a whole 256-byte lap before the TC ISR runs — higher-priority traffic, IRQ
  latency, or interrupts masked elsewhere for longer than 256 byte-times —
  the TC flag is simply already set when the *next* lap completes; one
  service increments `g_laps` by exactly 1. One lap (256 bytes) is lost from
  the count: `produced` under-counts, `uart_rx_available()` under-reports by
  256 from then on, and the overwritten data is gone. **This is not
  detected** — the overrun checks run on the same under-counted total, so
  they cannot catch it either.
- **HT/TC flag folding** (ISR latency > 128 byte-times): HT+TC arriving in
  one status word → the HT checkpoint is skipped (its lap arithmetic would be
  ambiguous) and only the exact TC check runs. Two *TCs* folding (latency
  > 256 byte-times) is the lost-lap case above.
- **What IS detected:** any overrun where the consumer falls more than 256
  bytes behind *and* the TC ISR runs within one lap of each boundary — the
  normal case for any consumer that drains on the HT/TC/IDLE notifications.
  The read-side check (`U > 256` inside `uart_rx_read()`) catches the same
  condition independently of ISR timing, as long as the application calls it.
- **What is NOT detected:** data loss caused by the ISR itself being delayed
  beyond a full lap. That is inherent to lap counting with a single sticky
  flag on hardware without a lap counter (the F4 DMA has none) — the
  alternatives are a ping-pong (double-buffer) DMA scheme or a smaller
  latency budget.

Practical bound: at 115200 baud a 256-byte lap takes ≈ 22.2 ms (10 bits per
frame), so the TC ISR must be serviced within that window — trivially met
unless something masks DMA1 Stream 5 for ~22 ms.

### New-data notification

IDLE and HT/TC are not inert: each raises `uart_rx_event_count()` (IDLE by
the USART ISR, HT/TC by the DMA ISR). The application can poll the count for
changes or feed it to an event flag/RTOS semaphore, waking on every frame
boundary (IDLE) and at least every 128 bytes (HT) even in continuous streams.

## Lock-free design: who writes what

| Variable | Written by | Read by |
|---|---|---|
| ring buffer contents, `NDTR` | DMA hardware (producer) | consumer, ISRs |
| `g_rd`, `g_ctot`, `g_ovr_c`, `g_ovr_ack` | **only** `uart_rx_read()`/`uart_rx_clear_overrun()` (consumer) | consumer, ISRs |
| `g_laps`, `g_ovr`, `g_dma_evt`, `g_dma_err` | **only** `DMA1_Stream5_IRQHandler` | consumer |
| `g_usart_evt`, `g_uart_err` | **only** `USART2_IRQHandler` | consumer |

- Every shared variable has **exactly one writer context**; no variable is
  written from two contexts, so no lock, no queue and no IRQ masking is ever
  needed.
- All are aligned 32-bit words — single-copy atomic loads/stores on Cortex-M4,
  so no torn values are observable.
- `__DMB()` before publishing `g_rd`/`g_ctot` ensures byte copies complete
  before slots are advertised as consumed.
- `uart_rx_available()`/`uart_rx_read()` never disable interrupts; ISRs only
  touch their own variables plus flag registers.
- The DMA write side needs no synchronisation at all because software never
  writes it — it is a pure function of NDTR.

## Interrupts and flag clearing

- **USART2 (`USART2_IRQHandler`, `USART2_IRQn`=38)**: IDLE bumps
  `g_usart_evt`; ORE/NE/FE/PE are latched sticky into `g_uart_err`; flags are
  cleared with the documented *read SR, then read DR* sequence (the DR read
  is harmless while DMA drains it).
- **DMA1 Stream 5 (`DMA1_Stream5_IRQHandler`, `DMA1_Stream5_IRQn`=16)**:
  status is read from `DMA1->HISR` (the *read-only status* register — the
  original code read `LIFCR`, which is write-only, so it could never see a
  pending flag), masks to stream 5's bits, and clears with
  `DMA1->HIFCR = hisr & RX_DMA_CLEAR_MASK` (write-1-to-clear). HT/TC also
  feed lap/notification/overrun bookkeeping described above; TEIF/DMEIF latch
  into `g_dma_err`.

## Limitations

1. **Overrun detection latency**: `g_laps` updates at ISR service, so right
   after a lap boundary during a heavy overrun the consumer's view can lag by
   up to one lap; the exact TC check and the read-side check make detection
   guaranteed by the next checkpoint at the latest. Lost bytes are dropped,
   not recovered — detection, not prevention (drain on events to prevent).
2. **Hard limit of lap counting** (see its own section above): TC ISR delay
   > 256 byte-times, or two TCs folding into one service, lose a lap from
   `g_laps` — under-reporting, and that particular data loss is not detected.
   Folded HT+TC (latency > 128 byte-times) collapses into one notification;
   checkpoint accounting relies on the exact TC check and the read-side check
   in that window.
3. **Single instance / hard-coded mapping**: Stream 5 / CHSEL 4 / USART2 are
   compile-time choices (RM0090 Table 43); porting means changing the stream
   registers, IRQn and handler name together.
4. **No flow control**, and **TEIF/DMEIF** are reported sticky but the stream
   is not auto-restarted (a production driver should re-init on them).
5. **BRR** = `round(PCLK1/baud)` assumes 16× oversampling and
   `UART_RX_PCLK1_HZ` matching the real APB1 clock (override with `-D`).

## Verification

**Target build against real ST headers** — `test/cmsis/` contains
`stm32f4xx.h`, `stm32f411xe.h`, `stm32f407xx.h`, `system_stm32f4xx.h`
(STMicroelectronics/cmsis-device-f4) and the ARM CMSIS core headers
(ARM-software/CMSIS_5, `CMSIS/Core/Include`). `answer.c` compiles with
**zero errors and zero warnings** (`-Wall -Wextra`):

```
arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -DSTM32F411xE -Itest/cmsis -Wall -Wextra -c answer.c
arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -DSTM32F407xx -Itest/cmsis -Wall -Wextra -c answer.c
arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -DSTM32F411xE -ffreestanding -Itest/cmsis -Wall -Wextra -c answer.c
```

Both required variants were re-run against the final code with
**arm-none-eabi-gcc 14.3.1**: zero errors, **zero warnings** (also clean with
`-O2 -Werror`). The disassembly of `-O0` output confirms the compiler keeps
the volatile load order (`g_laps` first, NDTR second).

(The host stub `test/stm32f4xx.h` uses the same macro names *and bit values*
as these headers — including the HISR/HIFCR split and `CHSEL` field constants
— so `answer.c` is compiled unmodified in both environments.)

**Host simulation** (`test/`): the fake stream instance is `DMA1_Stream5`
with 64-bit `PAR`/`M0AR`, so the driver stores a real host address; the test
"becomes the DMA": writes bytes, advances NDTR like hardware, and raises
HISR flags chronologically (HT every 128 B, TC every 256 B) into the real
handler. Covered: init register checks (CHSEL=4, PAR=&USART2->DR, HTIE/TCIE/
EIE), partial reads, wraparound reads spanning the buffer end, small-max
reads across the wrap, NDTR==0/256 edges, **exactly-256-pending reported as
256**, **overrun beyond 256 with ISR detection, coalesced boolean reporting,
clear API and resynchronised survivor data**, mid-stream partial-overrun
resync, DMA handler reading HISR and writing exactly the stream-5 clear mask
to HIFCR (no write when nothing is pending), and IDLE notification + SR/DR
clear sequence.

**Deterministic race tests (test-side only — `answer.c` compiles unmodified).**
Every `DMA1_Stream5` access in the stub goes through a one-shot hook
(`stub_set_stream_hook()`; the real ST headers define none of this), so a
test can run the *real* TC ISR inside the driver's sampling window:

- **`[race-a]` — window A**: the TC ISR fires exactly at the driver's NDTR
  load, while NDTR still shows the pre-wrap offset 250. With 200 bytes
  already consumed, an NDTR-first driver over-reports (`produced` = 506 vs
  250). The test asserts the read returns **exactly bytes 201..250** (50),
  no unwritten slots, **no overrun**, then completes the lap and drains the
  remaining 6 bytes exactly.
- **`[race-b]` — window B**: hardware has wrapped (NDTR reloaded, TC flag
  pending in HISR) but the ISR is unserviced. The test asserts the driver
  reports **0** — conservative, never negative, never garbage, no false
  overrun — and returns the exact byte sequence once the TC is serviced
  (both with and without a non-zero consumer position).

**Before/after demonstration.** Against the original code (NDTR-first
sampling, counting overrun report) the suite reports **9 failures, exit 1**:
`[race-a]` fails on every symptom — `read()` returns 256 instead of 50, hands
out the never-written slots at offsets 250..255 plus already-consumed bytes,
flags a false overrun, and leaves the next lap's 6 bytes invisible (stream
corrupted); the two coalescing checks report 3 and 2 where one boolean
indication is required. `[race-b]` passes even before the fix — window B was
already conservative under NDTR-first order — and stays as a regression guard
for the lap-first order. Against the final code: **`RESULT: ALL TESTS
PASSED`, exit 0**. Build & run (host, WSL Ubuntu, gcc 15.2.0):

```
gcc -std=c11 -Wall -Wextra -Itest test/test_uart.c test/stm32_stub.c answer.c -o test/test_uart
./test/test_uart
```

Zero warnings, all tests pass. (For the "before" record the unmodified
`answer.c` was kept as-is until the fix landed; the pre-fix driver used for
the comparison run was reconstructed by restoring only the two changed spots
— sampling order and the overrun formula — so the demonstration is exactly
the two defects under review.)