# STM32F4 UART RX driver — DMA circular ring design notes

`answer.c` implements a lock-free single-producer / single-consumer UART
receive driver: **USART2 (PA3, AF7) → DMA1 Stream5 / Channel4 → 256-byte
circular ring**, 115200 baud, register-level CMSIS only.

Hardware facts were verified against **RM0090 Rev 23** (STM32F405/407
reference manual) and the ST CMSIS device header `stm32f407xx.h`:

| Fact | Source |
|---|---|
| DMA1 Stream5 / Channel4 = **USART2_RX** | RM0090 Table 43 "DMA1 request mapping" (Stream 5 / Ch 5 is USART2_TX) |
| `CHSEL[2:0]` = bits 27:25 of `DMA_SxCR`, `100b` = channel 4 | RM0090, DMA_SxCR register description |
| `NDTR` is **post-decremented** and **auto-reloaded in circular mode** | RM0090 circular-mode / NDTR description |
| IDLE cleared by **read SR, then read DR** | RM0090 `USART_SR.IDLE` bit description |
| Stream 5 flags live in the **high** registers (`DMA1->HISR/HIFCR`) | RM0090 DMA register block (streams 4–7) |
| `DIR=00b` = peripheral-to-memory; `PL=01b` = medium | RM0090 DMA_SxCR |
| **PFCTRL must stay 0** for a USART: peripheral flow control is **SDIO-only**, and with PFCTRL=1 the DMA ignores the programmed NDTR (behaves as 0xFFFF) and circular mode is not allowed | RM0090 DMA_SxCR.PFCTRL description |
| FIFO **direct mode** (FCR DMDIS=0) gives one request per byte and no data stuck in the FIFO | RM0090 DMA_SxFCR |

## 1. How the DMA write position is computed (NDTR relationship)

The driver **never stores the DMA write position** as a single variable.
It derives an absolute "bytes produced" count from hardware state on every
call:

```
produced = g_laps * 256 + (256 − DMA1_Stream5->NDTR)
```

where `g_laps` counts completed laps (incremented only by the
transfer-complete ISR). The two pieces are sampled **consistently** (see
§3), including the window where TC has fired but the ISR has not yet run
(`TCIF5` in `DMA1->HISR` adds the pending lap). The in-buffer write index
is `produced & 0xFF`, which equals the classical `(256 − NDTR) & 0xFF`
within the current lap.

Why this works:

- `DMA_SxNDTR` holds the number of data items **still to be transferred** in
  the current lap. RM0090 describes it as subject to a *post-decrement*
  "after each transfer" — so after `k` bytes have been written in the current
  lap, `NDTR == 256 − k`, i.e. `k == 256 − NDTR`.
- In **circular mode** the DMA automatically reloads NDTR with the
  programmed value (256) when it reaches 0, so the derivation stays valid
  forever with no software intervention — the write position wraps by
  hardware, not by our code.
- The DMA store to memory happens *before* the NDTR post-decrement (RM0090
  lists the sequence load-peripheral → store-memory → post-decrement), so
  whenever the CPU can read `NDTR == 256 − k`, bytes `0..k−1` of the lap are
  already committed to SRAM. Reading NDTR is therefore a safe, atomic
  "how much valid data is in the buffer" probe — a 32-bit register read,
  never torn.
- The `& 0xFF` / lap decomposition also absorbs the one-instant transient
  where NDTR reads as 0 exactly at the reload moment (mapped to "0 bytes
  into the new lap", with the completed lap accounted by `g_laps` or the
  pending-TCIF adjustment).

The consumer side is the mirror image: `g_head` is an **absolute** (never
masked) 32-bit byte counter, and the read index is `g_head & 0xFF`.
Available bytes = `produced − g_head` (clamped to the ring capacity),
which resolves the classic exactly-full ambiguity: a full, unconsumed
lap reports **256**, not 0.

## 2. Wraparound handling

Two distinct wraps are handled, both by power-of-two mask arithmetic:

1. **Buffer-end wrap (inside the ring).** The DMA writes from position 255
   back to 0 (hardware, via NDTR reload). `uart_rx_read()` walks its copy
   index with `idx = (idx + 1) & 0xFF`, so a read that straddles the buffer
   end is just two contiguous segments stitched by the mask. The test suite
   exercises exactly this (fill 250, consume 245, produce 20 more so the read
   window crosses the end, then odd chunks 7/13/61/19/97/72 across several
   more laps).
