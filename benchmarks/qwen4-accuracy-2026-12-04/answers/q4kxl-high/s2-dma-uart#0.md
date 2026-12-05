<thinking>
The user wants a UART receive driver for STM32F4 using DMA circular mode, IDLE interrupt, half/complete DMA interrupts, lock-free SPSC ring buffer API, and explanation of DMA write position computation and wraparound handling.

Let me think carefully about the design and correctness. This is a classic "double buffer + DMA circular" scheme. Key points:

1. DMA circular buffer of 256 bytes. Two logical halves: [0,128) and [128,256).
2. DMA counter register (DMA_SxPAR / CNDTR) tells remaining bytes. Write position = BUFSIZE - CNDTR.
3. On HT (half transfer) and TC (transfer complete) interrupts we know which half was just filled; we need to copy out the *other* half's newly-completed data. Careful: The standard approach is to track the half that was just completed and copy the complementary half, but there's subtlety: if the consumer hasn't drained yet, we can overwrite. Since it's a lock-free SPSC design with a secondary software ring buffer, we copy the DMA half into an SPSC ring buffer of, say, 256 or 512 bytes so that the consumer can lag.

Actually, the cleanest: use DMA circular buffer as the raw landing area, and then an SPSC ring buffer (power of two size) into which we memcpy the completed halves. Then `uart_rx_read` reads from the SPSC ring. That makes the SPSC lock-free and simple (no wraparound issues in the DMA buffer visible to consumer), and handles consumer lag.

Alternative: expose the DMA buffer directly with head/tail indices. That's also lock-free SPSC (head written by ISR, tail written by main loop). Actually that works too and avoids the extra copy. But then a wrap-around copy is needed, and half-completion tracking gets trickier but still fine. Hmm. The direct approach: consumer reads from tail up to available = (head - tail) & (MASK). Reading across the wrap boundary requires two memcpys, which is fine. But the danger: ISR writes into the DMA buffer region between tail and head... Actually with the DMA writing directly, the DMA can overwrite unconsumed data if the consumer is too slow. The half-buffer scheme gives 128 bytes of buffering granularity; you must ensure the consumer drains at least one half period. With a separate software ring buffer of e.g. 512 bytes, you get more slack. I'll go with the two-stage: DMA halves → SPSC ring buffer. That's the robust, textbook approach. I'll explain the trade-off.

Important correctness details for the IDLE handling:

- IDLE line detection: on IDLE interrupt, read the DMA CNDTR to get how many bytes remain unwritten. Total written since last reset = BUFSIZE - CNDTR. If that's > 0, there's data in the DMA buffer that hasn't been moved to the ring yet. But careful: at that point, half-transfers may have already moved part of it. So we need to track "how many bytes have already been consumed into the ring from the current DMA fill cycle."

Let me design with a clean invariant.

State:
- `dma_buf[256]`
- `rdx`: bytes in DMA buffer not yet moved to ring, measured from the current DMA write position backwards. i.e., "unconsumed tail length".
- Actually simpler formulation: maintain `dma_tail` = index into dma_buf of oldest byte not yet moved to ring. And we know the DMA write position `w = BUFSIZE - CNDTR`. The unconsumed bytes are dma_buf[tail .. w) modulo BUFSIZE. Hmm, but the half-transfer interrupts tell us when halves fill.

Let me define it more concretely with the "count of bytes since start of current DMA pass" approach.

Approach A (classic ST AN4031-ish / common pattern):

Track `prev_half` state? Let me think about the actual common implementation.

Common approach:
```
// number of bytes written into DMA buf since last "drain point"
static uint16_t dma_pos; // write position, mirrors DMA CNDTR
```
On HT: half of the buffer has been filled since the last reset point. On TC: full buffer filled.

The canonical implementation: maintain a variable `rx_tail` in the DMA buffer, plus we handle IDLE by reading CNDTR.

Let me do this instead, which is simple and provably correct:

Invariant: at any time, the bytes in `dma_buf` from index `tail` up to (but not including) the DMA write position `w` (both mod 256) are data that has not yet been copied into the ring buffer. `tail` is only modified by the ISR (single producer for this sub-ring — the ISR is the only writer, and the DMA is the only writer of data). Actually the consumer of this sub-buffer is also the ISR. So tail is ISR-private state. 

Wait but there's a subtlety: the DMA keeps writing ahead of `w`. Data between `w` and `tail` is data already copied. So the region between w and tail (wrapping) must not be overwritten before we copy. Since the DMA can be at most 256 bytes ahead... it wraps around and could overwrite tail region if tail is stale by 256 bytes. We ensure the ISR drains promptly: after each HT/TC we copy the whole completed portion. Actually if we drain at each HT/TC, then tail is at most 128 bytes behind w, so there's no overwrite hazard (as long as the ring buffer has room; if the ring is full we drop the oldest — standard SPSC policy).

Now the tricky part: HT and TC interrupts. When we get an HT interrupt, the DMA has written bytes [start, 128) where start is where the current pass began. Since we drain at HT, the pass start is always 0 or 128. Let's verify: after a TC we set tail = 0 conceptually... hmm, DMA wraps to 0 automatically and CNDTR reloads to 256.

Let me re-derive using CNDTR directly, avoiding tracking pass boundaries:

`w = BUFSIZE - CNDTR` at any moment (mod BUFSIZE). 
Unconsumed length `n = (w - tail) & (BUFSIZE-1)`. But careful: if `n` computed this way is ambiguous when the DMA has wrapped past tail... Since we drain at each HT/TC, tail lags w by at most 128, and `n <= 128` always, so `(w - tail) & 255` is unambiguous.

On HT interrupt: the DMA has just written the byte at index... Half transfer means CNDTR just went from 128 to 127, so w = 128. So the half just filled is [pass_start, 128). tail should be pass_start. We copy dma_buf[tail .. 128) i.e. n = (128 - tail) & 255 bytes, then set tail = 128.

Hmm, but is w exactly 128 at HT time? Not necessarily — the interrupt latency means more bytes may have been written already (UART at high baud, DMA at high speed). At 1 Mbaud, 115200 bps... let's say 115200 baud ≈ 11.5 kB/s ≈ 87 µs per byte. Interrupt latency ~1 µs → ~11 bytes. So w could be 128+11. So we can't assume w == 128. But we do know that at least the half [pass_start, 128) is complete, and w >= 128. Since tail <= pass_start... hmm actually we need to be careful about whether we should copy [tail, 128) or [tail, w).

