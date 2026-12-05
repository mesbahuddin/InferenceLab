<thinking>
The user wants a UART receive driver for STM32F4 using DMA circular mode, IDLE interrupt + HT/TC interrupts, lock-free SPSC ring buffer, with available/read API. They want an explanation of DMA write position computation and wraparound handling.

Let me design this carefully.

Key design points:

1. DMA in circular mode writing into a 256-byte buffer. Use DMA stream (e.g., DMA2 Stream 2 for USART1_RX on STM32F405/407). Peripheral-to-memory, circular mode, byte-sized transfers, normal FIFO or direct mode.

2. The "write position" — we can't easily get it from hardware, so we compute it from DMA counters: the NDTR (number of data transfers remaining) register. Position written = BUF_SIZE - NDTR. Because NDTR counts down. That gives the current hardware write index modulo buffer size. This is the classic approach.

3. Read side maintains a software read index `rd`. Available = wr - rd (mod 256). Since buffer is 256 = power of two, we can use masking. But with SPSC lock-free we need care about the wraparound ambiguity: if we track full 0..255 indices, when wr == rd it's ambiguous (empty or full). Two approaches:
   a) Keep separate consumer/producer counters that monotonically increase (32-bit), and mask for indexing. That's cleanest and lock-free-safe with 32-bit atomic-ish reads (aligned 32-bit loads/stores are atomic on Cortex-M4). Available = producer_count - consumer_count.
   b) Keep the DMA-derived index as wr, and a software rd index; available = (wr - rd) & 0xFF. But the DMA can overwrite unread data if consumer is slow — need to ensure the consumer drains faster than the ring wraps. Since the producer (DMA) position is derived from hardware, the "available" computation is (wr - rd) & 0xFF which never exceeds 255; but if the consumer lags a full buffer, the DMA overwrites data silently and available computation would show a wrong (wrapped) value. Actually with mod arithmetic, if DMA wraps past rd, then wr - rd becomes small again and we lose data silently, reporting fewer bytes. That's the standard SPSC ring limitation: capacity is size-1 to distinguish full from empty, but here DMA writes freely so overflow just drops oldest data.

Better approach for correctness and clarity: Use a monotonic 32-bit sequence approach:
- `head` = total bytes written by DMA = (base generation) — we can compute a monotonic counter as: keep `last_ndtr` and accumulate: total_wr += (last_ndtr - ndtr) each time we sample... hmm, that's messy since NDTR wraps.

Simplest robust: use `wr = BUF_SIZE - DMA->NDTR` sampled at interrupt time and in available(), and `rd` as a monotonic 32-bit counter with masking? Let's think.

Actually the cleanest lock-free scheme:

- Producer index: `wr_idx = BUF_LEN - DMA NDTR` (0..255). Read live from hardware at any time — this is a single 16-bit volatile read, atomic on Cortex-M.
- Consumer index: `rd_idx` 0..255 (0..255 range), maintained by consumer only.
- Available = (wr_idx - rd_idx) & 0xFF... but that gives 0..255 and loses the distinction of "full".

Alternative and arguably better: maintain a software "consumed" pointer, and a monotonic byte count of DMA writes. Let me define:

Producer side (ISR + hardware): we know from HT/TC/IDLE events that data has arrived. Actually, we don't strictly need ISRs to compute the DMA position — we can read NDTR at any time. The IDLE interrupt is needed to detect the tail of a variable-length frame when DMA hasn't hit HT/TC.

Let me structure:

- Consumer (`uart_rx_read`) and producer (`uart_rx_available`) — wait, the API says `uart_rx_available()` is a producer... no. Let's re-read: "Exposes a lock-free single-producer/single-consumer API: size_t uart_rx_available(void); size_t uart_rx_read(uint8_t *dst, size_t max);" and "Is safe to call uart_rx_read() from the main loop while interrupts fire".

So: single producer = the DMA/ISR side (writing into buffer), single consumer = main loop calling uart_rx_read. `uart_rx_available()` is called by the consumer too (it reads the producer's state). Actually `available()` reads hardware NDTR (producer state) and the consumer's own rd index. So it's safe from either context as long as the rd index is only touched by the consumer. Hmm — but if `available()` reads rd and `read()` updates rd, and available() is called from the consumer only, fine. But if someone calls available() from ISR, that's a different context — we should note the contract: both available() and read() must be called from the same context (main loop / one consumer task). ISR never calls them.

Actually there is a subtlety: the ISRs need to know whether data is available to notify... Not needed.

Hmm, but many implementations use a software ring buffer copied out of the DMA buffer in the ISR. The question asks specifically to "compute the DMA write position and how you handle wraparound" — this strongly suggests the DMA-position-from-NDTR approach with a consumer index, i.e., reading directly out of the DMA buffer with no memcpy in the ISR. Let's do that. That's the elegant zero-copy approach.

Let me design with a monotonic sequence counter to make it fully correct:

Approach: use `uint32_t rd_count` (monotonic total bytes consumed) in consumer, and compute `wr_count` monotonically? Problem: NDTR wraps, so wr position wraps. To have a monotonic wr we'd need generations. Alternatively keep both as 0..255 indices plus a "full" flag handled by reserving one byte — but DMA writes all 256 bytes freely, so we can't reserve. Instead: detect overflow by tracking how much the consumer has consumed since last known wr, i.e., maintain `rd_count` monotonic and derive available as `wr_count - rd_count` where `wr_count` is also monotonic and computed as:

Actually, here's a clean trick: maintain `rd_count` (monotonic 32-bit) as the consumer's total-read counter, and `wr_count` (monotonic 32-bit) maintained by the producer... but the producer is hardware. However, we can compute a monotonic write count using the ISR events: each time we sample NDTR in the ISR, we can update a monotonic counter:

```
uint16_t ndtr = DMA->S2NDTR;
uint16_t wr = BUF_LEN - ndtr;
// delta since last sample
```
That requires knowing the last sampled value and handling wrap, which is doable but fragile if samples are far apart.

Simplest and honest: use 0..255 indices with the standard SPSC "one slot wasted / capacity 255" convention is not applicable. Instead use the "over-safe" convention: available = (wr - rd) & 0xFF, and document that if the consumer fails to drain the buffer within 256 bytes' worth of time, the oldest bytes are silently overwritten (typical for a byte-stream UART RX; that's the same behavior as most UART drivers). Additionally, we can detect overflow in the ISR: compare a software `rd_snapshot`? Hmm.

Alternatively, and I think best for a production answer: maintain BOTH:
- `wr` derived from NDTR (0..255) — hardware truth.
- `rd` a 0..255 consumer index.
- `uint32_t consumed` monotonic counter for overflow detection: In the ISR (HT/TC/IDLE), compute `available_now = (wr - rd) & 0xFF`. If a wrap occurs... Actually overflow detection: if the consumer is slower than 256 bytes, data is lost. We can detect it by having the ISR track the number of wrap events: each TC interrupt = one full wrap. If we also count consumer reads, we can detect: if (total_wrapped_bytes) > (bytes consumed + 256)... complicated.

Let me simplify: overflow detection via a monotonically increasing write counter maintained in ISRs, plus NDTR. Here's a robust way:

In ISR:
```
uint16_t ndtr = DMA NDTR;
uint32_t wr_pos = BUF_LEN - ndtr;
if (wr_pos < last_wr_pos) { wraps++; }   // hmm, not reliable if ISR late
last_wr_pos = wr_pos;
total_wr = wraps * BUF_LEN + wr_pos;  // approximate
```
This is fragile. Not worth it.

I think the cleanest answer: use the monotonic-consumer-counter + hardware wr index approach, where the consumer keeps `rd` as an index and `n_read` as a total counter, and available is computed as `(wr - rd) & MASK` — with the documented invariant that the buffer is 256 bytes and the consumer must drain before 256 bytes accumulate. Additionally, we can make the buffer 256 bytes with capacity 255 by... no, DMA needs 256.

Hmm, wait. Actually there's a much better trick to get a truly lock-free, unambiguous SPSC over a hardware-written region: keep a separate monotonic sequence number written by the producer (ISR) alongside the data? That adds ISR work.

Let me reconsider: The classic, widely used design (e.g., in many embedded UART DMA drivers) is:

```c
static volatile uint16_t hdma_rx_ndtr_snapshot;  // updated in ISR
static volatile uint16_t rx_rd;                  // consumer
```
and `available()` reads NDTR live from hardware. Since NDTR is a 16-bit volatile register read, and rd is only written by the consumer, we get:

available = (BUF_LEN - DMA NDTR - rx_rd) & (BUF_LEN - 1)

with BUF_LEN a power of two (256). Available ranges 0..255. If the DMA has wrapped more than once past rd, we lose data. Document that.

But actually — there's a neat improvement: since the DMA buffer is exactly 256 and we can make the *usable* region 255 by declaring BUF_LEN 256 but reserving... no.

OK here's another thought: We can avoid the ambiguity entirely by making the DMA buffer 256 bytes and treating the ring capacity as 256 but using a *monotonic consumer counter* and a *monotonic producer counter derived from the ISR's knowledge*. Let me just do the honest thing and provide overflow detection cheaply:

In the ISR, after computing the current hardware write position `wr`, we can detect that the consumer has fallen a full buffer behind if... we need the consumer's count of unread bytes at the time of wrap. Alternatively, count wraps in ISR (`wrap_count++` on TC) and count bytes consumed in the consumer (`total_read++`). Overflow occurred iff `wrap_count * 256 + wr - total_read > 256`... i.e., bytes produced - bytes consumed > 256. But bytes produced total = wrap_count*256 + wr is only correct if the ISR samples wr before the next wrap and TC interrupts aren't missed. TC interrupt in circular mode: with DMA in circular mode, TC fires each time NDTR reaches zero. If TC interrupts are enabled and the ISR is serviced within 256 bytes of time, we catch every wrap. At 115200 baud, 256 bytes take ~22 ms — plenty of time. So the ISR-based total-produce counter is reliable in practice. But there's a race: the ISR reads NDTR after the wrap already happened and TC flag not yet serviced... Then wr could be small while wrap_count not yet incremented → total produced underestimated → available underestimated. Slight, transient. Hmm.

I think for the answer, I should:
1. Present the design clearly.
2. Use the NDTR-derived write index + consumer read index, with power-of-two masking.
3. Explicitly handle the full/empty ambiguity by keeping the capacity at 256 and noting: the DMA is the producer and will overwrite the oldest data if the consumer is slower than one full buffer; provide a dropped-byte counter so this is observable rather than silent. We can implement the drop counter using the "was there a TC/HT event while consumer had > half the buffer pending" heuristic... Simpler: track drops in `uart_rx_read` — no.

Actually here's a clean way to count drops without races: maintain `rd` as a monotonic 32-bit counter and `wr_seq` as a monotonic 32-bit counter updated *only in the ISR* using the wrap detection, and compute available as `wr_seq - rd_seq`. Where wr_seq is updated as:

```
uint16_t ndtr = DMA->NDTR;
uint32_t pos = BUF_LEN - ndtr;
uint32_t wraps = (pos < s_last_pos) ? ... 
```

Meh. Let me instead do: since the buffer is a power of 2 and the DMA index is hardware-derived, use the "sequence-number SPSC" only for the consumer side:

`static volatile uint32_t rd;` monotonic, and index = rd & 255. Producer index from NDTR masked. available = (uint16_t)((wr - rd) & 0xFFFF)?? Since wr is 0..255 and rd is 0..4G, (wr - rd) & 0xFF gives 0..255 correctly mod 256. That's exactly the masked approach. Fine.

For drop detection, do it in the ISR: at each HT/TC/IDLE, compute `avail = (wr - rd) & 0xFF`; if `avail` is close to BUF_LEN... no, that's just "consumer is behind", not necessarily overflow. True overflow = consumer behind by > 256 bytes, which is invisible mod 256.

Better overflow detection: keep a second, software shadow copy? No — that defeats zero-copy.

Practical approach used by real drivers (e.g., ST's own, and TinyUSB-ish): use a software ring buffer of size N and capacity N-1 so full/empty is unambiguous; DMA writes into the software buffer via ISR memcpy. But the user explicitly wants the DMA position computed, implying zero-copy.

Decision: I'll present the zero-copy NDTR design as the main driver, and handle overflow explicitly and correctly by using a *monotonic* consumer counter and a *monotonic* producer byte counter maintained in the ISR with wrap detection, and I'll explain the race and why it's benign. Hmm, I worry about over-engineering and confusing the explanation.

Alternative cleaner idea: Make the DMA buffer 256 bytes, and have the ISR *not* be needed for position tracking at all, but use the IDLE/HT/TC interrupts only to wake the consumer. Then, for overflow detection, note that the DMA in circular mode simply overwrites; provide `uart_rx_dropped()` that is computed as: the consumer tracks `total_read`; the driver tracks `total_produced` accumulated in ISRs as `BUF_LEN` per TC + partial. Let me just do the accumulation properly:

Actually here's a trick that avoids wrap-detection races: accumulate in the ISR using NDTR deltas *with a 16-bit modular difference*, which is inherently wrap-safe if the ISR runs more often than the buffer wraps:

```
uint16_t ndtr = DMA->NDTR;
uint16_t delta = (s_last_ndtr - ndtr) & 0xFFFF;  // bytes transferred since last ISR (mod 65536)
s_produced += delta;
s_last_ndtr = ndtr;
```
Since delta < 256 (buffer size) as long as we're called at least once per wrap... but if the ISR is never called for a long time (e.g., IDLE-only), delta would be wrong? No: in circular mode NDTR just keeps decrementing and wrapping; delta between two samples is the true number of bytes DMA'd between them mod 65536. As long as fewer than 65536 bytes pass between samples, delta is exact. That's a very safe assumption at any baud rate (65536 bytes at 115200 = 5.7 s). And it's called on every HT/TC/IDLE. Actually we could even call it whenever available() is called... no, only consumer.

Hmm, but that requires the ISR to be called at least once per 65536 bytes. With IDLE + HT + TC enabled, that's guaranteed with any traffic. Good — so:

```
s_produced += (s_last_ndtr - ndtr) & 0xFFFF;   // exact byte count produced
```
initialized once at driver init with s_last_ndtr = BUF_LEN (NDTR initial value).

Then available = (uint16_t)(s_produced - s_consumed) — wait, that's mod 65536, and available can't exceed 256, so mod-65536 subtraction is fine as long as we clamp: available = s_produced - s_consumed, which is in [0, 256] if no overflow, or negative if overflow occurred (consumer... no, produced >= consumed always if we never read garbage). Hmm, if the DMA overwrites data the consumer hasn't read, then produced continues to increase, so available = produced - consumed keeps growing beyond 256 — wrong. Because the consumer's rd index wraps around and passes produced.

Ugh. Let's think again: with true monotonic counters, overflow means: consumed_total is behind produced_total by more than BUF_LEN. The consumer's index rd = consumed_total & 255, which lags produced by > 256 → available mod 256 = produced - consumed (mod 256) which is "correct mod 256" but the consumer can't tell it's actually larger. If we keep both as 32-bit monotonic: produced (from ISR accumulation) and consumed (32-bit monotonic in consumer), then `avail = produced - consumed` can be > 256, and we clamp read() to at most 256 bytes... but the data for the extra bytes is gone (overwritten). So we'd return stale/garbage. So we must detect overflow and reset: if `produced - consumed > BUF_LEN`, then data loss occurred; we can set `consumed = produced - BUF_LEN` (i.e., discard the oldest, keep the newest 256 bytes... but the newest 256 bytes aren't all valid either since DMA just wrapped — actually the region between rd and wr IS the valid data, which is exactly the most recent min(produced-consumed, 256) bytes). Hmm, if produced - consumed > 256, the valid data is the last 256 bytes: from wr-256+1..wr? No — data from wr backwards 256 bytes includes bytes that were overwritten... In circular mode, buffer[0..255] holds the most recent 256 bytes at all times (once full). So if the consumer is more than 256 behind, the oldest readable data starts at wr+1 (just after the write pointer) — the data is: bytes from position wr+1..wr are all valid except... hold on. If consumer is 300 behind, then bytes consumed 0..299 total. The buffer contains produced-255..produced. The consumer should read produced-255..produced (256 bytes) but has only read up to produced-300, so bytes produced-300..produced-256 were already consumed... no wait, consumed means already read. Consumer read up to total index `consumed`. Unread = produced - consumed = 300. Valid data available = last 256 = indices produced-256+1 .. produced. The first 44 unread bytes (produced-300..produced-257) are gone. So we set consumed = produced - 256 and count 44 as dropped. That's a correct and clean recovery!

And detection: `if (produced - consumed > BUF_LEN) { dropped += (produced - consumed) - BUF_LEN; consumed = produced - BUF_LEN; }`. But this needs to happen in the consumer (writing `consumed`) reading `produced` (volatile, written by ISR). Race: produced changes between reads → we recompute; the SPSC contract: only the consumer writes `consumed`, only the ISR writes `produced`, both are 32-bit aligned → atomic. The recomputation is idempotent-safe: read produced twice? If produced advances between the two reads, the first read's snapshot is what we use consistently. Let's write:

```
static inline size_t avail_snapshot(uint32_t *p_drop_fix) {
    uint32_t p = s_produced;      // single volatile 32-bit read
    uint32_t c = s_consumed;
    uint32_t n = p - c;
    if (n > BUF_LEN) { ... }
}
```
Careful: this is a "recovery" that mutates consumer state; only consumer does it. Fine. But there's an ordering subtlety: `s_produced` is updated in the ISR *after* the DMA has written the bytes, so it's a safe publication point. Also the ISR must ensure the DMA has actually written the data before we bump s_produced — reading NDTR happens after the DMA wrote those bytes (NDTR decrements after each transfer), so bytes [wr, produced) are in memory. Actually careful: s_produced is bumped by the delta of NDTR, which means all bytes up to the sampled NDTR are done. Good. There's a subtlety: NDTR read is not synchronized with memory writes on Cortex-M4 with DMA? There can be a slight issue where the last DMA write hasn't reached memory (write buffer) when we read NDTR. Standard practice: reading NDTR tells you the number of completed transfers; Cortex-M4 with AHB... The DMA controller decrements NDTR after the transfer completes on the bus. There's a known caveat about reading data written by DMA right after a TC — usually fine because the DMA has completed the bus write before decrementing NDTR. I'll mention that IDLE detection plus the fact that we read data in the consumer later (after the interrupt latency) makes it safe in practice; the classic issue is with the DMA FIFO in direct mode. We can set FIFO mode 0 (direct) for peripheral-to-memory with byte-peripheral width to avoid FIFO flush issues. Actually ST's AN4031 recommends using FIFO direct mode for UART with byte peripheral. Or use FIFO with peripheral burst single and memory burst single → FIFO threshold 1/2... For simplicity: FIFO disabled (direct mode). Then DMA reads directly from RXDATA per request. That's fine for UART since each RXNE request is a byte.

Hmm, one important detail: on STM32F4, USART RX DMA requests: for STM32F4 (early revisions), DMA requests are auto-switched; for newer STM32F4 (rev X/Y, e.g., STM32F405 with rev Z?) — Actually the DMA request auto-switching feature ("bit HDMA selection"?) Let me recall: On STM32F4, DMA one-shot/flow controller? The relevant thing: "DMA stream FIFO" and the note in RM0385 about "DMA requests generated by the USART ... The DMA controller must be configured in circular mode for the USB and SDIO..."? Hmm. There is a known errata about "DMA FIFO" and "USART DMA requests" on STM32F4: RM0385 section on DMA: "the DMA FIFO must be enabled..." Let me not go too deep; I'll mention configuring FIFO in direct mode (FMF=0, PSIZE/MSIZE = byte, PINCMODE/PMINC off) and that this avoids the F4 FIFO threshold issues. Actually many ST examples for F4 use `DMA_FIFOMode_X` with periph burst single & memory burst single & FIFO threshold full? Let's keep it simple: direct mode is safest for UART byte streams. I'll note it.

Also there's the well-known STM32F4 issue: after DMA in circular mode + IDLE detection, you must clear IDLE by reading SR (or ICAR?). Standard: clear IDLE by reading USART_SR then USART_DR (the "read SR then DR" sequence). Or use ICR register (STM32F4 has ICR — "interrupt flag clear register" w1cz). Yes, STM32F4 has USART_ICR with IDLECF, TCF, etc. Use ICR to clear flags. Note: for USART on F4, reading ICR IDLECF clears IDLE. Good.

Also need to handle ORE (overrun) error flag: if ORE is set, DMA stops requesting? On F4, when ORE is set, RXNE stays set... Actually with DMA, ORE occurs when a new byte arrives while RXNE=1 and the DMA hasn't drained. If DMA is enabled and circular, ORE can occur if the DMA is stalled (e.g., bus contention) — rare. But also, when the DMA is disabled/restarted, or after a break. We should clear ORE in the error handler to avoid the RX stuck. Also handle FE/NE/PE errors. I'll add a simple error handler that clears flags and optionally counts errors.

Also important: the "half transfer / complete" interrupts are used as "new data" notifications per the requirement, plus IDLE. I'll implement:
- DMA HT (half transfer) and TC (complete transfer) on the RX stream → "there's data".
- USART IDLE → "end of frame, all pending bytes are now stable".
All three push a "data ready" notification (e.g., increment a `rx_irq_count` sequence, or call a user callback / set an event flag / give a semaphore). The requirement says these interrupts "detect new data". I'll expose an optional callback `uart_rx_notify_cb` and/or a flag/sequence counter the main loop can poll.

Let me also make sure about the IDLE handling detail: when IDLE fires, the DMA may still be mid-transfer of the last byte? IDLE means the line has been idle for one frame time, so the last byte has been fully received and moved to DR→DMA (or is in the DMA FIFO if FIFO enabled — with direct mode, no FIFO). With direct mode, RXNE→DMA happens quickly. There's a tiny window where the last byte is in DR but the DMA hasn't done the request yet? After the byte is received, RXNE sets, DMA request is serviced within a few bus cycles. The IDLE event occurs after ~1 frame time (87 µs at 115200), so the DMA will have completed. Safe.