2. **Consumer-counter wrap (at 2^32).** `g_head` keeps counting past
   2^32−1 and wraps. This is harmless *because* `RX_BUF_SIZE` (256) divides
   2^32: the masked index `g_head & 0xFF` is continuous across the wrap, and
   all availability math is done in unsigned 32-bit modular arithmetic
   (`produced − g_head`), which is wrap-safe by construction. At
   115200 baud (~11.5 KiB/s) the counter wraps roughly every 4.3 days — and
   nothing breaks when it does. (`g_laps * 256 + (256 − NDTR)` wraps the
   same way.)

The same unsigned-difference arithmetic makes `produced − g_head` correct
for *any* relative ordering of the two absolute counters, which is what
makes the ring work without extra state — and makes the overrun condition
(`produced − g_head > 256`) a single unsigned comparison.

## 3. Why the API is safe under concurrency (SPSC, no interrupts disabled)

The ring has exactly **one producer** (the DMA, plus ISRs that only do
diagnostics) and **one consumer** (main-loop code calling `uart_rx_read`).
It is lock-free because of four properties:

1. **Single writer per index.** `g_head` is written *only* by
   `uart_rx_read()` (including its overrun-resync store); the producer
   never writes it. The DMA write position is
   not a software variable at all — it is derived from `g_laps`/NDTR.
   Overrun accounting (`g_lost`) is also done by the consumer, so both
   share `g_head`'s single-writer discipline. So there is no
   read-modify-write race on any shared index, and no critical section is
   needed.
2. **Atomicity.** All shared state (`g_head`, `g_laps`, `g_lost`, NDTR) is
   32-bit aligned; on Cortex-M4 aligned 32-bit loads/stores are single-copy
   atomic, so a concurrent ISR reading `g_head` can never see a torn value.
   (A stale ISR read of `g_head` only delays overrun accounting by one lap —
   harmless.)
3. **`volatile` + one memory barrier.** `rx_buf` is `volatile` because the
   DMA is a second bus master: the compiler must never cache buffer contents
   across calls or vectorize the copy into non-volatile loads. In
   `uart_rx_read()`, a `__DMB()` is issued after the buffer loads and before
   the single `g_head` store, so the new index never becomes visible before
   the data it covers has been consumed (release semantics for that store),
   and the compiler cannot reorder across the volatile buffer. NDTR-read →
   buffer-read ordering is guaranteed by the bus itself (store-before-
   decrement, see §1), so no further barrier is required there.
4. **The producer never blocks on the consumer.** Nothing in the DMA path
   waits for `g_head`; when the consumer is too slow the DMA simply
   overwrites (see below). Therefore `uart_rx_read()` needs no interrupt
   disabling — interrupts may fire between any two instructions and the
   protocol remains correct. `uart_rx_available()` is pure read-only math
   over `g_laps`/NDTR/TCIF5 and `g_head`, also safe from any context.

The ISRs follow the same discipline: `USART2_IRQHandler` only performs the
documented SR→DR clear sequence; `DMA1_Stream5_IRQHandler` clears its flags
(write-1-to-clear via `DMA1->HIFCR`) and increments the ISR-private lap
counter `g_laps` — nothing else. The TC ISR runs before it clears TCIF5;
the consumer-side sampler (`producer_count()`) reads TCIF5 and `g_laps`
around its NDTR sample and retries if either changed, so the window where
TC has fired but the ISR has not finished (NDTR reloaded, laps not yet
incremented) can never be misread — the pending lap is either picked up
via the TCIF check or via the retry, never double-counted or skipped.

**Overrun behaviour (documented, deliberate).** If the consumer falls more
than 256 bytes behind, the DMA overwrites the oldest unread bytes — the
standard safe choice for a circular RX DMA (the alternative, halting the
DMA, would lose the live incoming stream instead):

- `uart_rx_available()` **never over-reports** (it would hand out bytes
  the DMA has not written; it is clamped to the 256-byte ring capacity)
  and it reports the **full 256** in the exactly-full case — with an
  absolute producer count there is no "full looks empty" ambiguity.
- The first read after an overrun **resynchronizes**: if
  `produced − g_head > 256`, `uart_rx_read()` skips `g_head` forward to
  `produced − 256` and adds the skipped amount to `g_lost` (readable via
  `uart_rx_lost()`). This is done by the consumer, so `g_head` keeps a
  single writer, `g_head` can never stay permanently lapped, and every
  overwritten byte is counted **exactly once** — the count is exact, not
  approximate. The bytes handed out after a resync are always the newest
  ones still in the ring.

## 4. Limitations