Actually, copying [tail, w) is safe too: those bytes have definitely been written by the DMA (they're behind the write pointer). And w is computed atomically-ish by reading CNDTR. Reading CNDTR gives a snapshot; bytes [tail, w) have all been written before that snapshot. So copying [tail, w) is safe and drains more. Then set tail = w. That's simplest and correct! Similarly for TC: copy [tail, w) where w = (BUFSIZE - CNDTR) & 255 — after TC, CNDTR may have reloaded and DMA is already writing at the start of the new pass, so w is small (like 3), and tail is around 128 → n = (w - tail) & 255 = (3 - 128) & 255 = 131. That correctly spans the wrap. 

Wait, is that right? Let's check: after TC, the buffer wrapped: bytes 0..2 have been written in the new pass. tail = 128 (we set it at the HT). Unconsumed bytes: [128, 256) plus [0, 3) = 128 + 3 = 131. And (3 - 128) & 255 = 131. ✓. Great, the modular arithmetic works.

And for IDLE: same thing, copy [tail, w) with w = (BUFSIZE - CNDTR) & 255, set tail = w. This handles the "frame ended mid-buffer" case, catching bytes that no HT/TC would have reported.

So the whole driver is: a single helper `drain()` that reads CNDTR, computes w, copies [(tail - w) mod 256] bytes into the SPSC ring, sets tail = w. Called from HT ISR, TC ISR, and IDLE ISR. Beautiful and uniform. 

But wait: there's a hazard with TC. After TC, CNDTR reloads and the DMA immediately continues writing from index 0. Meanwhile, we're reading from index 128..255 — that's fine, no conflict. But the IDLE interrupt could fire concurrently... interrupts don't nest by default (same priority), so IDLE ISR can't preempt TC ISR. But they could be pending simultaneously. That's fine because drain() is idempotent-ish and state (tail) is only touched in ISR context. Actually one subtlety: if IDLE and TC are both pending, we service both; the second drain finds n=0 and does nothing. Fine.

Another subtlety: reading CNDTR — the DMA CNDTR register is only updated at the end of each transfer item. Fine.

Race: `w` is read in ISR context only. Consumer (main loop) never touches DMA state; it only reads the SPSC ring's `head` (written by ISR) and `tail` (written by consumer). 

Now the SPSC ring buffer: power-of-two size, say 512 bytes (must be > 2× max drain per interrupt = 256, to avoid ambiguity). Actually requirement: the ring must be able to hold at least 256 + 1 bytes so that (head - tail) is unambiguous and a full drain always fits. Use 512. Ring size = 512, mask = 511, capacity = 511 usable... Let's be careful.

SPSC ring with power-of-two size N:
- `head`: total bytes written (monotonic counter) or index. Let's use indices with the "one slot wasted" convention? That limits capacity to N-1. Alternatively use monotonic counters (uint32_t) which never wrap in practice and allows full N usage. Monotonic counters are cleaner: 

```
static volatile uint32_t rx_head;  // written by ISR (producer)
static uint32_t rx_tail;           // written by consumer only
```
available = rx_head - rx_tail (unsigned arithmetic handles wrap).
read: copy from buf[rx_tail & MASK], two-part if crossing wrap, then rx_tail += n.

Memory ordering: on Cortex-M4 (single core, no cache concerns for SRAM, and DMA coherence...). Important: volatile + the fact that Cortex-M4 is single-issue in-order for normal memory, plus we should use `__DMB()` / DSB after updating head to ensure the data writes are visible before the index. Actually on Cortex-M, stores to SRAM are ordered w.r.t. each other in program order for the same master? Not guaranteed in general (ARM doesn't guarantee ordering of Normal memory accesses without barriers), so insert `__DMB()` before publishing head. Good practice. Also the consumer should read head before copying data — use `__DMB()` after reading head too, or at least a compiler barrier. I'll mention this.

Also: DMA writes to SRAM. The DMA (DMA2D? no, plain DMA) writes via the bus matrix; on Cortex-M4 with no D-cache, once the DMA has written the byte, it's in SRAM and visible. But the HT/TC/IDLE interrupts guarantee the data is written. There's a known subtlety: for the IDLE case, the last bytes are in the UART's shift register/DR and not yet in DMA. We must wait for DMA to finish the in-flight transfer before reading CNDTR — actually CNDTR reflects completed items, so bytes "in flight" (in DR) aren't counted, which is fine because they're incomplete anyway. But there could be a byte that's been moved from DR to... hmm. On IDLE, the UART finishes the current byte, sets IDLE. Any byte already accepted into DR by the UART (RXNE) will be DMA'd. If a DMA request is pending, CNDTR hasn't decremented yet. So we may miss the last 1 byte if we drain immediately on IDLE. Standard mitigation: on IDLE, drain, then check again — or just rely on the fact that the byte will be counted in the next drain (next interrupt or next read). Hmm, that's a real concern for latency but not for correctness of data (data will be picked up later). But if no further interrupt occurs and the consumer calls uart_rx_read() which doesn't drain... Then data sits in the DMA buffer until the next event. 

Solution: `uart_rx_available()` and `uart_rx_read()` — should they drain? They're called from the consumer (main loop), not ISR. Reading CNDTR from the consumer while the ISR might also be draining creates a race on `tail`. Options:
(a) Only drain in ISRs, and additionally schedule/pending a re-drain: on IDLE, after draining, if there might be pending data... 
(b) Have the consumer call a drain that is protected: e.g., disable the UART IRQs briefly (critical section) around the drain in the consumer. That's simple and safe: `__disable_irq(); drain(); __enable_irq();` — but that adds latency to interrupts. It's a short critical section though. Actually simpler and common: in `uart_rx_read()`, first mask the DMA/UART ITs, drain, unmask. Hmm.

Cleaner approach: make the "producer" side fully ISR-driven, and handle the tail-of-frame byte by having the IDLE ISR do: drain, then re-read CNDTR after a tiny delay? No.

Alternative clean approach: The IDLE ISR drains, and additionally we ensure that any byte still in flight will generate a subsequent event. If a byte is in DR pending DMA, when it completes, CNDTR decrements; if that lands exactly on the half boundary → HT interrupt fires → drain. Otherwise no interrupt. So a single byte could linger. To handle: in `uart_rx_available()`, we could check if there's a pending DMA/IDLE flag... complex.

Pragmatic and safe: have the consumer functions perform the drain inside a critical section (PRIMASK). Since the drain is at most 256 bytes memcpy, ~ tens of cycles to a few hundred ns at 168 MHz... 256 bytes memcpy at 32-bit words = 64 iterations, maybe 300-600 cycles ≈ 3 µs at 168MHz. That's a 3 µs interrupt-disable window — acceptable but not great; and it could break a strict IDLE latency requirement? 3 µs at 115200 baud is < 1 byte time, so no overrun risk. Fine. But better: only drain in the consumer if there's evidence of pending data. Let me simplify: 

Design decision: make drain() callable from both contexts, and protect the consumer-side call with PRIMASK. Explain the trade-off. Alternatively — and this is nicer — note that the consumer-side drain is unnecessary if we make the IDLE ISR the *only* place and additionally enable the DMA "direct mode"/... no.

Hmm, actually here's a cleaner trick: instead of masking, use a "drain requested" flag + the ISR. But the consumer needs the data now.

I think the cleanest is: consumer calls `uart_rx_poll()` internally which does:
```
uint32_t prim = __get_PRIMASK();
__disable_irq();
rx_drain_locked();   // ISR-shared helper
if (!prim) __enable_irq();
```
And document: this closes the "byte still in the DMA FIFO" window and the "IDLE + HT race" window.

Hmm, but there's another consideration: is it even safe for the consumer to run drain()? tail is then written by both ISR and consumer. With PRIMASK protection, yes — it's mutually exclusive. OK. But then it's not purely "lock-free SPSC" in the strict sense... The public API `uart_rx_read` is still lock-free w.r.t. the ring buffer; the drain is a serialized critical section. That's fine and I'll be explicit about it. Actually, I could avoid the critical section entirely by noting: DMA CNDTR is read-only from the consumer's perspective and `tail` updates are... no, race. Keep PRIMASK.

Hmm, wait. Let me reconsider — maybe simpler and more elegant: **don't use a second ring buffer at all**. Expose the DMA buffer directly as the SPSC ring. Producer = ISR (moves nothing! just updates indices), consumer = main loop. Then:
- `head` = DMA write position (computed from CNDTR, but the consumer shouldn't read CNDTR... well it can, it's read-only, but the ISR needs consistency).
- Actually with a pure zero-copy design: ISR publishes `head = w` on each HT/TC/IDLE; consumer computes available = (head - tail) & 255 and copies out. No memcpy in the ISR at all — the ISR just reads CNDTR and stores head. Super cheap. And the "ring buffer" is the DMA buffer itself. Wraparound handled by two-segment memcpy. Downside: only 256 bytes of buffering, and if the consumer stalls for a full buffer period, data is lost (overwritten). Also the consumer reading CNDTR isn't needed. This is elegant. But 256 bytes at 115200 = 22 ms of buffering — plenty usually. And the requirement says "Uses DMA in circular mode into a 256-byte buffer" — that suggests the 256-byte buffer IS the ring. Hmm! That reading suggests the zero-copy design is what's wanted: "Uses DMA in circular mode into a 256-byte buffer" + "Exposes ... uart_rx_available/read". 

I think the two-stage design is more robust and I can mention the zero-copy variant. But maybe I should go with the two-stage because it handles consumer lag and is a genuine SPSC lock-free queue, and the DMA 256-byte buffer is the DMA landing area. Actually, let me do the two-stage but size the SW ring at 512 and explain why (> 2× DMA buffer so head/tail arithmetic is unambiguous and a full drain always fits).

Hmm, but honestly, the two-stage might be seen as over-engineering. Let me present the two-stage as the main answer since it's the robust one, and add a short section on the zero-copy alternative. I'll keep it focused though. The user asked for specific things; I should deliver a complete, correct driver plus the explanation. Let me not bloat it too much.

Let me now also handle:
- Clock/enable: RCC for GPIOA, USART2, DMA1. Assume USART2 TX=PA2, RX=PA3, DMA2 Stream2 Channel4 (USART2_RX). Note: for USART2_RX on STM32F4, it's DMA2 Stream2 Channel4 or DMA2 Stream5 Channel4. I'll use DMA2 Stream 2 Channel 4.
- NVIC: DMA2_Stream2_IRQn for HT/TC, USART2_IRQn for IDLE.
- UART config: 8N1, enable DMAR (DMA request), enable IDLE IE, enable UE, RE.
- Important: set DMAR *before* enabling RE, or enable DMA request then UART enable. Standard: configure DMA, then set CR3 DMAR|IDLEIE, CR1 RE|TE, then UCSR1 PE... Also must clear TC in ICR? For IDLE: read SR then DR? The IDLE flag is cleared by reading SR followed by reading DR — but DR is being read by DMA! So clearing IDLE: `volatile uint32_t tmp = USARTx->SR; tmp = USARTx->DR;` — reading DR from CPU would steal a byte from the DMA! 

This is a critical detail. How to clear IDLE without stealing data? Options:
1. Don't clear IDLE explicitly — the IDLE flag is cleared by the SR-read + DR-read sequence, which we can't do safely. However, in practice, the standard trick: on STM32F4, IDLE is cleared by reading SR then DR. If we don't clear it, the IDLE interrupt will keep firing (since the flag stays set) → interrupt storm.

Hmm. Actually wait. Let's check RM0090: "IDLE: IDLE line detected. This bit is set by hardware when the UART receiver has detected an idle line... It is cleared by software sequence: a read operation to USART_SR (USART_ICR) bit followed by a read operation to USART_DR (USART_ICR). ... Writing the ICF bit in USART_ICR clears the IDLE flag." 

Oh wait — the STM32F4 has USART_ICR? Hmm. Actually, no. Let me think. STM32F1/F2/F4 USART_ICR? The F4 USART does NOT have ICR I believe... Let me recall: STM32F0/F3/F7/L4/H7 have USART_ICR with IDLECF? Hmm.

For STM32F4 (RM0090), USART registers: CR1, CR2, CR3, GTPR, RTOR, RQR, ISR, RDR, TDR. No ICR. So IDLE clearing requires SR read + DR read. Hmm, but many people note that on F4, you cannot clear IDLE without reading DR.

Hmm, actually let me reconsider. I recall that for STM32F4 HAL, the IDLE handling in HAL_UART_IRQ... In HAL, `HAL_UART_IRQHandler` → for IDLE it does `__HAL_UART_CLEAR_IDLEFLAG(huart)` which is `__HAL_UART_CLEAR_PEFLAG` = `(huart->Instance->ICR | ...)`? No — HAL defines:
```
#define __HAL_UART_CLEAR_PEFLAG(__HANDLE__)  ...
```
Hmm, in STM32F4 HAL (stm32f4xx_hal_uart.h):
```
#define __HAL_UART_CLEAR_OREFLAG(__HANDLE__) ...
```
I recall in older F1/F2 HAL there was `__HAL_UART_CLEAR_IDLEFLAG(__HANDLE__) ((__HANDLE__)->Instance->SR |= ...)`. 

Hmm, let me think about the actual silicon. I'm fairly confident STM32F4's USART has no ICR register. And the IDLE flag clear sequence is "read SR then read DR". 

BUT: there's an important practical point. Reading DR when DMA is enabled: does the DMA lose the byte? The DMA request is generated when RXNE=1. If the CPU reads DR before the DMA services it, the byte is lost. With DMA at higher priority/faster, this is a race but generally... it's a real risk. 

Common workaround used in practice: after handling IDLE, the IDLE flag will be cleared when... hmm. Actually here's the thing — many real drivers just clear IDLE by reading SR and then DR, accepting that at most... no, that loses data.

Alternative: Disable the IDLE IE, ... no.

Let me reconsider: Actually, I now recall more specifically. Looking at RM0090 section on IDLE: 

"Idle line detected interrupt: ... The IDLE flag is cleared by the following software sequence: read USART_SR register then read USART_DR register."

Hmm, and there's a known erratum/behavior: if DMA is enabled in circular mode, reading DR steals the byte.

Hmm, but wait. Actually there's a subtlety: if RXNE is 0 (no byte pending), reading DR is harmless — it just reads garbage into the CPU and clears RXNE (already 0). The risk is only if RXNE=1 at that instant. On IDLE detection, the last byte has just been received and moved out of the shift register into DR, so RXNE is likely 1 for that byte, but the DMA will grab it within a few cycles. So: read SR, then read DR — but check RXNE first? Race remains.

Better approach: **Don't rely on clearing IDLE via DR read.** Instead:
- Use the IDLE interrupt only as a "flush now" trigger, and clear the flag by... 

Hmm, alternatively: many implementations handle this by noting that the IDLE flag, once set, stays set until the next... no, it stays set.

OK here's a cleaner well-known solution: **On IDLE interrupt, clear IDLE by reading SR and DR only when RXNE==0; otherwise defer.** But if IDLE stays set, we get an interrupt storm — which is actually *fine/harmless* if we handle it idempotently? No, an interrupt storm would kill the CPU.

Another approach: **Disable IDLEIE at entry, service, re-enable after checking**: still storm.

Hmm, let me reconsider. Let me look at this from a different angle: what do real-world STM32F4 DMA+IDLE drivers do? 

I recall the widely-cited approach (e.g., from "STM32 UART DMA idle line" articles, and ARM mbed / ChibiOS): In ChibiOS STM32 UART driver... In mbed's `Serial` with DMA, they use `Usart::rxIrqHandler`? 

Actually! I remember now: many people observe on STM32F4 that reading SR then DR *is* required, and that when DMA is enabled the byte in DR is *already* the one that triggered the DMA request; the DMA has high priority and services it. Hmm.

Alternatively: I recall that on STM32F4, the IDLE flag is actually cleared automatically by hardware when a new byte starts being received? Let me think... RM0090: "IDLE: Idle line detected (IDLE) ... This bit is set by hardware when a Idle line is detected. It is cleared by a software sequence (an read to the USART_SR register followed by a read to the USART_DR register)." 

Hmm OK. But hold on — I have a memory that on some STM32 families the IDLE flag IS cleared automatically. Let me think about STM32F0/L4: L4 has USART_ICR? Checking memory of stm32l4xx.h: registers USART_ICR exists? I believe STM32F7/H7/L4/G0 do have `USART_ICR` with bits: WCF, RCF, TCFC, TEFC, FEFE, NEFE, OREF, IDLECF. Yes! I'm fairly confident STM32F7 and H7 have USART_ICR including IDLECF. And STM32F4... Hmm. Actually I think STM32F3 also has ICR? 

Let me think about stm32f4xx.h USART_TypeDef:
```c
typedef struct
{
  __IO uint32_t CR1;
  __IO uint32_t CR2;
  __IO uint32_t CR3;
  __IO uint32_t GTPR;
  __IO uint32_t RTOR;
  __IO uint32_t RQR;
  __IO uint32_t ISR;
  __IO uint32_t RDR;
  __IO uint32_t TDR;
} USART_TypeDef;
```
Yes, I'm confident this is right for F4 — no ICR. (The CMSIS F4 header has this.) And USARTx_ICR is defined for F7/H7/L4/G0 etc.

Hmm wait, actually — I now strongly recall that STM32F3 and STM32F0 CMSIS headers have `USART_ICR`. And F4 does not. OK.

So for F4: clear IDLE via `SR read; DR read`.

Given DMA is enabled, the safe way: The concern is stealing a byte. Solution used by careful drivers: **check RXNE; if RXNE is set, wait for DMA to clear it (spin briefly) or just re-enable IDLE and let it fire again**? Hmm.

Actually here's the cleanest safe solution: **Do the SR-read/DR-read only when `RXNE == 0`**, and if RXNE != 0, don't clear now — but then the flag stays set and we'd storm. Unless... we clear it on the *next* IDLE interrupt? No.

Alternative clean solution that avoids the whole problem: **Don't use the UART IDLE interrupt flag clearing at all — instead use the "IDLE + DMA" but clear IDLE by disabling/re-enabling?** No.

Hmm, hold on. Let me reconsider whether reading DR actually loses data when DMA is enabled. The DMA request for USART_RX is raised when RXNE=1. The DMA arbitrates, reads DR (via bus), RXNE clears. If the CPU reads DR at the same time as the DMA... Both are bus masters. If the CPU's read wins the arbitration, the byte goes to the CPU and the DMA sees... Actually the DMA reads DR too; if the CPU read first, RXNE goes to 0, and the DMA's read would return... the DMA request was already latched; the DMA would read DR (garbage/stale) and decrement CNDTR, storing a duplicate/stale byte. So you'd get a corrupted byte, not a lost byte. Hmm, either way it's bad.

Practical resolution used widely: **Only enable the IDLE interrupt when it's safe, i.e., accept the tiny race**, OR **use a different framing: don't clear IDLE, instead mask IDLEIE during the ISR and unmask it after**... doesn't clear the flag.

Hmm, wait. Let me reconsider. There IS a neat trick: the IDLE flag is cleared by "read SR then read DR". But we can *fake* the DR read... no.

Another approach that's actually used and correct: **Use the DMA's "Full rate transfer complete" no... Use DMA in normal mode + double buffer? no.**

OK, alternative approach that sidesteps IDLE clearing entirely: use **DMA in circular mode + a "DMA buffer position change detected by polling CNDTR" timer**? The user explicitly asked for the IDLE interrupt, so I should include it.

Let me just search memory for how ST's own examples do it. ST AN4031 "STM32 microcontroller application considerations using the I/O expander"? no. There's ST application note AN4226? Hmm. There's "Using the STM32F4 DMA in circular mode with IDLE" ... 

I recall the CubeMX-generated code for "USART2 asynchronous communication" uses HAL, and in `HAL_UART_IRQHandler` for IDLE with DMA... HAL's `UART_Receive_IT` IDLE handling calls `HAL_UART_RxCpltCallback`. And HAL clears IDLE via:
```c
/* IDLE flag */
if ((isrflags & USART_ISR_IDLE) != RESET) {
  ...
  /* Check if the Overrun error occurs */
  ...
  SET_BIT(huart->Instance->ICR, USART_ICR_IDLECF);  // F7/H7/G0
}
```
For F4 HAL, in `HAL_UART_IRQHandler`, IDLE isn't handled as a separate interrupt I think; F4 HAL uses `UART_EndRxTransfer` on IDLE via `huart->Instance->ISR & USART_ISR_IDLE`... 

Hmm, I found it: stm32f4xx_hal_uart.h has:
```c
#define __HAL_UART_CLEAR_IDLEFLAG(__HANDLE__)  ...
```
Hmm no. Let me think about stm32f1xx_hal_uart.h which has:
```c
#define UART_CLEAR_IDLEF(__HANDLE__) ((__HANDLE__)->Instance->SR |= ...)
```
no.

OK. Decision: I'll write the IDLE clear as `SR read; DR read` but **guard it**: do the sequence only if `RXNE == 0`, and if `RXNE == 1`, spin a bounded number of cycles waiting for the DMA to take it (it will, within a few cycles), then do the sequence. Since DMA has the byte and will service it quickly, a short bounded spin (e.g., wait until RXNE==0 with a timeout of a few hundred cycles) is practical. Hmm, this is getting complex for an answer.

Simpler, and I think actually the standard practical answer: **read SR then DR unconditionally is what most people do; but a safer ordering is to check RXNE.** Actually you know what — here's a much better idea:

**Since we drain on IDLE anyway, and we can *re-drain* on the next event, we can simply NOT worry about the last byte**: The problem is only clearing the flag.

Hmm, what if we clear IDLE by reading SR and DR *only when RXNE==0*, and when RXNE==1, we **wait for RXNE to clear** — this is guaranteed to happen quickly because DMA is enabled and the DMA request is pending. Bounded spin with timeout, and on timeout just leave IDLE set (accepting a possible extra IDLE interrupt storm... no, bad).

Alternatively, when RXNE==1, we simply re-enable and rely on... 

You know what, let me reconsider the whole thing. I bet the cleanest correct answer is:

**Use the IDLE interrupt to trigger a drain, and clear the IDLE flag with the standard SR+DR read, but protect against stealing by ensuring RXNE is drained by the DMA first.** And provide the code with a bounded wait. I'll write it as:

```c
static inline void uart_clear_idle(void)
{
    (void)huart->ISR;               /* 1st step of the clear sequence */
    /* Only touch DR once the DMA has taken the last received byte,
       otherwise the CPU steals it from the DMA. */
    uint32_t to = IDLE_CLEAR_TIMEOUT;
    while ((huart->ISR & USART_ISR_RXNE) && --to) { }
    (void)huart->RDR;               /* 2nd step */
}
```
Hmm, but reading ISR repeatedly... RXNE check then DR read is still racy (byte could arrive in between). At 115200, a byte takes 87 µs; the window between the RXNE check and the DR read is nanoseconds. The probability of a new byte arriving exactly there is ~ns/87µs ≈ negligible, but nonzero. And actually if a new byte arrives right then, it's the start of a new frame and IDLE would be... hmm, if a byte arrives, RXNE=1 and we'd steal it. But wait, at IDLE detection the line has been idle for a full frame time, so the next byte arrives ≥ 87 µs later. So the race window (a few ns) essentially never coincides. Actually more carefully: after we clear IDLE, if a byte arrives during our ISR, RXNE=1 and we'd steal it. That's the real risk: a byte arriving during the IDLE ISR. The IDLE ISR is maybe 1-3 µs. At 115200 with back-to-back... no: IDLE means the line was idle for ≥1 frame time, so the next byte can't start for at least... well, it could start immediately after the idle period ends, which is exactly when IDLE was detected. So the next byte's first bit could arrive right after IDLE is asserted! Its RXNE would be set 87 µs later. So the risk window is: our DR read happens within the first 87 µs after IDLE. Our ISR runs within ~1 µs. So there IS an 87 µs window in which... no wait: RXNE for the new byte is set only after its full frame is received (87 µs after its start bit). Our DR read happens within ~2 µs of IDLE. So RXNE is definitely 0 at that point (unless a byte was already pending). Good — so reading DR right after IDLE (plus the RXNE guard) is safe in practice. 

Hmm, but there's still the case: byte N received, DMA hasn't picked it up yet (RXNE=1) when IDLE fires? No — IDLE is detected after the stop bit of byte N plus a frame time of idle. By then DMA has long picked up byte N. Unless DMA is stuck. OK.

So: guard with `while (RXNE) {}` bounded, then read DR. Practically safe. I'll note it clearly and mention the alternative (don't clear IDLE via DR; instead... hmm).

Hold on, actually — wait. I want to double check the claim "STM32F4 USART has no ICR". Let me reconsider once more, because if there IS an ICR, using it is much cleaner. 

Thinking about stm32f4xx.h... I'm quite sure about the F4 USART_TypeDef having 9 registers ending with TDR. Also, STM32F4 HAL has `HAL_UARTEx_...`? no that's H7. And notably, STM32F4 HAL's `HAL_UART_Receive_IT` and the IDLE handling: in `stm32f4xx_hal_uart.c`, `HAL_UART_IRQHandler`:
```c
  /* Check if the Overrun error occurs */
  if ((isrflags & USART_ISR_ORE) != RESET) ...
  /* Check if the Framing Error occurs */
  ...
  /* Check if the Noise detected flag is set */
  ...
  /* Check if the Incomplete Idle flag is set */
  if ((isrflags & USART_ISR_IDLE) != RESET) { ... }
```
Hmm, actually I don't think F4 HAL handles IDLE in IRQHandler at all (it was added later maybe). 

I'm going to go with: **F4 has no USART_ICR; clear IDLE by `SR` read then `DR` read** — and I'll add a comment that on families with `USART_ICR` you'd write `IDLECF` instead. Hmm, but if I'm wrong the code is wrong. Let me hedge gracefully: write a helper `uart_idle_clear()` with the SR+DR sequence and a comment noting that some STM32 families provide ICR.IDLECF and there you can use it. That's honest and safe: SR+DR works on all of them (it's the documented sequence everywhere).

Hmm, but if the family has ICR and you read DR with DMA enabled, you steal bytes. Well, I'll note it. Actually, let me just present SR+DR with the RXNE guard and note the caveat. Good enough — and I'll explicitly flag it as a "gotcha" since it's a genuinely important detail that shows expertise.

Hmm, actually, hold on. Let me reconsider. There's another well-known approach to avoid the DR-read problem entirely: **Don't clear the IDLE flag; instead disable the IDLE interrupt (IDLEIE=0) at the start of the ISR and re-enable it... ** the flag stays set so it re-fires immediately. Storm. Unless we clear it somehow.

What if we temporarily disable DMA (DMAR=0) ... no.

Alternatively: **Clear IDLE by reading SR then DR, but first set DMAR=0?** No, that would break the DMA.

Another thought: some references say that on STM32, the IDLE flag is also cleared by hardware when... no.

OK, going with SR+DR + RXNE guard. Moving on.

Actually, hmm, wait. I want to reconsider one more time, because there's a neat alternative: many production drivers **don't clear IDLE at all** and instead **use the IDLE interrupt with the flag clearing done by the DR read that the DMA does**... no.

Hmm, alternatively, I recall that in some STM32 UARTs, when you write... no. Let me also mention: an alternative to IDLE-based framing that avoids this entirely is DMA in circular mode + periodic polling of CNDTR at e.g. 1 ms (or a timer), which some people prefer. I'll mention it as a footnote. Actually no, keep the answer focused. Maybe one sentence.

Now let's also handle overrun (ORE): if ORE is set, bytes were lost. On ORE, the DMA... we should just note it and optionally clear. ORE is cleared by SR read + DR read too, ugh. I'll just detect it and count/ignore, and mention it. Actually if ORE sets, RXNE stays... In ORE case, the shift register data is lost but RXNE... Let's just mention: on ORE, clear by the same SR/DR sequence and count the event. Keep it brief.

Now, the DMA/UART init code.

Let me write it for STM32F407 (USART2, DMA2 Stream2 Channel4), and make it easily portable via #defines.

Registers (STM32F4):
- RCC: `RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN | RCC_AHB1ENR_DMA2EN;`
- RCC APB1 ENR: `RCC->APB1ENR |= RCC_APB1ENR_USART2EN;`
- GPIO MODER: PA2, PA3 → alternate function (0b10), OSPEEDR, PUPDR pull-up, AFRL: AF7 for pins 2 and 3 → AFRL = ... pins 0-7, each 4 bits. AF7 on pin2 = bits [11:8] = 0x7 << 8; pin3 = bits [15:12] = 0x7 << 12.
- USART CR1: M(8 bits)=bit12, UE=bit13, TE=bit3, RE=bit2, RXNEIE=bit5, IDLEIE=bit4.
- USART CR3: DMAR = bit6, DMAT=bit7, RTSE... 
- USART BRR: with APB1 (typically 42 MHz on F407 at 168 MHz): BRR = f_ck / baud for oversampling 16 → 42e6/115200 = 364.58 → 364.583 → mantissa/fraction encoding. Easier: `BRR = (pclk + baud/2)/baud` for oversampling 16 gives the 16× value shifted... Actually for OVER8=0, USARTDIV = f/baud, and BRR = USARTDIV >> 0? Let me recall: BRR bits: mantissa[15:4], fraction[3:0] where the fraction is divided by 16. So BRR = round(f_ck / baud) when OVER8=0? Because USARTDIV = M + F/16, and BRR = (M<<4)|F = round(f/baud) essentially. Yes: with OVER8=0, BRR = f_ck / baud (rounded). E.g., 42e6/115200 = 364.58 → 365 (0x16D). Check: M=36, F=13 → 36 + 13/16 = 36.8125 → divider 36.8125*... hmm, BRR value 365 = 0x16D → M = 0x16 = 22? No: 365 = 0b1_0110_1101. Bits [15:4] = 365>>4 = 22, bits[3:0] = 13. So M=22, F=13 → 22.8125. Hmm that's wrong for 364.58.

Let me redo. 42e6/115200 = 364.58. As BRR: we need M.F where the actual divider = USARTDIV, and baud = f_ck/(16*USARTDIV). So USARTDIV = 42e6/(16*115200) = 22.786. M = 22, F = round(0.786*16) = 12.56 → 13 → 22.8125. BRR = (22<<4)|13 = 352+13 = 365. ✓. So BRR = (M<<4)|F where USARTDIV = f/(16*baud). Equivalent formula: `BRR = ((pclk*... )`. Simpler: `uint32_t div = (pclk + 8*baud) / (16*baud);` gives round(USARTDIV)... but we need to encode the fraction. Standard: `BRR = (pclk + baud/2) / baud` gives 364.58+... let's compute: (42e6 + 57600)/115200 = 42057600/115200 = 365.08 → 365. ✓ Yes! So `BRR = (pclk + baud/2)/baud` = 365. 

