# UART RX driver: circular DMA + IDLE/HT/TC, lock-free SPSC ring

Code: `answer.c` (register-level STM32F4, no HAL/LL; USART1 + DMA2 Stream2 Ch4
as an example mapping).

## 1. Structure

* `rx_buf[256]` — the DMA target, 4-byte aligned.
* `rx_wr_total` (volatile `uint32_t`) — **producer-owned**: absolute number of
  bytes the DMA has written into `rx_buf`, published by the ISRs.
* `rx_rd_total` (`uint32_t`) — **consumer-owned**: absolute number of bytes the
  application has taken out; written only inside `uart_rx_read()`.
* `rx_lost` — diagnostic counter for bytes overwritten before they were read.

The DMA is programmed circular (`DMA_SxCR_CIRC`) with `NDTR = 256`, memory
increment on, peripheral address fixed on `USART1->DR`, 8-bit/8-bit, and
`HTIE | TCIE` enabled. The USART additionally has `IDLEIE` enabled. Three
sources therefore tell us "new data":

| source | fires when | role |
|---|---|---|
| DMA half transfer (HT) | every 128 bytes | publishes data continuously, even on a saturated line that never goes idle |
| DMA transfer complete (TC) | every 256 bytes (wrap to `rx_buf[0]`) | same, plus a natural overrun-check point |
| USART IDLE | line idle for one frame time after the last byte | publishes the *partial* remainder so short messages appear immediately |

All three handlers do the same two things: clear their flag, then call
`rx_publish()`. DMA2 Stream2 has a *single* vector for HT/TC/TE, so one ISR
dispatches on `DMA2->LISR`; IDLE has the USART vector.

## 2. How the DMA write position is computed

The DMA stream register `NDTR` (read-only while running as `CNDTR`) is a
**down-counter**: it holds the number of bytes still to transfer in the current
pass. In circular mode it is reloaded with 256 every time it reaches 0, so the
hardware write cursor is always

```
pos = RX_BUF_SIZE - CNDTR          /* 0..256, index of the next byte DMA writes */
```

That is the whole "write index" of the ring — we do not need to maintain a
shadow copy of it, we read it straight from the hardware, which cannot drift.
A single aligned halfword load of `CNDTR` is one indivisible bus transaction on
Cortex-M4, so even reading it while the DMA is active yields a consistent
snapshot (it may be a few bytes stale, which is harmless: it is a *lower bound*
on how much has been written).

`rx_publish()` turns that instantaneous position into the absolute counter:

```c
uint32_t now  = rx_dma_pos();                 /* RX_BUF_SIZE - CNDTR */
uint32_t prev = rx_wr_total & RX_BUF_MASK;   /* last published cursor */
uint32_t adv  = (now - prev) & RX_BUF_MASK;  /* bytes written since, 0..255 */
rx_wr_total  += adv;
```

Why the modular delta instead of `rx_wr_total = pass*256 + pos`:

* The delta is unambiguous as long as no more than 255 bytes were written
  between two publishes. That is guaranteed, because HT/TC fire every 128
  bytes, so the worst case between two ISR invocations is < 256 bytes.
* It is **self-correcting**. At the HT interrupt the hardware may already be a
  byte or two past index 128, and IDLE is detected up to a frame time after the
  last byte; because every publish is computed from the real `CNDTR` relative
  to the last published cursor, those small boundary effects cancel out
  automatically instead of accumulating.
* Keeping `rx_wr_total` monotonically increasing (rather than a 0..255 index) is
  what kills the empty-vs-full ambiguity — see below.

Note the IDLE handler is exact rather than approximate: after an idle line no
byte is in flight, so `CNDTR` is settled and `pos` is the true cursor.

## 3. Wraparound handling

Two independent wraparounds exist, and both are handled by unsigned arithmetic
on `RX_BUF_MASK = 255` (buffer size is a power of two, so masking *is* modulo):