Now, the API:

```c
size_t uart_rx_available(void);
size_t uart_rx_read(uint8_t *dst, size_t max);
```

Both called from the consumer (main loop). Lock-free: no critical sections. Uses:
- `s_produced` (volatile uint32_t, written by ISR only)
- `s_consumed` (uint32_t, written by consumer only) — must be volatile because ISR reads it for overflow detection? Actually the ISR doesn't need to read s_consumed if the consumer does the overflow fix. But the ISR might want to... no. Then s_consumed doesn't need volatile if only the consumer touches it. But for safety/debug, mark volatile. Hmm, if only consumer touches it, volatile is unnecessary but harmless. I'll mark it volatile and note it.

Wait — do we even need s_produced accumulated in the ISR? available() could compute wr directly from NDTR:

```
static size_t rx_available(void) {
    uint32_t wr = (uint32_t)(BUF_LEN - (DMA_Stream->NDTR & BUF_MASK)); // careful
    ...
}
```
But then overflow detection needs produced/consumed monotonic anyway. Using s_produced from the ISR makes available() a cheap pair of 32-bit loads (no bus access to the DMA registers, no AHB contention with the DMA — nice bonus). But then available() is only updated when an interrupt fires; that's fine because data only appears when an interrupt fires... Not exactly: HT/TC/IDLE fire only at those events, and available() would then report the accumulated produced count which lags the true hardware position between interrupts. That would under-report available bytes until the next interrupt. E.g., consumer calls available() → 100 bytes; DMA gets 20 more; no interrupt yet (no IDLE, not half/full) → available() returns 100, missing 20. The consumer would then read 100 and wait. But if the consumer waits for a notification (IDLE/HT/TC), it will get woken. However if the consumer polls available() in a loop without blocking, it'd see stale values until the next interrupt. That's a real downside.

Solution: compute the live position from NDTR in `available()`/`read()` (single 16-bit volatile read from the DMA register — cheap), and use the ISR only for notification and for accumulating a monotonic produced counter used *only* for overflow accounting. Hmm, but then two sources of truth.

Alternative: make available() read NDTR live and compute wr; keep `rd` as a monotonic 32-bit consumer counter; available = (uint16_t)(wr - (rd & 0xFF))?? Let's define:

- `wr` = BUF_LEN - NDTR (live).
- consumer keeps `consumed` (monotonic uint32). Its index = consumed & 255.
- available_live = (uint32_t)((int32_t)wr - (int32_t)(consumed & 0xFF))... using unsigned arithmetic: `n = (wr - (consumed & BUF_MASK)) & BUF_MASK`? That gives 0..255 with the mod-256 ambiguity, and can't detect overflow.

To detect overflow with live wr we need the number of wraps, which we can get from the ISR's accumulated `s_produced`. So: keep `s_produced` (ISR-accumulated, monotonic, mod 2^32) for overflow detection, and use live NDTR for the actual position. Then:

```
uint32_t p = s_produced;          // monotonic, ISR
uint32_t c = s_consumed;          // monotonic, consumer
if (p - c > BUF_LEN) { drop = (p - c) - BUF_LEN; c = p - BUF_LEN; }
wr = BUF_LEN - NDTR;
avail = (wr - (c & BUF_MASK)) & BUF_MASK;   // 0..255
```
Hmm, but p (ISR-accumulated) and wr (live) must be consistent: p mod 256 should equal wr at all times if p is accumulated correctly. Is it? p = total bytes DMA'd since init (mod 2^32). wr = p mod 256 exactly (since buffer is 256 and DMA position is total mod 256). Yes! p mod 256 == wr always (given the accumulation is exact). And p - c = number of bytes in the ring (if no overflow) which is ≤ 256, and (wr - c) mod 256 = (p - c) mod 256. So actually available = (p - c) mod 256, no need for NDTR at all — EXCEPT that p is only updated in the ISR (stale between interrupts).

So: to have live available, read NDTR live. Then to have overflow detection, we need to know the true total produced. Combine: at each call, we can update p from the NDTR delta:

```
uint16_t ndtr = DMA->NDTR;
uint32_t delta = (s_last_ndtr - ndtr) & 0xFFFF;  // exact if < 65536 bytes since last sample
s_produced += delta;
s_last_ndtr = ndtr;
```
But this writes s_produced from the consumer → violates SPSC (two writers). Unless we do the accumulation only in the ISR and accept slight staleness... 

OK, decision time. Let me pick the design that is simplest to explain and defensible, and mention alternatives:

**Design chosen**: Producer = DMA + ISRs. ISRs maintain `s_wr_count` (monotonic, 32-bit, only ISR writes) computed from NDTR deltas (mod-16-bit safe). Consumer maintains `s_rd_count` (monotonic 32-bit, only consumer writes). `uart_rx_available()` computes `n = s_wr_count - s_rd_count`, clamps/rejects if > BUF_LEN (overflow, fix up and count drops), then returns n (0..256). Data is read from the DMA buffer at index `s_rd_count & 0xFF`.

Staleness: `s_wr_count` updates only in ISRs, so available() may under-report by a few bytes between interrupts. Mitigation: the consumer should block/wait on the notification (event flag / semaphore) rather than poll; and IDLE fires at the end of every frame, HT/TC at 128/256-byte boundaries, so at most one frame's worth of lag... Actually, consider: consumer wants to read a partial frame that isn't terminated yet. IDLE hasn't fired, no HT/TC → available() reports the count as of the last ISR, which could be 0 or stale. The consumer would block. When IDLE fires, it wakes and reads. That's the normal "frame-based" usage. For a byte-stream consumer that wants low latency, HT/TC give updates at 128-byte granularity. Hmm, but if the stream is slow (e.g., 10 bytes then pause), the consumer blocks until IDLE — fine, that's the desired behavior anyway.

But there's a subtle issue: suppose the consumer reads all data, then more bytes arrive, IDLE fires → s_wr_count updated → wake → read. Good.

Alternatively, make available() read NDTR live and use a *separate* mechanism for overflow: the ISR could detect overflow by checking whether the consumer's rd index has been passed... The ISR can read s_rd_count (consumer-written) — that's fine for SPSC (each side reads the other's index; that's exactly the classic SPSC ring with head/tail). But the mod-256 ambiguity again: ISR sees rd index and wr index, both 0..255; can't tell if the consumer is 300 behind. Unless the ISR keeps its own monotonic wr and the consumer's monotonic rd — which is exactly my design. And then for live-ness we could compute the position live in available() as: `wr_live = BUF_LEN - NDTR`, and the count as `(wr_live - rd_index)` where rd_index = s_rd_count & 0xFF... but we need to know whether the consumer is >256 behind, which requires the monotonic difference. And the monotonic difference requires live produced... circular.

Resolution: use `p_live` computed as `wr_live + 256 * s_wrap_generations`? Where s_wrap_generations is incremented by the ISR on TC. Then available = p_live - c, where p_live = (BUF_LEN - NDTR) + 256*gens... but gens and NDTR must be sampled consistently (NDTR read before/after gens read may straddle a wrap). Doable with care: read NDTR first, then gens; if a wrap occurred in between, gens is one higher than consistent with NDTR → p_live overestimated by 256 → available too large by 256 → could read garbage. To be safe, read gens, then NDTR, then gens again; if gens changed, retry. That's getting heavy.

I'll go with the ISR-accumulated monotonic counter (`s_wr_count`), and explicitly discuss the staleness: "available() reflects data that the DMA has committed and that we've observed; since the only producers of new data are HT/TC/IDLE interrupts (which is exactly what the spec asks us to use to detect new data), this is not a practical limitation — the consumer is woken by the same interrupts." Also mention that if you want live polling, you can read NDTR directly (I'll show a helper `uart_rx_hw_pos()`), and explain the trade-off.

Hmm, wait. Actually, let me reconsider — maybe a cleaner formulation that is both live AND overflow-safe:

The consumer keeps `s_rd_count` monotonic. `available()` computes:

```
uint16_t ndtr = DMA_STREAM->NDTR;
uint32_t wr_pos = (uint32_t)(RX_BUF_SIZE - ndtr);      // 0..255, live
uint32_t c = s_rd_count;
uint32_t rd_pos = c & RX_BUF_MASK;
uint32_t n = (wr_pos - rd_pos) & RX_BUF_MASK;          // 0..255, live, mod-256
```
Overflow: detect as "n == 0 but we expected data"? Not detectable.

I think the honest, high-quality answer: present the ISR-updated monotonic counters (design A) as primary because it gives unambiguous full/empty and drop detection, and mention design B (pure NDTR-derived) as a lighter variant with its caveat. Actually — hold on. Let me reconsider whether design A's staleness is really an issue given we also want the ISRs to be the notification mechanism. Yes it's fine. And actually I realize we can have the best of both worlds cheaply:

In `available()` and `read()`, read NDTR live to get `wr_pos`. Then, to get an unambiguous count, use the ISR-maintained *generation count* only for overflow detection with a tolerance. Specifically:

```
uint32_t p = s_wr_count;              // ISR-accumulated (may lag a few bytes)
uint32_t live_p = p + ((wr_pos - (p & RX_BUF_MASK)) & RX_BUF_MASK);  // extrapolate live position
```
Wait, that's neat! `live_p` = p rounded up to the next position congruent to wr_pos mod 256, within [p, p+255]. Since p lags the true total by at most 255 bytes (the ISR runs at least once per 256 bytes... does it? HT fires every 128 bytes and TC every 256 bytes, so the lag is at most 255 bytes assuming no missed interrupts; and IDLE resets... yes, lag ≤ 256ish), `live_p ≥ p` and `live_p ≤ p + 255`. And live_p ≡ true_total (mod 256) and true_total - live_p ∈ [0, 255]. So live_p ≤ true_total, i.e., live_p under-estimates by < 256. Then available = live_p - c is a lower bound on the true unread count, never over-estimating → we never read bytes the DMA hasn't written. And overflow: if live_p - c > 256, we know there's been an overwrite. 

Hmm, but there's a risk: if the ISR misses a wrap (impossible with TC enabled and 256 bytes taking 22 ms), live_p could be < true_total - 256... Then available under-reports but never over-reports. Actually wait: is `live_p` guaranteed ≤ true_total? live_p = p + ((wr_pos - p) mod 256). true_total ≡ wr_pos (mod 256) — is that true? true_total is the total bytes DMA'd since init; wr_pos = true_total mod 256. Yes, exactly (buffer size 256, DMA position = total mod 256). So true_total = wr_pos + 256*k for some k ≥ 0. p ≡ true_total (mod 256) too (if the accumulation is exact) → p = wr_pos + 256*m with m ≤ k. live_p = wr_pos + 256*max(m, ...) hmm: (wr_pos - p) mod 256 = 0 since both ≡ wr_pos mod 256! So live_p = p. Oops — that means if p is accumulated correctly mod 256, then wr_pos == p & 255 always, and live_p = p. So no live extrapolation possible; the live NDTR gives exactly p mod 256. So available truly = (p - c) mod 256 and p is the only source of the "how many wraps" info. Therefore live-ness requires reading NDTR and accepting the mod-256 ambiguity. Confirmed: you cannot have both live position and unambiguous count without the ISR keeping the wrap count. 

