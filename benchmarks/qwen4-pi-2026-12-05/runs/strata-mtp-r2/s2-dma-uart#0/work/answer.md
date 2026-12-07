# STM32F4 UART RX driver — DMA circular + IDLE/HT/TC, lock-free SPSC API

Deliverables: **`answer.c`** (complete C source) and this file (`answer.md`).

The driver is written at register level with CMSIS only (no HAL, no SPL).
Default instance is `USART1` / `DMA2 Stream2` / `DMA2 Channel4` (the USART1_TX
request); every instance-specific detail is a `#define` in the configuration
block at the top of `answer.c`, so moving it to e.g. `USART2`/`DMA1_Stream5` is
a matter of changing macros (`UART_RX_UART`, `UART_RX_STREAM`,
`UART_RX_STREAM_IDX`, `UART_RX_DMA_CHANNEL`, `UART_RX_PCLK_HZ`, pins/AF).

---

## 1. Architecture

```
        RX pin ──> UART ──> RDR ──(DMA, circular, 256 B)──> g_rx_buf[256]
                                                              ▲        ▲
                                              consumer index │        │ DMA write index
                                              g_rd_pos       │        │ (DMA_SxNDTR, in hardware)
                                                             └────────┘
   ISRs: DMA HT (after 128 B) + DMA TC (after 256 B / wrap) + USART IDLE line
```

Nothing is `memcpy`'d per byte. The DMA writes straight into the ring buffer and
the consumer copies out of it at most once per `uart_rx_read()` call.

**Producer** = the DMA engine (it alone moves the write index, in hardware) plus
the two ISRs, which only do wrap accounting, overrun detection and error
recovery.
**Consumer** = the application main loop (it alone moves `g_rd_pos`).

---

## 2. How the DMA write position is computed (the key idea)

The naive way to build such a ring is to keep a software write index and bump it
in an interrupt — which forces either a per-byte interrupt (defeats the purpose
of DMA) or a position that is stale by up to one buffer.

Instead, **the hardware already knows the write position**: in circular mode
`DMA_SxNDTR` is the number of transfers *still to do* before the stream wraps.
Therefore

```c
static inline uint32_t hw_wr_pos(void)
{
    return (uint32_t)(UART_RX_BUF_SIZE - UART_RX_STREAM->NDTR);
}
```

i.e. `wr_pos = 256 - NDTR` = "bytes the DMA has filled in the current lap".

Consequences:

* `wr_pos` is **exact at every instant**, including in the window between
  "DMA stored a byte in `g_rx_buf[n]`" and "the HT/TC ISR has run". Reading
  availability therefore never needs an interrupt, never needs a snapshot, and
  never lags.
* The write index does not have to be *stored* anywhere, so there is no
  producer-side variable to race on: the only shared state the consumer touches
  is its own `g_rd_pos`.
* Cost per poll: one 32-bit APB read of `DMA_SxNDTR` (a few cycles).
* `wr_pos` legitimately reaches 256 in the instant before `NDTR` is reloaded at
  the wrap. Masked to 8 bits, `256 & 0xFF == 0`, which is exactly the value the
  ring arithmetic wants — so no special case is needed anywhere.

Availability is then just the ring difference (see §3):

```c
size_t uart_rx_available(void)
{
    uint32_t wr = hw_wr_pos();   /* producer index, straight from hardware */
    uint32_t rd = g_rd_pos;      /* consumer index, owned by this context  */
    return (size_t)((wr - rd) & (UART_RX_BUF_SIZE - 1));
}
```

---

## 3. Wraparound handling

Because the buffer size is a power of two, indices are kept **modulo 256** and
all wraparound disappears into masked arithmetic — no `if (i == size) i = 0;`
branches, and the subtraction is correct for every combination of "producer
ahead of consumer" and "consumer ahead of producer":

| situation | `wr` | `rd` | `(wr - rd) & 0xFF` |
|---|---|---|---|
| empty | 100 | 100 | 0 |
| 7 bytes pending | 107 | 100 | 7 |
| pending, index wrapped past 255 | 3 | 250 | 9 (`3 - 250 = -247`, `& 0xFF` → 9) |
| consumer wrapped past producer | 5 | 252 | 9 |

The 32-bit unsigned subtraction followed by `& 0xFF` is the standard SPSC trick:
it works in *both* directions because the distance is always taken forward
around the circle.

### Reading that straddles the end of the buffer

`uart_rx_read()` splits the copy into at most two segments:

```c
rd   = g_rd_pos & MASK;                 /* 0..255                     */
tail = UART_RX_BUF_SIZE - rd;           /* bytes left in segment 1    */
n1   = (tail < max) ? tail : max;       /* never more than segment 1  */

memcpy(dst,      &g_rx_buf[rd], n1);    /* segment 1: [rd .. 256)     */
g_rd_pos = (rd + n1) & MASK;            /* publish (256 & MASK == 0)  */

n2 = max - n1;
if (n2) {
    memcpy(dst + n1, g_rx_buf, n2);     /* segment 2: [0 .. n2)       */
    g_rd_pos = (g_rd_pos + n2) & MASK; /* publish the second segment */
}
```

Two details that are easy to get wrong (and that I verified with a simulation —
see §7):

1. **`rd + n1` can be exactly 256.** `256 & 0xFF == 0` is the correct wrapped
   index, but it must still be masked; storing the raw 256 would break the next
   `available()` computation's assumption that indices are 0..255.
2. **The second segment must be *added* to the published index.** An earlier
   draft of mine wrote `g_rd_pos &= MASK;` after the wrap segment, which moved
   the read index *backwards* and silently corrupted the stream whenever a read
   straddled the wrap. The simulation in §7 caught it; the fix is the
   `(g_rd_pos + n2) & MASK` line above.

### Capacity: 255 of 256 bytes

With indices reduced to 8 bits, "0 bytes pending" and "256 bytes pending" would
both look identical (`wr == rd`). One slot is therefore sacrificed, giving a
usable capacity of `UART_RX_BUF_SIZE - 1 = 255` bytes, and `uart_rx_available()`
can never report more than 255. (If you truly need all 256 bytes, make the DMA
buffer 257→512 bytes or track a wrap counter; for a 256-byte buffer the standard
trade-off is to lose one slot.)

### Overrun

If the consumer stalls longer than 255 bytes of traffic, the DMA laps it and
overwrites unread data. The driver detects this conservatively in the HT/TC ISR
(`rx_check_overrun()` compares the ISR-granular `g_wr_total` against
`g_rd_total`), also counts UART `ORE` (overrun) flags, and exposes
`uart_rx_overrun_count()`. `uart_rx_flush()` drops everything after a framing
error or protocol resync.

---

## 4. Why IDLE *and* HT *and* TC are all needed

Because `wr_pos` comes from hardware, **none of these interrupts is required for
correctness of `uart_rx_available()`** — they exist for latency and for
housekeeping:

* **IDLE line interrupt** — fires when the line has been idle for one frame time
  after reception. This is what delivers a *short* message (e.g. a 3-byte
  command) after roughly one character time, instead of waiting for the next
  128-byte half-transfer boundary. Without it, a sparse protocol sees up to
  ~11 ms of extra latency at 115200 baud. It is the classic "message delimiter"
  event and is used here to invoke an optional user callback and to count
  bursts.
* **HT (half transfer)** — fires when `NDTR` reaches 128, i.e. the DMA has just
  passed the middle of the buffer. It bounds the worst-case latency for a
  continuous stream to 128 bytes and is the natural place to wake an RTOS task.
* **TC (transfer complete)** — fires when `NDTR` reaches 0, i.e. exactly at the
  **wrap point**. In circular mode it repeats forever, so HT+TC together mark the
  two wrap events of the ring; they are used for overrun accounting/statistics
  and to catch direct-mode/transfer errors (which, if not cleared, stop the
  stream permanently — the ISR restarts it from the buffer base).

Together: IDLE gives low latency for short frames, HT/TC guarantee a bounded
latency for long streams and give the driver a chance to notice lost data.

### Clearing IDLE without stealing bytes

IDLE is cleared by the "read `SR`, then read `DR`" sequence. With the DMA armed,
the freshly received character has *already* been copied into `g_rx_buf`, so `DR`
still holds the previous character; the extra `DR` read returns that harmless
duplicate into the void and loses nothing. The driver deliberately does **not**
enable `RXNEIE`: with the DMA running, a CPU read of `DR` would steal a byte the
DMA was supposed to transfer.

---

## 5. Why the API is lock-free and safe to call from the main loop

```c
size_t uart_rx_available(void);
size_t uart_rx_read(uint8_t *dst, size_t max);
```

* **Single producer / single consumer by construction.** `g_rd_pos`/`g_rd_total`
  are written *only* by `uart_rx_read()` (and `uart_rx_flush()`); the write side
  is the DMA plus the ISRs and never writes them. `g_wr_total` is written only by
  the ISRs. One writer per variable, one reader per variable.
* **No tearing.** Every shared index is a 32-bit naturally aligned word; on
  Cortex-M4 aligned 32-bit loads/stores are single-copy atomic, so no
  `LDREX/STREX`, no `volatile` struct copying and no interrupt masking is needed.