So BRR = (pclk + baud/2)/baud works for OVER8=0. I'll use that with a helper.

- DMA_SxCR: EN=0, ... CHSEL bits [10:8]? Let me recall DMA_SxCR for F4: 
  - bits: EN(0), DT(10), CMEM(11), PBURST(12-13), MBURST(14-15), PL(16-17), PINC(18), MINC(19), CIRC(20), DIR(21), TCIE(22), HTIE(23), TEIE(24), PFCTRL(25), DBM(26), CT(27-28)? Hmm. Let me be careful.

DMA_SxCR register map (STM32F4):
```
bit 0: EN
bits 2:1: reserved? Actually: 
0 EN
1..3 reserved? 
```
Let me recall the CMSIS-defined bits in stm32f4xx_hal_dma.h:
```c
#define DMA_SxCR_EN_Pos (0)
#define DMA_SxCR_MINC_Pos (18)
#define DMA_SxCR_PINC_Pos (19)
#define DMA_SxCR_CIRC_Pos (20)
#define DMA_SxCR_DIR_Pos (21)
#define DMA_SxCR_PFCTRL_Pos (25)
#define DMA_SxCR_CT_Pos (27)
#define DMA_SxCR_DBM_Pos (26)
#define DMA_SxCR_PL_Pos (16)
#define DMA_SxCR_PINCOS_Pos (15)
#define DMA_SxCR_MSIZE_Pos (13)
#define DMA_SxCR_PSIZE_Pos (11)
#define DMA_SxCR_MINC_Pos (18)
...
#define DMA_SxCR_TCIE_Pos (22)
#define DMA_SxCR_HTIE_Pos (23)
#define DMA_SxCR_TEIE_Pos (24)
#define DMA_SxCR_DMEIE_Pos (25)?
```
Hmm, I'm not fully certain. Let me reconstruct from the RM0090 DMA_SxCR figure:

DMA_SxCR (offset 0x00):
- 31:28 CHSEL[3:0]? No — CHSEL is bits 25:22? Hmm.

RM0090 DMA_SxCR bit description:
```
31 30 29 28 27 26 25 24 23 22 21 20 19 18 17 16 15 14 13 12 11 10 9 8 7 6 5 4 3 2 1 0
reserved TFCTRL? ...
```
Let me try to recall the actual layout:
- Bit 0: EN
- Bits 2:1: PMEM? no...
- Bits 4:2: reserved? Hmm.

I remember: 
```
#define DMA_SxCR_CHSEL_Pos  (25U)  /* hmm no, CHSEL is 8 bits? */
```
Actually for STM32F4 DMA, `DMA_SxCR` fields:
- EN: bit 0
- PMEM? no, there's no PMEM; there's PINC/MSIZE/PSIZE.
- Bits 1:0: EN + reserved? Actually bits 1:0 = EN and reserved? 

Let me recall stm32f4 cmsis `DMA_SxCR_bfields`? The HAL uses:
```c
#define DMA_SxCR_MBURST_Pos      (14U)
#define DMA_SxCR_MBURST          (0x3UL << DMA_SxCR_MBURST_Pos)
#define DMA_SxCR_PBURST_Pos      (12U)
#define DMA_SxCR_PBURST          (0x3UL << DMA_SxCR_PBURST_Pos)
#define DMA_SxCR_PL_Pos          (16U)
#define DMA_SxCR_PINCOS_Pos      (15U)
#define DMA_SxCR_MSIZE_Pos       (13U)
#define DMA_SxCR_PSIZE_Pos       (11U)
#define DMA_SxCR_MINC_Pos        (18U)
#define DMA_SxCR_PINC_Pos        (19U)
#define DMA_SxCR_CIRC_Pos        (20U)
#define DMA_SxCR_DIR_Pos         (21U)
#define DMA_SxCR_PFCTRL_Pos      (25U)
#define DMA_SxCR_CT_Pos          (27U)
#define DMA_SxCR_DBM_Pos         (26U)
#define DMA_SxCR_TEIE_Pos        (24U)
#define DMA_SxCR_HTIE_Pos        (23U)
#define DMA_SxCR_TCIE_Pos        (22U)
#define DMA_SxCR_EN_Pos          (0U)
#define DMA_SxCR_CHSEL_Pos       (25U)  ???
```
Hmm, CHSEL conflicts with PFCTRL at 25. Let me reconsider: In RM0090, DMA_SxCR:
- bit 25: PFCTRL? or CHSEL?

RM0090 Rev: DMA_SxCR:
```
Reserved(2) TEIE(24) HTIE(23) TCIE(22) DIR(1) CIRC PINC MINC PL(2) PINCOS MBURST(2) MSIZE(2) PBURST(2) PSIZE(2) Reserved(2) CHSEL(3) Reserved(1) PFCTRL DBM CT EN
```
Counting from bit 0:
- 0: EN
- 1: CT
- 2: DBM
- 3: PFCTRL  ... hmm, but I listed Reserved(2) before TEIE. Let's do it in order from LSB:
"EN (1 bit) = bit 0; CT = bit 1? " Hmm, but I recalled CT at 27.

Let me try yet another approach: I'm fairly confident about these from the HAL:
- `DMA_SxCR_CIRC` = bit 20? Hmm, in stm32f4xx_ll_dma.h: `#define LL_DMA_BIT_CIRC DMA_SxCR_bit20`? Hmm.

Honestly, precise bit positions from memory are risky. Given the user said "register-level or LL, no HAL", I could use the **CMSIS device header macros** (DMA_SxCR_CIRC, DMA_SxCR_MINC, USART_CR3_DMAR, etc.) which the ST header provides — these are reliable and it's still "register-level". That's the pragmatic answer: use `DMA_SxCR_CIRC`, `DMA_SxCR_MINC`, `DMA_SxCR_DIR_0`, `DMA_SxCR_PINC`? etc., and `USART_CR1_IDLEIE`, `USART_CR3_DMAR`, `USART_ISR_IDLE`, `DMA_LISR_TCIF2`, etc. That avoids me mis-stating bit numbers. I'll note "these macros come from the vendor CMSIS header; if you're writing bare-metal without it, here are the bit positions" — no, better to just use the header macros and mention the values in comments where I'm confident. I'll use header macros throughout and add a comment that all constants come from stm32f407xx.h. That's honest and correct.

Actually, I can state a few bit positions I'm confident about for the explanation (like CNDTR is a separate register DMA_SxNDTR, M0AR = DMA_SxM0AR). Those I'm sure about. And DMA LISR/FIFO counters: `DMA_LISR`, `DMA_LIFCR`, flags like `DMA_LISR_TCIF2`, `DMA_LISR_HTIF2`, `DMA_LISR_TEIF2`, and clearing with `DMA_LIFCR_CTCIF2` etc. Stream 2 and 3 are in LISR, streams 0 and 1 in HISR. Wait: DMA2 streams 0,1,2,3 → LISR; 4,5,6,7 → HISR. Yes, streams 0-3 in LISR, 4-7 in HISR. And F407 has DMA2 on AHB1 with 8 streams. So Stream2 → DMA2->LISR, flags TCIF2, HTIF2, TEIF2, cleared via DMA2->LIFCR = DMA_LIFCR_CTCIF2 | DMA_LIFCR_CHTIF2 | DMA_LIFCR_CTEIF2. IRQ: DMA2_Stream2_IRQn. ✓

Note: on F4, DMA streams also have FIFO threshold programming (DMA_SxFCR FTH). For peripheral→memory byte transfers, you can set FTH to full or leave default; for byte-sized transfers it's recommended... The F4 requires FIFO threshold configuration; with PSIZE=byte and MSIZE=byte, using the default threshold works but there's a known caveat about FIFO not being fully flushed. Also important: **FIFO status / DMAT** — not needed for RX.

Also important for F4 DMA: after configuring, check FIFONR? Not needed.

Let me write the code.

```c
/* ------------------------------------------------------------------ */
/*  uart_rx_dma.c — STM32F4 USARTx RX, DMA circular + IDLE framing    */
/* ------------------------------------------------------------------ */
#include <stdint.h>
#include <stddef.h>
#include "stm32f407xx.h"     /* CMSIS device header: all the bit macros */
#include "core_cm4.h"        /* __DMB, __disable_irq */
```

Configuration section:
```c
#define RX_DMA_BUF_SZ   256u            /* must be a power of two  */
#define RX_RING_SZ      512u            /* power of two, > 2*DMA buf */
```

Wait — the user said "Uses DMA in circular mode into a 256-byte buffer". So DMA buf = 256. Ring = 512. Good.

Structures:

```c
/* ---- DMA side: written only from ISR context ------------------ */
static uint8_t  dma_buf[RX_DMA_BUF_SZ] __attribute__((aligned(4)));
static volatile uint16_t dma_tail;   /* index of oldest byte not yet moved to ring */
```

Hmm, careful: `dma_tail` and `dma_head` are ISR-private, so `volatile` isn't needed for correctness but is harmless. Actually they must not be optimized; ISR-private + only used in ISR → no volatile needed, but I'll mark volatile anyway? Marking volatile on ISR-private variables is fine. I'll leave them non-volatile but static, with a comment... Actually `dma_pos`/`dma_tail` are only touched by ISRs → plain static is fine. But to be safe against surprises, I'll make them `static uint16_t` and note "ISR-private".

Ring:
```c
static uint8_t  ring[RX_RING_SZ];
static volatile uint32_t ring_head;  /* producer: ISR only, monotonic */
static uint32_t ring_tail;           /* consumer: main loop only, monotonic */
```

Using monotonic counters avoids the "full vs empty" ambiguity and lets us use the whole 512 bytes. `available = ring_head - ring_tail` (unsigned wrap arithmetic). Copy: `ring[i & (RX_RING_SZ-1)]`.

Drain function:

```c
static void rx_drain(void)
{
    /* Number of bytes the DMA has *not* written yet. */
    uint16_t rem   = (uint16_t)(hUSART->NDTR ...);
```
Let me name it: `USART2_RX_DMA->NDTR` — in CMSIS F4: `DMA2->Stream[2]->NDTR`. Yes: `DMA_Stream_TypeDef` has CR, NDTR, PAR, M0AR, M1AR, FCR, PTR? Actually the F4 struct is:
```c
typedef struct
{
  __IO uint32_t CR;
  __IO uint32_t NDTR;
  __IO uint32_t PAR;
  __IO uint32_t M0AR;
  __IO uint32_t M1AR;
  __IO uint32_t FCR;
  __IO uint32_t PTR?  -- no
} DMA_Stream_TypeDef;
```
Hmm, I think there's also `__IO uint32_t RESERVED[56];` at the end. Anyway, `DMA2->Stream[2]->NDTR` should be right. I'll define a macro `#define RX_DMA DMA2` and `#define RX_STREAM 2` then `RX_DMA->Stream[RX_STREAM]`.

Hmm, is `Stream` the member name? In stm32f407xx.h: 
```c
typedef struct
{
  DMA_Stream_TypeDef  *Stream[8];  /* hmm, or DMA_Stream_TypeDef Stream[8]? */
} DMA_TypeDef;
```
I believe it's `DMA_Stream_TypeDef *Stream[8];`? Hmm. Actually I recall `DMA2->Stream[2]->CR` being used in code. Hmm, some headers use `DMA2_Stream2->CR` (pointer to struct) — yes! I think the F4 header defines individual pointers: `#define DMA2_Stream2 ((DMA_Stream_TypeDef *) DMA2_BASE)`. Hmm, that's the F1 style (DMA2_Stream3 etc.). For F4, I'm fairly sure it's:
```c
typedef struct
{
  DMA_Stream_TypeDef  *Stream[8];
} DMA_TypeDef;
```
Hmm, no... Let me think: In stm32f4xx.h I recall:
```c
#define DMA1_BASE             APB1PERIPH_BASE
#define DMA2_BASE             AHBPERRIPH_BASE
...
DMA_TypeDef *DMA1;
DMA_TypeDef *DMA2;
```
and 
```c
typedef struct
{
  __IO uint32_t LISR;
  __IO uint32_t LIFCR;
  __IO uint32_t HISR;
  __IO uint32_t HIFCR;
  DMA_Stream_TypeDef *Stream[8];
} DMA_TypeDef;
```
Hmm, if Stream is an array of pointers, you'd need them initialized. I'm fairly confident it's `DMA_Stream_TypeDef Stream[8];` — hmm. 

To be safe, I'll use explicit address macros that I'm confident exist: `DMA2_Stream2->CR`? That's F1 naming. For F4... 

Ugh. Let me handle this by defining my own pointers with a comment:
```c
/* If your CMSIS header spells these differently, adapt the two defines. */
#define RX_DMA      DMA2
#define RX_STREAM   2U
#define RX_DMA_CR    (RX_DMA->Stream[RX_STREAM].CR)
```
Hmm. Alternatively, use the well-known F4 HAL usage: HAL code does `hdma->Instance->CR` where Instance is `DMA_Stream_TypeDef *`, and streams are declared as `DMA_Stream_TypeDef DMA2_Stream0;`? Hmm, no.

I recall in stm32f4xx_hal_dma.c: `DMA_ClearFlag(hdma->Channel->HAL_DMA_channel, hdma->Instance->...)`. And `hdma->Instance = DMA2_Stream0;` hmm, or `DMA2_Stream[0]`? 

I'm now fairly confident that for STM32F4 the CMSIS header has:
```c
typedef struct
{
  __IO uint32_t CR;
  ...
} DMA_Stream_TypeDef;

typedef struct
{
  __IO uint32_t LISR;
  __IO uint32_t LIFCR;
  __IO uint32_t HISR;
  __IO uint32_t HIFCR;
  __IO uint32_t RESERVED0[56];   /* ? */
} DMA_TypeDef;

#define DMA1  ((DMA_TypeDef *) DMA1_BASE)
#define DMA2  ((DMA_TypeDef *) DMA2_BASE)
#define DMA1_Stream0  ((DMA_Stream_TypeDef *) DMA1_STREAM0_BASE)
...
#define DMA2_Stream7  ((DMA_Stream_TypeDef *) DMA2_STREAM7_BASE)
```
Hmm, actually yes! I'm now recalling that stm32f4xx.h does define `DMA2_Stream0` ... `DMA2_Stream7` as pointers. Hmm, but I also have a memory of `DMA2->Stream[0]`. 

Hmm — I think both might exist: F4 header defines the DMA_TypeDef with an array? Let me think about STM32F7/H7: `#define DMA2_Stream0 ((DMA_Stream_TypeDef *) DMA2_STREAM0_BASE)`. And F1: `#define DMA2_Stream3 ((DMA_Stream_TypeDef *) DMA2_STREAM3_BASE)`.

I'll go with explicit `#define RX_DMA_STREAM_REG...` no. Simplest robust approach: define
```c
#define RX_DMA          DMA2_Stream2      /* CMSIS: DMA2_Stream2 or DMA2->Stream[2] */
#define RX_DMA_CR       RX_DMA->CR
#define RX_DMA_NDTR     RX_DMA->NDTR
#define RX_DMA_M0AR     RX_DMA->M0AR
```
with a comment "adjust if your header uses DMA2->Stream[2]". That's clean and honest. 

Similarly for the ISR flag bits, I'll use `DMA_LISR_TCIF2` etc. and `DMA_LIFCR_CTCIF2`. Those macro names I'm fairly confident about: `DMA_LISR_TCIF2`, `DMA_LIFCR_CTCIF2`, `DMA_LISR_HTIF2`, `DMA_LIFCR_CHTIF2`, `DMA_LISR_TEIF2`, `DMA_LIFCR_CTEIF2`, `DMA_LISR_FEIF2`, `DMA_LIFCR_CFEIF2`. Yes, F4 uses FEI/TEI/HTI/TCI/CGI per stream per LISR/HISR. I'm reasonably confident. Alternatively write raw bit positions: for LISR, each stream occupies 8 bits: FEIF(0), TCIF(1)? Hmm. LISR layout per stream n (bits 8n..8n+7): bit0 FEIFn? Actually: `LISR` bits: FEIF1(bit0), TCIF1(2), HTIF1(4), TEIF1(6), DMEIF? Hmm no, F4 removed DMEIF? There's "CTIF" at bit 23? Let me not. I'll use the macros and note they're from the CMSIS header, and give a fallback comment with bit positions? I'll just use macros; if a name differs the user can fix it in seconds. But I should be careful not to look careless. I'll add a short note: "All register/bit macros below come from the vendor CMSIS header (stm32f407xx.h); if you're porting, the only names you need to check are the DMA stream pointer and the LISR/LIFCR flag names."

Hmm, I realize I should double check `DMA_LISR_TCIF2` — in stm32f407xx.h, the DMA flag macros are like:
```c
/* DMA2 LISR */
#define DMA2_LISR_FEIF0_Pos ...
```
Hmm, the HAL defines `DMA_LISR_FLAG_POSITIONS` and uses `DMA_ClearFlag` with shift computation. But there are also direct macros like:
```c
#define DMA_LISR_TCIF1   ...
```
Hmm. In stm32f4xx_ll_dma.h there are:
```c
#define LL_DMA_ITFEIF0  DMA_LISR_FEIF0
```
Hmm, I'm not sure.

Let me define the flag bits myself with explicit bit positions to be safe. LISR bit layout (RM0090, Table: DMA low interrupt status register):

For DMA LISR:
- Bits 31:0 grouped per stream, stream n at bits [8n+7 : 8n]:
  - bit 8n+0: GIFn? Hmm.
  
RM0090 DMA LISR description:
```
Reserved  GIF4? ...
```
I recall the per-stream fields in LISR/HISR are:
- FEIFn (bit 0 of the group)? Actually the order in the register figure is (from MSB to LSB): ... GIF? no.

Let me recall from stm32f1: DMA_LISR bits: GIF(0)? For F1, DMA LISR: bit0 GIF1, bit1 TCIF1, bit2 HTIF1, bit3 TCIF1, bit4 CEIF1... F1 had GIF, TCI, HTI, TCI... F1 LISR per stream: GIF, TCI, HTI, TCI, CNI, CEI? 

For F4 (RM0090 Table 74? "DMA low interrupt status register"), each stream group of 8 bits:
- bit 0: FEIF (FIFO error interrupt flag)
- bit 1: (reserved)
- bit 2: DIR? no
Hmm.

I do recall for F4 LISR: `FEIF1` at bit 0? Actually I'm now recalling the F4 layout as:
```
Reserved(1) GIF? 
```
OK. I'm not going to reliably reproduce this. Let me look at it from a different angle: I'm fairly confident about these CMSIS names for F4:
```c
#define DMA_LISR_FEIF0              ...
```
Hmm.