- **Single consumer context.** `g_head` has one writer by design. Two tasks
  calling `uart_rx_read()` would race; if you need that, serialize the calls
  (mutex or a single owning task).
- **Overrun loses data by design.** Bytes overwritten before being read are
  gone; the driver counts them exactly (`g_lost`) and resynchronizes
  `g_head` on the next read, but cannot recover the data. There is no
  back-pressure to the sender (UART has none anyway).
- **No framing.** The IDLE interrupt marks packet boundaries but the ring is
  a byte stream; application-level framing (e.g. parsing on IDLE) is left to
  the hook points in the handlers.
- **Byte granularity / no FIFO batching.** With DMA flow control
  (`PFCTRL=0`) and **FIFO direct mode** (`DMA_SxFCR` FCR at its reset
  value, DMDIS=0), every received byte generates one DMA request — maximum
  bus traffic, but exact NDTR semantics and no data ever sitting in the
  DMA FIFO, which would desynchronize NDTR-derived positions from visible
  buffer contents. (Peripheral flow control is not an option here at all:
  PFCTRL=1 is SDIO-only and would make the DMA ignore NDTR.)
- **Transfer error halts the stream until serviced.** On TEIF the hardware
  clears the stream EN bit (RM0090) — the DMA does *not* keep running.
  The handler clears the flag and re-enables the stream (it resumes from
  the current M0AR/NDTR), but bytes arriving during the halt window are
  lost to the UART ORE path, not to the ring.
- **Clock assumption is compile-time.** `UART_RX_PCLK1_HZ` (default 16 MHz
  HSI, no PLL) fixes BRR=139 for 115200 (−0.08% baud error). Change the
  system clock without updating the macro and the baud rate drifts.
- **IDLE clear reads DR.** The documented SR→DR sequence clears IDLE, but if
  a byte is sitting in DR at that instant (DMA not yet serviced it — a rare
  race, since IDLE arrives ~87 µs after the last byte while DMA services in
  µs), that one byte is consumed by the clear and never reaches the ring.
- **Diagnostics.** `uart_rx_lost()` is exact: every overwritten byte is
  counted once, at the consumer's resync. `g_laps`/`g_lost` are 32-bit and
  wrap with the same harmless modular arithmetic as `g_head`.
- **Not multi-UART.** One stream, one USART, hardwired mapping (PA3/AF7,
  DMA1 Stream5/Ch4). Repurposing for another peripheral means re-checking
  the DMA request mapping table and CHSEL.

## 5. Verification (host tests)

Because the real CMSIS headers are not available on the host, `test/`
contains a minimal mock `stm32f4xx.h` (register structs and bit positions
copied from the real `stm32f407xx.h`) plus a harness that **simulates NDTR
decrementing**, HT/TC flag setting, circular auto-reload, and delivery of
the transfer-complete interrupt at lap boundaries, then drives the driver
through: register programming (asserting PFCTRL is **not** set and CIRC
**is**), buffer-end wraparound reads with odd-sized chunks, a 300-round
randomized produce/read stress, single-lap overrun accounting, IDLE
handling, half-transfer handling, edge cases (empty/capped reads, the
exactly-full case now reporting 256), a **multi-lap (>1 lap) overrun**
followed by keep-up reads across six further laps (newest data verified,
`lost` stays stable at 444), and transfer-error restart (hardware-cleared
EN is re-set by the handler, reception resumes).

Commands (run from the work folder):

```
gcc -fsyntax-only -Wall -Wextra -std=c11 -Itest answer.c
gcc -Wall -Wextra -std=c11 -Itest test/test_uart_rx.c -o test/test_uart_rx
./test/test_uart_rx
```

Result (gcc 15.2.0, Ubuntu 24.04 via WSL — no host gcc was on PATH; the
commands are byte-identical): both compiles are **warning-free** (zero
diagnostics), and the test binary prints
`682 checks, 0 failures` / `ALL TESTS PASSED` (exit code 0). Highlights
of the actual run: the wraparound test writes across the buffer end
(positions 250→255→0→…) and reads it back in odd chunks
(7/13/61/19/97/72 …), verifying every byte against the transmitted
pattern; the single-lap overrun test verifies that producing 300 bytes
into a sleeping consumer's ring yields `lost == 44` counted by the
consumer at resync and that the exposed 256 bytes are stream positions
44..299 (the newest ones); the multi-lap test produces 700 bytes into a
sleeping consumer (`lost == 444`), verifies the newest-256 read-back, then
keeps up across six more full laps with `lost` unchanged at 444 and every
byte pattern-verified.