* **No interrupts are disabled** in the read path — the consumer cannot be
  corrupted by an ISR firing mid-read, because an ISR cannot touch `g_rd_pos`.
* **Ordering is explicit, not accidental.** The consumer index is published only
  *after* the corresponding bytes have been copied out, and a `__DSB()` marks the
  release. That guarantees an ISR sampling `g_rd_pos` (overrun accounting, the
  IDLE callback) can never see an index ahead of what the application really
  consumed.
* **Monotonicity.** `uart_rx_read()` clamps `max` to the value returned by
  `uart_rx_available()` sampled *before* any copying, so it can never read past
  what the DMA produced. The DMA may only move *forward*, so the bytes being
  copied are stable unless the producer laps the consumer — which is the overrun
  case reported in §3, not a data race in the C sense.
* The copy is done in two `memcpy`s of at most 255 bytes total; on a Cortex-M4
  that is a bounded, interrupt-friendly operation (no long critical sections).

Supporting calls: `uart_rx_overrun_count()`, `uart_rx_idle_count()`,
`uart_rx_total_read()`, `uart_rx_flush()`, `uart_rx_wait_and_read()`.

---

## 6. Configuration highlights (`answer.c`)

* `DMA_SxCR = CHSEL | MINC | CIRC | DMEIE | TEIE | HTIE | TCIE`, then `EN` last.
  `PSIZE = MSIZE = 0` (byte granularity), `DIR = 0` (peripheral→memory),
  `PINC = 0` (always read the same `DR`), `CT/DBM = 0` (single buffer).
  Note that on the F4 the **stream interrupt enables live in `SxCR` bits 1–4**
  (there is no separate enable register) — a common source of "DMA never
  interrupts" bugs.
* `DMA_SxFCR = DMDIS` (direct mode): RDR→memory with no FIFO packing, so a
  partial burst is never left sitting inside the FIFO across a wrap.
* `USART_CR1 = UE | RE | TE | IDLEIE`; `BRR = PCLK / baud` (OVER8 = 0).
* GPIO: MODER = AF, OSPEEDR = very high, PUPDR = pull-up on RX (RX must not float
  with no cable), AFR = AF7.
* Register bit positions used by the driver (stream flag groups in `LISR`/`LIFCR`,
  `SxCR`, `SxFCR`, `USART_SR`/`CR1`) were cross-checked against ST's own
  `STM32F407.svd` CMSIS description, because the DMA flag groups are *not* evenly
  spaced (`stream%4` bases are 0, 6, 16, 22).

---

## 7. Verification performed

* **Compile check**: `arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -O2 -std=c11
  -Wall -Wextra -Wpedantic -Wconversion -Wshadow` → clean, no warnings.
  (Compiled against a minimal register-layout stub of `stm32f4xx.h`, since no
  device pack is installed here; the stub's field names/types match CMSIS:
  `CR`, `NDTR`, `PAR`, `M0AR`, `FCR`, `LISR`, `LIFCR`, …)
* **Ring-logic simulation**: the exact C index arithmetic was re-implemented
  against a simulated circular DMA (`NDTR` counting down, reloading at 0, HT/TC
  hooks) and run over 30 000 random bytes with several consumer policies:
  drain-everything, one-byte-at-a-time, awkward chunk sizes (1/2/3/7/64/127/128/
  129/255/256/257) and random chunk sizes. All reproduced the input byte stream
  exactly, across many buffer wraps and read positions that straddle the wrap.
  This is what exposed the `g_rd_pos &= MASK` bug described in §3.
* **Capacity check**: with the consumer draining only at the limit, the observed
  maximum of `uart_rx_available()` was exactly 255, confirming the one-slot
  rule.

---

## 8. Known limitations / notes

* 255 usable bytes per buffer; if the consumer is starved for longer than that,
  bytes are lost and counted (`uart_rx_overrun_count()`), by design — the
  alternative is blocking the DMA.
* `rx_check_overrun()` is deliberately conservative (ISR-granular accounting);
  a true exact "DMA lapped the consumer" detector is impossible for an 8-bit
  index pair without giving up a slot, which the capacity rule already does.
* The IDLE callback receives a pointer *into* the circular buffer plus a length;
  if the length crosses the wrap, the callback should treat it as "at least *n*
  bytes starting here" or simply call `uart_rx_read()`. For RTOS use, replace
  `uart_rx_wait_and_read()`'s spin loop with a semaphore/binar semaphor released
  from the IDLE and HT/TC ISRs (they mark the two wrap points, giving bounded
  128-byte latency).
* The driver configures RX only for the given pins; TX is enabled (`TE`) because
  USART1_RX/TX share an AF block, but no TX path is provided.