New plan: Use the LL-style or just define flags via a helper that takes the stream number and uses the known 8-bit-per-stream grouping with the F4 field offsets that I'll state as: within each 8-bit group for stream n: 
- bit 0: FEIF (FIFO error)
- bit 1: FULL? no
- bit 2: TRANSFER ERROR? 

Hmm, actually! I remember now: STM32F4 DMA LISR/HISR per-stream fields are (RM0090 Figure 44):
```
31..24: reserved? no...
```
The F4 LISR figure shows for each stream: `FEIFn`, `reserved`, `DIR? `... 

I'll take yet another approach that's both safe and clear: compute the flag/clear bits arithmetically with a documented constant, and clearly flag it as "verify against RM0090 Table 'DMA low interrupt status register'". Hmm, that's weak.

Alternative: **Just use the LL API for DMA** (the user allowed LL!). "register-level or LL, no HAL". Using LL for DMA init and flags is completely legitimate and avoids me mis-stating bit positions:
```c
LL_DMA_SetDataLength(...)
LL_DMA_ConfigTransfer(...)
LL_DMA_ClearFlag_HT2(&dma2_ll) ...
LL_DMA_SetStreamArbitrator? 
```
LL function names: `LL_DMA_DeInit`, `LL_DMA_DisableStream`, `LL_DMA_ConfigTransfer`, `LL_DMA_SetMemoryAddress`, `LL_DMA_SetPeripheralAddress`, `LL_DMA_SetDataLength`, `LL_DMA_EnableStream`, `LL_DMA_ClearFlag_HT2(&DMA2, LL_DMA_STREAM_2)`, `LL_DMA_IsActiveFlag_HT2(&DMA2, LL_DMA_STREAM_2)`, `LL_DMA_ClearFlag_TE2`, `LL_DMA_GetIntStatus`? Hmm, LL flag names: `LL_DMA_IsActiveFlag_HT2(DMA2, LL_DMA_STREAM_2)` — hmm, is the signature `(DMA_TypeDef *DMAx, uint32_t Channel)`? LL_DMA uses "Channel" naming: `LL_DMA_CHANNEL_2`? In stm32f4xx_ll_dma.h I believe it's `LL_DMA_STREAM_0..7` and `LL_DMA_CHANNEL_0..7`? I recall `LL_DMA_STREAM_0`. Hmm, LL for F4 DMA: `LL_DMA_ConfigChannel`? I think F4 LL DMA uses `LL_DMA_CHANNEL_0`... Hmm, honestly LL naming is: `LL_DMA_Stream`? 

Ugh, both routes have naming uncertainty. 

Decision: I'll write register-level code but keep the *bit-level* details encapsulated in a small set of #defines at the top with explicit numeric bit positions, chosen from the RM0090 layout that I'm most confident about, and add a comment block giving the exact register/field names so the user can verify. Let me settle the F4 DMA LISR layout definitively by reasoning about the FIFCR/LIFCR symmetry and known values.

Known: `DMA_LIFCR` clear bits mirror LISR. And I'm confident the F4 stream status bits are spaced 8 apart? Hmm, actually no! I recall for STM32F4 DMA LISR:
- bit 0: FEIF1? 
- Actually, hmm, I have a memory of code like `DMA2->LIFCR = DMA_LIFCR_CTCIF2 | ...` and also `DMA->LIFCR = (1 << (stream*8))`? 

I'm now recalling the F4 LISR bit layout more concretely. RM0090 Section "DMA low interrupt status register (DMA_LISR)" — bit offsets:
```
0   FEIF1? no...
```
OK here's a concrete memory anchor: In the F4 DMA, the flags are: GIF? No GIF on F4. F4 DMA interrupt flags per stream: FEIF (FIFO error), TEIF (transfer error), HTIF (half transfer), TIF (transfer complete), DMEIF? (direct mode error) — and F4 does have DMEIF? Hmm, F4 removed direct mode? No, F4 DMA doesn't have FIFOMODE? Actually F4 DMA does have FIFOMODE (DMA_SxCR_FIFOMODE is bit 17? hmm).