**(a) Index wrap.** The consumer's position inside the buffer is
`head = rx_rd_total & RX_BUF_MASK`. A read of `n` bytes starting at `head`
splits in at most two pieces:

```c
head  = rx_rd_total & RX_BUF_MASK;
first = RX_BUF_SIZE - head;             /* bytes from head to the end */
if (n <= first)  copy from &rx_buf[head];
else           { copy `first` bytes from &rx_buf[head];
                 copy n-first bytes from &rx_buf[0]; }   /* wrapped */
rx_rd_total += n;                       /* commit */
```

`rx_rd_total` itself just keeps counting up; the mask handles the wrap for free
and the 32-bit counters only wrap after 4 GiB, at which point subtraction of two
unsigned counters is still correct.

**(b) Buffer wrap (wrap-around of the DMA pass).** When `CNDTR` hits 0 the DMA
restarts at `rx_buf[0]` and silently overwrites the oldest data. The protocol
that keeps this safe:

* The consumer may only lag the producer by **less than 256 bytes**, because
  that is the whole slack the circular buffer provides.
* `uart_rx_available()` returns `rx_wr_total - rx_rd_total` (unsigned). Because
  the counters are absolute, `0` means empty and `256` means *exactly* full — no
  byte is sacrificed as a "full" sentinel, and there is no `head == tail`
  ambiguity of a classic ring buffer.
* If the value ever exceeds 256, the consumer stalled for more than a full
  buffer and the oldest bytes are gone. `uart_rx_available()` then resynchronises
  with `rx_rd_total = rx_wr_total - 256` (discard the stale prefix, keep the
  newest 256 bytes) and adds the discarded amount to `rx_lost`. The DMA is never
  stopped and never corrupted; only application data is dropped, and the drop is
  measurable via `uart_rx_lost()`.
* The producer side does the same accounting in `rx_publish()`: it reads
  `rx_rd_total` (single-writer variable, so the read is race-free), and if the
  consumer is already a full buffer behind it bumps `rx_lost`. This detects the
  overrun at the moment it happens rather than at read time.

Because the consumer copies from the *oldest* unread bytes forward, and the DMA
overwrites the *oldest* bytes forward, the two cursors only ever collide after a
full 256-byte lap — i.e. a copy in progress can only be invalidated if the app
fails to drain the buffer for a whole message-length window. For short reads
(the normal case) the data being copied is guaranteed intact.

## 4. Why it is lock-free and interrupt-safe

* **One writer per word.** The ISRs write only `rx_wr_total` (and `rx_lost`);
  `uart_rx_read()` writes only `rx_rd_total`. Neither thread ever writes a word
  the other writes, so there is no lost-update race and no need for a mutex,
  `PRIMASK` masking, or a `__DMB()`/data barrier — the variables are 32-bit,
  aligned, `volatile`, and each store is a single atomic bus access on
  Cortex-M4.
* **Interrupts may fire in the middle of a copy.** That is fine: the ISR only
  moves the producer cursor; it never touches `rx_buf[]` region [head, head+n)
  that the consumer is copying, unless a full 256 bytes arrive during the copy
  (the overrun case above).
* **No torn reads.** `uart_rx_available()` snapshots `rx_wr_total` once; the
  consumer index is private to the caller, so the caller's own sequence
  (`available` → `read`) is consistent with respect to its own state.
* **Re-entrancy.** `uart_rx_read()` calls `uart_rx_available()` but never the
  reverse, and nothing in the consumer path disables interrupts or blocks, so
  the main loop keeps low latency even at full line rate (115200 Bd → one byte
  every ~87 µs; 256 bytes of slack ≈ 22 ms of buffering).

Caveats worth stating explicitly: this API supports **exactly one** consumer
task (the single-writer rule for `rx_rd_total`); if you need multiple readers,
fan out from one reader task with a queue. And the DMA/IDLE interrupt priority
must be high enough (here 5, above any long-running critical section) that a
full 256-byte gap between publishes cannot occur.