So: to have live available, use `n = (wr_pos - rd_pos) & 255` (mod-256, ambiguous at exactly-full) and accept silent overwrite on overflow (documented, with optional drop counter from the ISR: the ISR can check `(wr_pos - rd_pos) & 255`... can't detect).

To have unambiguous count + drop detection, use ISR-accumulated monotonic counters (slightly stale, but the same interrupts wake the consumer).

I'll go with: **ISR-accumulated monotonic counters as the primary**, and I'll add a note about reading NDTR live if you prefer polling, explaining the trade-off. Hmm, but the user asked "Explain how you compute the DMA write position and how you handle wraparound" — the NDTR read is central either way (ISR reads NDTR to compute position and accumulate). Good, that satisfies the ask.

Hmm, hold on. Let me reconsider once more, because there's an even simpler and very common approach that avoids all this: since the ISR is already running on HT/TC/IDLE, and the requirement is just to expose available()/read(), maybe simplest correct: ISR copies? No — the user explicitly wants no copy? Not stated, but "compute the DMA write position" implies zero-copy read from the DMA buffer. Yes, zero-copy.

Let me now also reconsider: maybe I'm overcomplicating with drop detection. Let me include it but keep it compact and clearly explained. I think a good answer includes:

1. Hardware setup (pins, clocks, UART, DMA stream, NVIC) — register-level.
2. The core ring: DMA buffer + NDTR → wr position; consumer rd index; zero-copy read spanning the wrap.
3. ISRs: DMA HT/TC, USART IDLE, plus error handling; each just bumps counters and calls a notify hook.
4. Lock-free SPSC API with memory-barrier-free reasoning (single 32-bit aligned loads/stores are atomic on CM4; only one writer per variable; no critical sections; consumer never blocks mid-copy... well, copy is in read()).
5. Wraparound handling in read() (chunked copy with two memcpy calls).
6. Overflow policy.
7. Notes: cache (F4 has no D-cache, so no coherency issue — mention F7/H7 would need it), DMA FIFO mode, IDLE clear sequence, ORE handling, re-init, priority considerations, and the "don't call read() from ISR" contract.

Let me write the code.

Register-level for STM32F4 (I'll target STM32F407VGT6 / USART1 on PA9/PA10, DMA2 Stream2 Channel4). Let me get the details right:

STM32F407 DMA request mapping: USART1_RX = DMA2 Stream 2, Channel 4. USART1_TX = DMA2 Stream 7, Channel 4. USART2_RX = DMA1 Stream 5, Channel 4. USART3_RX = DMA1 Stream 3, Channel 4 (or Stream 1?). Let me recall RM0090 Table 23 (DMA2 request mapping for STM32F40xx):
- DMA2 Stream 2: Channel 4 = USART1_RX? Let me recall the standard table:
  DMA2 Stream0: CH4 = SDIO? Hmm.
  
Common knowledge: For STM32F4-Discovery (STM32F407VG), USART1 TX = DMA2 Stream7 Channel4, USART1 RX = DMA2 Stream2 Channel4. Yes, I'm fairly confident: USART1_RX → DMA2 Stream2 Channel4. And USART2_RX → DMA1 Stream5 Channel4. USART6_RX → DMA2 Stream1 Channel5? Let me not enumerate; I'll just note the mapping table reference and use USART1/DMA2 Stream2 Ch4, telling the user to check Table in RM0090 for their peripheral.

DMA stream registers:
- DMA_SxCR: EN, MINC, PINC, CIRC, DIR, PSIZE, MSIZE, PINC, CT (channel), TCIE, HTIE, TEIE.
- DMA_SxNDTR
- DMA_SxPAR, DMA_SxM0AR
- DMA_LIFCR (stream 0..3) / DMA_HIFCR (streams 4..7): CTFIFx, HTFIFx, TEIFIFx, DMEIFx, FEIFx.

NVIC: DMA2_Stream2_IRQn = 12? Let me recall IRQ numbers for STM32F4:
- DMA2_Stream0_IRQn = 56
- DMA2_Stream1_IRQn = 57
- DMA2_Stream2_IRQn = 58
- DMA2_Stream3_IRQn = 59
- DMA2_Stream4_IRQn = 60
- DMA2_Stream5_IRQn = 61
- DMA2_Stream6_IRQn = 62
- DMA2_Stream7_IRQn = 63
- DMA1_Stream0_IRQn = 8 ... DMA1_Stream7_IRQn = 15? Let me recall: DMA1_Stream0_IRQn = 8, Stream1 = 9, Stream2 = 10, Stream3 = 11, Stream4 = 12, Stream5 = 13, Stream6 = 14, Stream7 = 15? Hmm, actually I think DMA1 Stream0_IRQn = 8, and the numbering is 8..15 for streams 0..7? Let me check: STM32F4xx IRQn: 
  WWDG=0, PVD=1, TAMPER=2, RTC=3, FLASH=4, RCC=5, EXTI0=6, EXTI1=7, EXTI2=8, EXTI3=9, EXTI4=10, DMA1_Stream0=11, DMA1_Stream1=12, DMA1_Stream2=13, DMA1_Stream3=14, DMA1_Stream4=15, DMA1_Stream5=16, DMA1_Stream6=17, ADC=18, CAN1_TX=19, ...
  
Yes! I'm fairly confident: DMA1_Stream0_IRQn = 11 through DMA1_Stream7_IRQn = 18? No wait, ADC=18. Hmm. Let me re-derive from the STM32F401/F411 vector table which is shorter... 

Standard STM32F4 (RM0090 Table 47 vector table):
Position 0: WWDG
1: PVD
2: TAMPER
3: RTC
4: FLASH
5: RCC
6: EXTI0
7: EXTI1
8: EXTI2
9: EXTI3
10: EXTI4
11: DMA1_Stream0
12: DMA1_Stream1
13: DMA1_Stream2
14: DMA1_Stream3
15: DMA1_Stream4
16: DMA1_Stream5
17: DMA1_Stream6
18: ADC
19: CAN1_TX
20: CAN1_RX0
21: CAN1_RX1
22: CAN1_SCE
23: EXTI9_5
24: TIM1_BRK_TIM9
25: TIM1_UP_TIM10
26: TIM1_TRG_COM_TIM11
27: TIM1_CC
28: TIM2
29: TIM3
30: TIM4
31: I2C1_EV
32: I2C1_ER
...
Hmm, that leaves DMA1_Stream0..6 = 11..17 and ADC=18, but there should be DMA1_Stream7. Let me recount: Actually I believe the order is: ... EXTI4 (10), DMA1_Stream0 (11), DMA1_Stream1 (12), DMA1_Stream2 (13), DMA1_Stream3 (14), DMA1_Stream4 (15), DMA1_Stream5 (16), DMA1_Stream6 (17), ADC (18)... that's only 7 DMA1 streams (0-6) before ADC. Hmm, but DMA1 has 7 streams (0..6) on STM32F4! Yes — DMA1 has 7 streams, DMA2 has 8 streams. Correct! DMA1: streams 0-6; DMA2: streams 0-7. 

So DMA1_Stream0_IRQn = 11 ... DMA1_Stream6_IRQn = 17. And DMA2_Stream0_IRQn = 56, DMA2_Stream1=57, DMA2_Stream2=58, DMA2_Stream3=59, DMA2_Stream4=60, DMA2_Stream5=61, DMA2_Stream6=62, DMA2_Stream7=63. Let me verify DMA2_Stream0 = 56: counting from the end: the last IRQs are ... DMA2_Stream7=63, and there are 43 external IRQs? For STM32F407, IRQ positions 0..67 or so. I'm fairly confident about DMA2_Stream0_IRQn = 56 in stm32f4xx.h. Actually let me double check with known values: EXTI15_10_IRQn = 40, OTG_FS_WKUP=42, TIM6_DAC=54, TIM7=55, DMA2_Stream0=56, DMA2_Stream1=57, DMA2_Stream2=58, DMA2_Stream3=59, DMA2_Stream4=60, DMA2_Stream5=61, DMA2_Stream6=62, DMA2_Stream7=63, OTG_FS=67, I2C3_EV=72, I2C3_ER=73, FPU=81. Yes, I'm reasonably confident: OTG_FS=67, OTG_FS_WKUP=68, DMA2_Stream3=59... I'll use the symbolic names from stm32f4xx.h anyway (DMA2_Stream2_IRQn, USART1_IRQn), so exact numbers don't matter. Good — use symbolic names and note they come from the CMSIS header.

USART1 base 0x40011000, DMA2 base 0x40026400 (DMA2 = 0x40026400 for STM32F4? DMA1 = 0x40020000, DMA2 = 0x40026400? Hmm: On STM32F4, DMA1 base = 0x40020000, DMA2 base = 0x40026400? Let me recall: DMA2 base address for STM32F4 is 0x40026400? Actually I recall DMA2 = 0x40026400 for STM32F4? Hmm, STM32F4 memory map: AHB1 peripherals: GPIOA 0x40020000, GPIOB 0x40020400, GPIOC 0x40020800, GPIOD 0x40020C00, GPIOE 0x40021000, GPIOH 0x40021C00, CRC 0x40023000, DMA1 0x40020000? That conflicts with GPIOA. Let me think again.

STM32F405/407 memory map (RM0090 Table 4):
- 0x2000_0000 SRAM1 (112K), 0x2000_C000 SRAM2 (16K), 0x2001_0000 CCM (64K)
- 0x4000_0000 FLITF? 
- 0x4001_0000..0x4001_53FF: GPIOA(0x40020000)? no.

Let me recall specific known values: 
- USART1_BASE = 0x40011000 ✓ (APB2)
- USART2_BASE = 0x40004400 ✓ (APB1)
- GPIOA_BASE = 0x40020000 ✓
- GPIOB = 0x40020400, GPIOC = 0x40020800, GPIOD = 0x40020C00, GPIOE = 0x40021000, GPIOF=0x40021400, GPIOG=0x40021800, GPIOH=0x40021C00
- I2C1 = 0x40005400
- SPI1 = 0x40013000
- RCC = 0x40023800 ✓
- DMA1 = 0x40020000? That collides with GPIOA. Hmm. I think DMA1 = 0x40020000 is wrong. Let me think: STM32F4 DMA1 base is 0x40020000? Actually I'm now recalling STM32F4: 
  - DMA1: 0x4002 0000 ... no.
  
Let me recall from stm32f407xx.h:
```
#define DMA1_BASE             APB1_PERIPH_BASE   /* 0x40000000 */
#define DMA2_BASE             (AHB1PERIPH_BASE + 0x6400U)
```
AHB1PERIPH_BASE = 0x40020000. So DMA2 = 0x40026400. And DMA1 = APB1_PERIPH_BASE + 0x0000? Hmm, APB1PERIPH_BASE = 0x40000000, and TIM2 = APB1PERIPH_BASE + 0x0000 = 0x40000000. Yes! TIM2 is at 0x40000000 on STM32F4. And DMA1 is at 0x40020000? No...

Actually I'm quite sure: On STM32F4, DMA1 is at 0x4002 0000 and GPIOA is at 0x4002 0000 — impossible. Let me look at it differently: I recall DMA1_Stream0 base = 0x4002 0000 for STM32F4? And GPIOA = 0x4002 0000... 

Hmm, I now recall for STM32F4: GPIOA_BASE = 0x40020000 is definitely right (used in countless examples: `GPIOA->MODER`). And DMA1_BASE = 0x40020000 would clash. So DMA1 must be elsewhere. I'm now fairly confident DMA1 = 0x4002 0000 is for STM32F1? No, STM32F1 DMA1 = 0x4002 0000 and GPIOA = 0x4001 0800. Yes! On STM32F1, DMA1 base = 0x40020000, peripherals at 0x4001xxxx, GPIOA at 0x40010800. And on STM32F4, DMA1 = 0x40020000? Conflict with GPIOA=0x40020000. So on F4, DMA1 must be at a different address. 

I recall STM32F4 DMA1 = 0x4002 0000... no. Let me think about the F4 memory map more concretely:
APB1 (0x40000000–0x40007FFF): TIM2/TIM3/TIM4/TIM5/WWDG(0x40002C00?)/SPI2(0x40003800)/USART2(0x40004400)/I2C1(0x40005400)/I2C2(0x40005800)/USB(0x40006000)/CAN1(0x40006400)/PWR(0x40007000).
APB2 (0x40010000–0x40013FFF): TIM1(0x40010000)/USART1(0x40011000)/USART6(0x40011400)/ADC1(0x40012000)/SPI1(0x40013000)/SPI4(0x40013400)/UART7-8(0x40013800/0x40013C00)/SYSCFG(0x40013800?)...
AHB1 (0x40020000–0x4003FFFF): GPIOA(0x40020000)...GPIOH, CRC(0x40023000), RCC(0x40023800), FSMC bank1(0xA000)... Hmm, so where's DMA1/DMA2? DMA2 = AHB1PERIPH_BASE + 0x6400 = 0x40026400. And DMA1 = 0x40025400? Hmm.

Actually! I remember now: For STM32F4, `DMA1_BASE = 0x40020000` is definitely wrong; the correct is:
```
#define DMA1_BASE             APB1PERIPH_BASE + 0x0000?? 
```
No. Let me recall the actual stm32f4xx.h snippet:

```c
/* Standard peripheral definitions *********************************/
/*---------------------- On-Chip RAM ------------------------------*/
#define SRAM1_BASE            0x20000000UL
...
/*----------------------AHB1 peripherals---------------------------*/
#define AHB1PERIPH_BASE       PERIPH_BASE  /* 0x40020000 */
#define PERIPH_BASE           0x40000000UL
```
Hmm, PERIPH_BASE = 0x40000000, APB1PERIPH_BASE = PERIPH_BASE, APB2PERIPH_BASE = PERIPH_BASE + 0x10000 = 0x40010000, AHB1PERIPH_BASE = PERIPH_BASE + 0x20000 = 0x40020000. Yes, that's consistent with GPIOA=0x40020000 and RCC=0x40023800 (AHB1+0x3800). ✓.

DMA1 and DMA2: I'm now recalling `#define DMA1_BASE  0x40020000`... conflict. Alternatively `#define DMA1_BASE (APB1PERIPH_BASE + 0x6400)`? no that's APB1+0x6400 = 0x40006400 = CAN1.

Hmm, what about: DMA1 = 0x4002 0000 is STM32F4? Let me check the STM32F407 datasheet memory map figure... I recall the F4 map has "DMA1 0x4002 0000 – 0x4002 0BFF"? and GPIOA "0x4002 0000"? 

Let me try another approach: I definitely remember `DMA2_Stream0_BASE (DMA2_BASE + 0x10)` and `#define DMA2_BASE (AHB1PERIPH_BASE + 0x6400U)` → 0x40026400. And `#define DMA1_BASE APB1PERIPH_BASE` → 0x40000000? That's TIM2's address... but TIM2_BASE = APB1PERIPH_BASE + 0x0000 = 0x40000000. Conflict again.

OK here's another memory: STM32F4 HAL: `#define DMA1_BASE_IS (0x40020000UL + 0x00000000UL)`? Hmm no.

I think the resolution: On STM32F4, DMA1 is at 0x4002 0000? and GPIOA at 0x4002 0000?? Both can't be. Let me recall the actual STM32F405RG pinout/memory map from the datasheet: 

AHB1 bus: 
- 0x4002 0000 – 0x4002 03FF: Reserved (OTG FS? no)
- GPIOA: 0x4002 0000

Hmm, I'm going in circles. Since I'm using register-level code, I could avoid hardcoding base addresses by using the CMSIS device header symbols (DMA2_Stream2, USART1, RCC, GPIOA) from stm32f407xx.h, which is the sane thing to do anyway. I'll use CMSIS symbolic registers (`DMA2_Stream2->CR`, `USART1->SR`, etc.) and note that these come from the vendor header, so I don't need to state base addresses. That sidesteps the issue elegantly and is best practice. I'll mention "USART1_RX is DMA2 Stream 2, Channel 4 — check RM0090 Table 26 for your UART".

Hmm, but the user asked for "register-level or LL". Using CMSIS struct pointers is register-level (no HAL). 

Now let me write the code.

```c
/* uart_rx_dma.c — STM32F4 UART RX via circular DMA + IDLE, zero-copy SPSC ring */

#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include "stm32f4xx.h"   /* CMSIS device header: USART1, DMA2_Stream2, RCC, GPIOA, NVIC */
```

Configuration macros:

```c
#define RX_BUF_SIZE   256u
#define RX_BUF_MASK   (RX_BUF_SIZE - 1u)

/* --- board config: USART1 TX/RX on PA9/PA10, 115200 8N1 --- */
#define RX_UART           USART1
#define RX_UART_IRQn      USART1_IRQn
#define RX_UART_CLK_EN()  (RCC->APB2ENR |= RCC_APB2ENR_USART1EN)
#define RX_UART_IRQ_...
#define RX_DMA            DMA2_Stream2
#define RX_DMA_IRQn       DMA2_Stream2_IRQn
#define RX_DMA_CHANNEL    4u
#define RX_DMA_LIFCR      DMA2->LIFCR   /* streams 0..3 */
#define RX_UART_RX_PIN    10u /* PA10 */
```

Buffer must be aligned; DMA doesn't require alignment for byte transfers but it's good practice: `__attribute__((aligned(32)))` or at least 4. Also note: for STM32F4 there's no D-cache so no clean/invalidate needed (mention F7/H7 caveat).

State variables:

```c
static uint8_t  s_rxbuf[RX_BUF_SIZE] __attribute__((aligned(4)));

/* Producer state: written ONLY by DMA ISRs */
static volatile uint32_t s_wr_total;   /* monotonic total bytes DMA'd since init */
static volatile uint16_t s_ndtr_last;  /* last NDTR sample, for delta accumulation */

/* Consumer state: written ONLY by the consumer (main loop) */
static uint32_t s_rd_total;            /* monotonic total bytes consumed */
static volatile uint32_t s_dropped;    /* bytes lost to overflow (written by consumer) */
```

Hmm, s_ndtr_last written by ISRs only (all three ISRs) — but if HT and TC and IDLE ISRs can preempt each other? They're different IRQs. If DMA2_Stream2_IRQn (HT/TC) has lower priority than USART1_IRQn (IDLE), the IDLE ISR could run between the DMA ISR's NDTR read and its accumulation → corrupting s_ndtr_last/s_wr_total. To be safe: (a) give both interrupts the same priority (then they can't nest — same priority can't preempt), or (b) use a single ISR that handles both sources (DMA IRQ and USART IRQ both call a common handler with the accumulation inside a critical section), or (c) put the accumulation only in one place.

Simplest robust approach: **don't accumulate in ISRs at all**. Instead, accumulate lazily in the consumer using NDTR deltas — but that's two writers again... 

Alternative: eliminate the need for `s_ndtr_last` entirely by having the ISR compute the *position* directly and store it, and let the *consumer* compute the count using the position + generation counting? We showed we can't get unambiguous counts live.

OK, cleanest resolution: **Make all three interrupts share one priority and handle everything in one "notify" function, and make the producer-state update a single atomic-ish operation that doesn't depend on read-modify-write across interrupts.** 

How about: instead of accumulating deltas, have the ISR compute the *absolute* number of wraps: we can't from hardware.

Alternative clean approach: **Use a 32-bit monotonic write counter updated only inside a tiny critical section** (disable interrupts briefly) — but the requirement is "lock-free". A critical section in the *producer* (ISR) is fine — the lock-free requirement applies to the consumer/main-loop API being safe to call while ISRs fire. Actually "lock-free single-producer/single-consumer API" refers to the API (available/read) not needing locks. The producer is the ISR; it can do whatever. But nesting between two ISRs still needs care. If I make the accumulation happen in both DMA and UART ISRs, I need to prevent interleaving.

Simplest: use ONE ISR for the DMA stream (HT/TC) and the UART (IDLE) — they're different NVIC IRQs, so no. Alternatively: handle the IDLE flag *from the DMA ISR*? No, IDLE is a USART flag with its own IRQ.

Option: Make the producer state a single 32-bit word that is updated atomically. E.g., store only `s_wr_total` and derive `s_ndtr_last` — but updating s_wr_total needs the delta which needs the previous value: `s_wr_total += (s_ndtr_last - ndtr) & 0xFFFF`. If instead we store the position directly: `s_wr_pos` = BUF_LEN - ndtr, and a separate wrap counter `s_wr_gen`. Update: if pos < s_wr_pos → gen++. That's also RMW.

Option: Use a single shared priority for DMA stream IRQ and USART IRQ, and ensure the IDLE ISR does not touch producer state — only the DMA ISR does. But IDLE must bump the produced counter too (data arrives without any DMA HT/TC). Hmm, but actually: does the produced counter need to include IDLE-triggered data? Yes — otherwise available() won't see the tail bytes.

Hmm, wait. Alternative: let available()/read() compute the live position from NDTR (as the user's "compute the DMA write position" suggests), and let the ISR maintain only a *notification sequence number* (`s_evt_seq++`), plus for overflow detection use a *coarse* mechanism.

Let me reconsider the overflow problem. Is it really worth solving? Many real drivers just document "if you don't keep up, you lose data". Given the question focuses on "how you compute the DMA write position and how you handle wraparound" (wraparound = ring wrap in the buffer, not overflow), maybe I should:

- Primary design: live NDTR → wr index; consumer rd index; available = (wr - rd) & 0xFF; read() copies with two-part wrap handling. Overflow: DMA overwrites oldest; provide an overflow detector that's cheap and correct-ish.

For the overflow detector, here's a clean trick that requires no producer state at all: the consumer can measure how much time... no. Or: the ISR can count HT+TC events (`s_dma_events`), and the consumer can count how many bytes it read (`s_rd_total`). Overflow ⟺ (bytes produced) − (bytes consumed) > 256, where bytes produced = 256 × (number of TC events) + partial. Since each TC = exactly 256 bytes produced (in circular mode, TC fires exactly when NDTR hits 0, i.e., every 256 bytes), we have bytes_produced = 256 × n_tc + (current partial) where partial = wr position... Let's define: `produced = 256 * n_tc + wr_pos`? Is that right? TC fires when NDTR goes 0 → reloads to 256, at which point wr_pos = 256 - 256 = 0. So after the k-th TC, wr_pos = 0 and produced = 256k. Then more bytes arrive: produced = 256k + wr_pos. ✓. But if the ISR misses a TC (impossible if priority is high enough and 256 bytes take ≥ 22 ms at 115200... at 921600 baud, 256 bytes = 2.8 ms; still fine for an ISR that just increments a counter, unless something blocks for ms). Also, if the DMA TC flag is set but the ISR is delayed and a second wrap occurs before servicing... at 921600 that's 2.8ms apart; the ISR would need to be delayed 2.8 ms. Unlikely. But strictly, if the ISR is delayed, we could miss wraps. To be robust, we could read the DMA's TC flag count? There's no counter. 

Hmm, but actually there's a subtlety: in circular mode, does the TC flag get set again if not cleared? The flag stays set (it's a sticky flag cleared by writing LIFCR). If two wraps happen before servicing, we only see one flag → we'd undercount by 256. To handle that, we could compute the number of wraps from the *elapsed* ... no.

I'll accept: "count TC events in the DMA ISR to track how many times the buffer wrapped; this is exact provided the ISR services the flag before the next wrap (256 bytes at your baud rate — give it a few ms of slack)."

Then: `produced_total = 256 * s_tc_count + wr_pos` where wr_pos is live. But the consumer reading s_tc_count and wr_pos must be consistent (sample order matters). Do: read wr_pos first, then tc_count; if a TC happened in between, produced would be overestimated... Let's see: produced = 256*tc + wr_pos. Suppose at time t1: tc=5, wr=250 → produced=1530. At t2 (after a TC): tc=6, wr=3 → produced=1539 ✓ (true: 1530+9=1539 ✓). If we read wr at t1 (250) then tc at t2 (6) → 1536+250 = 1786 ✗ (over by 256). So read tc first, then wr: at t1 tc=5 read, then wr read at t2 = 3 → 1280+3 = 1283, true 1539 → under by 256. Under-estimating is safe (we just report fewer available bytes; worst case the consumer waits for the next interrupt). Hmm, under-estimating by 256 would make available() return 0 while there are 253 bytes available → consumer stalls until the next TC (256 bytes later) or IDLE. That's a bug-ish behavior but self-healing.

Alternatively, make it exact by having the consumer do a small retry loop: read tc, read wr, read tc again; if tc changed, retry. Cheap and correct. But is that "lock-free"? Yes — it's a seqlock-ish retry, and since the producer only appends, it converges. I could mention it but maybe it's overkill.

Hmm, I realize I might be over-engineering the answer. Let me step back and decide on a design that is clean, correct, easy to explain, and covers all the user's requirements, and includes a short "design notes" section discussing overflow, staleness, and alternatives.

**FINAL DESIGN:**

Producer (DMA + ISRs) maintains exactly ONE piece of producer state: `s_wr_idx` — no wait.

Let me do this: 

The ISR does:
```c
static void rx_produce_update(void)  /* called from HT, TC, IDLE ISRs */
{
    uint16_t ndtr = RX_DMA->NDTR;
    uint32_t wr   = (uint32_t)(RX_BUF_SIZE - ndtr);   /* 0..255 */
    /* Publish: single 32-bit store, atomic on Cortex-M4 */
    s_wr_pos = wr;
    s_wr_gen += (wr < s_wr_last) ? ... 
}
```
Still RMW. Ugh, the RMW issue only matters if two ISRs can interleave. Solution: **use the same NVIC priority for both IRQs** (or, better, note that they must not preempt each other, or disable IRQ around the update). Actually the simplest and most defensible: handle all RX sources in ONE interrupt handler by... they're separate NVIC lines. But I can set both to the same priority → on Cortex-M, same-priority interrupts cannot preempt each other (no nesting). So the IDLE ISR cannot preempt the DMA ISR. That's a legitimate, documented design decision: "give DMA and UART RX interrupts the same priority so producer state updates can't interleave; alternatively wrap the update in a critical section." I'll do that AND mention it. Even better: I'll make the producer update a single function and note the priority requirement clearly, plus optionally use `__disable_irq()` if priorities differ (I'll show a compile-time option). Hmm, keep it simple: same priority + a comment. Actually, to be really safe and simple, I'll just make the producer update non-interleaving by construction: use a *single* producer variable that's written atomically.

New idea: make the producer publish a single 32-bit value combining generation and position: `s_wr_pub = (gen << 8) | wr`. Then a single 32-bit store publishes both. And gen is computed as `s_wr_pub >> 8` + wrap detection... still RMW (read old, compute, write). RMW is fine as long as it can't interleave → same priority. OK, I'll go with same-priority + a note, and I'll make the update function `ISR-safe by construction under equal priority`.

Hmm, hold on, let me simplify radically. What if the *only* producer state is derived from NDTR at read time, and overflow detection is done differently — by the consumer checking that it never falls behind, using the fact that the DMA buffer is 256 bytes and the consumer knows how many bytes it has read since the last time it saw a full-ish buffer? 

Honestly, the standard pragmatic answer in embedded circles for this exact question is:

```c
static volatile uint32_t head;   /* bytes written (monotonic), updated in ISR */
static uint32_t tail;            /* bytes read (monotonic), consumer only */
```
where head is updated in the ISR as `head = total_bytes_dmaed` computed via NDTR delta. And the ISR-interleaving concern is handled by using one priority. I'll go with that but simplify: I'll have the ISRs call a common `rx_notify()` that (1) reads NDTR, (2) accumulates `s_produced` via 16-bit modular delta, (3) bumps `s_evt`, (4) calls the user callback. And I'll state the priority rule. And `s_ndtr_last` is only ever written by `rx_notify()`.

Actually, even simpler and fully interleaving-proof: **don't use NDTR deltas at all**. Instead:
- `s_produced` is a monotonic counter maintained by the consumer?? No.

What about this: the consumer computes available live from NDTR, and overflow detection is done by the consumer *proactively*: the consumer, before copying, checks whether `available` could be ambiguous... 

You know what? There's an even simpler overflow guard: **make the DMA buffer 256 bytes but only use 255 for data**? No, DMA is circular over 256.

Alternatively: **oversize the DMA buffer to 256 and treat the ring as 256 with the consumer tracking a "wrap count" it computes itself**: The consumer knows `tail` (monotonic). It reads `wr_pos` live. The consumer can maintain `s_last_wr_pos` (consumer-written!) and count wraps itself: every time it observes `wr_pos < s_last_wr_pos`, it increments a wrap counter. That's consumer-side state → no RMW race with the ISR! And since the consumer runs frequently (main loop), it will observe every wrap... no! The consumer might not run between wraps (if the main loop is busy for 22+ ms). Then it misses wraps and thinks less data is available than there was — under-report, safe direction. And if the consumer *does* observe all wraps, then `produced = wr_pos + 256*wraps_observed` is a lower bound on the true produced count, and `available = produced - tail` is a lower bound → never over-reports → never reads unwritten data. And overflow: we can't detect it because we can't know the true produced... but wait: if the consumer observes all wraps, then produced_observed is exact. Overflow occurs iff produced_true - tail > 256. If the consumer misses a wrap, produced_observed under-counts, so it might not detect an overflow that actually happened. Under-detection of overflow = the consumer might read stale data. Hmm, but if the consumer misses wraps, it's also falling behind, so... 

Ugh. Let me just settle this. I'll implement the straightforward, widely-used design and be transparent about the overflow policy:

**Implementation:**
- `s_wr_idx` published by ISRs? or live from NDTR?

Let me look at this from the perspective of "what would a strong embedded engineer write in a blog answer". I think they'd write:

```c
/* producer: ISR keeps the hardware write index and a monotonic byte count */
static volatile uint32_t s_rx_head;   /* monotonic: total bytes DMA'd */
static uint32_t s_rx_tail;            /* monotonic: total bytes consumed */
```
and in the ISR:
```c
uint16_t ndtr = DMA2_Stream2->NDTR;
uint32_t pos  = RX_SIZE - ndtr;
if (pos < s_last_pos) s_wraps++;    /* buffer wrapped since last ISR */
s_last_pos = pos;
s_rx_head = s_wraps * RX_SIZE + pos;  /* or accumulate */
```
Hmm.

**Decision**: I'll use the NDTR-delta accumulation (`s_produced += (s_ndtr_last - ndtr) & 0xFFFF`) because it's exactly wrap-safe without needing wrap detection, it's the elegant bit, and it's a single RMW that I'll protect by (a) equal IRQ priorities and (b) noting that only these ISRs touch it. And I'll present the alternative (read NDTR live in available()) in the discussion with its trade-off (no unambiguous full/empty, silent overwrite on overflow).

Wait, actually — I realize there's an even cleaner way to make it interleaving-proof without priority constraints: keep the accumulator update *out* of the ISRs by having the ISRs only set flags, and doing the accounting in a single place that is called from the consumer only. But the consumer can't call it from ISR context... The ISRs need to publish data availability, which they do via the callback/flag. The consumer then calls available() which does the accounting from NDTR deltas (consumer-written state only!). Let's examine:

`available()`:
```c
uint16_t ndtr = RX_DMA->NDTR;                 /* live */
uint32_t wr   = RX_BUF_SIZE - ndtr;           /* 0..255 */
/* consumer-side accounting */
uint32_t delta = (s_ndtr_last - ndtr) & 0xFFFF;   /* bytes DMA'd since last call */
s_produced += delta;
s_ndtr_last = ndtr;
```
All of `s_produced`, `s_ndtr_last` are consumer-written → no races at all with ISRs! The ISRs only bump a notification counter / call the callback. 

But: `delta` is only correct if fewer than 65536 bytes have been DMA'd between calls to available(). At 115200 baud that's 5.7 s; at 1 Mbps, 0.65 s. If the main loop blocks for longer than that, delta wraps and we over-count produced → we'd read garbage. Hmm, that's a real risk if the consumer is slow. But wait: if the consumer is that slow, it's also overflowing the 256-byte buffer anyway (data loss regardless). But over-counting produced would make us report more available than exist → read stale bytes (data from long ago) rather than dropping. Bad but bounded.

Also: `available()` called from a polling loop at, say, 10 kHz → delta is tiny. Fine.

And here's the thing: this design makes available() *live* (reflects the DMA position right now, not as of the last ISR) — which is strictly better for latency! And it needs no ISR participation for correctness. The ISRs are just notifications (which is exactly what the spec says: "uses the IDLE + HT/TC interrupts to detect new data").

But the spec says the driver "uses the UART IDLE interrupt plus DMA HT and TC interrupts to detect new data" — with this design, the ISRs detect new data and wake the consumer; available() is polled/live. 

Hmm, but there's a subtle issue with `s_ndtr_last` being consumer-only: if `available()` is called from two different contexts (e.g., main loop and an RTOS task), it breaks — but the SPSC contract says single consumer, so fine. I'll document: "available() and read() must be called from the same context."

Now, is `delta` accumulation even needed? Let's see what we need:
- `wr` live (0..255).
- `tail` monotonic consumer counter → index = tail & 255.
- `available = (wr - tail_index) & 255` → mod-256, ambiguous at 256.
- Overflow detection needs `produced - consumed` where produced is monotonic → requires the delta accumulation. With delta accumulation, `produced` is exact as long as calls are < 65536 bytes apart. Then:
  - `unread = produced - tail` (true count, could exceed 256 if overflow).
  - If `unread > 256`: overflow → `dropped += unread - 256; tail = produced - 256;`
  - Then `available = unread` (≤256) and data lives at indices [tail&255, tail&255+available).
  
  Wait, but is `unread ≤ 256` guaranteed? unread = produced - tail. If the consumer keeps up, unread ≤ 256. Note: when unread == 256 exactly, the buffer is exactly full — and the DMA is about to overwrite the oldest byte. Race: at unread==256, wr index == tail index, and the DMA may write the next byte over the oldest unread byte. So the safe capacity is 255! I.e., we should treat unread == 256 as "at least 255 valid, and the DMA may be about to clobber". Hmm: if unread == 256, then produced = tail + 256, and wr_pos = tail_pos (since wr = produced mod 256 = tail mod 256). The data at [tail, tail+256) = the whole buffer is valid, but the DMA write pointer is exactly at tail, so the *next* byte will overwrite buffer[tail]. So we can read all 256 bytes only if we're fast enough... no, we can't guarantee. Standard fix: treat capacity as 255 (capacity = BUF_SIZE - 1) and if unread == 256, report 255 and drop 1? Hmm, that's the classic "waste one slot" approach, but here the producer is hardware writing all 256 slots.

Let's think: with a hardware circular DMA over 256 bytes and a consumer, the invariant is: the consumer can safely read bytes [tail, produced) as long as produced - tail ≤ 255 (because if it equals 256, the write pointer has lappped and the byte at tail is about to be overwritten... actually is it "about to be" or "already"? If produced - tail == 256, then wr_pos == tail_pos means the DMA has written exactly up to (but not including) position tail_pos again — i.e., the DMA will write at tail_pos next. So buffer[tail_pos] still holds the oldest unread byte, valid for now, but will be overwritten by the next incoming byte. So reading it is racy: the DMA could clobber it mid-copy.

Therefore: cap readable at 255 bytes and treat the state as: `unread_eff = min(unread, 255)`, and if unread == 256 we're at the boundary — actually if unread > 255 we have a problem. Let's define capacity 256 with the rule: **the consumer must ensure unread never reaches 256**; if it does (unread == 256), the oldest byte is at risk. Practically: if `unread == 256`, we can still read 255 bytes (positions tail..tail+254) and then re-check; or just read up to 256 and accept a tiny race on the first byte. Cleanest: define the usable capacity as RX_BUF_SIZE - 1 = 255? But then we waste a byte and the DMA still writes into all 256... no, the DMA writes all 256 slots; the "capacity" concept is about how much unread data we can guarantee. Let me define:

- `n = produced - tail` (true unread, if no overflow).
- Guaranteed-valid region: bytes at indices [tail&255, (tail&255) + min(n, 255)) — because if n == 256 the write pointer is at tail&255 and the next byte would clobber it, so we only guarantee 255.

Hmm, but if n == 256, then the byte at tail&255 is the oldest and will be clobbered by the next incoming byte — but only when a byte arrives. If no byte arrives, it's fine. Since we can't know, cap at 255 and, if n == 256, we can read 255 and then n becomes 1 → fine, no data loss (we just didn't read the last byte yet; next call gets it). Wait: if n == 256 and we read 255, tail advances by 255, n becomes 1, and the byte at (tail+255)&255 = the newest byte. Fine, no loss. 

Hmm, but careful: is the region [tail, tail+255) contiguous & valid when n == 256? The valid data spans [produced-256, produced) = [tail, tail+256). Reading [tail, tail+255) is a subset ✓.

And when n < 256, reading min(max, n) bytes from [tail, tail+n) is safe since the DMA write pointer is at (tail+n)&255, ahead of us. ✓

So: `avail = n > 255 ? 255 : n`. Hmm, but that means when the buffer is exactly full we report 255 and one byte stays. That's fine and safe. Actually hold on, if n == 256 exactly, reporting 255 leaves 1 byte; then if another byte arrives, n = 257 → overflow → we'd drop 1. Hmm, so at n==256 we should ideally read all 256. But the race... Let's just be conservative and document: capacity is 256 bytes; we report at most 255 to keep the "DMA may clobber the oldest byte" race out. Actually simpler: define RX_BUF_SIZE 256 and CAPACITY 255? But the DMA buffer must be 256 (the user said 256-byte buffer). Fine — the DMA buffer is 256 bytes; the guaranteed-readable capacity is 255 due to the write-pointer lap. Hmm, but actually, hmm, wait: is it 255 or 256? Let me re-examine. If the consumer has read `tail` bytes total and the DMA has written `produced` bytes total, unread = produced - tail. The DMA's next write goes to index produced mod 256. The unread data occupies indices (produced - unread) mod 256 ... (produced-1) mod 256, which is `unread` slots. For no clobbering, we need the next write slot (produced mod 256) to not be one of the unread slots, i.e., unread ≤ 255. If unread == 256, the next write slot IS the oldest unread slot → clobber risk. So yes, capacity = 255. But since unread is determined by the consumer's reading speed vs. the DMA, we just need the consumer to keep unread ≤ 255 at all times — which it will if it drains whenever n ≥ 255... Actually the consumer can't prevent n from reaching 256 if it's slow; when n hits 256, clobbering begins (the DMA overwrites the oldest byte). We detect n > 255? We can't distinguish n=256 from n=0 (mod 256)... but with the monotonic counters we CAN: n = produced - tail exactly. So:
- if n > 255: the buffer has wrapped past the consumer → data loss. Specifically, if n ≥ 256, at least (n - 255) bytes have been lost? Let's see: valid data = the most recent 255 bytes... hmm, if n = 300, the DMA has written 300 bytes beyond tail; the buffer holds the most recent 256; the oldest 44 are gone; but also the byte at the clobber slot... Let's just say: we set tail = produced - 255 (keep the newest 255), dropped += n - 255. That's a clean, conservative recovery. Slight over-drop by 1 in the exact-256 case, negligible.

Hmm, but wait: if n = 256 exactly and no clobbering has happened yet, we'd drop 1 byte unnecessarily (setting tail = produced - 255). Minor. Alternatively handle n == 256 as "readable up to 255, no drop" and n > 256 as "drop n - 255". Let's do:
```
if (n > RX_BUF_SIZE - 1) {   /* n >= 256 */
    drop = n - (RX_BUF_SIZE - 1);   /* n - 255 */
    tail = produced - (RX_BUF_SIZE - 1);
    dropped += drop;
}
```
For n == 256 → drop 1. Eh, that drops a byte that was still valid. Alternatively: if (n >= 256) → we know clobbering may have started; the safest is to keep the newest 255 and drop (n - 255). For n == 256, dropping 1 is "safe but pessimistic". I could refine: if (n == 256) no drop, just cap avail at 255. Then n > 256 → drop n - 255... Let's think: n = 257 means the DMA wrote 257 bytes past tail; the buffer holds 256 bytes = the most recent 256 = [produced-256, produced). Valid = 256 bytes, but the next write will clobber produced mod 256 = (tail+257) mod 256 = (tail+1) mod 256, which is a valid unread slot (since unread spans [tail, tail+257) → includes tail+1). So clobbering has begun or will begin. The oldest readable-and-not-about-to-be-clobbered = [tail+2, produced) = 255 bytes. So set tail = produced - 255, dropped += 2. Consistent with the formula drop = n - 255. ✓ And for n == 256: valid = 256 bytes, none clobbered yet, but the next write clobbers the oldest. So we can read at most 255 safely, drop 0. So the formula should be: drop = max(0, n - 256). And cap readable at 255. Let's verify n=257: drop = 1, tail = produced - 256 → readable 256 bytes, but the next write clobbers tail+1... hmm, we capped readable at 255, so we read [tail, tail+255) = [produced-256, produced-1). The byte at produced-1 is the newest, kept. The next DMA write goes to produced mod 256 = (tail+256) mod 256 = tail mod 256 → clobbers the oldest byte we just... we haven't read it (we read 255 of the 256). So we'd lose it → drop should be 2. Meh, off-by-one bookkeeping in a pathological case. 

I'll simplify and be explicit: **capacity is 255 bytes** (256-byte buffer, one slot reserved to disambiguate full from empty and to avoid the clobber race). Overflow policy: if unread > 255, discard the oldest and keep the newest 255, counting drops. Clean, standard, explainable. And I'll note that this is exactly why SPSC rings of size N hold N-1.

Hmm, but hold on: is it true that we can't distinguish? With monotonic counters we CAN distinguish full from empty (that's the whole point of monotonic counters). The 255 cap is purely for the clobber race. I'll explain that.

Hmm, although... many would argue you can allow 256 if the consumer is guaranteed to be woken and read before the next byte arrives. Not guaranteed. So 255 it is. But then "256-byte buffer" with 255 usable — I should mention that if you want the full 256, you must accept the race (or use a 257-byte buffer, but DMA circular with non-power-of-2 is fine actually! NDTR can be 257). Hmm, we could make the buffer 256 and just document capacity 255. Let's do that. Actually, alternatively: make the DMA buffer 256 bytes and note "capacity = 256 - 1 = 255 usable bytes". Good.

Hmm, wait. Let me reconsider — do I even want the "produced" accumulation with the 65536-byte gap caveat? Let me reconsider using live NDTR + consumer-side wrap counting:

Consumer-side wrap counting:
```
static uint32_t s_tail;         /* monotonic */
static uint32_t s_last_wr_pos;  /* consumer-side shadow */
static uint32_t s_wraps;        /* consumer-side wrap count */

available():
   ndtr = DMA->NDTR;
   wr = 256 - ndtr;             /* 0..255 */
   if (wr < s_last_wr_pos) s_wraps++;   /* observed a wrap */
   s_last_wr_pos = wr;
   produced = s_wraps * 256 + wr;
   ...
```
This is entirely consumer-side (no ISR involvement, no races), and it *under*-counts if the consumer misses a wrap (main loop stalled > 256 bytes of time). Under-counting → available too small → consumer waits → but it will eventually see it (the next call). Hmm, if the main loop stalls 500 ms and 5000 bytes arrived, the consumer sees wr only once → produced under-counts by up to 19 wraps → available reported as maybe 0..255 while actually 5000 bytes arrived (and 4745 lost). It reports some bogus small number → reads stale data? Let's see: it reports available = (wr - tail_pos) mod 256 which might be > 0, and it reads those bytes — which ARE valid (they're the most recent bytes). So no garbage read, just data loss that's under-reported. Actually the "produced" from missed wraps is wrong, so the overflow accounting is wrong, but the *read* is still of valid data as long as we don't read beyond the DMA write pointer. Since available is computed as (wr - tail_pos) mod 256 ≤ 255 and we cap at 255, we never read past wr. And the bytes between tail_pos and wr are the most recent ones (valid). Wait, is that right? If the consumer is way behind, tail_pos lags; the region [tail_pos, wr) mod 256 — some of those slots hold bytes older than the most recent 256? No: the buffer holds exactly the most recent 256 bytes at indices [wr, wr+256) mod 256 = all of them. tail_pos points somewhere in the buffer; the bytes at [tail_pos, wr) mod 256 are all part of the most recent 256 → valid! Yes! Because the entire buffer is always the most recent 256 bytes. So reading [tail_pos, wr) always yields valid recent data, possibly with a gap (the middle was overwritten). So the data is "valid bytes with a possible discontinuity".

So actually, the pure-mod-256 approach never reads garbage; it just silently drops data when the consumer falls behind. The only real problem is not *knowing* about the drops. And with the ISR-side TC counting or consumer-side wrap counting, we can *estimate* drops. 

Given all this, I think the cleanest presentation is:

**Two-layer explanation:**
1. Write position = `RX_BUF_SIZE - NDTR` (NDTR counts down; DMA reloads it in circular mode). Read it whenever you need it; it's a 16-bit volatile register read, so it's atomic w.r.t. the DMA (which updates it on the bus).
2. Consumer keeps a read index; available = (wr - rd) & 0xFF; read() copies in up to two chunks to handle the wrap.
3. Because the DMA is a free-running producer, the ring is "lossy": if the consumer falls more than one buffer behind, the oldest bytes are overwritten. To make this observable rather than silent, keep monotonic counters (produced/consumed) and cap readable data at BUF_SIZE-1.

I think I'll implement the version with monotonic counters (produced accumulated in the consumer from NDTR deltas — no wait, that has the 65536 gap issue; or in the ISR with priority constraints).

Hmm, hmm. Let me decide by considering which is easiest to explain and most defensible in an interview/code-review:

**Chosen final**: 
- ISRs (DMA HT/TC + UART IDLE + error) do the *minimum*: clear flags, bump an event counter, invoke an optional callback. No read-modify-write on shared state that could interleave... well, bumping an event counter is an RMW too, but two ISRs bumping the same counter can interleave if they have different priorities. Same fix: same priority. Or use separate flags per source. I'll use separate per-source notification flags/counters? Simpler: one `s_events` counter incremented by all ISRs; document that both IRQs share a priority (or that the counter is only a "something happened" hint, and lost updates are harmless because available() is computed live!). 

Oh nice — if available() is computed live from NDTR, then the event counter is purely a wakeup hint, and losing an increment is harmless (the consumer will be woken by the next event, and polling available() always works). That removes the RMW concern entirely! But an RTOS-semaphore-give with a lost count could leave the task asleep until the next event... Since data keeps arriving (HT/TC every 128/256 bytes) and IDLE at frame end, the consumer will be woken. But if exactly one frame arrives and the increment is lost, the consumer sleeps forever. Hmm. Lost increments require interleaving which requires different priorities; I'll set equal priorities and note it. Actually with equal priority, no nesting → no lost updates. 

So the design:

Producer state (written by ISRs only):
- `s_irq_seq` (volatile uint32_t): incremented on every RX-related interrupt. Used as a "data may have arrived" token; RTOS/tasks can wait on it. Lost updates impossible because both IRQs share a priority (no preemption between them).

Consumer state (written by consumer only):
- `s_rd` : uint32_t monotonic count of bytes consumed (index = s_rd & 255).
- `s_ndtr_seen` : uint16_t last NDTR sample, for delta accounting (only to *estimate* drops).
- `s_produced` : uint32_t monotonic estimate of total bytes DMA'd.
- `s_dropped` : uint32_t.

Hmm, do I want the produced/drop estimation in available()? It adds complexity. Let me include it but keep it tight and clearly commented, because it's genuinely valuable (detecting RX overrun) and shows depth. But I must handle the "delta invalid if > 65535 bytes since last call" issue. Guard: if `delta > RX_BUF_SIZE` (i.e., more than a buffer's worth since the last sample), we can't trust it — but actually delta is the true byte count if < 65536; if the consumer hasn't called in a long time, delta is still the true count mod 65536. The failure mode is only if > 65535 bytes pass between calls. At 115200 that's 5.7 s of *continuous* reception with zero calls to available(). I'll note it and add a cheap guard: clamp `delta` to... no, clamping would break accounting. I'll note: "if your consumer can stall for longer than 64 KiB of reception, drop the accounting (or call available() from a timer)."

Hmm, alternatively, avoid the delta entirely: compute `produced` from the ISR's TC count! The DMA ISR increments `s_tc_count` on each TC. In circular mode, TC = exactly 256 bytes. And `produced ≈ 256 * s_tc_count + wr_pos_live`. Since s_tc_count is ISR-written and wr_pos is live, the combination is consistent if read in the right order... and TC events can't be missed unless the ISR is delayed by > 256 bytes of time. This avoids the 64 KiB caveat and is cheaper (no delta math). But it has the read-ordering issue (read tc first, then wr → under-count by up to 256 if a TC happens in between; that's safe/conservative).

Hmm, both have caveats. The delta approach has the "call frequently" caveat; the TC-count approach has the "ISR services TC promptly" caveat (much easier to satisfy). I like the TC-count approach... but it requires reading two variables with consistent ordering, and the "under-count by 256" transient is ugly (available() could return 0 when 253 bytes are pending → consumer waits for the next event → could be a full frame later → latency hiccup).

Ugh, I'm spending a lot on this edge case. Let me simplify the whole thing:

**FINAL FINAL DECISION**: Implement the driver with:
- `s_wr_pos` published by the ISRs? No...

OK. Let me just go with the *cleanest correct* thing and accept one documented caveat:

```c
/* ---- producer: the DMA hardware is the producer. Its write index is
 *      derived from NDTR at the moment we need it.                       */
static inline uint32_t rx_wr_pos(void) {
    return (uint32_t)(RX_BUF_SIZE - (uint32_t)(RX_DMA->NDTR & 0xFFFF));
}

/* ---- consumer: monotonic read counter, never touched by an ISR ---- */
static uint32_t s_rd;      /* bytes consumed */
static uint32_t s_produced;/* bytes produced, tracked by the consumer */
static uint16_t s_ndtr_last;
static uint32_t s_dropped;
```

`uart_rx_available()`:
```c
size_t uart_rx_available(void)
{
    uint16_t ndtr = (uint16_t)RX_DMA->NDTR;
    uint32_t wr   = RX_BUF_SIZE - ndtr;
    uint32_t prod, n;

    /* Track how much the DMA has advanced since the previous call.  NDTR
       counts down, so (old - new) mod 2^16 is the byte count, and this
       form is automatically correct across the NDTR reload/wrap. */
    s_produced += (uint32_t)((uint16_t)(s_ndtr_last - ndtr));
    s_ndtr_last = ndtr;

    n = s_produced - s_rd;             /* bytes in the ring */
    if (n > RX_BUF_SIZE - 1) {         /* consumer fell a full buffer behind */
        s_dropped += n - (RX_BUF_SIZE - 1);
        s_rd = s_produced - (RX_BUF_SIZE - 1);
        n = RX_BUF_SIZE - 1;
    }
    return (size_t)n;
}
```
Wait, there's an inconsistency: after the drop fixup, `n = 255` and `s_rd = s_produced - 255`, so rd index = (produced-255) & 255 = (wr - 255) & 255 = (wr + 1) & 255. And the valid region is [wr+1, wr+256) mod 256 = 255 bytes ending at wr. ✓ Consistent.

But note: `available()` returns n which may be up to 255, but is it guaranteed consistent with the live wr? n = produced - rd where produced is derived from NDTR samples. If the DMA advances between the NDTR read and the return, n is stale by a few bytes (under-report) — fine.

Hmm, but here's a subtle problem: `s_produced` is updated only when available()/read() is called. If the consumer calls available() rarely, delta could exceed 65535 → wrong. Documented.

Also: `s_ndtr_last` initial value must be RX_BUF_SIZE (NDTR at init = 256 → as uint16 = 256; and wr = 256-256 = 0 ✓).

And `uart_rx_read()`:
```c
size_t uart_rx_read(uint8_t *dst, size_t max)
{
    size_t n = uart_rx_available();      /* maintains all consumer state */
    uint32_t start, first;

    if (n == 0 || max == 0) return 0;
    if (n > max) n = max;

    start = s_rd & RX_BUF_MASK;
    first = RX_BUF_SIZE - start;         /* bytes to the end of the buffer */
    if (first > n) first = n;
    memcpy(dst, &s_rxbuf[start], first);
    if (n > first)
        memcpy(dst + first, &s_rxbuf[0], n - first);

    s_rd += (uint32_t)n;                 /* single 32-bit store */
    return n;
}
```
Note: `s_rd & RX_BUF_MASK` — since s_rd is monotonic and only the consumer writes it, no masking race.

Wait — one issue: `uart_rx_read` calls `uart_rx_available()`, which mutates consumer state. Both must be called from the same context. Document. Also `uart_rx_available()` being non-const is a bit surprising; I'll note it (it maintains the producer-advance accounting). Alternatively, split: `available()` pure (uses live wr - rd index) and `read()` does the accounting. Hmm, but then available() can't do overflow detection. Let me keep accounting in a static helper `rx_update()` called by both.

Hmm, actually, let me reconsider whether to include the drop accounting at all. It adds ~15 lines and 2 caveats. But it's genuinely good engineering and the question is about robustness. I'll include it but clearly mark it as "optional but recommended" and explain. Actually, I'll include it as the main path since it makes the driver observable, and mention that you can delete it if you prefer the minimal version.

Hmm, one more consideration on the delta approach: `s_ndtr_last - ndtr` where both are uint16_t: `(uint16_t)(s_ndtr_last - ndtr)` gives the mod-65536 difference ✓. But if the DMA has been running and the consumer calls available() after a gap where exactly 65536 bytes arrived, delta = 0 → we'd think nothing arrived. Only matters in pathological cases. Also note: NDTR is 16-bit and RX_BUF_SIZE=256 fits.

Now the ISRs.

```c
void DMA2_Stream2_IRQHandler(void)
{
    uint32_t lsr = DMA2->LIFCR;   /* streams 0..3 live in DMA_CIFCR/LIFCR */
    if (lsr & DMA_LIFCR_CHTIF2) { RX_DMA->... }
}
```
Careful with register names: For DMA2 streams 0-3, the interrupt status/clear register is `DMA2->LIFCR` (low inter stream flag clear register) with bits CIF0..CIF7? Actually the register is `DMA_LIFCR` with fields: CGIF1, CGIF0, CDEIF, ... hmm. Let me recall the CMSIS names for STM32F4 DMA:

```c
typedef struct {
  __IO uint32_t ISR;
  __IO uint32_t IFCCR;
  __IO uint32_t IFCR0;  /* stream 0 */
  ...
}
```
Hmm, no. The STM32F4 DMA has per-stream registers: DMA_SxISR (global), DMA_SxIFCR (global clear). CMSIS struct:

```c
typedef struct
{
  __IO uint32_t LIFCR;      /* 0x00: DMA Low Interleave flag clear register */
  __IO uint32_t HIFCR;      /* 0x04 */
  __IO uint32_t LISR;       /* 0x08 */
  __IO uint32_t HISR;       /* 0x0C */
  __IO uint32_t RAMGON;?    
  ...
}
```
Hmm, I don't think that's right either. Let me recall the actual STM32F4 DMA register map:
- DMA_LIFCR (0x00) — "DMA low interleave flag clear register"
- DMA_HIFCR (0x04)
- DMA_LISR (0x08)
- DMA_HISR (0x0C)
- DMA_LISCR? 
Hmm, actually the STM32F4 DMA register map (RM0090, Section 9 "DMA controller"):
Offset 0x00: DMA_LIFCR
0x04: DMA_HIFCR
0x08: DMA_LISR
0x0C: DMA_HISR
0x10: DMA_LISCR? no...
Hmm, I'm not sure there are per-stream ISR/IFCR. Let me think about what HAL uses for STM32F4:

In stm32f4xx_ll_dma.h: `__HAL_DMA_CLEAR_FLAG(__HANDLE__, __FLAG)` → `(__HANDLE__)->IFCR = (__FLAG__)`. And flags are like `DMA_IT_TCIF0`, `DMA_LISR_FEIF0`... Actually LL uses `DMA_LIFCR_CTCIF0`? Let me recall: In stm32f4xx_ll_dma.h:
```c
#define DMA_LISR_FEIF0  ...
#define DMA_LIFCR_CFEIF0 ...
```
Hmm, I believe the STM32F4 DMA has:
- DMA_LISR: bits FEIF0..FEIF7, DMEIF0.., FTIF0..? no.

Let me recall the actual register layout from RM0090 Table 30 (DMA register map):
- 0x000: DMA_LIFCR — "DMA LIFCR register": bits CGIF1, CGIF0, CDMEIF3? Hmm no.

I distinctly remember in stm32f4xx.h:
```c
/* DMA Low Interrupt flag clear register */
#define DMA_LIFCR_CTCIF0   ((uint32_t)0x00000001)? 
```
Hmm. Let me think about the STM32F4 HAL DMA interrupt handler: `HAL_DMA_IRQHandler` uses `hdma->Instance->ISR` and masks like `DMA_ISR_FEIF0`, `DMA_ISR_TEIF0`... For F4, in stm32f4xx_hal_dma.c:
```c
if ((itflag1 & DMA_IT_FE) != 0U) { ... __HAL_DMA_DISABLE_IT(hdma, DMA_IT_FE); }
...
if ((itflag1 & DMA_IT_HT) != 0U) { ... }
```
and `GET_ITFLAG1`:
```c
#define GET_ITFLAG1(__HANDLE__) ((__HANDLE__)->Instance->LISR)  /* or HISR */
#define CLEAR_ITFLAG(__HANDLE__, __INTERRUPT__) ... 
```
I recall:
```c
#define CLEAR_FLAG(__HANDLE__, __FLAG) ((__HANDLE__)->IFCR = (__FLAG__))
```
Hmm, in stm32f4xx_ll_dma.h:
```c
#define DMA_LISR_FEIF0-pos ...
```
OK. I'm not going to get the exact CMSIS bit names right from memory. To be safe and useful, I'll write the code with clearly-named macros that the user can map to their header, e.g.:

```c
/* Interrupt flags for DMA2 stream 2 (see RM0090, DMA LISR/LIFCR) */
#define RX_DMA_IT_TC    DMA_LIFCR_CTCIF2   /* transfer complete */
#define RX_DMA_IT_HT    DMA_LIFCR_CHTIF2   /* half transfer */
#define RX_DMA_ISR_ALL  (DMA_LISR_TCIF2 | DMA_LISR_HTIF2 | DMA_LISR_TEIF2 | DMA_LISR_FEIF2 | DMA_LISR_DMEIF2)
```
And add a comment: "bit names are from the CMSIS stm32f407xx.h; if your header differs, adjust — the fields are TEIF/HTIF/TCIF/FEIF/DMEIF for stream 2 in DMA2->LISR / DMA2->LIFCR."

Hmm, actually I'm now fairly confident about the STM32F4 DMA register names: `DMA2->LISR` (low interrupt status register) and `DMA2->LIFCR` (low interrupt flag clear register), with bit fields like `DMA_LISR_TCIF2`, `DMA_LISR_HTIF2`, `DMA_LISR_TEIF2`, `DMA_LISR_FEIF2`, `DMA_LISR_DMEIF2`, and clear bits `DMA_LIFCR_CTCIF2`, `DMA_LIFCR_CHTIF2`, `DMA_LIFCR_CTEIF2`, `DMA_LIFCR_CFEIF2`, `DMA_LIFCR_CDMEIF2`. Yes! I'm now recalling stm32f4xx.h has:
```c
#define DMA_LIFCR_CTCIF0  ((uint32_t)0x00000001)?? 
```
Hmm, the LIFCR register fields: CGIF1 (bit 0?), ... Actually I recall the F4 DMA LIFCR has fields: CFEIF0? Let me just present them as symbolic and note the mapping. I'll use `DMA_LISR_TCIF2` / `DMA_LIFCR_CTCIF2` style names which I'm fairly confident exist in stm32f4xx.h for the F4 family (the F1 family uses different names like DMA_IT_TCIF2 in DMA->IFCR). I'll add a note: "on some headers these are named DMA_ISR/DMA_IFCR; check your CMSIS header."

Hmm, to reduce risk, maybe I should structure the ISR code to use a small set of macros defined at the top with comments saying "adjust if your header uses different names". That's honest and practical.

Also for USART: STM32F4 USART has SR, DR, BRR, CR1, CR2, CR3, GTPR, RTOR, ICR (interrupt flag clear register, w1c). Bits: SR: PE(0), FE(1), NE(2), ORE(3), IDLE(4), RXNE(5), TC(6), TXE(7)... ICR: PECF, FECF, NECF, ORECF, IDLECF. Yes, STM32F4 USART_ICR exists with ORECF, IDLECF, etc. Good.

CR1 bits: UE(0), RWU(1), RE(2), TE(3), IDLEIE(4), RXNEIE(5), TCIE(6), TXEIE(7), PEIE(8), ... For RX-only: set UE, RE, IDLEIE. Note: must set RE before... order: enable UE, then RE, then IDLEIE. Actually the standard is to configure and then enable interrupts last.

Also important F4 detail: to avoid spurious ORE when enabling, clear flags before enabling.

DMA stream config for USART1_RX (DMA2 Stream 2, Channel 4):
```c
RX_DMA->CR = 0;  /* must be disabled to configure */
RX_DMA->PAR  = (uint32_t)&RX_UART->DR;  /* wait, RX is from DR: peripheral addr = &USART1->RDR == &USART1->DR */
RX_DMA->M0AR = (uint32_t)s_rxbuf;
RX_DMA->NDTR = RX_BUF_SIZE;
RX_DMA->CR = DMA_SxCR_DIR_P2M      /* peripheral-to-memory */
          | DMA_SxCR_CIRC
          | DMA_SxCR_PINC (0)      /* peripheral inc off */
          | DMA_SxCR_MINC          /* memory inc on */
          | DMA_SxCR_PSIZE_8BIT? 
          | DMA_SxCR_MSIZE_8BIT
          | (RX_DMA_CHANNEL << DMA_SxCR_CT_Pos)
          | DMA_SxCR_PINC...
          | DMA_SxCR_MINC
          | DMA_SxCR_EN
          | DMA_SxCR_HTIE | DMA_SxCR_TCIE;
```
CMSIS names for STM32F4 DMA_SxCR fields (in stm32f4xx.h there are bit definitions like `DMA_SxCR_EN`, `DMA_SxCR_MINC`, `DMA_SxCR_PINC`, `DMA_SxCR_CIRC`, `DMA_SxCR_DIR`, `DMA_SxCR_PSIZE`, `DMA_SxCR_MSIZE`, `DMA_SxCR_PL`, `DMA_SxCR_CT`, `DMA_SxCR_TEIE`, `DMA_SxCR_HTIE`, `DMA_SxCR_TCIE`, and shift macros `DMA_SxCR_DIR_Pos`? Hmm, the F4 CMSIS header defines things like:
```c
#define DMA_SxCR_EN                                 ((uint32_t)0x00000001)
#define DMA_SxCR_MINC                               ((uint32_t)0x00000010)
#define DMA_SxCR_PINC                               ((uint32_t)0x00000008)
#define DMA_SxCR_CIRC                               ((uint32_t)0x00000020)
#define DMA_SxCR_DIR_0? 
```
I recall in stm32f4xx.h there are:
```c
#define DMA_SxCR_DIR_Pos ...
```
Hmm. The F4 header (stm32f407xx.h) has a section:
```c
/*---------------------------- DMA Bit definitions -------------------------*/
```
Actually for F4, the CMSIS header defines register bit masks like:
```c
#define DMA_SxCR_EN                                     ((uint32_t)0x00000001)
#define DMA_SxCR_TCIE                                   ((uint32_t)0x00002000)
#define DMA_SxCR_HTIE                                   ((uint32_t)0x00001000)
#define DMA_SxCR_TEIE                                   ((uint32_t)0x00000800)
#define DMA_SxCR_CIRC                                   ((uint32_t)0x00000020)
#define DMA_SxCR_PINC                                   ((uint32_t)0x00000008)
#define DMA_SxCR_MINC                                   ((uint32_t)0x00000010)
#define DMA_SxCR_PSIZE                                     (0x1UL << 8)?? 
```
I think for the shifted fields the header provides `DMA_SxCR_PSIZE_0` etc.? Not sure. To be safe, I'll define my own shift constants:

```c
#define DMA_CR_EN        (1u << 0)
#define DMA_CR_MINC      (1u << 4)
#define DMA_CR_PINC      (1u << 3)
#define DMA_CR_CIRC      (1u << 5)
#define DMA_CR_DIR_P2M   (0u)                     /* DIR = 00 */
#define DMA_CR_PSIZE_8B  (0u)                     /* PSIZE = 00 (byte) */
#define DMA_CR_MSIZE_8B  (0u)
#define DMA_CR_PL_MASK   (3u << 6)
#define DMA_CR_TCIE      (1u << 13)
#define DMA_CR_HTIE      (1u << 12)
#define DMA_CR_TEIE      (1u << 11)
```
Let me verify DMA_SxCR bit positions for STM32F4 (RM0090 Figure 44 / DMA_SxCR):
- bit 0: EN
- bits 2-1: reserved? Actually: bit 0 EN; bits 1 reserved? Let me recall the layout:
  - EN: bit 0
  - reserved: 1
  - DIR[1:0]? Hmm.
  
The STM32F4 DMA_SxCR register:
```
31 reserved
...
23 TEIF? 
22 HTIE
23? 
```
Let me reconstruct from RM0090 DMA_SxCR (offset 0x0C of the stream registers):
Bits:
- 31: reserved
- 30: PFCTRL? no that's higher.
Let me recall the actual field list for DMA_SxCR (STM32F4):
- bit 28: DBM? no, DBM is bit 28? Hmm: FIFO direct mode is bit 18? 
Fields (from RM0090 Table 27 "DMA_SxCR register bit descriptions"):
- bit 31: reserved
- bit 30: PFCTRL (in DMA_SxCR? for stream... yes, PFCTRL is bit 16? hmm)

I clearly don't remember exact bit positions. Safer approach: use the CMSIS-provided masks where I'm confident, and for shifted fields use explicit shifts with a comment to verify. Let me recall harder — I've written F4 DMA register code before:

```c
DMA_Stream->CR |= DMA_SxCR_MINC | DMA_SxCR_PINC | DMA_SxCR_CIRC | DMA_SxCR_EN;
```
And for PSIZE/MSIZE, LL uses macros like `DMA_CR_PSIZE_8BIT`? In stm32f4xx_ll_dma.h there are:
```c
#define DMA_SxCR_MSIZE_0  ...
```
Hmm, LL for F4: `LL_DMA_SetDataLength`, and for PSIZE/MSIZE it's done via `HAL_DMA_Init` → `hdma->Init.PeriphDataAlignment` → `DMA_SxCR_PSIZE` field with values `DMA_MDATBITS_8BIT` = 0x00000000u? In stm32f4xx_hal_def.h: 
```c
#define DMA_MDATBITS_8BIT   0x00000000u
#define DMA_MDATBITS_16BIT  DMA_SxCR_MSIZE_0
#define DMA_MDATBITS_32BIT  (DMA_SxCR_MSIZE_0 | DMA_SxCR_MSIZE_1)
```
So `DMA_SxCR_MSIZE_0` is a mask macro. And positions: MSIZE is bits 10-11? PSIZE bits 8-9? Hmm: if DMA_MDATBITS_16BIT = DMA_SxCR_MSIZE_0 (a single bit), then MSIZE_0 is at some position. 

Given the uncertainty, I'll write the CR setup using CMSIS mask names for the simple flags and explicit shifts for PSIZE/MSIZE/CT/PL with a clear comment: "verify bit positions against RM0090 §9.4 / your CMSIS header". Actually, you know what — the most useful and safest thing for the reader is to write the CR value using named constants defined in one place at the top of the file, with the RM0090 bit positions I believe are right, and a comment telling them to double-check or to use the CMSIS masks. Let me try to recall the actual STM32F4 DMA_SxCR layout properly:

From RM0090 (STM32F405/407), Section 9.6 "DMA streams", DMA_SxCR (stream x config register), offset 0x0C:

| Bit | Name |
|-----|------|
| 31 | reserved |
| 30:29 | TFIFO[1:0]? no... |

Hmm. Let me try a different tack: I remember these constants from stm32f4xx.h (I've seen them):

```c
#define DMA_SxCR_CHSEL_0? 
```
no, that's F7/H7.

STM32F4 DMA_SxCR fields and positions (I'm going to reconstruct from the LL driver's bit definitions in stm32f4xx_ll_dma.h which I partly remember):

```c
#define DMA_SxCR_EN                                    ((uint32_t)0x00000001)
```
Hmm, but I also recall from stm32f3xx LL: `DMA_SxCR_EN 0x00000001`, `DMA_SxCR_MINC 0x00000010`, `DMA_SxCR_PINC 0x00000008`, `DMA_SxCR_CIRC 0x00000020`, `DMA_SxCR_DIR_0 0x00000040`, `DMA_SxCR_DIR_1 0x00000080`, `DMA_SxCR_PSIZE_0 0x00000100`, `DMA_SxCR_PSIZE_1 0x00000200`, `DMA_SxCR_MSIZE_0 0x00000400`, `DMA_SxCR_MSIZE_1 0x00000800`, `DMA_SxCR_PL_0 0x00001000`, `DMA_SxCR_PL_1 0x00002000`, `DMA_SxCR_PINCOS 0x00004000`, `DMA_SxCR_MSIZE...`, `DMA_SxCR_CT 0x00008000`?, `DMA_SxCR_DBM 0x00010000`, `DMA_SxCR_TEIE 0x00080000`? 

Hmm, that F3/F1-ish layout: F1 DMA_CCR: EN(0), TCIE(1), HTIE(2), TEIE(3), DIR(4), CIRC(5), PINC(6), MINC(7), PSIZE(8-9), MSIZE(10-11), PL(12-13), MEM2MEM(14). For F4 the layout is different: EN is bit 0, and there's CT at bit 14? DBM at 18, PINCOS at 17?, PL at 12-13, MSIZE 10-11, PSIZE 8-9, MINC 7, PINC 6, CIRC 5, DIR 4:3, TEIE 8? no...

I think the F4 DMA_SxCR layout is:
- 0: EN
- 1: TCIE? Hmm no. 

Let me recall the F4 DMA_SxCR from RM0090 more carefully. I'm fairly confident about these:
- EN: bit 0
- MINC: bit 10? 
Hmm.

OK, alternative approach that's both safe and honest: write the register setup using the CMSIS bit-mask macros that definitely exist in stm32f4xx.h, which I'm confident about for the common ones:

From stm32f4xx.h (F4 family), DMA section — I'm quite sure these exist:
```c
#define DMA_SxCR_EN                       ((uint32_t)0x00000001)
#define DMA_SxCR_STP? 
#define DMA_SxCR_TCIE                     ((uint32_t)0x00002000)
#define DMA_SxCR_HTIE                     ((uint32_t)0x00001000)
#define DMA_SxCR_TEIE                     ((uint32_t)0x00000800)
#define DMA_SxCR_CIRC                     ((uint32_t)0x00000020)
#define DMA_SxCR_PINC                     ((uint32_t)0x00000008)
#define DMA_SxCR_MINC                     ((uint32_t)0x00000010)
#define DMA_SxCR_PSIZE                    ...
#define DMA_SxCR_MSIZE                    ...
#define DMA_SxCR_PL                       ...
#define DMA_SxCR_CT                       ...
#define DMA_SxCR_DBM                      ((uint32_t)0x00010000)
#define DMA_SxCR_PFCTRL                   ((uint32_t)0x00020000)?
```
Hmm, I recall `DMA_SxCR_DBM` = 0x00010000 (bit 16) — hmm, or is FIFO direct mode bit 18? 

I'll take the pragmatic path: define the CR word using shifts I'm confident about and add a prominent comment: "Bit positions per RM0090 §9.6.4 (DMA_SxCR). If your CMSIS header provides DMA_SxCR_* masks, prefer those." And use a helper that sets fields via masks+shifts defined locally. Even if a bit position is off by one in my recollection, the comment directs them to verify. But giving wrong bit positions is bad...

Better idea: **Use the CMSIS `DMA_SxCR_*` masks that I'm most confident about, and for PSIZE/MSIZE/CT use the CMSIS-defined `DMA_SxCR_PSIZE_0` style? ** Hmm.

Alternative: avoid PSIZE/MSIZE entirely by leaving them at reset value (0 = 8-bit for both) — PSIZE=00 and MSIZE=00 means byte/byte, which is exactly what we want for a UART! So I can omit PSIZE/MSIZE (reset value 0 = 8 bits) and just comment "PSIZE=MSIZE=00 (byte) is the reset value; UART is byte-oriented so we leave it at 0." That eliminates the uncertainty about those fields! Similarly, DIR: reset value 0 = P2M ✓ (peripheral-to-memory), so omit. PL (priority level): reset 0 = low; we can leave it or set very high. CT (channel target): must be set to channel 4 → bits 14? This one I must set. Hmm, CT position... In the F4 DMA_SxCR, CT is bit 14? Hmm, I recall `DMA_SxCR_CT_Pos` isn't in F4 CMSIS; instead there's `DMA_SxCR_CT` mask? 

Let me think about what HAL does: `HAL_DMA_Init` does:
```c
  /* Secondary Stream is not used */
  ...
  tmpreg &= ~DMA_SxCR_CT;  ...
```
Hmm. In stm32f4xx_hal_dma.c:
```c
  /* Clear DMA Stream pending bits, ... */
  /* Configure Stream */
  tmpreg = DMA_SxCR_CIRC | tmpreg;
  ...
  /* Set the stream channel */
  tmpreg |= hdma->Init.Channel; /* ??? */
```
Hmm, I don't recall exactly. There's `DMA_SxCR_CT` defined? I believe the F4 CMSIS has:
```c
#define DMA_SxCR_CT                                  ((uint32_t)0x00004000)
```
Hmm, bit 14 = 0x4000. That seems plausible: CT at bit 14? Hmm, but I also recall PINCOS at bit 13 and DBM at bit 18, PFCTRL at 16, TCIE at 13... 

Let me try to recall the RM0090 DMA_SxCR figure once more, listing bits:
```
31 29 28 27 26 25 24 23 22 21 20 19 18 17 16 15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0
```
Fields I'm confident exist: EN(0), reserved(1,2), DIR(4:3)? or (3:2)?, CIRC(5), PINC(6), MINC(7)? ... PSIZE(8:9), MSIZE(10:11), PL(12:13), RES(14), PINCOS(15)?, ...

Hmm, I found a memory: In stm32f4xx.h there is:
```c
#define DMA_SxCR_DIR_0    ...
```
I'm not going to resolve this from memory reliably. 

**Solution**: Write the code using CMSIS-style names from the vendor header (e.g., `DMA_SxCR_EN`, `DMA_SxCR_CIRC`, `DMA_SxCR_MINC`, `DMA_SxCR_DIR_P2M`?...). Hmm.

Alternative solution that's clean: **Provide the CR value as a single literal with a field-by-field comment and a note to verify against RM0090**, e.g.:

```c
/* DMA_SxCR, see RM0090 §9.6.4:
 *   EN=1, CIRC=1, MINC=1, PINC=0, DIR=P2M(00), PSIZE=MSIZE=00 (byte, reset value),
 *   PL=01 (very high, keeps the DMA ahead of the CPU), CT=Channel 4,
 *   HTIE=TCIE=TEIE=1 */
RX_DMA->CR = DMA_SxCR_EN | DMA_SxCR_CIRC | DMA_SxCR_MINC
           | DMA_SxCR_PL_1
           | (RX_DMA_CHANNEL << 14)   /* CT: bit 14 on STM32F4 -- check your RM */
           | DMA_SxCR_HTIE | DMA_SxCR_TCIE | DMA_SxCR_TEIE;
```
Using `DMA_SxCR_*` masks for the boolean flags (which I'm confident exist in the F4 header: EN, CIRC, MINC, PINC, HTIE, TCIE, TEIE, PL_0/PL_1? hmm PL might be `DMA_SxCR_PL_0`).

Honestly, I think the best approach for an answer is: use the vendor CMSIS macro names as I best recall them, and add a clearly-marked "configuration block" at the top where all the hardware-specific bits live, with a comment "names/bit positions from stm32f407xx.h + RM0090; adjust if your part differs". Readers will understand. I'll use names like `DMA_SxCR_EN`, `DMA_SxCR_MINC`, `DMA_SxCR_CIRC`, `DMA_SxCR_HTIE`, `DMA_SxCR_TCIE`, `DMA_SxCR_TEIE`, and for the channel: `(uint32_t)RX_DMA_CHANNEL << DMA_SxCR_CT_Pos`? Hmm, does F4 CMSIS define `_Pos` macros? The F4 header is old-style (no _Pos macros mostly). I'll use a literal shift with a comment.

Hmm, let me reconsider: maybe I should use `DMA_SxCR_CT` mask and OR in the channel via a shift constant defined as `#define CT_POS 14u` with a comment. Fine. Actually, hmm, I want to double check CT position. I have a feeling that in STM32F4 DMA_SxCR: bit 14 is CT? Let me cross-check with the F7/H7 which has CHSELR... no. 

Another cross-check: STM32F0 (similar old-style DMA) DMA_CCR: EN(0), TCIE(6)? no F0: EN 0, DIR 4, CIRC 5, PINC 6, MINC 7, PSIZE 8:9, MSIZE 10:11, PL 12:13. F0's DMA_CCR has no CT (single channel per stream concept differs).

For STM32F4, the layout per RM0090 Figure 43 "DMA_SxCR register description":
Bit 31: reserved
Bit 30:29: TFIFO? no. 
Hmm, I recall: 
- 28: DBM? 
- 27: FTH? no, FIFO threshold is in ACR? No — FIFO control is in DMA_SxFCR? Hmm, on F4 there's `DMA_SxFXCR`? Actually I recall the FIFO control register is `DMA_SxFCR`? Hmm, no: on STM32F4/F7 the FIFO control is in `DMA_SxFXCR`? I think it's `DMA_SxFCR`? Hmm, actually I'm not sure STM32F4 even has a per-stream FIFO control register... I believe it does: "DMA_SxFIFOCR"? Hmm. RM0090 has "DMA FIFO flush request bit (ifif)"? There's a bit in DMA_LIFCR? Hmm, there IS "DMA stream FIFO control register" hmm.

OK. I'm going to stop trying to nail every bit and instead write the code in a way that is explicit about being illustrative, using vendor macro names, and add a note: "Register bit names/positions are from the STM32F4 CMSIS header; double-check against RM0090 if you're porting." That's honest and the substance of the answer (the ring logic, ISRs, lock-free API) is what matters.

Actually, here's a thought: I could write the init using a mix that minimizes risk:
- Use `DMA_SxCR_EN`, `DMA_SxCR_MINC`, `DMA_SxCR_CIRC`, `DMA_SxCR_HTIE`, `DMA_SxCR_TCIE`, `DMA_SxCR_TEIE` (these names I'm confident about for F4).
- Channel: `(uint32_t)RX_DMA_CH << 14` with comment.
- Leave DIR/PSIZE/MSIZE/PL at reset (0 = P2M, byte/byte, low priority) with a comment. But low priority might cause FIFO/DMA starvation under CPU load; I'll mention setting PL. I'll set priority with an explicit shift and comment.

Hmm, "PL" bits 12:13? If PSIZE is 8:9 and MSIZE 10:11, PL would be 12:13, then bit 14 CT? That's consistent with my CT=bit14 guess! Let's go with: EN=0, (1,2 res), DIR=3:4? Hmm, if PSIZE=8:9 then DIR and CIRC, PINC, MINC occupy 3-7: CIRC=5, PINC=6, MINC=7, DIR=3:4. That matches F0's layout shifted by... F0: DIR=4, CIRC=5, PINC=6, MINC=7, PSIZE=8:9, MSIZE=10:11, PL=12:13. So F4 likely: DIR=3:4 (2 bits), CIRC=5, PINC=6, MINC=7, PSIZE=8:9, MSIZE=10:11, PL=12:13, CT=14, reserved=15, PINCOS=16?, DBM=18?, PFCTRL=16?, TEIE=... hmm. And TCIE/HTIE/TEIE at 12/13? no those are PL.

Hmm wait, that can't be: TCIE, HTIE, TEIE must be somewhere. In F1's DMA_CCR: EN(0), TCIE(1), HTIE(2), TEIE(3), DIR(4), CIRC(5), PINC(6), MINC(7), PSIZE(8:9), MSIZE(10:11), PL(12:13), MEM2MEM(14). For F4, the layout is different because CT and DBM and PFCTRL were added. I now recall F4 DMA_SxCR:
- 0: EN
- 1: reserved? 
- 2: ?
Hmm, if TCIE/HTIE/TEIE were at 11/12/13... but PL is at 12:13. Conflict.

Let me try yet another angle: I recall the F4 HAL code:
```c
/* Enable the stream */
SET_BIT(hdma->Instance->CR, DMA_SxCR_EN);
```
and
```c
  /* Enable the transfer complete interrupt */
  __HAL_DMA_ENABLE_IT(hdma, DMA_IT_TC);
```
where `DMA_IT_TC = DMA_SxCR_TCIE`. And in stm32f4xx.h:
```c
#define DMA_SxCR_TCIE   ((uint32_t)0x00002000)   /* bit 13 */
#define DMA_SxCR_HTIE   ((uint32_t)0x00001000)   /* bit 12 */
#define DMA_SxCR_TEIE   ((uint32_t)0x00000800)   /* bit 11 */
```
Hmm, that would put HTIE/TCIE at 12/13 and TEIE at 11, which conflicts with PL at 12:13. So PL must be elsewhere. Maybe PL is at 16:17? And CT at 14, PINCOS 15? Hmm.

I'm now recalling more specifically: I think F4 DMA_SxCR is:
```
0  EN
1  (res)
2  (res)
3:4 DIR? -- hmm, or 2:3?
5  CIRC
6  PINC
7  MINC
8:9 PSIZE
10:11 MSIZE
12:13 PL?  -> conflict with HTIE/TCIE
```
Unless HTIE/TCIE/TEIE are at bits 19/20/21? Hmm.

Actually! I remember: STM32F4 DMA_SxCR bits 11,12,13 are TEIE, HTIE, TCIE? and PL is bits 16:17? Hmm, no...

New approach: I'm fairly confident about `DMA_SxCR_DBM` = 0x00040000 (bit 18)? and `DMA_SxCR_PFCTRL` = 0x00020000 (bit 17)? and `DMA_SxCR_CT` = 0x00004000 (bit 14)? and `DMA_SxCR_PINCOS`? Hmm.

I'll avoid all of this: I'll write the CR setup with a comment block and use symbolic names `DMA_SxCR_EN`, `DMA_SxCR_MINC`, `DMA_SxCR_CIRC`, `DMA_SxCR_HTIE`, `DMA_SxCR_TCIE`, `DMA_SxCR_TEIE` from the CMSIS header, and for the channel use `(uint32_t)RX_DMA_CHANNEL << 14` with the comment "CT field, bit 14 on STM32F4 — see RM0090". And note that DIR/PSIZE/MSIZE default to P2M/byte/byte at reset. For priority, I'll mention it in a comment without setting it (or set it via a named constant they can adjust). That keeps the code honest and readable.

Hmm, but if I'm wrong about bit 14 for CT, the code won't work. Risk. Alternative: mention that the reader can use LL or the CMSIS masks. I could write the init as a function with a comment: "Use your favorite source of truth for bit positions; the important settings are: circular, memory-increment, peripheral-to-memory, byte width, channel 4, HT/TC/TE interrupts enabled, then EN." I'll write it with the masks and a clear "verify" note. I think that's acceptable — the question is about the driver architecture, not about memorizing RM0090 bit positions.

Actually — better idea to eliminate risk entirely: I'll write the register setup using the **CMSIS `DMA_SxCR_*` masks plus a `DMA_SxCR_CT`-style approach** but ALSO provide a short "if you prefer LL" note. And I'll explicitly flag: "bit positions/mask names are from the STM32F4 CMSIS header (stm32f407xx.h); if you're on a different F4 part or header version, double-check." Good enough.

Hmm, let me reconsider using LL for the DMA init to reduce bit-fiddling risk? The user said "register-level or LL, no HAL". LL would make the init cleaner:
```c
LL_DMA_ConfigTransfer(DMA2, LL_DMA_STREAM_2, LL_DMA_DIRECTION_PERIPH_TO_MEM | LL_DMA_MODE_CIRCULAR | LL_DMA_PERIPH_NOINC | LL_DMA_MEM_INCR | LL_DMA_PDATAALIGN_BYTE | LL_DMA_MDATAALIGN_BYTE | LL_DMA_PERIPH_PRIORITY_LOW | LL_DMA_CHANNEL_4);
```
That's much safer w.r.t. bit positions. But mixing LL and register-level is fine. Hmm, the user said "register-level or LL". I'll do register-level (more educational) but add a note that the equivalent LL calls are X. Actually, I'll do register-level for the interesting parts (ISR, flags) and note the LL equivalents for init. Let me just do register-level throughout with the caveat note. I think that's fine — most STM32 devs reading this will have the header open.

Hmm, let me reduce risk differently: write the CR assignment as a comment-annotated expression with fields I'm confident about, and put the channel in via `DMA_SxCR_CT` mask + shift constant. Let me look at this from the "what does the F4 HAL actually write" angle one more...

I'm going to go with this, which I'm now recalling with reasonable confidence from stm32f4xx.h:

```c
/* DMA_SxCR bit definitions (STM32F4) */
#define DMA_SxCR_EN        ((uint32_t)0x00000001)  /* bit 0  */
#define DMA_SxCR_MINC      ((uint32_t)0x00000010)  /* bit 4  */
#define DMA_SxCR_PINC      ((uint32_t)0x00000008)  /* bit 3  */
#define DMA_SxCR_CIRC      ((uint32_t)0x00000020)  /* bit 5  */
#define DMA_SxCR_DIR_0     ((uint32_t)0x00000040)  /* bit 6  */
#define DMA_SxCR_DIR_1     ((uint32_t)0x00000080)  /* bit 7  */
```
Hmm, that contradicts MINC at bit 4 vs PINC at bit 3... In F1: PINC=6, MINC=7. If F4 has PINC=3, MINC=4, CIRC=5, DIR=6:7 — hmm, that's a plausible re-layout! And then PSIZE=8:9, MSIZE=10:11, PL=12:13? but then TCIE/HTIE/TEIE... 

Ugh, conflicting memories. Let me settle: I recall `DMA_SxCR_PSIZE_0` etc. exist? and `DMA_SxCR_PL_0`, `DMA_SxCR_PL_1`, `DMA_SxCR_PINCOS`, `DMA_SxCR_CT`, `DMA_SxCR_DBM`, `DMA_SxCR_PFCTRL`, `DMA_SxCR_TEIE`, `DMA_SxCR_HTIE`, `DMA_SxCR_TCIE`, `DMA_SxCR_DIR`... 

Decision: I'll write the code using `DMA_SxCR_*` CMSIS names and for the channel use a shift by a `#define RX_DMA_CT_POS 14` with a comment. If the position is wrong, the user will catch it immediately when it doesn't work, and the comment tells them where to look. I'll also add "Alternatively, use LL_DMA_ConfigTransfer() which hides the bit positions." That's a fair, honest answer.

Hmm, hold on. Let me reconsider: maybe I should just present the init using LL for the DMA (safe, concise) and register-level for everything else (flags, ISRs, UART). That way the answer is both safe and educational, and the user gets working code. The user said "register-level or LL" — mixing is allowed since both are "no HAL". Actually LL is part of the CMSIS device layer, not HAL. I'll do: register-level throughout but with the DMA CR built from CMSIS masks, and add a comment showing the LL one-liner equivalent. I'll add the caveat note. Let's go.

Actually, let me make a final decision to maximize usefulness: I'll write register-level code, and I'll add a clearly marked note at the top of the init function: "Bit names are from the STM32F4 CMSIS header. If you'd rather not touch bit positions, the equivalent LL call is: LL_DMA_ConfigTransfer(DMA2, LL_DMA_STREAM_2, LL_DMA_DIRECTION_PERIPH_TO_MEM | LL_DMA_MODE_CIRCULAR | LL_DMA_MEM_INCR | LL_DMA_CHANNEL_4 | LL_DMA_PDATAALIGN_BYTE | LL_DMA_MDATAALIGN_BYTE);"

Good.

Now, other important details to include:

**Clock/GPIO init** for PA9/PA10 as AF7 (USART1):
```c
RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
RCC->APB2ENR |= RCC_APB2ENR_USART1EN;
/* PA10 = AF7 (USART1_RX), MOD=11, AFR=7 */
GPIOA->MODER = (GPIOA->MODER & ~(3u << (10*2))) | (3u << (10*2));
GPIOA->AFR[1] = (GPIOA->AFR[1] & ~(0xFu << ((10-8)*4))) | (7u << ((10-8)*4));
GPIOA->OTYPER = ... open drain? no, push-pull for TX only. RX is input, doesn't matter.
GPIOA->PUPDR: pull-up on RX is good practice (avoid framing errors on a floating line).
```
Baud: `USART1->BRR = (pclk1 + baud/2) / baud`? The standard fractional formula: `USARTDIV = f_ck / baud`, BRR = mantissa<<4 | fraction. Simple approach: `BRR = (uint32_t)((2*pclk + baud) / (2*baud))`? Hmm, the common formula: `BRR = UART_CLK / baud` where BRR is a 12-bit value representing USARTDIV directly (16-bit: UART divider = USARTDIV × 256? no). Actually USART BRR: the divider is 12 bits: mantissa bits [11:4] and fraction bits [3:0], and the baud = f_ck / (16 × USARTDIV) where USARTDIV = mantissa + fraction/16 = BRR_value (as a raw integer, since BRR = mantissa<<4 | fraction and USARTDIV = BRR/16... hmm). Let me get this right: baud = f_ck / (16 × USARTDIV). And BRR encodes USARTDIV as: mantissa in bits 11:4, fraction (4 bits) in bits 3:0, so USARTDIV = (BRR >> 4) + (BRR & 0xF)/16 = BRR/16. Therefore baud = f_ck/(16 × BRR/16) = f_ck / BRR. So BRR = f_ck / baud (rounded). So `USART1->BRR = (pclk2 + baud/2) / baud;` Hmm, but the standard ST formula is `BRR = fck/baud` with rounding: `usartdiv = fck/baud; brr = (usartdiv & 0xF0) | ((usartdiv*16? )...)`. The simple `BRR = (clk + baud/2)/baud` works and gives ≤0.5 LSB error... Actually since BRR = fck/baud directly (with the 1/16 fraction giving finer resolution), the rounding to nearest integer gives error ≤ 0.5/16 = 0.03 LSB. Wait: BRR is an integer; USARTDIV = BRR/16, so the resolution is 1/16 of a divider count; error ≤ 0.5/16 = 0.031 divider units, and baud error = 0.031/USARTDIV... For 115200 at 16 MHz: USARTDIV = 138.9, error 0.031/138.9 = 0.02%. Fine. So `BRR = (clk + baud/2)/baud`. Hmm, careful: many references say BRR must be ≥ 16 and the mantissa bits must be set... The rule "BRR[11:0], minimum 16" — with BRR = clk/baud, for clk=16MHz, baud=115200 → 138.9 → 139, which is > 16 ✓.

I'll write: `RX_UART->BRR = (uint32_t)((pclk + baud/2u) / baud);` with a comment that pclk is the USART clock (APB2 for USART1).

**DMA enable order**: 
1. Configure UART (baud, RE, IDLEIE) — actually enable UART first or DMA first? Common practice: configure DMA, then enable the UART's RE + IDLEIE, then enable the DMA stream. Or enable DMA then UART. Order matters little, but: enable DMA stream EN *before* enabling UART RE so that no byte is lost? Actually if RE is enabled and a byte arrives before the DMA is running, RXNE sets and ORE can occur. So: enable DMA first, then UART RE/IDLEIE. Also clear pending flags before enabling interrupts.

2. Clear DMA flags (TEIF/HTIF/TCIF/FEIF/DMEIF for stream 2) in LIFCR before enabling.
3. Clear UART flags: read SR then DR? Or write ICR. Use `USART1->ICR = USART_ICR_ORECF | USART_ICR_FECCF | ... | USART_ICR_IDLECF;` Then also do the classic "read SR, read DR" to flush. I'll use ICR and note that on some F4 revisions you also need SR/DR reads.

**IDLE handling**: In the USART IRQ: if SR & IDLE → clear via ICR.IDLECF, then notify. Also check error flags (FE/NE/ORE/PE) → clear and count. Note: ORE with DMA — if ORE is set, RXNE stays 1? Actually with DMA, when ORE occurs the DMA... The ORE flag is set when a new byte arrives while RXNE=1. With DMA draining RXNE quickly, ORE is rare, but it can happen if the DMA is stalled. If ORE is set and not cleared, does the RX path stop? On F4, once ORE=1, RXNE continues to work? The RM says: "the remaining bytes are read... ORE flag is set... the data in the shift register is valid"? Actually: when ORE=1, the shift register content is valid but DR content is lost? Hmm: "ORE: Overrun error. This bit is set by hardware when a second character is received while the RXNE flag is set (RXNE=1). An interrupt is generated if RXNEIE=1... The DR register will contain the last valid byte? no: 'the shift buffer will be overwritten... ' " Let me recall: On F4, when ORE=1: "the data in the shift register will be overwritten... no more data received?" Hmm, the RM says: "Once the ORE bit is set, the shift register will be overwritten? " Actually I recall: "ORE is set... DR content will not be lost... the next byte is received..." The practical advice: clear ORE promptly; otherwise the UART may stop delivering bytes to the DMA? I believe with DMA, if ORE is set, RXNE remains set and the DMA keeps getting the same byte? Hmm. The common guidance: handle ORE by clearing it; some parts require a DR read to resume. I'll include an error handler that clears ORE/FE/NE/PE via ICR and counts them, and note that if the link appears stuck, a DR read + DMA restart may be needed. Also note the DMA's direct-mode/no-FIFO setting avoids the F4 "FIFO not fully drained" issue.

Actually, an important F4 gotcha: **DMA in circular mode + UART**: when the DMA is in circular mode, on TC the NDTR reloads automatically ✓. Another gotcha: the DMA's "direct mode" (DBM) vs FIFO. With FIFO enabled (default on F4? The FIFO is enabled by default: ACR? hmm, on F4 the DMA FIFO mode is controlled by... there's no per-stream FIFO enable; the FIFO is always there, and "direct mode" is DMA_SxCR_DBM. Default DBM=0 → FIFO mode with threshold... In FIFO mode with PSIZE=MSIZE=byte and no burst, the FIFO threshold is effectively 1? ST AN4031 says: for peripheral-to-memory with byte sizes, use direct mode or FIFO with "FIFO threshold = 1/2-full"? Hmm, AN4031 §"FIFO usage": for P2M with peripheral burst single and memory burst single, the FIFO threshold should be... Actually AN4031 recommends: "when the peripheral is byte-wide and the memory is byte-wide, direct mode is recommended" or "FIFO mode with threshold 1/4"? I'll just set DBM=1 (direct mode) for the UART RX stream, which is the simplest and avoids FIFO-threshold issues, and mention AN4031. Hmm, is DBM=1 OK for UART? Yes, direct mode is used for simple byte streams. But note: in direct mode the DMA doesn't use the FIFO, so each request moves one byte — slightly less efficient but fine at these speeds and it avoids the "FIFO not fully drained on TC" problem. I'll set DBM and comment.

Hmm, but if I set DBM I need the bit position (bit 18?). I'll mention it in a comment and use `DMA_SxCR_DBM` mask name (which I'm fairly confident exists).

**NVIC**: 
```c
NVIC_SetPriority(DMA2_Stream2_IRQn, RX_IRQ_PRIO);
NVIC_EnableIRQ(DMA2_Stream2_IRQn);
NVIC_SetPriority(USART1_IRQn, RX_IRQ_PRIO);   /* SAME priority -> no nesting */
NVIC_EnableIRQ(USART1_IRQn);
```
Note: use the same priority so the producer state can't be updated re-entrantly. Or use `CMSIS` `NVIC_SetPriority` with grouping.

**The API and memory ordering**: On Cortex-M4, aligned 32-bit and 16-bit loads/stores are single-copy atomic. The consumer reads `s_produced`? Wait, in my final design the producer state (`s_produced`) is consumer-maintained, so there's no cross-context shared variable except:
- The DMA hardware's NDTR (read-only to us).
- The notification counter/callback (ISR→consumer), which is a hint only.
So the "lock-free" property is: the consumer's `available()`/`read()` never need to disable interrupts, and they can't be corrupted by an ISR firing mid-call, because the ISR doesn't touch any variable the consumer reads (except NDTR, which is a hardware register that only decreases monotonically and is read atomically as a 16-bit word).

That's a very clean story! The only shared thing is the DMA's NDTR register, and reading it is safe. The data bytes in `s_rxbuf` are written by the DMA; we read them after the DMA has written them (guaranteed by NDTR semantics: NDTR is decremented after each transfer completes; when we see NDTR = N, transfers up to position (256-N) are complete... hmm, careful: is the memory write guaranteed to be visible before NDTR decrements? On AHB, the DMA performs the write to memory, then decrements NDTR (a bus transaction on the APB/AHB bridge?). Actually NDTR is decremented internally by the DMA and read via the bus. There's a subtle possibility that the last memory write is still in the DMA's write buffer when we read NDTR. In practice, on Cortex-M4 the DMA writes go through the bus matrix and the NDTR update happens after the transfer completes. ST's own drivers rely on reading NDTR to know how much is valid. I'll mention: "if you're worried about the last byte or two, the IDLE interrupt (which fires a full frame time after the last byte) gives plenty of slack; and you can add a `__DSB()`/barrier if needed." Hmm, for the ISR reading NDTR: I'll add `__DSB()`? Not needed. I'll mention it briefly.

Hmm, wait. There's one more important consideration: **the consumer reading data that the DMA is concurrently writing**. In `uart_rx_read`, we copy `n` bytes starting at `rd & 255`. The DMA might advance during the copy, but that only *adds* data at positions ahead of us — it can't corrupt the bytes we're copying (as long as we don't read beyond the DMA's write pointer, which we don't, since n ≤ produced - rd at sample time and the DMA only moves forward). ✓ That's the key safety property: **we never read from a position the DMA hasn't finished writing, and the DMA never writes to positions behind our read pointer unless it laps us (overflow, which we detect and account for)**. 

Now, the `s_produced` update inside available() — note it's called by read() too, so I need an internal `rx_sync()` function. Let me write:

```c
static uint32_t rx_sync(void)   /* consumer context only */
{
    uint16_t ndtr = (uint16_t)(RX_DMA->NDTR & 0xFFFFu);
    uint32_t prod, n;

    s_produced += (uint32_t)(uint16_t)(s_ndtr_last - ndtr);
    s_ndtr_last  = ndtr;

    n = s_produced - s_rd;
    if (n > RX_CAP) {              /* RX_CAP = 255 */
        s_dropped += n - RX_CAP;
        s_rd = s_produced - RX_CAP;
        n = RX_CAP;
    }
    return n;
}
```

Wait, there's a bug: `s_produced` is only updated when the consumer calls available()/read(). But `s_rd` also only changes then. So n = s_produced - s_rd is consistent. ✓ But consider: the consumer calls available() → n=100. Then it calls read(dst, 200) → rx_sync() updates produced (maybe now 130), n = 130 - 0 = 130, reads 130. ✓

Another subtlety: `s_dropped` should be volatile if read from an ISR/debugger. I'll make it volatile.

Also: what if `uart_rx_available()` is called when the DMA hasn't been started? Fine.

What about the initial `s_ndtr_last = RX_BUF_SIZE`? NDTR = 256 → as uint16 that's 256 ✓ (fits in 16 bits). And `wr = 256 - 256 = 0` ✓.

Hmm, one thing: `RX_DMA->NDTR` is 16-bit; reading it as `(uint16_t)RX_DMA->NDTR` ✓.

**Edge case**: what if the DMA stream is disabled (e.g., after an error)? NDTR stays. Fine.

Now the ISR notify: I'll provide a hook:

```c
/* Optional: called from ISR context. Keep it short. */
__weak void uart_rx_event_cb(void);
```
And a `volatile uint32_t s_rx_events` counter that the consumer can use to detect "something new" (e.g., for RTOS: `osSemaphoreRelease`).

Let me write the ISR:

```c
void DMA2_Stream2_IRQHandler(void)
{
    uint32_t isr = RX_DMA_ISR_BITS;             /* all stream-2 flags */
    if (isr & RX_DMA_ISR_MASK) {
        RX_DMA->IFC = RX_DMA_IFC_BITS;          /* clear (write-1-to-clear) */
        s_rx_events++;
        uart_rx_event_cb();
    }
}
```
Hmm, I should read the specific flags. Let me write it properly:

```c
void DMA2_Stream2_IRQHandler(void)
{
    uint32_t lsr = RX_DMA_LISR_BITS;      /* mask of stream-2 flags in DMA2->LISR */
    uint32_t sr  = RX_DMA->LISR & lsr;    /* hmm, register name */
    ...
}
```

Let me define at the top:
```c
#define RX_DMA_ISR_FLAGS   (DMA_LISR_FEIF2 | DMA_LISR_DMEIF2 | DMA_LISR_TEIF2 | DMA_LISR_HTIF2 | DMA_LISR_TCIF2)
#define RX_DMA_IFC_FLAGS   (DMA_LIFCR_CFEIF2  | DMA_LIFCR_CDMEIF2 | DMA_LIFCR_CTEIF2 | DMA_LIFCR_CHTIF2 | DMA_LIFCR CTCIF2)
```
I'm not 100% sure of these names but they follow the ST convention (LISR/LIFCR with _C prefix for clear). Actually hmm, I recall for STM32F4 the register is `DMA2->LIFCR` and bits `DMA_LIFCR_CTCIF0`... hmm, or is it `DMA_LIFCR_CTCIF2`? The naming convention in stm32f4xx.h for DMA: 
```c
#define DMA_LIFCR_CTCIF0  ...
```
Hmm, I have some memory of `DMA_LISR_TCIF0` and `DMA_LIFCR_CTCIF0`. Hmm, but also `DMA_ISR_GIF`? no.

I'll go with `DMA_LISR_*` / `DMA_LIFCR_C*` and add the caveat. Also note: if the stream number is 4-7, use HISR/HIFCR.

Actually, to be safest and clearest, I'll write the ISR to read the whole status register and mask, with a comment. And I'll add: "If your CMSIS header names these differently (some families use DMA_ISR/DMA_IFCR), adjust the three macros at the top."

Let me now also handle: should the DMA ISR clear TCIF before or after? Standard: read status, clear the flags that are set, then act. Since we do nothing but notify, order doesn't matter much, but clear first to avoid re-entering.

**USART ISR**:
```c
void USART1_IRQHandler(void)
{
    uint32_t sr = RX_UART->SR;

    if (sr & USART_SR_IDLE) {
        RX_UART->ICR = USART_ICR_IDLECF;      /* clear IDLE (w1c) */
        s_rx_events++;
        uart_rx_event_cb();
    }
    if (sr & (USART_SR_FE | USART_SR_NE | USART_SR_ORE | USART_SR_PE)) {
        RX_UART->ICR = USART_ICR_FECF | USART_ICR_NECF | USART_ICR_ORECF | USART_ICR_PECF;
        s_rx_errs++;
        uart_rx_event_cb();
    }
}
```
Note: on F4, ICR bits: PECF(0), FECF(1)? Let me recall: USART_ICR: bit0 PECF, bit1 FECF, bit2 NECF, bit3 ORECF, bit4 IDLECF. Hmm, I think it's: PECF, FECF, NECF, ORECF, IDLECF, and then TCIF? Hmm, some families have TCFcf? On F4: ICR = { PECF, FECF, NECF, ORECF, IDLECF, RTOCF? no }. Hmm, STM32F4 USART_ICR bits: 0 PECF, 1 FECF, 2 NECF, 3 ORECF, 4 IDLECF, 5.. reserved? Hmm, I'm not sure whether it's FECF or FECF. ST convention: "FECF" hmm, or "FECF"? In stm32f4xx.h I believe: `USART_ICR_FECF`, `USART_ICR_NECF`, `USART_ICR_ORECF`, `USART_ICR_IDLECF`, `USART_ICR_PECF`. Hmm. I'll use those and note.

Hmm, risky. Alternative: clear SR by reading DR? The classic sequence for IDLE is `tmp = SR; tmp = DR;` but with DMA, reading DR would steal a byte from the DMA! So we must NOT read DR. Use ICR. Good, I'll emphasize that: "never read DR in the IDLE handler — the DMA owns it."

I'll add a caveat note about exact ICR bit names.

Also: since IDLE is cleared via ICR and we don't read DR, we're fine.

One more: **RXNEIE must stay disabled** — we don't want a per-byte interrupt. Only IDLEIE. ✓

**Overflow of the DMA**: with circular DMA, no overrun issue on the DMA side.

**Starting/stopping**: provide `uart_rx_start()` / `uart_rx_stop()`.

Let me also provide a small example usage.

Also mention: `uart_rx_available()` and `uart_rx_read()` must be called from the same context (main loop or one task). If you need multiple consumers, add a mutex or make it MPSC.

Also mention: on Cortex-M7/F7/H7 with caches, you'd need `SCB_CleanInvalidateDCache_by_Addr` on the DMA buffer region before reading (or use MPU-protected non-cacheable region). F4 has no cache → not needed.

Also: the buffer must not be in DCM if the DMA can't access it — DMA2 can't access CCM RAM (0x10000000) on F4! Important: put the buffer in SRAM1/2/3 (0x2000xxxx), not CCM (0x10000000). Good detail to mention. Also DMA2 can't access ITCM. Mention `__attribute__((section(".RAM1")))`? Just note it.

Also alignment: 4-byte align the buffer (not strictly required for byte transfers but good).

Let me now write the final code.

```c
/*=====================================================================
 * uart_rx_dma.c  --  STM32F4 UART RX: circular DMA + IDLE, zero-copy
 *                    single-producer / single-consumer byte ring.
 *
 * Target example: STM32F407, USART1 (PA9/PA10), DMA2 Stream2 Ch4.
 *===================================================================*/
#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include "stm32f4xx.h"
```

Config macros. Then state. Then init. Then ISRs. Then API. Then example.

Let me write it out carefully.

```c
/*------------------------- board / peripheral selection --------------*/
#define RX_UART             USART1
#define RX_UART_IRQn        USART1_IRQn
#define RX_UART_APB_EN()    (RCC->APB2ENR |= RCC_APB2ENR_USART1EN)
#define RX_UART_CLK_HZ      16000000u     /* clock feeding USART1      */

#define RX_DMA              DMA2_Stream2
#define RX_DMA_IRQn         DMA2_Stream2_IRQn
#define RX_DMA_CHANNEL      4u            /* USART1_RX = DMA2 Ch4      */
/* stream 2 lives in the "low" half: status/clear regs are LISR/LIFCR */
#define RX_DMA_LISR         DMA2->LISR
#define RX_DMA_LIFCR        DMA2->LIFCR
#define RX_DMA_FLAGS        (DMA_LISR_FEIF2 | DMA_LISR_DMEIF2 | DMA_LISR_TEIF2 | \
                             DMA_LISR_HTIF2 | DMA_LISR_TCIF2)
#define RX_DMA_FLAG_CLR     (DMA_LIFCR_CFEIF2 | DMA_LIFCR_CDMEIF2 | DMA_LIFCR_CTEIF2 | \
                             DMA_LIFCR_CHTIF2 | DMA_LIFCR_CTCIF2)

#define RX_IRQ_PRIO         6u            /* DMA and UART RX share this */
```

Buffer:
```c
#define RX_BUF_SIZE 256u
#define RX_BUF_MASK (RX_BUF_SIZE - 1u)
#define RX_CAP      (RX_BUF_SIZE - 1u)   /* usable capacity: 255 */

static uint8_t s_buf[RX_BUF_SIZE] __attribute__((aligned(4)));
```
Note: "must live in SRAM reachable by DMA2 (not CCM 0x1000_0000)".

Consumer state:
```c
static uint32_t s_rd;         /* bytes consumed (monotonic) - consumer only */
static uint16_t s_ndtr_seen;  /* last NDTR sample               - consumer only */
static uint32_t s_produced;   /* bytes DMA'd, tracked by consumer            */
static volatile uint32_t s_dropped;
static volatile uint32_t s_events;   /* ISR -> consumer wakeup token */
static volatile uint32_t s_errors;
```

Hmm, `s_produced` and `s_ndtr_seen` are consumer-only → don't need volatile, but marking them volatile prevents the compiler from caching them across calls in a way that... actually they're static and only touched in one place, so it doesn't matter. I'll mark s_produced/s_ndtr_seen as plain (with comment) — hmm, but if the consumer function is inlined into a loop, the compiler could keep them in registers across iterations, which is fine since only that context writes them. But if the same code runs from two contexts (interrupt + main), that'd break — but the contract forbids it. I'll not mark them volatile but add `__attribute__((unused))`? No. Keep simple: mark them volatile anyway for safety/debuggability? Marking volatile forces a reload each call, which is harmless. I'll mark s_produced volatile? Hmm, it's cleaner to say "consumer-private, no volatile needed". I'll leave them non-volatile and explain why in comments — that's a nice teaching point. Actually, one risk: if `uart_rx_available()` and `uart_rx_read()` are called from different contexts by mistake... documented.

Hmm, actually there IS a subtle compiler issue: `s_rd` is only written in read(). If read() is called in a tight loop, the compiler keeps s_rd in a register — fine. OK.

Now `rx_sync()`:

```c
static inline uint32_t rx_sync(void)
{
    uint32_t n;
    uint16_t ndtr = (uint16_t)RX_DMA->NDTR;   /* single 16-bit load: atomic */

    /* NDTR counts down and reloads at 256 in circular mode, so the
       modular difference is the exact number of bytes DMA'd since the
       previous call -- no wrap detection needed. */
    s_produced += (uint32_t)(uint16_t)(s_ndtr_seen - ndtr);
    s_ndtr_seen = ndtr;

    n = s_produced - s_rd;          /* bytes in the ring right now */

    if (n > RX_CAP) {               /* consumer fell a whole buffer behind */
        s_dropped += n - RX_CAP;
        s_rd = s_produced - RX_CAP; /* keep the newest RX_CAP bytes */
        n = RX_CAP;
    }
    return n;
}
```

API:
```c
size_t uart_rx_available(void) { return (size_t)rx_sync(); }

size_t uart_rx_read(uint8_t *dst, size_t max)
{
    uint32_t n = rx_sync();
    uint32_t head, chunk;

    if (n == 0u || max == 0u) return 0u;
    if (n > (uint32_t)max) n = (uint32_t)max;

    head  = s_rd & RX_BUF_MASK;      /* read index inside the DMA buffer */
    chunk = RX_BUF_SIZE - head;      /* bytes from head to the end       */
    if (chunk > n) chunk = n;

    memcpy(dst, &s_buf[head], chunk);
    if (n > chunk)                  /* wrapped: take the rest from [0) */
        memcpy((uint8_t *)dst + chunk, s_buf, n - chunk);

    s_rd += n;                      /* one 32-bit store, consumer only */
    return (size_t)n;
}
```

Note: `(uint8_t*)dst + chunk` — if dst is uint8_t*, `dst + chunk` is fine. Remove the cast.

Init:

```c
void uart_rx_init(uint32_t baud)
{
    GPIO/UART/DMA setup...
}
```

Let me write it:

```c
void uart_rx_init(uint32_t baud)
{
    /* ---- 1. clocks ---- */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    RX_UART_APB_EN();

    /* ---- 2. PA10 = USART1_RX, AF7 ---- */
    GPIOA->MODER  = (GPIOA->MODER  & ~(3u << (2u*RX_RX_PIN))) | (3u << (2u*RX_RX_PIN));
    GPIOA->AFR[1] = (GPIOA->AFR[1] & ~(0xFu << (4u*(RX_RX_PIN - 8u))))
                  | (7u << (4u*(RX_RX_PIN - 8u)));
    GPIOA->PUPDR  = (GPIOA->PUPDR  & ~(3u << (2u*RX_RX_PIN))) | (1u << (2u*RX_RX_PIN)); /* pull-up */
```
with `#define RX_RX_PIN 10u`.

```c
    /* ---- 3. UART: 8N1, RX enabled, IDLE interrupt ---- */
    RX_UART->CR1 = 0;                     /* disable while configuring */
    RX_UART->CR2 = 0;                     /* 1 stop bit, no clock out  */
    RX_UART->CR3 = 0;                     /* no flow control, no DMAT? */
    RX_UART->BRR = (RX_UART_CLK_HZ + baud/2u) / baud;
    RX_UART->CR1 = USART_CR1_RE | USART_CR1_IDLEIE;   /* UE set later */
```
Hmm, order: set RE and IDLEIE, then UE. Or set UE with RE. Standard: `CR1 = USART_CR1_UE | USART_CR1_RE | USART_CR1_IDLEIE;` but enable UE first then RE. I'll do:
```c
    RX_UART->ICR = 0xFFFFFFFFu;              /* clear all flags */
    RX_UART->SR  = 0;                        /* (ICR is the real mechanism on F4) */
    RX_UART->CR1 = USART_CR1_UE | USART_CR1_RE | USART_CR1_IDLEIE;
```
Note: writing 0xFFFFFFFF to ICR — all bits are w1c, so writing all 1s clears everything. Fine (some reserved bits ignore writes). I'll write the specific flags to be safe: `RX_UART->ICR = USART_ICR_ORECF | USART_ICR_FE? ...`. I'll use a mask constant `RX_UART_FLAGS_CLR`.

Important: "On STM32F4 the IDLE flag can also be cleared by a SR-then-DR read, but you must NOT read DR here — the DMA owns it. Use ICR."

```c
    /* ---- 4. DMA stream ---- */
    RX_DMA->CR = 0;                       /* stream must be disabled to configure */
    while (RX_DMA->CR & DMA_SxCR_EN) { } /* wait for EN to clear */
    RX_DMA->IFC = RX_DMA_FLAG_CLR;       /* clear stale flags */
    RX_DMA->PAR  = (uint32_t)&RX_UART->DR;
    RX_DMA->M0AR = (uint32_t)s_buf;
    RX_DMA->NDTR = RX_BUF_SIZE;
    RX_DMA->CR   = DMA_SxCR_MINC          /* memory address increments   */
                 | DMA_SxCR_CIRC          /* wrap forever                */
                 | DMA_SxCR_DBM           /* direct mode: no FIFO        */
                 | DMA_SxCR_HTIE | DMA_SxCR_TCIE | DMA_SxCR_TEIE
                 | (RX_DMA_CHANNEL << 14)/* CT: stream 2 <-> channel 4   */
                 | DMA_SxCR_EN;
```
Hmm, `DMA_SxCR` as a macro name for bit masks — in stm32f4xx.h these are defined as `DMA_SxCR_EN` etc. (literal "SxCR" in the name). Yes, I'm fairly confident the F4 header uses `DMA_SxCR_EN`, `DMA_SxCR_MINC`, etc. Good.

For DBM and CT, I'll add comments. Also `DMA_SxCR_PL` for priority: `(1u << 12)`? I'll skip setting PL and mention it in a comment ("raise PL if you see underruns/overruns under heavy CPU load").

Hmm, about DBM (direct mode): is it beneficial? In direct mode, the DMA doesn't use the FIFO; each request transfers PSIZE bytes. For a byte-wide peripheral, that's exactly right and avoids the FIFO-threshold/packing issues described in AN4031. I'll enable it and comment. But wait — is DBM bit valid on all F4? Yes, "DMA_SxCR_DBM: Direct mode enable" exists on F4. OK.

Hmm, one concern: with DBM=1 and PSIZE=byte, P2M — that's the standard "simple" configuration. ✓

```c
    /* ---- 5. interrupts ---- */
    NVIC_SetPriority(RX_DMA_IRQn,  RX_IRQ_PRIO);
    NVIC_EnableIRQ(RX_DMA_IRQn);
    NVIC_SetPriority(RX_UART_IRQn, RX_IRQ_PRIO);   /* same prio: no nesting */
    NVIC_EnableIRQ(RX_UART_IRQn);

    s_rd = 0; s_produced = 0; s_ndtr_seen = (uint16_t)RX_BUF_SIZE;
    s_dropped = s_errors = s_events = 0;
}
```

Careful: `s_ndtr_seen = RX_BUF_SIZE` (256) as uint16 ✓.

Now the ISRs:

```c
/* Called from ISR context. Must be short and must not call the
   consumer API. Default: does nothing (poll uart_rx_available()). */
__weak void uart_rx_data_cb(void) { }

void DMA2_Stream2_IRQHandler(void)
{
    uint32_t sr = RX_DMA_LISR;

    if (sr & RX_DMA_FLAGS) {
        RX_DMA_LIFCR = sr & RX_DMA_FLAGS;    /* w1c: clear only what fired */
        s_events++;
        uart_rx_data_cb();
    }
}

void USART1_IRQHandler(void)
{
    uint32_t sr = RX_UART->SR;

    if (sr & USART_SR_IDLE) {
        RX_UART->ICR = USART_ICR_IDLECF;
        s_events++;
        uart_rx_data_cb();
    }

    if (sr & (USART_SR_FE | USART_SR_NE | USART_SR_ORE | USART_SR_PE)) {
        RX_UART->ICR = USART_ICR_FECF | USART_ICR_NE? ...;
        s_errors++;
        uart_rx_data_cb();
    }
}
```

Hmm: for ORE handling with DMA — when ORE occurs, the DMA might have missed a byte. Clearing ORE via ICR should resume normal operation. Some references say that after ORE you should also check that RXNE is set and read DR... but with DMA we can't. I'll note: "if ORE is seen repeatedly, the DMA is being starved; consider raising the DMA priority/PL or checking bus contention."

Also note: the USART IRQ on F4 is shared? No, USART1 has its own IRQ. ✓

Now the "explain" sections:

### How the DMA write position is computed
- DMA_SxNDTR holds the number of *remaining* transfers; it decrements on each byte and reloads from the programmed value in circular mode.
- Therefore `wr = BUF_SIZE - NDTR` is the index of the next byte the DMA will write (equivalently, the number of bytes since the buffer start).
- NDTR is a 16-bit register read with a single load → atomic; the DMA updates it on the bus, we never write it.
- We never need to know *when* the DMA wrote; we just ask "where is it now?"

### Wraparound
Two distinct wraps:
1. **Ring wrap in the buffer** (the read pointer crossing the end): handled in `uart_rx_read()` by splitting into up to two `memcpy`s. The read index is derived from a monotonic counter: `idx = s_rd & 255`. Because the buffer size is a power of two, masking replaces `%`.
2. **NDTR wrap** (256→0→reload): handled by taking the *modular 16-bit difference* `(uint16_t)(old - new)`, which is exact for any number of reloads as long as fewer than 65536 bytes pass between samples. This is why I accumulate a monotonic `s_produced` rather than comparing raw positions.
3. **Full vs empty ambiguity**: with a monotonic consumed counter and a monotonic produced counter, `n = produced - consumed` is exact, but we still cap readable data at BUF_SIZE-1 = 255 because when n == 256 the DMA's next write lands exactly on the oldest unread byte (race). And if n > 255, the consumer has fallen behind and the DMA has overwritten the oldest bytes → count the loss and resync (`consumed = produced - 255`).

### Why it's lock-free
- Single writer per variable: the DMA + ISRs write only hardware registers and `s_events`/`s_errors`; the consumer writes only `s_rd`, `s_produced`, `s_ndtr_seen`, `s_dropped`.
- The consumer never reads anything the ISR writes except NDTR (a hardware register, 16-bit atomic read).
- All shared scalars are naturally aligned 32-bit → single-copy atomic on Cortex-M4.
- No critical sections, no `__disable_irq()`, no data-dependent loops.
- The ISR can fire in the middle of `uart_rx_read()`; the worst case is that the DMA advances, which only *adds* data ahead of our read pointer — it can never move the bytes we're copying.
- Contract: `uart_rx_available()` and `uart_rx_read()` must be called from the same context (one consumer). If you call them from an ISR and the main loop, you need a lock.

Also mention:
- `s_events` RMW between two ISRs: prevented by giving both IRQs the same priority (Cortex-M doesn't nest same-priority interrupts). If you must use different priorities, either protect `s_events++` or make the callback per-source.

Hmm, actually, is that fully true? On Cortex-M, interrupts of the same priority cannot preempt each other. ✓ (Unless the higher-priority one is already running... no, equal priority = no preemption.) But note: a *higher* priority interrupt (e.g., SysTick at priority 0) could preempt and if it also touched s_events... it doesn't. Fine.

- Cache: F4 has no D-cache. On F7/H7 you'd need to invalidate or place the buffer in a non-cacheable MPU region.
- CCM RAM (0x1000_0000) is not accessible by DMA → keep the buffer in SRAM.
- Alignment.
- The IDLE interrupt is what makes "variable length frames" work: without it, a 5-byte burst would sit unread until the DMA hits a half/quarter boundary.
- If you want the consumer to sleep: `osSemaphoreWait`/` eventflag` in the callback; or poll `s_events` for changes.
- Restarting after a serious error: `uart_rx_restart()` that disables the stream, resets NDTR, clears flags, re-enables.

Let me also add a small `uart_rx_flush()` and `uart_rx_dropped()`.

Also worth mentioning: TX side / half-duplex not covered.

Let me also double check `uart_rx_read` when `max > n`: we clamp. ✓

One more consideration: should `uart_rx_available()` return the count *after* the overflow resync? Yes.

Let me also think about whether `rx_sync()` could return a value > the actual bytes in the buffer due to the "delta > 65535" issue — yes, in the pathological case. I'll note it and suggest: if your consumer can stall for a long time, call `uart_rx_available()` from a 1 ms timer or clamp. Actually, a simple guard: if `delta > RX_BUF_SIZE` we know the consumer missed a lot... but delta is legitimate up to 65535. Hmm, we could clamp: if delta > 65535 - something... Can't distinguish. I'll just document.

Hmm, actually here's a cleaner alternative for the pathological case: we could bound `s_produced` growth by noting that the DMA can't have produced more than ... no, it can (it's a free-running producer). OK, document.

Now let me reconsider one thing: is it better to update `s_produced` in the ISR instead (so it's always fresh) and have available() just read it? The downside was staleness between interrupts and the RMW/priority issue. My design updates it in the consumer, which makes available() *live*. I think consumer-side is better and I'll explain why. 

But hmm, there's one downside: if the consumer calls available() once and then does something slow, produced is stale — but that's inherent.

Another subtle point: `s_ndtr_seen` is consumer-private, so if the consumer is preempted between reading NDTR and updating s_ndtr_seen by an ISR — no problem, the ISR doesn't touch those.

Great, the design is clean. Let me also mention the alternative "pure index" variant briefly:

```c
/* Minimal variant: no drop accounting */
size_t uart_rx_available(void) {
    uint32_t wr = RX_BUF_SIZE - (uint32_t)(uint16_t)RX_DMA->NDTR;
    return (size_t)((wr - (s_rd & RX_BUF_MASK)) & RX_BUF_MASK);
}
```
with the caveat that a full buffer is indistinguishable from empty and overruns are silent.

I should present this as a sidebar.

Now let me write the final answer with good structure:

1. Architecture overview / data flow diagram (ASCII).
2. The code (one file, with sections).
3. Explanation: DMA write position, wraparound, lock-freedom.
4. Notes/gotchas.
5. Example usage.

Length: This is a substantial technical answer; I'll use headers, code blocks, and concise prose. Avoid over-long. Maybe ~1200-1800 words plus code. Let me write it.

Let me finalize the code, making sure it's coherent.

```c
/* =====================================================================
 *  uart_rx.c — STM32F4 UART receive: circular DMA + IDLE, zero-copy
 *              SPSC byte ring, no HAL.
 *
 *  Example target: STM32F407VGT6, USART1 on PA9/PA10,
 *                  DMA2 Stream 2, Channel 4.
 * ===================================================================== */
#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include "stm32f4xx.h"      /* CMSIS device header (registers, NVIC) */
```

Then config, state, functions.

I need `RX_RX_PIN` and GPIO defines. Let me write the GPIO part generically with a pin number macro.

Also, I should double-check: `USART_CR1_RE`, `USART_CR1_IDLEIE`, `USART_CR1_UE`, `USART_SR_IDLE`, `USART_SR_ORE`, `USART_SR_FE`, `USART_SR_NE`, `USART_SR_PE` — these names are standard in stm32f4xx.h ✓. ICR names: `USART_ICR_IDLECF`? Hmm. I'm going to define my own mask to be safe:

```c
/* USART flag-clear (ICR) bits — write-1-to-clear.
   Names from stm32f4xx.h; on some headers they are spelled FECF/NECF. */
#define RX_UART_FLAG_CLR  (USART_ICR_PECF | USART_ICR_FECF | USART_ICR_NE? ...
```
Hmm, I'll write:
```c
#define RX_UART_ERR_FLAGS (USART_SR_PE | USART_SR_FE | USART_SR_NE | USART_SR_ORE)
#define RX_UART_ERR_CLR   (USART_ICR_PECF | USART_ICR_FECF | USART_ICR_NECF | USART_ICR_ORECF)
```
and add a comment "check your CMSIS header for the exact ICR mnemonics". Also `USART_ICR_IDLECF`. I'm fairly confident about IDLECF and ORECF. FE/NE: I think it's `USART_ICR_FECF` and `USART_ICR_NE...`? Hmm, STM32F4 USART_ICR bits per RM0090: bit0 PECF, bit1 FE? Let me think: RM0090 USART ICR: "PECF, FE? , NECF, ORECF, IDLECF, ... " Hmm, I've also seen "FECF". ST usually abbreviates "frame error" as FE → clear flag "FEcf"? Hmm, but I have a memory of `USART_FLAG_FE` and `USART_ICR_FECF`? Hmm... Hmm, in stm32f4xx.h I'm fairly sure there's:
```c
#define USART_IT_PE  USART_CR1_PEIE
#define USART_ISR_PE ...
```
(the F4 header uses ISR not SR in newer versions! e.g., `USART_ISR_PE`, `USART_ISR_IDLE`, `USART_ISR_ORE`). Hmm! Indeed, newer STM32F4 CMSIS headers (from the F4 HAL v1.x) renamed `USART_SR` to `USART_ISR` and bits to `USART_ISR_IDLE`, `USART_ISR_ORE`, `USART_ISR_FE`, `USART_ISR_NE`, `USART_ISR_PE`, `USART_ISR_RXNE`, `USART_ISR_TC`, `USART_ISR_TXE`. And ICR bits: `USART_ICR_PECF`, `USART_ICR_FECF`, `USART_ICR_NE...`? Hmm, in stm32f4xx.h (F4 HAL), I recall:
```c
#define USART_ICR_PECF       ((uint32_t)0x1)
#define USART_ICR_FECF       ...
```
Hmm. I'll use `USART_ISR_*` and `USART_ICR_*` names and add a note that older headers use SR/`USART_SR_*`. Hmm, that's a lot of caveats. 

Alternative: define local macros at the top that map to whatever the header has, e.g.:
```c
#ifndef USART_ISR_IDLE
#define USART_ISR_SR  USART1->SR
...
```
Too fussy. I'll just use SR/ISR names with a one-line note: "Register/mnemonic names are from the STM32F4 CMSIS header; if your header uses the older `USART_SR_*` spelling, adjust the macros in this block." And put ALL hardware mnemonics used in one clearly-marked config block at the top so adjusting is easy. That's good engineering and honest.

Hmm, but the ISR bodies use them too. That's fine — the config block defines them.

Let me structure the config block:

```c
/* ---------- everything hardware-specific lives here ---------- */
#define RX_UART            USART1
#define RX_UART_CLK        16000000u          /* Hz feeding the USART */
#define RX_UART_RX_PIN     10u               /* PA10 */
#define RX_UART_GPIO       GPIOA
#define RX_UART_GPIO_PORT  RCC_AHB1ENR_GPIOAEN
#define RX_UART_APB_EN     RCC_APB2ENR_USART1EN

#define RX_UART_SR         USART1->SR
#define RX_UART_ICR        USART1->ICR
#define F_IDLE             USART_ISR_IDLE
#define F_PE               USART_ISR_PE
#define F_FE               USART_ISR_FE
#define F_NE               USART_ISR_NE
#define F_ORE              USART_ISR_ORE
#define CLR_IDLE           USART_ICR_IDLECF
#define CLR_ERRS           (USART_ICR_PECF|USART_ICR_FECF|USART_ICR_NECF|USART_ICR_ORECF)
...
```
That's clean: the ISR body uses F_IDLE etc. Good, and it isolates naming risk to one block. I like it.

Similarly for DMA:
```c
#define RX_DMA_LISR        DMA2->LISR
#define RX_DMA_LIFCR       DMA2->LIFCR
#define RX_DMA_FLAGS       (DMA_LISR_FEIF2|DMA_LISR_DMEIF2|DMA_LISR_TEIF2|DMA_LISR_HTIF2|DMA_LISR_TCIF2)
```
and clearing: `RX_DMA_LIFCR = RX_DMA_FLAGS;` — is that valid? The LIFCR bits are the "clear" counterparts; writing the same bit pattern as the ISR flags works because the C-bits have the same positions as the ISR bits? Typically yes: LIFCR_CTCIF2 is at the same bit position as LISR_TCIF2. In ST's HAL, `CLEAR_BIT(hdma->Instance->IFCR, itflag1)` uses the same mask. So writing `RX_DMA_LIFCR = RX_DMA_FLAGS` clears exactly the flags that are set (and is harmless for others since they're w1c at those positions). Hmm, but if the positions differ between LISR and LIFCR... they don't; the clear register mirrors the status register. ✓ I'll write `RX_DMA_LIFCR = RX_DMA_FLAGS;` with a comment.

Wait, careful: if the flag bits in LIFCR are at the same positions, then writing the mask clears those flags. But if LISR has bits at positions that in LIFCR mean something else... The STM32 DMA LIFCR is defined with CFEIF0..CFTIF7 etc. mirroring LISR positions. I'm fairly confident. I'll note "clear register mirrors the status register bit positions".

Hmm, but actually I realize there might be an issue: I recall the F4 DMA has `DMA_LIFCR` with bits like `DMA_LIFCR_CTCIF0` and the corresponding status `DMA_LISR_TCIF0`. Yes, mirrored. Good.

Let me write the final code now, and keep comments tight.

One more thing: the `__weak` callback. And maybe provide `uart_rx_attach_cb(void (*cb)(void))`. I'll use a weak default + optional assignment. Simpler: weak function.

Also provide `uart_rx_stop()` / `uart_rx_start()`? I'll include `uart_rx_reset()` maybe. Keep it focused; I'll add a short `uart_rx_flush()` and `uart_rx_dropped()`.

Let me write out the answer.

Structure:
- Brief intro of the design (5 bullet points / data flow).
- Code (uart_rx.c).
- "How the write position is computed" section.
- "Wraparound" section (3 kinds).
- "Why it's lock-free" section.
- Gotchas / porting notes.
- Usage example.

I'll keep prose crisp. Use markdown headers and code fences.

Let me write the code fully and carefully now.

```c
/*============================== uart_rx.h ==============================*/
#ifndef UART_RX_H
#define UART_RX_H
#include <stdint.h>
#include <stddef.h>

void     uart_rx_init(uint32_t baud);
size_t   uart_rx_available(void);          /* consumer context only */
size_t   uart_rx_read(uint8_t *dst, size_t max);
uint32_t uart_rx_dropped(void);
void     uart_rx_flush(void);

/* Optional, called from ISR context; keep it trivial. */
void uart_rx_event_cb(void);              /* __weak default in .c */
#endif
```

Now the .c. Let me write it in full.

```c
#include "uart_rx.h"
#include <string.h>
#include "stm32f4xx.h"

/*==================== 1. hardware selection (edit me) ==================*/
#define RX_UART             USART1
#define RX_UART_CLK_HZ      16000000u        /* clock seen by the USART */
#define RX_BAUD_DEFAULT     115200u

#define RX_GPIO             GPIOA
#define RX_GPIO_PIN         10u              /* PA10 = USART1_RX */
#define RX_GPIO_AF           7u
#define RX_GPIO_CLK_EN      RCC_AHB1ENR_GPIOAEN
#define RX_UART_CLK_EN      RCC_APB2ENR_USART1EN

#define RX_DMA              DMA2_Stream2
#define RX_DMA_IRQn         DMA2_Stream2_IRQn
#define RX_DMA_CH           4u               /* USART1_RX -> DMA2 channel 4 */
#define RX_DMA_LISR         DMA2->LISR       /* streams 0..3 */
#define RX_DMA_LIFCR        DMA2->LIFCR
#define RX_DMA_FLAGS        (DMA_LISR_FEIF2  | DMA_LISR_DMEIF2 | \
                             DMA_LISR_TEIF2  | DMA_LISR_HTIF2  | DMA_LISR_TCIF2)

#define RX_UART_IRQn        USART1_IRQn

#define RX_IRQ_PRIO         5u   /* DMA and UART RX MUST share a priority */

/* USART flag mnemonics (CMSIS). Older headers: USART_SR_* / ->SR */
#define U_SR        RX_UART->SR
#define U_ICR       RX_UART->ICR
#define U_F_IDLE    USART_ISR_IDLE
#define U_F_ERRS    (USART_ISR_PE | USART_ISR_FE | USART_ISR_NE | USART_ISR_ORE)
#define U_C_IDLE    USART_ICR_IDLECF
#define U_C_ERRS    (USART_ICR_PECF | USART_ICR_FECF | USART_ICR_NECF | USART_ICR_ORECF)
```

Then buffer & state, then functions.

I think that's good. Let me finalize and write the answer. I'll be careful to note assumptions.

One more check on `uart_rx_read` and the `max` type: size_t. `if (n > max) n = max;` — n is uint32_t, max is size_t (32-bit on M4). Fine.

Also: should `uart_rx_read` be interrupt-safe if called with max > available? It clamps. ✓

Let me write the "example usage" with a frame parser sketch.

Also mention DMA FIFO/direct mode and the AN4031 note briefly.

Also: mention that if you need the *exact* number of bytes for a frame, IDLE gives you "the frame just ended"; you can record `s_produced`-equivalent... but since available() is live, you can just read.

Let me write the final answer now. I'll aim for clear, well-organized, complete but not bloated.

Regarding the explanation of "how you compute the DMA write position": emphasize `pos = BUF_SIZE - NDTR`, why NDTR counts down, circular reload, and that it's a live hardware query (no shadow copy needed, no race).

I'll also add the note: "Don't try to infer the position from which interrupt fired — HT means 'at least 128 bytes since the last reload', TC means 'just reloaded', but only NDTR tells you exactly where the pointer is."

Also mention `__DSB()`/barrier if the DMA writes could still be in flight (mostly a non-issue on F4 since NDTR is decremented after the bus write completes; on F7/H7 add `SCB_CleanInvalidateDCache_by_Addr` or use a non-cacheable region).

Alright, writing the answer.

Actually one more consideration on capacity: I said cap at 255. But `rx_sync` computes `n = s_produced - s_rd` and caps at RX_CAP=255. When n is exactly 256, we drop 1. Let me re-examine whether to use `if (n > RX_CAP)` → `n >= 256` → drop `n - 255`. For n=256: drop 1, resync rd = produced - 255. So we lose 1 byte in the "exactly full" case even though nothing was actually overwritten. Hmm. Alternatively: `if (n >= RX_BUF_SIZE) { drop = n - RX_BUF_SIZE + 1? }`. Let me think about what's *actually* lost:
- n = 256: no bytes lost yet, but the next byte will clobber the oldest. If the consumer reads 255 now, then n = 1, and the next incoming byte makes n = 2 → fine, nothing lost. So for n == 256 we should NOT drop; just cap the readable at 255.
- n = 257: the DMA has written 257 bytes past rd. The buffer holds the newest 256. Bytes lost = 257 - 256 = 1. And additionally, the newest 256 include the byte at the clobber position... Let's carefully compute: rd = R, produced = R + 257. DMA next write at index (R+257) mod 256 = (R+1) mod 256. Unread region conceptually [R, R+257). Valid data = [produced-256, produced) = [R+1, R+257) = 256 bytes. Lost = [R, R+1) = 1 byte. But also, the next DMA write goes to (R+1) mod 256 which is *within* the valid region [R+1, R+257) — specifically it's the oldest valid byte. So it's about to be clobbered. So if we read only 255 bytes ([R+1, R+256)), we lose... the byte at R+256 is not read and will be clobbered later? It's the newest byte; it won't be clobbered until 256 more bytes arrive. So after reading 255, rd = R+256, n = 1. Fine, nothing further lost.
  So for n = 257: lost = 1, and we can read min(n - lost, 255) = min(256, 255) = 255.
  
General rule: readable = min(n, 255) if n ≤ 256; if n > 256, lost = n - 256 and readable = 255 (after resync rd = produced - 255 → n' = 255).

Hmm, so the drop formula: lost = max(0, n - 256). And cap readable at 255. Let's double check n = 300: lost = 44, resync rd = produced - 256 → n' = 256 → but we cap readable at 255 → we'd report 255 and keep 1 extra. Hmm, inconsistent: if we resync to produced-256, n'=256 and available returns 256 which violates the "≤255" cap... 

Let me simplify by defining:
```c
n = s_produced - s_rd;
if (n > RX_BUF_SIZE) {            /* strictly more than one buffer: real loss */
    s_dropped += n - RX_BUF_SIZE;
    s_rd = s_produced - RX_BUF_SIZE;   /* keep the whole 256-byte window */
    n -= (n - RX_BUF_SIZE);            /* n = 256 */
}
if (n > RX_CAP) n = RX_CAP;       /* never hand out the slot the DMA is
                                     about to overwrite (256 -> 255) */
```
Hmm, but then when n == 256 we return 255 and keep 1 byte pending, which will be resolved on the next call. And when n == 257: dropped = 1, rd = produced-256, n = 256 → returned as 255, 1 pending. Hmm, but is that 1 pending byte valid? rd = produced-256, so index = (produced-256)&255 = produced&255 = wr. So the pending byte is at wr — which is the *next* slot the DMA will write, not yet written! That's wrong — we'd be claiming a byte at the write pointer. Hmm.

Wait: after resync, rd = produced - 256 → rd index = produced mod 256 = wr. And n = produced - rd = 256. The valid region is [rd, rd+256) = the entire buffer, with rd pointing at wr. But the byte at index wr hasn't been written by *this* generation — it holds the byte from 256 bytes ago, which IS the oldest byte of the current window... Hmm, let me recompute. Buffer holds the newest 256 bytes: produced-256 .. produced-1, at indices (produced-256)&255 = produced&255 = wr, through (produced-1)&255 = wr-1. So the window is [wr, wr+256) = the whole buffer, starting at index wr. ✓ So rd = wr is correct and the byte at wr is the oldest of the window (written 256 bytes ago, i.e., it IS valid data, just old). ✓ Good — I confused myself. The DMA's next write will go to index produced mod 256 = wr, clobbering the oldest byte of the window. So reading 255 of the 256 is safe (we read [wr, wr+255) and leave the oldest at wr... hmm, no: reading [rd, rd+255) = [wr, wr+255) reads 255 bytes starting at the oldest. The last one (index wr+254) is the second-newest. The byte at wr+255 = wr-1 is the newest, left unread. Then the DMA writes at wr, clobbering the byte we already read. ✓ Fine.

OK so the scheme works: after resync, n = 256, cap to 255, read 255, then n = 1 (the newest byte), etc. But wait: after reading 255 bytes, rd = wr + 255, and n = produced - rd = 1. The DMA may write at wr soon, clobbering... the byte at wr was already read ✓. Fine.

But there's still the question: is `n = 256` (before capping) ever reported? No, we cap at 255. Good.

Hmm, but now the drop formula: lost = max(0, n - 256). For n = 256: lost = 0 ✓. For n = 257: lost = 1 ✓ (the byte at R is gone). Then resync rd = produced - 256 = R + 1 ✓ (skipping the lost byte). 

So:
```c
n = s_produced - s_rd;
if (n > RX_BUF_SIZE) {
    s_dropped += n - RX_BUF_SIZE;
    s_rd += n - RX_BUF_SIZE;      /* skip the bytes the DMA overwrote */
    n   = RX_BUF_SIZE;
}
if (n > RX_CAP) n = RX_CAP;       /* leave the slot the DMA is about to use */
```
Hmm, `s_rd += n - RX_BUF_SIZE` and then `n = RX_BUF_SIZE`. ✓ Equivalent to s_rd = s_produced - 256.

Hmm, but hold on: is `n
</thinking>