RM0090 DMA_LISR fields (I'm going to commit to this, it matches my memory of the register figure which lists for stream n: `FEIFn` at 8n+... ). The figure lists bits 31..0 with, for stream 4: GIF? 

Time to stop. Practical resolution: **I'll use the CMSIS macro names** (`DMA_LISR_TCIF2`, `DMA_LIFCR_CTCIF2`, `DMA_LISR_HTIF2`, `DMA_LIFCR_CHTIF2`, `DMA_LISR_TEIF2`, `DMA_LIFCR_CTEIF2`, `DMA_LISR_FEIF2`, `DMA_LIFCR_CFEIF2`) and state that they come from stm32f407xx.h. If the exact spelling differs slightly, that's a trivial fix, and I'll note it. This is the best I can do, and it's honest. Actually — hmm, one more consideration: I'm now recalling that stm32f4xx.h DOES define things like:
```c
/*************************** Bit Masks For DMA2 LISR **************************/
#define DMA2_LISR_FEIF0  ((uint32_t)0x00000001)
...
```
That's the F1 style. For F4, HAL uses `DMA_LISR_FLAG_POSITIONS` with a shift-based scheme... and the LL header defines `LL_DMA_IT_FEIF0`? 

I'll go with macros + a comment. Also, I can make the ISR robust by checking flags with a helper and clearing all relevant ones.

Actually, better idea to reduce risk: **use a single combined clear of all five stream-2 flags in the ISR**, computed via a macro the user can verify:

```c
/* Stream-2 flags live in DMA2->LISR (streams 0..3 -> LISR, 4..7 -> HISR).
   Each stream owns an 8-bit field: bit0 FEIF, bit2 TEIF? ... */
```
No, don't state uncertain bit positions. Just use macros.

OK let me now write the final code. I'll aim for clear, complete, well-commented code, then the explanation sections. I should keep the explanation focused on what was asked: DMA write position computation and wraparound handling. Plus notes on the IDLE-clear gotcha, memory ordering, and why it's lock-free.

Let me structure the answer:

1. Architecture overview (brief) — 3 layers: DMA circular 256B → SPSC ring 512B → API.
2. Code (single file), split into: config, init, ISR, drain, API.
3. Explanation: how the DMA write position is computed (BUF - NDTR), why NDTR is the source of truth, and how wraparound works (modular arithmetic, `(w - tail) & MASK`, why the mask/size constraints matter, why NDTR is read once, why HT/TC/IDLE all funnel into the same drain function, and why we don't need to know which "pass" we're in).
4. Concurrency/memory-ordering notes.
5. Gotchas: IDLE clear needs SR+DR read (no ICR on F4) → guard with RXNE; ORE handling; NDTR is only updated at end of transfer; NVIC priorities; DMA FIFO; the "don't call from ISR" note; the 2× size constraint.

Let me write the code carefully.

```c
/* ============================== uart_rx.c ============================== */
#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include "stm32f407xx.h"   /* CMSIS device header: every register/bit macro below */

/* ---------------------------------------------------------------- config */
/* USART2: PA2 = TX (AF7), PA3 = RX (AF7), 115200 8N1
   RX DMA : DMA2 Stream2 Channel4 (USART2_RX)  -> flags in DMA2->LISR      */
#define RX_UART            USART2
#define RX_UART_CLK_EN()   (RCC->APB1ENR |= RCC_APB1ENR_USART2EN)
#define RX_UART_IRQ        USART2_IRQn
#define RX_UART_IRQ_PRIO   6

#define RX_DMA             DMA2_Stream2      /* or DMA2->Stream[2] */
#define RX_DMA_CLK_EN()    (RCC->AHB1ENR |= RCC_AHB1ENR_DMA2EN)
#define RX_DMA_IRQ         DMA2_Stream2_IRQn
#define RX_DMA_IRQ_PRIO    6
#define RX_DMA_CH          DMA_SxCR_CHSEL_4  /* Channel 4 = USART2_RX */

#define RX_BAUD            115200u
#define RX_PCLK            42000000u         /* USART2 clock (APB1) in Hz */

/* DMA landing buffer. Power of two, >= 2 * largest chunk you can drain. */
#define RX_DMABUF_SZ       256u
#define RX_DMABUF_MASK     (RX_DMABUF_SZ - 1u)

/* Software ring: power of two, must be > 2 * RX_DMABUF_SZ so that
   (head - tail) is unambiguous and a full drain always fits.            */
#define RX_RING_SZ         512u
#define RX_RING_MASK       (RX_RING_SZ - 1u)
```

State:
```c
static uint8_t  rx_dmabuf[RX_DMABUF_SZ] __attribute__((aligned(4)));

/* --- written by ISR context only (the DMA + ISRs are one producer) --- */
static uint16_t rx_dma_tail;   /* oldest byte in rx_dmabuf not yet moved on */

/* --- SPSC ring: producer = ISR, consumer = main loop ----------------- */
static uint8_t          rx_ring[RX_RING_SZ];
static volatile uint32_t rx_head;   /* monotonic byte count, ISR writes   */
static uint32_t          rx_tail;   /* monotonic byte count, main loop    */
```

Drain:
```c
/* Move everything the DMA has written since rx_dma_tail into rx_ring.
   Callable from ISR context, or from the consumer inside a critical
   section (see uart_rx_read). */
static void rx_drain(void)
{
    /* NDTR = number of bytes the DMA has *still to write* in this pass.
       Everything below the write cursor is already in memory. */
    uint32_t w = (RX_DMABUF_SZ - RX_DMA->NDTR) & RX_DMABUF_MASK;

    uint32_t n = (w - rx_dma_tail) & RX_DMABUF_MASK;
    if (n == 0u) return;

    /* ... push into ring, dropping oldest if the ring is full ... */
    uint32_t avail = rx_head - rx_tail;
    uint32_t space = RX_RING_SZ - 1u - avail;   /* hmm */
```
Careful with the monotonic-counter ring: capacity is RX_RING_SZ (we can use all slots because head/tail are monotonic counts, not indices). So free space = RX_RING_SZ - avail. If n > free, we drop `n - free` bytes from the tail (advance rx_tail) and then copy `free` bytes.

```c
    uint32_t free_slots = RX_RING_SZ - (rx_head - rx_tail);
    if (n > free_slots) {
        rx_tail += n - free_slots;          /* drop oldest: consumer overruns */
        n = free_slots;
    }
    uint32_t idx = rx_head & RX_RING_MASK;
    uint32_t first = RX_RING_SZ - idx;
    if (first > n) first = n;
    memcpy(&rx_ring[idx], &rx_dmabuf[rx_dma_tail], first);
    if (n > first)
        memcpy(&rx_ring[0], &rx_dmabuf[(rx_dma_tail + first) & RX_DMABUF_MASK], n - first);
    rx_head += n;
    rx_dma_tail = (uint16_t)((rx_dma_tail + n) & RX_DMABUF_MASK);
}
```
Wait, careful: `rx_dma_tail + n` — n could be up to 255, and rx_dma_tail up to 255, so sum up to 510; masking is fine. And `first` is the number of contiguous bytes from rx_dma_tail to the end of rx_dmabuf. Let me re-derive: source is rx_dmabuf[rx_dma_tail .. w) with wrap. Since n = (w - tail) & MASK and n <= 255, the contiguous run from tail to end of buffer is `RX_DMABUF_SZ - tail` bytes, capped at n. Yes, `first = min(RX_DMABUF_SZ - tail, n)`. ✓. Then remaining source starts at `(tail + first) & MASK` = w & MASK... and count n - first. ✓

Also note `rx_head` is written by producer only, but `rx_tail` is read here (consumer-owned). Reading consumer's variable in the producer is allowed in SPSC (the producer only reads it to check space; the consumer's updates are monotonic so reading a stale value only means we might drop slightly more or less than optimal — but could it cause data loss or corruption? If we read a stale (smaller) rx_tail, we think there's more space than there is → we'd overwrite unconsumed data. Hmm! Is that a problem? 

In a strict SPSC ring where the producer only writes and the consumer only writes tail, the producer reading tail is allowed but there's a subtlety: the producer must not write into slots the consumer hasn't read. If the producer reads a stale tail (from its cache/register), it may compute too much space. On Cortex-M4 with no caching of normal SRAM... but the compiler could cache `rx_tail` in a register across the check? No — it's not volatile, and the compiler can't prove the ISR won't change it... Actually within rx_drain, the compiler loads rx_tail once; the consumer could change it concurrently but that only *increases* free space, never decreases. The dangerous direction is the consumer *decreasing* free space, i.e., the producer seeing a *larger* tail than reality — impossible, since only the consumer advances tail and it advances monotonically. So a stale read means tail_seen <= tail_actual → free_space_seen >= free_actual. That's the dangerous direction! Because free = RING_SZ - (head - tail); larger tail → larger head-tail? No: head - tail; larger tail → smaller (head - tail) → more free. So free_seen = RING_SZ - (head - tail_seen) with tail_seen <= tail_actual → head - tail_seen >= head - tail_actual → free_seen <= free_actual. 

Let me redo: tail advances as the consumer reads. Stale = smaller tail. head - tail_stale > head - tail_actual. free = RING_SZ - (head - tail). So free_stale < free_actual. Conservative. ✓ Good — the producer under-estimates available space with a stale tail, which is safe (drops nothing extra... well, it might drop when it didn't need to, but only by the amount of staleness which is 0 in practice since we re-read each call).

Hmm, but "drops data" — if free_stale is smaller, we drop more. With rx_tail read fresh at each drain call, staleness is essentially nil. And note: rx_tail is a plain uint32_t written by the consumer — a 32-bit aligned load/store is atomic on Cortex-M4. ✓ And it's not volatile so the compiler might hoist... it's a static in the same TU, and rx_drain is static and called from ISRs; the compiler will load it fresh in each invocation. Fine. To be extra safe I could make rx_tail volatile too — but then the consumer's read-modify-write `rx_tail += n` could be split... it's only touched by the consumer, so it's fine either way. I'll leave rx_tail non-volatile and note that alignment guarantees atomicity. Hmm, actually let me make it `volatile` for clarity and note that only the consumer writes it. Wait — if rx_tail is volatile and the consumer does `rx_tail += n`, that's a load/store, fine, single-threaded. And the producer reads it. OK, either works. I'll keep it non-volatile with a comment... Actually I'll use volatile for both head and tail with a comment explaining that 32-bit aligned accesses are atomic on Cortex-M4 and each has a single writer. That reads as intentional.

Now the ISR:

```c
void DMA2_Stream2_IRQHandler(void)
{
    uint32_t lisr = RX_DMA->CR? no, LISR
```
Need to know which stream's flags — we hardcode stream 2. But LISR vs HISR: streams 0-3 → LISR.

```c
void DMA2_Stream2_IRQHandler(void)
{
    volatile uint32_t *isr  = &RX_DMA_LISR;   /* streams 0..3 */
    volatile uint32_t *ifcr = &RX_DMA_LIFCR;
    uint32_t flags = *isr;
    uint32_t mask  = DMA_LISR_TCIF2 | DMA_LISR_HTIF2 | DMA_LISR_TEIF2 | DMA_LISR_FEIF2;
    if (flags & mask) {
        *ifcr = mask & flags;      /* write-1-to-clear */
        if (flags & (DMA_LISR_TEIF2 | DMA_LISR_FEIF2)) rx_dma_err++;
        rx_drain();
    }
}
```
Hmm, `volatile uint32_t *isr = &DMA2->LISR;` fine.

Note: TCIE and HTIE must be enabled in DMA_SxCR.

USART IRQ:
```c
void USART2_IRQHandler(void)
{
    uint32_t sr = RX_UART->ISR;   /* F4: ISR register (F1 called it SR) */
    if (sr & USART_ISR_IDLE) {
        /* Clearing IDLE = read ISR then read RDR (F4 has no ICR.IDLECF).
           Wait for the DMA to take any byte that is still in RDR, else we
           would steal it from the DMA. */
        uint32_t to = 1000u;
        while ((RX_UART->ISR & USART_ISR_RXNE) && --to) { }
        (void)RX_UART->ISR;
        (void)RX_UART->RDR;
        rx_drain();
    }
    if (sr & USART_ISR_ORE) { ... }
}
```
Hmm, the order: the clear sequence is "read SR then read DR". I read ISR (in `sr`), then again in the loop, then read RDR. Fine.

Actually, hmm: is the `while (RXNE)` wait needed/harmful? If RXNE is stuck (e.g., DMA disabled), we spin 1000 iterations then proceed. It's a safety net. But note: if a byte IS in RDR pending DMA, waiting for it to be DMA'd is right. I'll keep it with a comment.

ORE handling: On ORE, a byte was lost. We can't clear ORE without the SR/DR sequence either (ORE clear = same sequence, or... RM0090: ORE is cleared by the read-to-USART_SR followed by read-to-USART_DR sequence). Since we do that on IDLE anyway, ORE will be cleared then. I'll just count it. Keep it simple: count overruns in a stats variable.

Wait, careful about ORE + DMA: with DMA enabled, when ORE occurs, RXNE stays 1 and the DMA... RM says in ORE case the shift register is overwritten and data is lost; RXNE remains set? Actually ORE: "the data in the shift register is corrupted, the other byte to be read is lost... An additional byte was received... The ORE bit is set". With DMA, after ORE the DMA may still get RXNE. It's a known messy area. Just count and move on.

Now `uart_rx_available` and `uart_rx_read`:

```c
size_t uart_rx_available(void)
{
    return (size_t)(rx_head - rx_tail);
}

size_t uart_rx_read(uint8_t *dst, size_t max)
{
    if (max == 0) return 0;

    /* The last byte of a frame can still be inside the DMA/UART pipeline
       when the IDLE ISR ran, so top up the ring here.  rx_drain() touches
       rx_dma_tail, which the ISRs also touch -> serialise it. */
    uint32_t pm = __get_PRIMASK();
    __disable_irq();
    rx_drain();
    if (!pm) __enable_irq();

    uint32_t n = rx_head - rx_tail;
    if (n > (uint32_t)max) n = (uint32_t)max;
    if (n == 0) return 0;

    uint32_t idx = rx_tail & RX_RING_MASK;
    uint32_t first = RX_RING_SZ - idx;
    if (first > n) first = n;
    memcpy(dst, &rx_ring[idx], first);
    if (n > first) memcpy(dst + first, &rx_ring[0], n - first);

    __DMB();                     /* data reads before the index update */
    rx_tail += n;
    return (size_t)n;
}
```
Hmm: `__DMB()` before updating tail — we want the consumer's reads of ring[] to complete before we publish the new tail to the producer. On Cortex-M4, out-of-order? M4 is in-order, so loads complete before the store retires... but the store buffer / write buffer could allow the store to be observed before the loads complete? For a single master with no cache, and the producer being the DMA (different master) — the DMA only reads/writes rx_dmabuf, not rx_ring. And the producer (ISR) reads rx_tail. Ordering matters for: consumer reads ring[i] then writes rx_tail; producer reads rx_tail then reads/writes ring[i]. If the producer sees the new rx_tail before the consumer's reads are done... The consumer's reads are done long before; but architecturally a DMB is the safe thing. Also for the producer side: ISR writes ring[i] then writes rx_head; a DMB between them ensures the DMA... no, the CPU wrote them. Another observer (the consumer CPU) reading rx_head then ring — on M4 in-order single core, program order is preserved for the same master; but different masters (DMA writing rx_dmabuf, not rx_ring). So DMBs are mostly belt-and-braces. I'll include them with a brief comment and note they're cheap/defensive. Good.

Also `if (!pm) __enable_irq();` — using PRIMASK save/restore is nicer: `__set_PRIMASK(pm)`. I'll use that:
```c
uint32_t pm = __get_PRIMASK();
__disable_irq();
rx_drain();
__set_PRIMASK(pm);
```
Cleaner and handles nested-critical-section correctly.

Hmm, but is disabling interrupts in the consumer acceptable for a "lock-free" API? The user asked for "safe to call from main loop while interrupts fire" and "lock-free SPSC". Disabling IRQs briefly is not lock-free strictly. Let me reconsider whether I can avoid it.

Option: Make the drain ISR-only, and solve the "trailing byte" problem differently. The trailing-byte problem: at IDLE, a byte may be in RDR not yet DMA'd, so NDTR hasn't decremented for it. Actually wait — is that true? Let's think. IDLE is detected when the line has been idle for one frame time after the stop bit. The received byte is in RDR (RXNE=1) until the DMA reads it. The DMA request fires as soon as RXNE=1 and it will service it within a handful of cycles (bus arbitration). The IDLE interrupt fires after the IDLE flag is set, which is after the stop bit + 1 frame time of idle... no wait: IDLE is set when an idle frame is detected, i.e., after the previous frame's stop bit and then... Let me get this right: The IDLE flag is set when the line stays idle for a full frame period after the last received character. So IDLE is set ~1 frame time (87 µs) after the last byte's stop bit. The DMA will have taken that byte within nanoseconds. So **at IDLE time, NDTR already accounts for the last byte**. 

Hmm, but there's a subtlety: "RxNE pending DMA request" — the DMA might be busy with a burst or higher-priority stream. Worst case delay is maybe a few hundred cycles. Still way under 87 µs. So in practice, no trailing byte issue at IDLE.

But: what about the *very* last byte when the sender stops mid-frame? Not applicable.

Another subtlety: the DMA request could be blocked if the DMA stream is disabled or if there's an error. Edge case.

So actually, the consumer-side drain may be unnecessary! Because:
- Every byte that lands in rx_dmabuf either (a) triggers HT/TC → drain, or (b) is followed by IDLE (end of frame) → drain.
- Any byte written but not yet drained will be picked up by whichever comes next. The only window where data sits undrained is between "byte written to dmabuf" and "next HT/TC/IDLE". If the frame is complete, IDLE comes. So after the frame completes + IDLE ISR, everything is in the ring. 

Wait, but what if the consumer wants data *before* IDLE arrives? E.g., a protocol where the responder waits for a request and then replies. The consumer calls uart_rx_read() and blocks/waits for data. If the master sends 4 bytes and stops, IDLE fires ~87 µs later and the data appears. Fine — that's inherent to IDLE framing.

But there's a nasty case: continuous back-to-back streaming where no IDLE ever occurs and... no, HT/TC fire.

Another case: exactly 128 bytes arrive and then the line goes idle. HT fires at 128 → drain. IDLE fires → drain (n=0). Fine.

Another case: the sender sends bytes slowly, one at a time with gaps > 1 frame time. Each gap → IDLE → drain. Fine.

So the trailing-byte concern is mostly theoretical. But there IS one real race: **the IDLE ISR reads NDTR while a DMA request for the last byte is still pending.** As argued, essentially impossible timing-wise, but a defensive re-check is cheap. 

Hmm, and another real one: what if the DMA writes a byte *between* the IDLE flag being set and the ISR reading NDTR? That would require a byte arriving during that window, which requires the line to have gone idle and then a new byte to fully arrive — ≥ 87 µs later. Not possible.

What about: byte N's DMA transfer completes and decrements NDTR; then IDLE fires. NDTR is correct. ✓

OK so I can make the API purely lock-free: `uart_rx_read()` just reads the ring. And I can additionally offer an optional `uart_rx_flush()` that the user can call if they want to force a drain (documented as ISR-context-or-critical-section). Hmm, but then a user might need it.

Hmm, but there's still a scenario worth covering: what if the user wants low-latency reads without waiting for the full idle time? Not our problem.

But here's a scenario that DOES need consumer-side drain: **the DMA is mid-transfer and the IDLE interrupt was never enabled/enough**... no.

And another: **the very first bytes** — if the DMA/UART init races. No.

Decision: I'll make the public API strictly lock-free (no critical section), and explain that IDLE guarantees the flush, plus provide an *optional* `uart_rx_flush_now()` that does the critical-section drain for users who want to squeeze out the last in-flight byte (e.g., before switching to TX or entering low-power). That's a nice, defensible design and directly addresses "lock-free SPSC". I'll mention the trailing-byte reasoning in the explanation. Hmm — but I earlier wanted to be safe. Let me include `uart_rx_poll()` as a documented optional API that does the IRQ-masked drain, and mention in the explanation why it's normally unnecessary. Good compromise. Actually, to keep the API surface as requested, I'll add it but clearly mark it optional.

Hmm, wait. Let me reconsider one more time. There's a subtle but REAL case where consumer-side drain matters: **NDTR is read at IDLE, but the DMA's FIFO.** On STM32F4 DMA in peripheral→memory mode with PSIZE=byte, MSIZE=byte, the DMA may hold data in its FIFO... The FIFO is filled from the peripheral and flushed to memory. For byte-sized transfers, the FIFO threshold default (full, 4 words?) — if FTH is set to "full" and the transfer is only 1 byte, does the DMA write it to memory? RM0090 says: for byte-peripheral/byte-memory configurations, the FIFO threshold should be set to less than 3/4 full or... Actually RM0090 5.3.4: "FIFO threshold configuration... it is advised to use... When the peripheral data size is equal to the memory data size and the transaction is complete, the FIFO is automatically flushed." There's a note that at the end of a transfer the remaining FIFO content is flushed automatically (for normal mode). For circular mode... Hmm, in circular mode the FIFO is not flushed at "end" because there is no end. But the DMA writes to memory whenever the FIFO reaches the threshold or when a new item arrives? 

This matters for the IDLE case: if the DMA has fetched a byte into its FIFO but not yet written it to memory, NDTR would already be decremented (NDTR decrements on fetch from peripheral, I believe) but the byte isn't in memory yet → we'd copy stale data! That's a real hazard.

RM0090 says: "The number of remaining data items to be transferred in the channel is decremented when a data transfer occurs" — hmm, actually NDTR decrements when data moves from FIFO to memory? Or on fetch? I believe NDTR decrements when the DMA performs the memory write... Let me think about the FIFO: DMA fetches from source into FIFO, and writes from FIFO to destination when the FIFO level >= threshold. NDTR is decremented... The reference manual: "The DMA is event-driven... Each time an item is transferred, the number remaining (NDTR) is decremented." And there's a known note: "when the FIFO is not full and the threshold is not reached, data may remain in the FIFO."

The safest configuration for byte-level UART RX on F4 DMA: set PSIZE = byte, MSIZE = byte, and FTH = "less than 3/4 full"? Hmm. Actually the common recommendation: for peripheral-to-memory with PSIZE=byte, MSIZE=byte, set the FIFO threshold to full (or the default) — and RM says the FIFO content is flushed when the stream is disabled or on transfer complete. Hmm, but for circular + IDLE, we need the FIFO flushed.

Hmm, this is a real, known gotcha. Let me think about what actually happens: STM32F4 DMA FIFO is 4 words (16 bytes) per stream. Data path: peripheral read → FIFO write; FIFO read → memory write. The FIFO threshold FTH determines when the FIFO is drained to memory. If PSIZE=MSIZE=byte and FTH=full (4 words = 4 items? "greater than 1/4, 1/2, 3/4, full"), then for a single byte, the FIFO would hold it and not write to memory until 4 bytes accumulate? That would break byte-at-a-time RX badly... but in practice UART RX with F4 DMA works fine byte by byte. 

I recall the resolution: RM0090 5.3.4 "FIFO threshold configuration": "...the FIFO controller manages both source and destination transfers. Data are prescaled from the source width (PSIZE) to the FIFO entry size (FTH config * 4)..." and importantly: "**When the source is a peripheral and the peripheral data size is equal to the memory data size, ... it is recommended to set the FIFO threshold to less than 3/4 full? " Hmm.

Actually, the well-known statement in RM0090 (and AN4031?) is: "**It is recommended to configure the FIFO threshold to 'less than 1/2 full' or use the default when the peripheral and memory transfers are not aligned**"... 

And crucially, there IS a documented behavior: "when the DMA is configured in circular mode and the FIFO contains data that has not been transferred, the IDLE event..." Hmm.

Let me instead recall the practical answer that everyone uses: For UART RX on STM32F4 with DMA, people set:
```
hdma.Init.PeriphInc = DISABLE;
hdma.Init.MemInc = ENABLE;
hdma.Init.PeriphDataAlignment = DMA_PDATAALIGN_BYTE;
hdma.Init.MemDataAlignment = DMA_MDATAALIGN_BYTE;
hdma.Init.Mode = DMA_CIRCULAR;
hdma.Init.FIFOMode = DMA_FIFOMODE_DISABLE;
hdma.Init.FIFOThreshold = DMA_FIFO_THRESHOLD_FULL;
hdma.Init.MemBurst = DMA_MBURST_SINGLE;
hdma.Init.PeriphBurst = DMA_PBURST_SINGLE;
```
With FIFOMode_DISABLE, the FIFO acts as a direct-path buffer (FTH irrelevant / bypassed): "When FIFOMODE is disabled, ... the FIFO is bypassed?" Hmm, RM: "FIFOMODE: ... When the FIFO control bit is cleared, the FIFO is used with the default threshold"? 

I believe with FIFOMODE=0, the DMA uses the direct mode internally: data goes peripheral → (FIFO bypassed) → memory, one item at a time. That's the safe configuration for byte transfers and it's what everyone uses. So NDTR decrements as each byte is written to memory. 

So: set `DMA_SxCR` with FIFOMODE cleared (bit 17? whatever the macro is: `DMA_SxCR_FIFOMODE`? hmm) — HAL's `DMA_FIFOMODE_DISABLE` = 0. So just don't set the bit. Since default after reset is 0, and I'll write CR from scratch, FIFOMODE=0. And I'll set FCR FTH to full explicitly? With FIFOMODE=0, FCR is... I'll just set FTH = full via `DMA_SxFCR_FTH_Full`? Hmm, macro naming. I'll skip configuring FCR and note "FIFOMODE=0 (default) → FIFO is bypassed, NDTR tracks memory writes exactly; this is the configuration you want for byte-wise UART RX."

Hmm, is "FIFO bypassed" accurate? RM0090: "5.3.4 FIFO threshold configuration ... When the FIFO is disabled (FIFOMODE=0 in DMA_SxCR), ... " I'm not 100% sure of the wording. Let me phrase it as: "FIFOMODE=0 (reset value): each peripheral request produces exactly one memory write and one NDTR decrement, so NDTR is an exact byte count of what is in rx_dmabuf. This is what you want for byte-wise UART RX; with FIFOMODE=1 and a large FIFO threshold, NDTR can run ahead of what has actually reached memory and the IDLE flush would copy stale bytes." That statement is defensible and captures the practical wisdom. I'm reasonably confident this is right — I recall that in FIFO mode with byte PSIZE/MSIZE, you must set FTH appropriately, and that NDTR relates to FIFO items. Good.

I'll also mention MBURST/PBURST single.

Now, DMA init code (register level):

```c
void uart_rx_init(void)
{
    /* 1. clocks */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN | RCC_AHB1ENR_DMA2EN;
    RCC->APB1ENR |= RCC_APB1ENR_USART2EN;

    /* 2. PA2/PA3 -> AF7 (USART2) */
    GPIOA->MODER |= (3u << (2*2)) | (3u << (2*3));   /* hmm: AF = 10b = 2 */
```
MODER encoding: 00=input, 01=output, 10=alternate, 11=analog. So AF = 2. For pin 2: bits [5:4] = 2 → `2u << 4`. Pin 3: bits [7:6] = 2 → `2u << 6`. So `GPIOA->MODER = (GPIOA->MODER & ~((3u<<4)|(3u<<6))) | (2u<<4) | (2u<<6);`

OSPEEDR: set to e.g. 0b01 (medium) or high: `GPIOA->OSPEEDR |= (3u<<4)|(3u<<6)` — not strictly needed but harmless. Actually for 115200 not needed. I'll set high for good measure? Keep it minimal: I'll set them anyway with a comment "not required at 115200".

PUPDR: pull-up on RX (and TX): `GPIOA->PUPDR |= (1u<<4)|(1u<<6)` (01 = pull-up).

AFRL: pins 0-7 → AF7. Pin2 nibble at bits [11:8], pin3 at [15:12].
```c
GPIOA->AFRL = (GPIOA->AFRL & ~(0xFu<<8)) | (7u<<8);
GPIOA->AFRL = (GPIOA->AFRL & ~(0xFu<<12)) | (7u<<12);
```

3. USART: 
```c
    RX_UART->CR1 = 0;                       /* disable while configuring */
    RX_UART->BRR = (RX_PCLK + RX_BAUD/2) / RX_BAUD;   /* OVER8 = 0 */
    RX_UART->CR2 = 0;                       /* 1 stop bit */
    RX_UART->CR3 = USART_CR3_DMAR;          /* DMA requests on RX   */
                                       /* + IDLE interrupt      */
    RX_UART->CR1 = USART_CR1_RE | USART_CR1_RXNEIE? ... | USART_CR1_IDLEIE | USART_CR1_TE | USART_CR1_UE | USART_CR1_M?;
```
8-bit word length = M=0 (default). So no M bit needed. Enable: RE | IDLEIE | UE. Also TE if we want TX (the user only asked for RX; I'll enable TE optionally — I'll include TE and note it, or leave TE out and mention). I'll leave TX out but mention `USART_CR1_TE` if needed. Hmm, better to keep the driver RX-only as asked; I'll add a comment.

Order matters: set DMAR before enabling RE? RM says: "the DMAR bit must be set before enabling the DMA... " Actually recommended sequence: configure DMA stream, enable it, then set DMAR/IDLEIE, then RE, then UE. Also: "It is recommended to write the DMA controller destination address and the remaining amount of data before enabling the USART DMA request"? I'll do: DMA stream configured + enabled → USART CR3 DMAR + IDLEIE → CR1 RE|UE. And note the "set DMAR after the stream is enabled" guidance.

Also should clear pending flags: `RX_UART->ICR`? no. Write `RX_UART->ISR = 0`? Can't clear by writing. Just don't worry; or read ISR/RDR once at init to clear stale flags. I'll do a "dummy read" at init: `volatile uint32_t t = RX_UART->ISR; (void)RX_UART->RDR;` — safe at init since DMA hasn't started. Hmm, that could be confusing. I'll skip or mention briefly.

4. DMA stream:
```c
    DMA_Stream_TypeDef *s = RX_DMA;
    s->CR = 0;                     /* must be 0 to (re)configure */
    while (s->CR & DMA_SxCR_EN) {}
    s->PAR  = (uint32_t)&RX_UART->RDR;
    s->M0AR = (uint32_t)rx_dmabuf;
    s->NDTR = RX_DMABUF_SZ;
    s->FCR  = 0;                   /* FIFOMODE=0, single bursts, FTH don't care */
    s->CR   = RX_DMA_CH                 /* channel 4 */
            | DMA_SxCR_DIR_P2M?  ...
            | DMA_SxCR_CIRC
            | DMA_SxCR_MINC
            | DMA_SxCR_PINC? no
            | DMA_SxCR_PSIZE_8BIT?  (0)
            | DMA_SxCR_MSIZE_8BIT?  (0)
            | DMA_SxCR_PL_1? 
            | DMA_SxCR_TCIE | DMA_SxCR_HTIE;
    NVIC_EnableIRQ(DMA2_Stream2_IRQn);
    s->CR |= DMA_SxCR_EN;
```
For DIR: `DMA_SxCR_DIR_P2M`? HAL: `DMA_DIR_PERIPHERAL_TO_MEMORY` and `DMA_CCR_DIR`? The F4 register bit is DMA_SxCR_DIR (2 bits): 00 = memory→peripheral? Hmm, actually: DIR: 00 = Peripheral-to-memory? Let me recall HAL: 
```c
#define DMA_DIR_PERIPHERAL_TO_MEMORY  ((uint32_t)0x00000000U)
#define DMA_DIR_MEMORY_TO_PERIPHERAL  (DMA_SxCR_DIR_1)
#define DMA_DIR_MEMORY_TO_MEMORY      (DMA_SxCR_DIR_1 | DMA_SxCR_DIR_0)
```
Hmm, I think in the F4 HAL: `#define DMA_DIR_PERIPHERAL_TO_MEMORY ((uint32_t)0x00000000U)`. Hmm, but I also recall `DMA_SxCR_DIR_0` meaning P2M. RM0090: DIR[1:0]: 00: peripheral-to-memory? Hmm, I recall 01 = memory-to-peripheral, 10 = memory-to-memory, 00 = peripheral-to-memory. Yes I'm fairly confident: **DIR = 00 → peripheral-to-memory**. So for RX, DIR bits = 0. 

So I can just write `/* DIR = 00 : peripheral -> memory (reset value) */`. 

For PSIZE/MSIZE: 00 = 8-bit. Default 0. So I can omit and note "8-bit/8-bit are the reset values (00)". But being explicit is better for readability. I'll use explicit shifts with a comment? Risky. I'll use macro names where I'm confident:
- `DMA_SxCR_MINC` (bit 18) — confident.
- `DMA_SxCR_PINC` (bit 19) — confident.
- `DMA_SxCR_CIRC` (bit 20) — confident.
- `DMA_SxCR_DIR_0/1` — bits 21:20? Hmm, if CIRC is 20 then DIR can't be 21:20. 

Ugh, conflicts. Let me settle DMA_SxCR bit layout properly. I'll reason from a known HAL define I'm more sure about: `DMA_SxCR_EN` = bit 0 (very confident, `__HAL_DMA_ENABLE` does `SET_BIT(hdma->Instance->CR, DMA_SxCR_EN)`).

And I'm confident about `DMA_SxCR_CT` (current target) being bit 27 and `DMA_SxCR_DBM` (double buffer mode) bit 26, `DMA_SxCR_PFREEA`/`PFCTRL` bit 25? and CHSEL bits 25:22? Hmm.

Let me try to recall the RM0090 DMA_SxCR figure text order (MSB→LSB):
```
31      30:27?  
Reserved | TFCTRL? 
```
Alternative: I recall this listing from stm32f4xx_hal_dma.h:
```c
#define DMA_SxCR_CHSEL_Pos       (25U)
#define DMA_SxCR_CHSEL           (0x7UL << DMA_SxCR_CHSEL_Pos)  /* 0x0E000000 */
```
Hmm, CHSEL is 3 bits in F4 (channels 0-7) → `DMA_SxCR_CHSEL` bits 25:23? and PFCTRL bit 25? conflict again.

OK: I'm going to avoid ALL uncertain bit macros by using explicit numeric values that I derive... no, I can't derive them reliably.

Best solution: **Use the LL HAL for the DMA stream programming** (user允许 LL), or **use HAL-style macro names and add a prominent note**: "The register/field names below are the ST CMSIS/HAL names for STM32F4; if your header spells them differently the mapping is 1:1."

Actually, you know what — there's a much better solution for the answer's robustness: **write the DMA/UART bring-up using the well-known HAL-independent field names but present them as a small, clearly-marked "portability layer" at the top**, e.g.:

```c
/* ---- portability: ST CMSIS names for the bits we touch ----------------
   If you compile against a header that spells these differently, only
   this block needs editing.  Values are the STM32F4 (RM0090) ones.      */
```
and inside put the macro usages. That way any naming discrepancies are localized to one block, which is honest and helpful. I'll do that. And for the values I'm confident about I'll put the numeric bit positions in comments; for ones I'm not, I'll just use the name. Hmm, mixing confident and unconfident numbers looks bad. I'll just use names without numeric values, and add the note.

Hmm, but actually — maybe I'm overthinking. Let me reconsider: the user asked for a driver. They will adapt it to their part. What matters most is the *algorithm* (write position, wraparound, lock-free structure), which I should nail. The register init should be plausible and clearly labeled. I'll write it cleanly with CMSIS names, add a note that names come from stm32f407xx.h / stm32f4xx_hal_dma.h, and focus the prose on the algorithm. I'll also mention the LL alternative in one line.

Actually, let me reduce risk differently: for the DMA CR I'll build it from named macros that I'm most confident exist:
`DMA_SxCR_EN`, `DMA_SxCR_MINC`, `DMA_SxCR_CIRC`, `DMA_SxCR_TCIE`, `DMA_SxCR_HTIE`, `DMA_SxCR_PL_1` (hmm), `DMA_SxCR_PSIZE_8BITS`? 

The HAL F4 defines (stm32f4xx_hal_dma.h):
```c
#define DMA_SxCR_MBURST_Pos
#define DMA_SxCR_PBURST_Pos
#define DMA_SxCR_PL_Pos
#define DMA_SxCR_PINCOS_Pos
#define DMA_SxCR_MSIZE_Pos
#define DMA_SxCR_PSIZE_Pos
#define DMA_SxCR_MINC_Pos
#define DMA_SxCR_PINC_Pos
#define DMA_SxCR_CIRC_Pos
#define DMA_SxCR_DIR_Pos
#define DMA_SxCR_PFCTRL_Pos
#define DMA_SxCR_CT_Pos
#define DMA_SxCR_DBM_Pos
#define DMA_SxCR_TEIE_Pos
#define DMA_SxCR_HTIE_Pos
#define DMA_SxCR_TCIE_Pos
#define DMA_SxCR_EN_Pos
#define DMA_SxCR_CHSEL_Pos
```
and value macros like `DMA_SxCR_MSIZE_8BIT`, `DMA_SxCR_PSIZE_8BIT`? Hmm, I recall `DMA_MSIZE_8BITS`? In HAL there's `DMA_MDATAALIGN_BYTE` = 0. 

Given PSIZE=MSIZE=0 (8-bit) is the reset value and DIR=0 is P2M... wait is DIR=0 P2M? If I'm not sure, I could just not rely on it: I'll set the whole CR explicitly = 0 first, then OR in only the bits I need, and add a comment stating the assumption for DIR ("DIR=00 → peripheral-to-memory, which is the reset value"). If DIR=00 were M2P, the code obviously wouldn't work and the user would flip it — but I want to be right. 

Let me try to recall RM0090 DMA_SxCR DIR field: "DIR[1:0]: Directory bit. These bits are set and cleared by software. ... 00: memory-to-peripheral? or peripheral-to-memory?" 

Hmm. I have a memory of STM32 code: `DMA_SxCR_DIR_0` used for "peripheral to memory"? And HAL: 
```c
#define DMA_DIR_PERIPHERAL_TO_MEMORY      ((uint32_t)0x00000000U)
```
Hmm, but I also have a competing memory:
```c
#define DMA_DIR_PERIPHERAL_TO_MEMORY  DMA_SxCR_DIR_0
```
I'm going to go with **00 = peripheral-to-memory** because I'm fairly confident that in the F4 the default/reset direction is "memory to peripheral"? Hmm, that doesn't help.

Hmm, let me think about the F1 for comparison: In STM32F1's DMA_CCR, DIR bit: 0 = read from peripheral, write to memory (i.e., 0 = P2M); 1 = M2P. And F4 kept similar semantics with 2 bits. I'm fairly confident F4 DIR: 00 = P2M, 01 = M2P, 10 = M2M. Hmm, but wait, I have a distinct memory of RM0090 saying "01: Peripheral-to-memory"? 

Let me try to recall the LL: `LL_DMA_CONFIGURE...` `LL_DMA_DIRECTION_PERIPH_TO_MEM = 0x00000000`? In stm32f4xx_ll_dma.h:
```c
#define LL_DMA_DIRECTION_PERIPH_TO_MEM    (0x00000000u)
#define LL_DMA_DIRECTION_MEM_TO_PERIPH    (DMA_SxCR_DIR_1)
#define LL_DMA_DIRECTION_MEM_TO_MEM       (DMA_SxCR_DIR_1 | DMA_SxCR_DIR_0)
```
Yes! I'm now reasonably confident this is it: PERIPH_TO_MEM = 0. Good, I'll use DIR = 0 and comment it. 

Hmm, one more: I have a nagging memory of `DMA_SxCR_DIR_0` = peripheral-to-memory in some family (F7?). For F7 (RM0385) DIR: 00 = peripheral-to-memory? Same lineage. OK, going with 0. I'll note "00 = peripheral→memory".

For CHSEL: I'll use `DMA_SxCR_CHSEL_4` if it exists... The HAL defines `DMA_SxCR_CHSEL_0..7`? I think `DMA_SxCR_CHSEL` values are like `DMA_SxCR_CHSEL_4`. Hmm, in HAL F4 there's `HAL_DMA_MAX_CHANNEL`? and `DMA_SxCR_CHSEL_7`. I'll write `DMA_SxCR_CHSEL_4  /* Channel 4 = USART2_RX */` and note it. Risk accepted; it's in the portability block.

Hmm, alternatively, to eliminate CHSEL risk, I could mention "Channel 4 for USART2_RX — see the DMA request mapping table in RM0090". I'll put it in the portability block as a comment.

OK. Also NVIC priority grouping: `NVIC_SetPriorityGrouping`? I'll just call `NVIC_SetPriority(IRQ, n)` and `NVIC_EnableIRQ`. Note: recommend DMA IRQ priority >= UART IRQ priority? Think: The IDLE ISR reads NDTR; if the DMA TC/HT ISR is more urgent it could preempt... doesn't matter since both call the same drain and it's the same context. Actually if HT ISR preempts IDLE ISR, both run drain() — reentrancy! If HT fires while IDLE's drain is in progress, and both are the same IRQ? No, different IRQs (DMA2_Stream2_IRQn vs USART2_IRQn). If DMA2_Stream2_IRQn has higher preempt priority than USART2_IRQn, the DMA ISR can preempt the USART ISR *in the middle of rx_drain()*, and both touch rx_dma_tail → corruption!

This is an important point. Solutions:
- Set both IRQs to the same priority → no preemption between them. Simple and correct. ✓
- Or make drain reentrant-safe.

I'll set both to the same priority (6,6) and explain why: "rx_drain() is not reentrant; keep the two interrupt sources at equal priority (or disable one around the other) so they can never nest." Good catch — worth calling out.

Alternatively, give DMA the higher priority and protect drain with PRIMASK inside the ISR too. Equal priority is simpler. But note: with equal priority, if both are pending, they serialize — fine.

Hmm, but there's a subtlety: the USART IRQ and DMA IRQ at the same priority — the DMA HT/TC won't preempt the UART IDLE handler. Correct.

Now, about `uart_rx_read` being called from main loop while ISRs fire: the ring's producer index is volatile and 32-bit; consumer reads it once into a local. ✓

Let me also think: should `uart_rx_available()`/`uart_rx_read()` be usable from an ISR too? Not needed.

One more: **alignment** — rx_dmabuf aligned to 4 (and 32 for good measure). Not strictly needed for byte transfers.

Let me now also double check the drain() correctness for the TC case in more depth, including the possibility that between TC and the ISR reading NDTR, the DMA wraps again? Only if 256 bytes pass, impossible.

What if the DMA TC flag is set and, before the ISR runs, the DMA has written 200 more bytes? Then NDTR = 56, w = 200. tail = 128 (from HT). n = (200-128) = 72. Correct — bytes 128..199 moved. ✓ And bytes 200..255 still pending, will be picked up by the next event or the next drain. But wait — will they? The DMA will wrap to 0 and write 0..? and eventually hit HT again at 128 → drain → picks up 200..255 plus more. ✓ Unless the stream ends (it won't; circular). And IDLE will catch it. ✓

Now, one potential issue: **the DMA buffer being overwritten before drain if the consumer... ** no, drain is ISR-driven and runs promptly. The only risk is if interrupts are disabled for > 128 byte-times. At 115200, 128 bytes = 11 ms. Fine. I should mention: "don't disable interrupts for longer than half a DMA buffer period."

Also: what if rx_drain drops data because the ring is full? We should count it. I'll add a `volatile uint32_t rx_dropped;` counter. Nice touch for diagnostics.

Also mention: `rx_head`/`rx_tail` as uint32_t wrap after 4 GiB; unsigned subtraction handles it. ✓

Let me write the final code now, complete and tidy.

Also add a `uart_rx_init` that also flushes state (rx_dma_tail = 0, rx_head = rx_tail = 0).

Let me write:

```c
/* =====================================================================
 *  uart_rx.c  --  STM32F4  USARTx RX  ->  DMA circular  ->  SPSC ring
 *
 *  USART2 / PA2-TX PA3-RX / DMA2 Stream2 Channel4 / 115200 8N1
 *  No HAL, no CubeMX.  Register access through the CMSIS device header.
 * ===================================================================== */
```

I'll write the whole thing.

For the ISR flag names, let me pick: `DMA_LISR_TCIF2`, `DMA_LISR_HTIF2`, `DMA_LISR_TEIF2`, `DMA_LISR_FEIF2`, and clear bits `DMA_LIFCR_CTCIF2` etc. And note in the portability block. I'll add a comment: "streams 0..3 report in DMA_LISR, 4..7 in DMA_HISR; stream 2 → LISR".

Let me write the portability block containing everything risky:

```c
/* ---------------------------------------------------------------------
 * Portability block: the only place that knows ST register/field names.
 * Names below are the ST CMSIS ones for STM32F4 (stm32f407xx.h +
 * stm32f4xx_hal_dma.h).  Everything else in this file is portable.
 * --------------------------------------------------------------------- */
#define RX_UART           USART2
#define RX_UART_IRQn      USART2_IRQn
#define UART_RDR          RX_UART->RDR      /* (F1: DR, F4: RDR) */
#define UART_ISR_IDLE     USART_ISR_IDLE
#define UART_ISR_RXNE     USART_ISR_RXNE
#define UART_ISR_ORE      USART_ISR_ORE
#define UART_CR1_RE       USART_CR1_RE
#define UART_CR1_IDLEIE   USART_CR1_IDLEIE
#define UART_CR1_UE       USART_CR1_UE
#define UART_CR3_DMAR     USART_CR3_DMAR

#define RX_DMA            DMA2_Stream2      /* stream pointer, F4 CMSIS */
#define RX_DMA_IRQn       DMA2_Stream2_IRQn
#define DMA_LISR          DMA2->LISR        /* streams 0..3 */
#define DMA_LIFCR         DMA2->LIFCR
#define DMA_TCIF          DMA_LISR_TCIF2
#define DMA_HTIF          DMA_LISR_HTIF2
#define DMA_TEIF          DMA_LISR_TEIF2
#define DMA_FEIF          DMA_LISR_FEIF2
...
```
Hmm, `#define DMA_LISR DMA2->LISR` conflicts with using `DMA_LISR_TCIF2`. Fine, different names. But I named the macro `DMA_LISR` and also use `DMA_LISR_TCIF2` — no conflict.

Hmm, this portability block is getting long. Maybe simpler: just use the names inline with a single note at the top. I think a short portability block for the handful of genuinely variable things (stream pointer spelling, flag macro spelling) is good engineering and shows care. But it adds length. Let me do a moderate version: use names inline, and put one comment block at the top saying "register/field names are ST CMSIS names for STM32F407; the only things you'll need to touch when porting are marked with [port]". And mark those spots with `[port]` comments. That's cleaner than a big block. I'll do that.

Now writing final answer.

Structure:
- Brief design summary + ASCII diagram.
- Full code.
- "How the DMA write position is computed" section.
- "Wraparound" section with concrete example table.
- "Why this is safe / lock-free" section (memory model, single writer, monotonic counters, 32-bit atomicity, DMB).
- Gotchas list (IDLE clear, equal IRQ priorities, NDTR/FIFO mode, min interrupt-disabled time, ring sizing constraint, drop counter, ORE).

Keep it tight but complete. Use headers and a table for the wraparound example.

Let me draft the wraparound worked example:

Buffer 256 B. Suppose:
- t0: NDTR=256 → w=0, tail=0, n=0.
- 100 bytes arrive, line goes idle: NDTR=156 → w=100, tail=0, n=100 → copy dmabuf[0..99], tail=100.
- Next frame: 200 bytes arrive in one burst, no idle in between.
  - At 128 total in this pass? Careful: the pass started at 0 (NDTR was 256 at reset, we drained at 100 leaving tail=100, DMA continues at 100). DMA writes 100→255 (156 bytes), wraps to 0, writes 0→43 (44 bytes) → total 200. At the wrap point, TC fires: DMA has written 156 bytes since wrap... let's compute when HT fires: HT fires when NDTR goes 128→127, i.e., when w=128. At that moment, bytes written since tail=100: 100→127 = 28 bytes. So drain copies 28 bytes, tail=128.
  - Then DMA writes 128→255, TC fires when w wraps to 0. ISR latency: NDTR might be 253 → w = 3. tail=128. n = (3-128) & 255 = 131. Copy dmabuf[128..255] (128 B) + dmabuf[0..2] (3 B) = 131 B. tail = (128+131)&255 = 3. ✓
  - Then IDLE fires: NDTR = 256-44+... hmm after TC the DMA keeps going; total bytes in this pass = 200, so w = 44, NDTR = 256-44 = 212. n = (44 - 3) & 255 = 41. Copy dmabuf[3..43]. tail = 44. Total moved: 28+131+41 = 200 ✓. 

That's a great worked example. I'll include a condensed version.

Also mention: the invariant `n = (w - tail) & MASK` is only unambiguous because `n < 256` always holds — guaranteed because we drain at every half-transfer, so tail trails w by at most ~128+latency bytes. That's the key reason for enabling HTIE. Good point to make explicit.

And: why not just use `(w - tail)` without mask? Because of wrap. And why not track a separate "pass counter"? Because NDTR gives it to us for free.

Also: why read NDTR once (not twice)? Because reading twice could give different values; and we must snapshot w before computing n. Also NDTR is 32-bit aligned → single load.

Also: `RX_DMABUF_SZ - NDTR` — NDTR could momentarily be... at reset NDTR=0 until programmed. We program before enabling. Also, note: NDTR = 0 in circular mode never persists (reloads). ✓

Edge: what if NDTR reads 0 because the DMA just reloaded and hasn't... In circular mode, when TC occurs NDTR reloads to 256 immediately. So NDTR ∈ [1,256]. w = (256 - NDTR) & 255: NDTR=256 → 0 ✓; NDTR=1 → 255 ✓; NDTR=0 would give 0 (would mean 256 written) — can't happen. Actually if NDTR could read 0 we'd get w=0 which is correct-ish (256 bytes written → w=0). Since we mask, 256-0=256 & 255 = 0. So even NDTR=0 maps to 0 correctly! Nice — the masking makes it self-consistent. Worth a one-liner.

Let me also handle: `rx_dma_tail` type uint16_t but masked with 255 → fine.

Now the final code. Let me write it out properly.

```c
/* ============================================================================
 *  uart_rx.c   STM32F4 UART receiver: DMA-circular + IDLE framing + SPSC ring
 *
 *      USART2_RX --+--> DMA2 Stream2 (circular, 256 B) --+--> SPSC ring 512 B
 *                   HT/TC/IDLE interrupts -> rx_drain()   +--> uart_rx_read()
 *
 *  Producer thread : the DMA + the three interrupt handlers (they never nest)
 *  Consumer thread : main loop
 *  No locks, no critical sections on the fast path.
 * ========================================================================= */

#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include "stm32f407xx.h"          /* CMSIS device header */
```

Then config, state, init, drain, ISRs, API.

I need `__get_PRIMASK` etc. from core_cm4.h — included via stm32f407xx.h. And `__DMB()`.

Let me write it all out.

One more consideration on `uart_rx_read` and the ring-full drop policy: I drop the OLDEST data (advance rx_tail). Alternative: drop the NEWEST. For most protocols (e.g., parsing frames), dropping the oldest is usually wrong — you'd rather keep the beginning and drop the tail? Actually for a stream parser, dropping the oldest corrupts the frame either way. Common embedded choice: drop newest (keep what's already queued, since the consumer is about to read it). Hmm. I'll drop the oldest and note the alternative, and expose rx_dropped. Actually let me reconsider: if the ring is full, the consumer is stalled. Keeping the oldest means the consumer sees a contiguous stream from the oldest point; dropping the oldest means it sees data starting mid-stream. Either way a frame is broken. I'll drop oldest (more typical for "latest data wins" telemetry) and document it. Fine.

Let me write out the code fully now.

```c
/* ---------------------------------------------------------------- config */
#define RX_BAUD            115200u
#define RX_APB1_CLK_HZ     42000000u     /* USART2 kernel clock */

#define DMA_BUF_SZ         256u          /* power of two          */
#define DMA_BUF_MASK       (DMA_BUF_SZ - 1u)
#define RING_SZ            512u          /* power of two, > 2*DMA_BUF_SZ */
#define RING_MASK          (RING_SZ - 1u)

/* ----------------------------------------------------------------- state */
static uint8_t  dma_buf[DMA_BUF_SZ] __attribute__((aligned(4)));

/* ISR-private: only the DMA IRQ and the UART IRQ ever touch these, and we
   keep them at the same NVIC priority so they can never nest.            */
static uint16_t dma_tail;                /* oldest byte not yet moved on   */

static uint8_t           ring[RING_SZ];
static volatile uint32_t ring_head;      /* monotonic, written by ISR only */
static volatile uint32_t ring_tail;      /* monotonic, written by main only*/

volatile uint32_t rx_dropped;            /* bytes lost because ring was full */
volatile uint32_t rx_overruns;           /* UART ORE events                  */
```

drain:
```c
static void rx_drain(void)
{
    /* --- 1. where is the DMA write cursor? -----------------------------
       NDTR = bytes the DMA still has to write in this pass, so
       w = (DMA_BUF_SZ - NDTR) is the index of the next byte to be
       written.  One load, one snapshot: never re-read NDTR.              */
    uint32_t w = (DMA_BUF_SZ - DMA2_Stream2->NDTR) & DMA_BUF_MASK;

    /* --- 2. how much is outstanding? -----------------------------------
       Unsigned modular arithmetic gives the length of the run
       [dma_tail .. w) including the wrap, with no branching.             */
    uint32_t n = (w - dma_tail) & DMA_BUF_MASK;
    if (n == 0u) return;

    /* --- 3. make room, dropping oldest if the consumer has stalled ----- */
    uint32_t free_slots = RING_SZ - (ring_head - ring_tail);
    if (n > free_slots) {
        ring_tail += n - free_slots;
        rx_dropped += n - free_slots;
        n = free_slots;
        if (n == 0u) return;
    }

    /* --- 4. copy out, up to two pieces because of the two wrap points -- */
    uint32_t di = ring_head & RING_MASK;
    uint32_t a  = DMA_BUF_SZ - dma_tail;          /* contiguous in dma_buf */
    if (a > n) a = n;
    memcpy(&ring[di], &dma_buf[dma_tail], a);
    if (n > a)
        memcpy(&ring[(di + a) & RING_MASK],
               &dma_buf[(dma_tail + a) & DMA_BUF_MASK], n - a);

    /* --- 5. publish: data first, then the index ------------------------ */
    __DMB();
    ring_head += n;
    dma_tail = (uint16_t)((dma_tail + n) & DMA_BUF_MASK);
}
```
Wait: `free_slots` — if ring is full, free_slots = 0, then `n > 0` → drop all, n=0, return. ✓ But careful: `ring_tail += n - free_slots` where n-free_slots = n. ✓

Note `free_slots` is uint32_t; `RING_SZ - (ring_head - ring_tail)` — ring_head-ring_tail ≤ RING_SZ always (we never let it exceed). ✓ So free_slots ≥ 0. ✓

ISRs:
```c
void DMA2_Stream2_IRQHandler(void)
{
    uint32_t flags = DMA2->LISR;                       /* streams 0..3 */
    uint32_t mine  = DMA_LISR_TCIF2 | DMA_LISR_HTIF2 |
                     DMA_LISR_TEIF2 | DMA_LISR_FEIF2;

    if (flags & mine) {
        DMA2->LIFCR = flags & mine;                    /* write-1-to-clear */
        if (flags & (DMA_LISR_TEIF2 | DMA_LISR_FEIF2)) rx_overruns++;  /* hmm, name */
        rx_drain();
    }
}
```
Rename the DMA error counter to `rx_dma_err`.

UART ISR:
```c
void USART2_IRQHandler(void)
{
    uint32_t isr = USART2->ISR;

    if (isr & USART_ISR_ORE) rx_overruns++;

    if (isr & USART_ISR_IDLE) {
        /* The F4 USART has no ICR.IDLECF: IDLE is cleared only by
           "read ISR, then read RDR".  Reading RDR could steal the byte
           the DMA is about to collect, so make sure RDR is empty first. */
        uint32_t spin = 1024u;
        while ((USART2->ISR & USART_ISR_RXNE) && --spin) { }
        (void)USART2->ISR;
        (void)USART2->RDR;

        rx_drain();
    }
}
```
Hmm — reading ISR twice: the clear sequence is read SR then read DR. Fine.

Note: if IDLE is set and we don't clear it (spin exhausted with RXNE stuck), we'd storm. Add: if spin hits 0, disable IDLEIE? Let me just note it. Or: `if (spin == 0) USART2->CR1 &= ~USART_CR1_IDLEIE;` — that's a reasonable safety valve. I'll include it with a comment. Hmm, it complicates. I'll include a brief comment instead. Actually a safety valve is good practice; but then the driver silently stops. I'll leave a comment noting that RXNE stuck means the DMA is broken anyway.

Init:
```c
void uart_rx_init(void)
{
    /* clocks ------------------------------------------------------------ */
    RCC->AHB1ENR  |= RCC_AHB1ENR_GPIOAEN | RCC_AHB1ENR_DMA2EN;
    RCC->APB1ENR  |= RCC_APB1ENR_USART2EN;

    /* PA3 = USART2_RX, alternate function 7, pull-up --------------------- */
    GPIOA->MODER  = (GPIOA->MODER  & ~((3u<<4)|(3u<<6))) | (2u<<4) | (2u<<6);
    GPIOA->OSPEEDR|= (GPIOA->OSPEEDR | ((3u<<4)|(3u<<6)));
    GPIOA->PUPDR  = (GPIOA->PUPDR  & ~((3u<<4)|(3u<<6))) | (1u<<4) | (1u<<6);
    GPIOA->AFRL   = (GPIOA->AFRL   & ~((0xFu<<8)|(0xFu<<12)))
                                    | (7u<<8) | (7u<<12);
    ...
}
```
Wait, `MODER` for pin 2 is bits [5:4], pin 3 is bits [7:6]. `(3u<<4)` covers bits 5:4 ✓, `(3u<<6)` covers 7:6 ✓. AFRL: pin2 nibble bits [11:8] → `0xFu<<8` ✓; pin3 nibble bits [15:12] → `0xFu<<12` ✓. AF7 value: pin2 → `7u<<8`, pin3 → `7u<<12` ✓.

USART:
```c
    USART2->CR1 = 0;                                   /* off while setting up */
    USART2->CR2 = 0;                                   /* 1 stop bit */
    USART2->CR3 = USART_CR3_DMAR;                      /* RX -> DMA requests  */
    USART2->BRR = (RX_APB1_CLK_HZ + RX_BAUD/2u) / RX_BAUD;   /* OVER8 = 0 */

    /* DMA stream --------------------------------------------------------- */
    DMA_Stream_TypeDef *s = DMA2_Stream2;
    s->CR = 0;
    while (s->CR & DMA_SxCR_EN) { }                    /* must be clear to program */
    s->PAR  = (uint32_t)&USART2->RDR;
    s->M0AR = (uint32_t)dma_buf;
    s->NDTR = DMA_BUF_SZ;
    s->FCR  = 0;                       /* FIFOMODE off: 1 request = 1 byte
                                          written = 1 NDTR decrement, which is
                                          exactly what the IDLE flush relies on */
    s->CR   = DMA_SxCR_CHSEL_4         /* [port] channel 4 = USART2_RX */
            | DMA_SxCR_MINC            /* memory increments */
            | DMA_SxCR_CIRC            /* circular: never stops, never wraps NDTR */
            | DMA_SxCR_PL_1            /* [port] medium priority */
            | DMA_SxCR_HTIE            /* half transfer  (NDTR 128->127) */
            | DMA_SxCR_TCIE;           /* transfer complete (wrap to 0) */
                                       /* DIR=00 (reset value) = peripheral->memory
                                          PSIZE/MSIZE=00 (reset value) = 8 bit   */

    dma_tail = 0; ring_head = 0; ring_tail = 0;
    rx_dropped = rx_overruns = 0;

    NVIC_SetPriority(DMA2_Stream2_IRQn, 6);
    NVIC_SetPriority(USART2_IRQn,       6);   /* MUST equal the DMA priority */
    NVIC_EnableIRQ(DMA2_Stream2_IRQn);
    NVIC_EnableIRQ(USART2_IRQn);

    s->CR |= DMA_SxCR_EN;                       /* start listening */
    USART2->CR1 = USART_CR1_RE | USART_CR1_IDLEIE | USART_CR1_UE;
}
```
Note: `DMA_SxCR_PL_1` — is that the right name? PL field values: 00 low, 01 medium, 10 high, 11 very high. HAL: `DMA_PRIORITY_MEDIUM`. Register macro `DMA_SxCR_PL_1`. I'll use `DMA_SxCR_PL_1` with a [port] comment, or just omit PL (reset = 00 = low). Safer to omit and comment. Actually medium priority for the DMA stream is good practice but low is fine. I'll omit PL and note it. Hmm, I'll include it as optional comment. Let me omit to reduce risk, with a comment "PL left at reset (low); raise it if you have other DMA streams".

Hmm, actually I'd like to set it. I'll write it commented out.

API:
```c
size_t uart_rx_available(void)
{
    uint32_t h = ring_head;            /* single 32-bit load: atomic */
    return (size_t)(h - ring_tail);
}

size_t uart_rx_read(uint8_t *dst, size_t max)
{
    if (dst == NULL || max == 0u) return 0u;

    uint32_t h = ring_head;
    uint32_t n = h - ring_tail;
    if (n > (uint32_t)max) n = (uint32_t)max;
    if (n == 0u) return 0u;

    uint32_t i = ring_tail & RING_MASK;
    uint32_t a = RING_SZ - i;                 /* bytes to the end of the ring */
    if (a > n) a = n;
    memcpy(dst, &ring[i], a);
    if (n > a) memcpy(dst + a, &ring[0], n - a);

    __DMB();                                  /* reads above before the publish */
    ring_tail += n;
    return (size_t)n;
}
```

Optional flush:
```c
/* Optional: force a drain even if no interrupt has fired yet.  Only needed
   if you must not wait for the end of frame (e.g. right before you switch
   the pin to TX, or before entering Stop mode).  Not part of the lock-free
   fast path: it touches dma_tail, so it runs with interrupts masked.     */
void uart_rx_flush(void)
{
    uint32_t pm = __get_PRIMASK();
    __disable_irq();
    rx_drain();
    __set_PRIMASK(pm);
}
```

Good. Now the explanation sections.

"How the DMA write position is computed":
- NDTR (DMA_SxNDTR) is the number of data items *still to be transferred* in the current pass. In circular mode it reloads to N on TC and keeps going, so it's always a live "bytes remaining in this pass" counter.
- write index w = (BUF_SZ − NDTR) mod BUF_SZ.
- Everything with index < w (going backwards, mod) has already been written to memory by the DMA.
- We take exactly one snapshot of NDTR per drain and derive both w and n from it; re-reading it mid-function would let w and n disagree.
- Why not maintain our own write counter incremented in the ISR? Because then you'd have to know how many bytes arrived between two interrupts — you don't; the hardware already counts for you. NDTR *is* the hardware's write cursor.
- The mask also makes NDTR==0 map to w==0 correctly, so even a transient 0 reading is harmless.
- Alignment/atomicity: NDTR is a 32-bit aligned peripheral register, one load.

"Wraparound":
- Two independent ring geometries: the DMA buffer (fixed 256, wrap is done by hardware) and the software ring (power-of-two, wrap done with `& MASK`).
- The key quantity is the *length* of the outstanding run, `n = (w - tail) & MASK`. Unsigned modular subtraction gives the distance from tail forward to w, which is exactly what we want whether or not the run crosses index 0.
- Invariant that makes it unambiguous: `n < 256` always. Guaranteed because HTIE is enabled → we drain at least every 128 bytes, so tail trails w by ≤ ~128 + interrupt latency. Without HTIE (IDLE only), a >256-byte frame would make tail and w ambiguous and you'd silently lose or duplicate data — this is *the* reason the half-transfer interrupt is in the design.
- Copy is at most two memcpy calls: one from dma_tail to the end of dma_buf, one from 0. Similarly at most two when reading out of the software ring.
- Worked example table.

"Lock-free / concurrency":
- Two rings, each with exactly one writer and one reader, no shared writer:
  - dma_buf: written by DMA, read by ISRs only.
  - ring: written by ISRs (head), read by main (tail).
- head/tail are monotonic uint32_t counters, not indices → no full/empty ambiguity, no separate count variable, and the 4 GiB wrap is handled free by unsigned subtraction. Aligned 32-bit load/store is atomic on Cortex-M4.
- The consumer never looks at NDTR or dma_tail; the producer never looks at anything but ring_tail (and only to size the copy, and a stale read can only make it conservative).
- Publish order: fill data, __DMB(), then bump the index. Consumer: read index, then read data (in-order core; the DMB on the producer side plus the single-copy atomicity is what makes it safe).
- The ISR side is not reentrant-safe, hence equal NVIC priorities for DMA2_Stream2_IRQn and USART2_IRQn.
- Nothing in the fast path disables interrupts, so `uart_rx_read()` can be called from any thread/mode including from a lower-priority ISR (well, not from the same-priority ISRs).

Gotchas:
1. Clearing IDLE on F4 needs ISR-then-RDR read (no ICR.IDLECF). Guarded by RXNE. On F7/H7/G0/L4 you can write ICR.IDLECF and skip the RDR read entirely — strictly better if you have it.
2. FIFOMODE must be 0 for byte-wise UART RX, otherwise NDTR can run ahead of what's in memory.
3. Equal IRQ priorities.
4. Don't mask interrupts for more than half a DMA buffer's worth of time.
5. Ring must be > 2× DMA buffer.
6. ORE: with DMA enabled, overrun means bytes were dropped by the hardware; count it and resync (the DMA stays in sync).
7. `dma_buf` should not be in DTCM if... on F4 DMA1/DMA2 can't reach DTCM (DTCM is only reachable by the CPU and... actually DMA can't access CCM data RAM at 0x10000000). So put dma_buf in SRAM1/SRAM2, not DTCM. Good gotcha! With default linker script, .bss/.data go to SRAM (0x20000000) so fine, but if someone puts things in DTCM it breaks. Mention it.
8. If you need TX too, note DMAT.

Also mention: at init, drain the UART's stale flags.

I think that's a thorough answer. Let me also double check `USART_ISR_ORE` exists in F4 CMSIS — yes, `USART_ISR_ORE`. And `USART_ISR_IDLE`, `USART_ISR_RXNE`. And `USART_CR1_RE`, `USART_CR1_IDLEIE`, `USART_CR1_UE`, `USART_CR3_DMAR`. These I'm confident about for F4.

`RCC_AHB1ENR_GPIOAEN`, `RCC_AHB1ENR_DMA2EN`, `RCC_APB1ENR_USART2EN` — confident.

`DMA_SxCR_EN`, `DMA_SxCR_MINC`, `DMA_SxCR_CIRC`, `DMA_SxCR_HTIE`, `DMA_SxCR_TCIE`, `DMA_SxCR_CHSEL_4` — reasonably confident (the first five definitely).

`DMA_LISR_TCIF2` etc. — flagged with [port].

Also: is the member `NDTR` on DMA_Stream_TypeDef? I'm confident (F1 used CNDTR, F4 uses NDTR). ✓

Let me write the final answer. I'll keep prose tight and use the code as the centerpiece. Length: substantial but organized. Use markdown headers, a table for the worked example.

One more check on `uart_rx_available()` — should it also be able to report data still sitting in dma_buf? With the IDLE-guaranteed flush, everything is in the ring by the time IDLE fires. So no. But I'll note that if you want zero-latency visibility you can add uart_rx_flush(). Good.

Also, I should double-check the claim "IDLE fires ≥1 frame time after the last byte, so NDTR is up to date". Actually there's a subtle thing: the IDLE flag is set when the receiver detects an idle line. RM0090: "IDLE: ... set by hardware when the UART receiver has detected an idle frame... " Hmm, some sources say the IDLE flag is set as soon as the line goes idle (i.e., after the stop bit), not after a full frame time of idle. Let me reconsider: RM0090 says "This bit is set by hardware when the Idle line is detected. An interrupt is generated if IE=1 in the USART_CR1 register." And in the "Idle line" section: the receiver waits for an idle frame... Hmm. Actually, the classic description: "IDLE is set one character time after the last character is received" — I'm not certain.

If IDLE is set immediately at the end of the stop bit, then the last byte's DMA transfer might genuinely still be in flight (RXNE=1, DMA request pending). The RXNE spin loop in my ISR handles exactly that! Great — so the spin loop is not just defensive, it's the right thing. I'll phrase it that way: "depending on the exact IDLE detection point relative to the DMA request, the final byte may still be sitting in RDR; the RXNE wait closes that window." And note the alternative: you could instead just re-drain after a short delay, but the wait is cleaner.

Actually, better: instead of spinning on RXNE, we could simply drain twice — but the issue isn't drain timing, it's that the byte isn't in dma_buf yet. So waiting for RXNE→0 (i.e., for the DMA to take it) and *then* reading NDTR is the correct fix. My code does: wait for RXNE==0, then clear IDLE (read ISR+RDR), then drain (reads NDTR). ✓ Correct order. 

Hmm, but is RXNE→0 sufficient to guarantee the byte reached dma_buf and NDTR decremented? RXNE clears when the DMA reads RDR. The DMA then writes to memory — is that before or after NDTR decrement? Within a couple of bus cycles. To be safe, spin until RXNE==0 AND then read NDTR — there's a tiny window. I could add a tiny extra safety: after RXNE==0, the DMA write is essentially simultaneous. I'll note that if you want to be paranoid you can also wait for the FIFO... overkill. Alternatively spin until RXNE==0 then read NDTR twice and require equality. That's a neat, cheap trick! `while ((r1 = NDTR) != (r2 = NDTR));` Hmm, that only detects changes. I'll mention it as optional. Keep the main code simple; mention in gotchas.

Alright, writing the answer now.

Also, I should note the driver assumes the receiver is never disabled; and mention how to stop it.

Let me finalize. I'll keep the code well-commented but not bloated.

For the table of the worked example, columns: event, NDTR, w, tail, n, action.

Rows:
| IDLE after 100 B | 156 | 100 | 0 | 100 | copy buf[0..99], tail←100 |
| HT (w=128) | 127 | 128 | 100 | 28 | copy buf[100..127], tail←128 |
| TC (wrapped, latency → NDTR=253) | 253 | 3 | 128 | 131 | copy buf[128..255] + buf[0..2], tail←3 |
| IDLE (44 B into new pass) | 212 | 44 | 3 | 41 | copy buf[3..43], tail←44 |
Total 200 ✓

Good. Write it.
</thinking>

# Design in one picture

```
                 ┌──────────────── DMA2 Stream2 ────────────────┐
 USART2_RX ──► DMA ──► dma_buf[256]  (circular, hardware wraps) │
                        ▲            │                          │
        HTIF2 ──────────┘            │ rx_drain()               │
        TCIF2 ───────────────────────┤  (ISR context only)      │
        USART IDLE ──────────────────┘                          │
                                     ▼                          │
                        ring[512]  SPSC queue, monotonic head/tail
                                     │
              uart_rx_available() / uart_rx_read()  ◄── main loop
```

The 256‑byte DMA buffer is **never** handed to the caller. The ISRs copy completed chunks out of it into a power‑of‑two SPSC ring, so the consumer sees a plain lock‑free queue and only ever touches `head`/`tail`. That buys you consumer lag tolerance and removes all DMA wraparound arithmetic from the caller.

---

# Code

```c
/* ==========================================================================
 *  uart_rx.c  --  STM32F4 UART RX: DMA circular + IDLE framing + SPSC ring
 *
 *  Example target: STM32F407, USART2 on PA2/PA3 (AF7),
 *                  DMA2 Stream2 Channel4 (USART2_RX), 115200 8N1.
 *
 *  No HAL. Register/bit names are the ST CMSIS ones from stm32f407xx.h;
 *  the few spelling-sensitive spots are tagged [port].
 * ========================================================================== */

#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include "stm32f407xx.h"        /* pulls in core_cm4.h: __DMB, PRIMASK, ... */

/* --------------------------------------------------------------- geometry */
#define RX_BAUD          115200u
#define RX_PCLK_HZ       42000000u          /* USART2 kernel clock (APB1)   */

#define DMA_BUF_SZ       256u               /* power of two                 */
#define DMA_BUF_MASK     (DMA_BUF_SZ - 1u)
#define RING_SZ          512u               /* power of two, MUST be > 2*DMA_BUF_SZ */
#define RING_MASK        (RING_SZ - 1u)

/* ------------------------------------------------------------------ state */
/* NOTE: DMA1/DMA2 on the F4 cannot reach DTCM. Default linker script puts
   this in SRAM1 @0x2000xxxx, which is fine. Never place it in CCMRAM.      */
static uint8_t dma_buf[DMA_BUF_SZ] __attribute__((aligned(4)));

/* ISR-private. The DMA IRQ and the UART IRQ are the only writers/readers,
   and they are kept at the SAME NVIC priority so they can never nest.      */
static uint16_t dma_tail;                   /* oldest byte not yet moved on */

static uint8_t           ring[RING_SZ];
static volatile uint32_t ring_head;         /* monotonic byte count, ISR only   */
static volatile uint32_t ring_tail;         /* monotonic byte count, main only */

volatile uint32_t rx_dropped;               /* bytes lost: ring was full        */
volatile uint32_t rx_overruns;              /* UART ORE / DMA TE+FEIF events    */

/* ====================================================== bring-up ========= */
void uart_rx_init(void)
{
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN | RCC_AHB1ENR_DMA2EN;
    RCC->APB1ENR |= RCC_APB1ENR_USART2EN;

    /* PA2/PA3 -> alternate function 7, RX pulled up ----------------------- */
    GPIOA->MODER   = (GPIOA->MODER   & ~((3u<<4)|(3u<<6))) | (2u<<4) | (2u<<6);
    GPIOA->OSPEEDR = (GPIOA->OSPEEDR |  ((3u<<4)|(3u<<6)));
    GPIOA->PUPDR   = (GPIOA->PUPDR   & ~((3u<<4)|(3u<<6))) | (1u<<4) | (1u<<6);
    GPIOA->AFRL    = (GPIOA->AFRL    & ~((0xFu<<8)|(0xFu<<12)))
                                       | (7u<<8) | (7u<<12);

    /* USART ------------------------------------------------------------ */
    USART2->CR1 = 0;                                       /* off while set up */
    USART2->CR2 = 0;                                       /* 1 stop bit       */
    USART2->CR3 = USART_CR3_DMAR;                          /* RX -> DMA req    */
    USART2->BRR = (RX_PCLK_HZ + RX_BAUD/2u) / RX_BAUD;     /* OVER8 = 0        */

    /* DMA stream -------------------------------------------------------- */
    DMA_Stream_TypeDef *s = DMA2_Stream2;                  /* [port]           */

    s->CR = 0;
    while (s->CR & DMA_SxCR_EN) { }        /* EN must read 0 before programming */

    s->PAR  = (uint32_t)&USART2->RDR;      /* F1 calls this DR, F4 RDR          */
    s->M0AR = (uint32_t)dma_buf;
    s->NDTR = DMA_BUF_SZ;
    /* FIFOMODE = 0 (reset value). This matters: with the FIFO bypassed one
       peripheral request == one memory write == one NDTR decrement, so NDTR
       is an exact byte count of what is actually in dma_buf. With FIFOMODE=1
       NDTR can run ahead of memory and the IDLE flush would copy stale bytes. */
    s->FCR  = 0;

    s->CR   = DMA_SxCR_CHSEL_4             /* [port] ch4 = USART2_RX           */
            | DMA_SxCR_MINC                /* memory address increments        */
            | DMA_SxCR_CIRC                /* circular: NDTR reloads, never ends */
            | DMA_SxCR_HTIE                /* half transfer: NDTR 128 -> 127   */
            | DMA_SxCR_TCIE;               /* transfer complete: wrap to 0     */
            /* DIR = 00 (reset) = peripheral->memory, PSIZE/MSIZE = 00 = 8 bit.
               PL left at reset (low); raise it if you have other streams.     */

    dma_tail = 0; ring_head = 0; ring_tail = 0;
    rx_dropped = rx_overruns = 0;

    /* MUST be equal: rx_drain() is not reentrant. ------------------------ */
    NVIC_SetPriority(DMA2_Stream2_IRQn, 6);
    NVIC_SetPriority(USART2_IRQn,       6);
    NVIC_EnableIRQ(DMA2_Stream2_IRQn);
    NVIC_EnableIRQ(USART2_IRQn);

    s->CR |= DMA_SxCR_EN;               /* start the DMA first ...            */
    USART2->CR1 = USART_CR1_RE | USART_CR1_IDLEIE | USART_CR1_UE;   /* ... then the UART */
}

/* ================================================== the one drain path === */
/* Called from DMA HT/TC/TE/FE ISR and from the UART IDLE ISR. Also callable
   from the main loop, but only with interrupts masked (see uart_rx_flush). */
static void rx_drain(void)
{
    /* 1. Where is the DMA write cursor?  One snapshot, never re-read. */
    uint32_t w = (DMA_BUF_SZ - DMA2_Stream2->NDTR) & DMA_BUF_MASK;

    /* 2. How much is outstanding?  Modular distance tail -> w, wrap for free. */
    uint32_t n = (w - dma_tail) & DMA_BUF_MASK;
    if (n == 0u) return;

    /* 3. Make room.  Stalled consumer -> drop oldest (swap for drop-newest). */
    uint32_t free_slots = RING_SZ - (ring_head - ring_tail);
    if (n > free_slots) {
        uint32_t lost = n - free_slots;
        ring_tail += lost;
        rx_dropped += lost;
        n = free_slots;
        if (n == 0u) return;
    }

    /* 4. Copy out.  At most two pieces: one per wrap point. */
    uint32_t di = ring_head & RING_MASK;
    uint32_t a  = DMA_BUF_SZ - dma_tail;             /* contiguous run in dma_buf */
    if (a > n) a = n;
    memcpy(&ring[di], &dma_buf[dma_tail], a);
    if (n > a)
        memcpy(&ring[(di + a) & RING_MASK],
               &dma_buf[(dma_tail + a) & DMA_BUF_MASK], n - a);

    /* 5. Publish: data first, then the index. */
    __DMB();
    ring_head += n;
    dma_tail = (uint16_t)((dma_tail + n) & DMA_BUF_MASK);
}

/* ========================================================== interrupts === */
void DMA2_Stream2_IRQHandler(void)
{
    uint32_t flags = DMA2->LISR;                       /* streams 0..3 -> LISR */
    uint32_t mine  = DMA_LISR_TCIF2 | DMA_LISR_HTIF2 | /* [port]              */
                     DMA_LISR_TEIF2 | DMA_LISR_FEIF2;

    if (flags & mine) {
        DMA2->LIFCR = flags & mine;                    /* write-1-to-clear     */
        if (flags & (DMA_LISR_TEIF2 | DMA_LISR_FEIF2)) rx_overruns++;
        rx_drain();
    }
}

void USART2_IRQHandler(void)
{
    uint32_t isr = USART2->ISR;

    if (isr & USART_ISR_ORE) rx_overruns++;

    if (isr & USART_ISR_IDLE) {
        /* The F4 USART has NO ICR.IDLECF: IDLE can only be cleared by
           "read ISR, then read RDR".  Reading RDR would steal the byte the
           DMA is about to collect, so first let the DMA take anything that
           is still sitting in RDR.                                          */
        uint32_t spin = 1024u;
        while ((USART2->ISR & USART_ISR_RXNE) && --spin) { __NOP(); }
        (void)USART2->ISR;         /* clear-sequence step 1 */
        (void)USART2->RDR;         /* clear-sequence step 2 */

        rx_drain();                /* IDLE and HT/TC all funnel into one path */
    }
}

/* ================================================================ public == */
size_t uart_rx_available(void)
{
    uint32_t h = ring_head;             /* single aligned 32-bit load: atomic */
    return (size_t)(h - ring_tail);     /* unsigned wrap makes this exact     */
}

size_t uart_rx_read(uint8_t *dst, size_t max)
{
    if (dst == NULL || max == 0u) return 0u;

    uint32_t n = ring_head - ring_tail;                 /* snapshot the index */
    if (n > (uint32_t)max) n = (uint32_t)max;
    if (n == 0u) return 0u;

    uint32_t i = ring_tail & RING_MASK;
    uint32_t a = RING_SZ - i;                           /* run to end of ring */
    if (a > n) a = n;
    memcpy(dst, &ring[i], a);
    if (n > a) memcpy(dst + a, &ring[0], n - a);

    __DMB();                     /* data reads complete before we release it  */
    ring_tail += n;
    return (size_t)n;
}

/* Optional, NOT part of the lock-free path: force a drain right now.
   Normally unnecessary (IDLE already flushes), but useful right before you
   flip the pin to TX or enter Stop mode. Masks IRQs because it writes
   dma_tail, which the ISRs also write.                                     */
void uart_rx_flush(void)
{
    uint32_t pm = __get_PRIMASK();
    __disable_irq();
    rx_drain();
    __set_PRIMASK(pm);
}
```

---

# How the DMA write position is computed

`DMA_SxNDTR` is the number of data items the stream **still has to write** in the current pass. In circular mode it reloads to 256 on transfer complete and keeps counting down forever, so at any instant:

```c
w = (DMA_BUF_SZ - NDTR) & DMA_BUF_MASK;   /* index the DMA will write next */
```

Three things make this the right source of truth:

1. **The hardware already counts for you.** The naive alternative is to keep a software write counter and add "bytes received since the last interrupt" — but you don't know that number; that's the whole problem. NDTR *is* the write cursor.
2. **Everything below `w` is in memory.** Bytes at indices `w+1 … tail` (mod 256) have already been written and already copied out; bytes at `tail … w-1` are the outstanding run. So the outstanding length is `n = (w - tail) & 255`.
3. **Take exactly one snapshot per drain.** `w` and `n` must be derived from the *same* NDTR read, otherwise a byte landing between two reads makes them disagree and you copy garbage. NDTR is a 32‑bit aligned register, so it's a single load.

The mask also makes the degenerate `NDTR == 0` reading map to `w == 0`, which is the correct answer for "256 bytes written", so a transient zero can't corrupt the state.

Note we never need to know *which pass* of the circular buffer we're in, or whether a half boundary was crossed. All three interrupts — HT, TC, IDLE — call the identical `rx_drain()`, which is stateless apart from `dma_tail`. That uniformity is the point: there is no "which branch am I in" logic to get wrong.

---

# Wraparound handling

There are two independent wrap geometries, and each is handled by a different trick.

**DMA buffer (fixed 256):** the wrap is done by hardware. We just consume it with modular arithmetic.

**Software ring (512):** power of two, so `index & MASK` replaces `%`, and head/tail are *monotonic counters* rather than indices.

The load‑bearing quantity is the outstanding **length**, not the two indices:

```c
n = (w - dma_tail) & DMA_BUF_MASK;
```

Unsigned modular subtraction gives the forward distance from `tail` to `w`, correct whether or not the run crosses index 0. The copy then needs at most two `memcpy` calls (one ending at the buffer end, one starting at 0) — same on the read side.

**The invariant that makes this unambiguous:** `n < 256` *must* always hold, otherwise `tail` and `w` become indistinguishable and you silently lose or duplicate a byte. That is guaranteed by `HTIE`: we drain at least every 128 bytes, so `tail` trails `w` by at most ~128 + interrupt latency. **This is the real reason the half‑transfer interrupt is in the design** — an IDLE‑only driver breaks on any frame longer than 256 bytes. It also means you must never leave interrupts masked for more than half a DMA buffer's worth of byte times (≈11 ms at 115200).

### Worked example (256‑byte buffer)

| Event | NDTR | `w` | `tail` | `n = (w-tail)&255` | action |
|---|---|---|---|---|---|
| IDLE after 100 B | 156 | 100 | 0 | 100 | copy `buf[0..99]`, tail←100 |
| HT fires (`w`=128) | 127 | 128 | 100 | 28 | copy `buf[100..127]`, tail←128 |
| TC fires, ISR latency ⇒ 3 B into new pass | 253 | 3 | 128 | **131** | copy `buf[128..255]` + `buf[0..2]`, tail←3 |
| IDLE (44 B into the new pass) | 212 | 44 | 3 | 41 | copy `buf[3..43]`, tail←44 |

28 + 131 + 41 = 200 bytes, exactly what arrived. The TC row is the interesting one: `w` is *behind* `tail` numerically, and the mask turns that into the correct 131 spanning the wrap. Note we do **not** assume `w == 0` or `w == 128` at TC time — interrupt latency means more bytes have already landed, and the modular formula absorbs that automatically.

---

# Why `uart_rx_read()` is safe to call while ISRs fire

**Two rings, each with exactly one writer and one reader:**

| | data written by | data read by | index written by | index read by |
|---|---|---|---|---|
| `dma_buf` | DMA controller | ISRs only | (DMA) | ISRs only |
| `ring` | ISRs only | main loop | ISRs (`head`) | main loop (`tail`) |

No variable has two writers, so no lock is needed. Specifically:

* **The consumer never touches DMA state.** `uart_rx_available()`/`uart_rx_read()` read only `ring_head` and `ring[]`. They never read NDTR or `dma_tail`, so there is no race with the ISRs on the fast path — no critical section, no `disable_irq()`.
* **The producer only reads `ring_tail`**, and only to size the copy. A stale read can only make it *under*‑estimate free space (`head - tail_stale ≥ head - tail_real`), which is the safe direction; worst case it drops a byte it didn't need to.
* **Monotonic counters, not indices.** `head`/`tail` are free‑running `uint32_t`. There is no full/empty ambiguity, no separate `count` variable to keep consistent, and the 4 GiB rollover is handled for free by unsigned subtraction: `head - tail` is exact as long as fewer than 2³² bytes are outstanding, which is guaranteed. Aligned 32‑bit load/store is single‑copy atomic on Cortex‑M4.
* **Publish order.** The producer fills data, `__DMB()`, *then* bumps `head`; the consumer reads `head`, *then* the data. Without the barrier a store could in principle become visible before the data it indexes.
* **ISR non‑reentrancy.** `rx_drain()` writes `dma_tail` and is not reentrant, so `DMA2_Stream2_IRQn` and `USART2_IRQn` are given the **same** NVIC priority. Equal priority means they serialize instead of nesting. (If you need them at different priorities, wrap the `rx_drain()` call in a PRIMASK critical section.)

---

# Gotchas worth knowing

* **Clearing IDLE on the F4.** There is no `USART_ICR.IDLECF` on STM32F4 — IDLE is cleared *only* by "read `USART_SR`, then read `USART_DR`". With DMA enabled, that DR read can steal a byte, hence the `RXNE` wait first. On F7/H7/G0/L4 you have `ICR.IDLECF` and can skip the DR read entirely (strictly better if you have it).
* **`FIFOMODE` must be 0** for byte‑wise UART RX. With the FIFO enabled and a large threshold, NDTR can be decremented for data that has not yet reached `dma_buf`, and the IDLE flush copies stale bytes. If you insist on FIFO mode, re‑read NDTR until two consecutive reads agree before draining.
* **The last byte of a frame** may still be in `RDR` when IDLE is asserted; the `while (RXNE)` spin closes that window before NDTR is sampled. If you'd rather not spin, `uart_rx_flush()` from the main loop is a legitimate alternative.
* **ORE with DMA enabled** means the UART hardware genuinely dropped a byte; the DMA stays in sync, so just count `rx_overruns` and resync at the protocol level.
* **`RING_SZ > 2 * DMA_BUF_SZ`** is required: a single drain can be up to ~128+latency bytes, and the ring must hold two drains plus one so `head - tail` stays unambiguous.
* **Don't put `dma_buf` in DTCM/CCMRAM** (0x10000000) — DMA1/DMA2 can't reach it. SRAM1/SRAM2 at 0x20000000 is fine.
* If you need TX as well, add `USART_CR3_DMAT` and a second stream; nothing above changes.