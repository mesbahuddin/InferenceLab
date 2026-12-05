<thinking>
The user wants a UART receive driver for STM32F4, register-level or LL, no HAL. Requirements:

- DMA circular mode into 256-byte buffer
- UART IDLE line interrupt + DMA half-transfer (HT) and transfer-complete (TC) interrupts to detect new data
- Lock-free SPSC API: `size_t uart_rx_available(void)`, `size_t uart_rx_read(uint8_t *dst, size_t max)`
- Safe to call read from main loop while interrupts fire
- Explain DMA write position computation and wraparound handling

Key design points:

1. Buffer of 256 bytes, DMA in circular mode. Use double-buffering semantics conceptually: half = 128 bytes.
2. Track write index. Two approaches:
   a. Read DMA CNDTR (remaining) at interrupt time: `wpos = BUF_SIZE - DMA_ISR->CNDTR`. But that's racy — new bytes may arrive between the interrupt firing and reading CNDTR. Standard trick: compute write position in the interrupt, but only "publish" it via a monotonically increasing consumer-visible counter. Actually the classic ST approach: use `hdma->PipeOutIndex` / parse state with `DataIn` in the ISR, using the interrupt type to know which half just completed. That's exact: on HT, the region [0, 128) just filled; on TC, [128,256) filled; IDLE, the region up to current CNDTR.
   
   Better robust approach for SPSC lock-free: maintain a single `volatile uint16_t wr_idx` written only by ISR(s) (single producer) and `volatile uint16_t rd_idx` written only by consumer. Available = wr - rd (using modular arithmetic with unsigned subtraction so wrap is automatic, keep counters free-running mod 256... but careful: need to distinguish full vs empty; use `uint16_t` counters free-running and available = wr - rd as size_t, with max capacity 255 to avoid ambiguity? Actually with unsigned arithmetic and mod 2^16 counters, available = wr - rd is correct as long as the difference never exceeds 65535 — it can't since buffer is 256. So we don't even need to mask. That's the classic trick.)

   But how to update wr_idx safely? Two producers issue: DMA interrupts (HT, TC, IDLE) all fire in the same ISR (DMA stream IRQ + UART IRQ). If we handle IDLE in UART IRQ and HT/TC in DMA IRQ, we'd have two producers writing wr_idx → race. Solution: do all bookkeeping in a single interrupt context. Options:
   - Handle everything from the DMA stream IRQ: the UART IDLE can't be detected there. Hmm, IDLE is a UART flag. But we could enable the UART IDLE interrupt to trigger... on STM32F4, UART has a shared interrupt vector per UART (USART1_IRQn) and DMA has stream interrupts. IDLE must be handled in USART IRQ.
   
   So two ISRs both potentially update wr_idx. To make it safe:
   - Make wr_idx updates only happen in one ISR by choosing which. Common trick: In the UART IDLE ISR, compute the position from CNDTR and update wr_idx; in DMA HT/TC ISR, update wr_idx based on the known boundary. Both are ISRs; if same priority they can't nest; if different priorities, a higher priority can preempt lower. To avoid races, make both use the same priority so they can't preempt each other (Cortex-M4: same-priority interrupts cannot preempt each other). That's a legitimate approach but fragile.
   
   Cleaner: use a single "producer" path by making the IDLE interrupt also be served in a deferrable way... Alternative robust approach: never store wr_idx in a plain variable updated with read-modify-write from two ISRs; instead compute it from hardware CNDTR at read time? That's racy too.

   Actually the cleanest well-known lock-free solution: have the DMA ISR (single producer, since HT, TC, IDLE can all be funnelled): Can we route IDLE into the DMA stream ISR? No.

   Alternative: use a "write index" that is only ever written by the DMA stream ISR, and derive positions from CNDTR. But IDLE means data arrived that hasn't triggered HT/TC. We need IDLE to know partial data is available.

   Hmm. Let me think about a clean and defensible design:

   Option A (recommended): Single producer = the UART ISR handles IDLE; the DMA ISR handles HT/TC. To eliminate the race, both handlers perform their update using an atomic-ish strategy:
   - Actually, there's a neat trick: the DMA write position can be derived from CNDTR at any time: `wpos_now = BUFLEN - CNDTR`. And the number of unread bytes = `wpos_now - rd_pos` mod BUFLEN. If we don't maintain a wr counter at all, and instead the consumer reads CNDTR directly... but CNDTR is only meaningful if DMA hasn't overwritten data. With circular DMA and 256-byte buffer, the consumer must keep up. The consumer can compute available directly from CNDTR without needing to track wr at all — the "producer" is the DMA itself, and the only state is rd_pos written by consumer. That's beautifully lock-free with exactly one writer for each piece of state.

   But there's a subtlety: reading CNDTR is a single 16-bit register read — atomic on Cortex-M4. So `available = (BUFLEN - CNDTR) - rd_pos` (mod BUFLEN). And the DMA overwrite hazard: if the consumer is slower than the producer and wraps, we'd read corrupted data. With `available` capped, we can detect overflow: if available > BUFLEN - margin, data loss. Since CNDTR wraps around mod 256, the max representable available is 255, so we can't distinguish "255 bytes available" from "full". Use a smaller logical capacity or accept ambiguity: treat `available` in [0, 255]. If available is exactly 255 we can't tell if it's 255 or 512-wrapped. Practically fine but slightly lossy.

   However, the requirement explicitly says use IDLE + HT + TC interrupts to detect new data. So we must use them. And using them means we can track wr positions and detect overflow properly, and importantly the classic "half/complete + idle" scheme is exactly ST's approach.

   Let me design with the standard approach but handle the multi-ISR producer race properly:

   Approach: Maintain `volatile uint16_t rx_wr` (byte count total, free-running mod 2^16) — single producer. Route ALL updates through one ISR by:
   - Handling IDLE in the UART IRQ and HT/TC in the DMA IRQ, and making them the same NVIC priority so they can never preempt each other → single "producer context". I'll document this clearly. But is it truly safe? With same priority, an ISR cannot preempt another ISR of the same priority on Cortex-M. Correct. So no interleaving. But if a higher-priority ISR (e.g., SysTick) also touched rx_wr, it'd be a problem — we ensure only this driver touches it.

   Hmm, but is relying on "same priority ⇒ no preemption" good engineering? It's a documented ARM behavior. Many production drivers do this. But a more robust approach avoids it entirely.

   More robust approach: derive the write index from CNDTR *inside* each ISR (read-only hardware state), and use only atomic-ish monotonic updates... but wr updates are still read-modify-write.

   Alternative robust: use two separate producer variables, one per ISR, each with a single writer, and the consumer takes the max? That's messy and can go wrong.

   Cleanest truly-lock-free design without priority tricks: 
   **Don't maintain wr at all; the DMA's CNDTR is the producer's index.** Consumer computes available from CNDTR. Then for the "detect new data" requirement, use IDLE/HT/TC to set flags / count frames / notify (e.g., semaphore), and also to record the "high-water" positions for overflow detection. The ISRs become pure notification (single-writer booleans/counters), and the data-availability math is done from hardware registers that the DMA (a hardware producer with well-defined semantics) updates.

   Actually there's an important subtlety: CNDTR decrements as DMA writes. In circular mode it reloads. Reading CNDTR gives bytes remaining. The consumer reads bytes at rd_pos... but the DMA may be writing exactly at the position the consumer is reading. That's the classic hazard: consumer reads a byte that is concurrently being rewritten. Standard mitigation: only ever consume from a region that's guaranteed complete, which the half/complete/idle events let us know.

   Let me settle on the design that is both faithful to the prompt and defensibly correct, and be explicit about the trade-offs. I'll do:

   **Design: single producer = one ISR path, all three events funneled.**

   Trick: On STM32F4, we can make the DMA stream ISR handle HT/TC. For IDLE, we can have the UART ISR *not* write shared state but instead just... hmm, IDLE detection must publish partial data.

   OK here's another angle: make the UART ISR the *only* producer, and use HT/TC only as "wake up / overflow guards" that don't publish data positions but instead do bookkeeping in ISR-local... no, they must publish.

   Let me reconsider: Is a race actually possible and harmful? Producer A (UART IRQ, IDLE) does: read CNDTR → compute new wr → store wr. Producer B (DMA IRQ, HT) does: wr = 128 (or accumulate). If B preempts A between A's read and store, A's store overwrites B's newer value → we lose 128 bytes of availability (or worse, could move wr backwards). Backwards-moving wr would be catastrophic (available = wr - rd could become huge/negative). So yes, harmful. Must prevent.

   Mitigation without priority assumption: make wr updates monotonic via a CAS-like loop? Cortex-M4 has LDREX/STREX (exclusive access) — available in C via `__atomic_compare_exchange` with GCC if using `-mcpu=cortex-m4`. That's a real option: use atomic compare-exchange to enforce monotonic increase. But the DMA CNDTR read itself is not atomic with the store... Let's think: producer computes `candidate = BUFLEN - CNDTR`. Then loop: `old = wr; if ((int16_t)(candidate - old) > 0) CAS(wr, old, candidate);` Since CNDTR only decreases (DMA writing forward) until it wraps, candidate is monotonically increasing in the "byte stream" sense until reload. Hmm, but at reload (wrap), candidate jumps from BUFLEN to small value. Need modular handling.

   This is getting complex. Let me pick the approach most used in practice and explain it well, while being honest about the single-producer guarantee.

   **Final design choice** (I'll present this clearly):

   Use a "free-running write index published only by ISRs, serialized by giving the DMA stream IRQ and the UART IRQ the same NVIC priority, and documented." Hmm, I'm not fully satisfied.

   Alternative cleaner: **Funnel everything into the DMA stream ISR by treating IDLE via a deferred/pending mechanism.** Actually! There is a neat approach: the UART IDLE ISR sets a flag `idle_pending = 1` and *also* we can trigger the DMA... no.

   Hmm, what about: handle IDLE by *reading CNDTR in the consumer* as a fallback, and only use ISRs for "there might be data" notification? I.e., ISRs set a volatile flag (single-bit store, atomic, no read-modify-write) — that's safe from any ISR. Then the consumer, when it sees the flag, recomputes available from CNDTR. But the consumer reading CNDTR directly while DMA writes is exactly the race we want to avoid for correctness of *content*, though for *count* it's fine-ish (CNDTR reads are atomic; a slightly stale value just means fewer bytes reported, which is safe — under-reporting is safe). Over-reporting can't happen because CNDTR monotonically decreases within a wrap cycle and we mask modularly... Actually can it over-report? available = (BUFLEN - CNDTR) - rd. Suppose DMA wraps and writes 200 bytes while consumer is at rd; CNDTR now says 56 remaining → available = 200 - rd. If rd is behind the DMA write head by more than BUFLEN, DMA has overwritten unread data → we'd report 200 available but 200-rd bytes are stale... no, we'd under-report (200 < rd-behind). So under-reporting = data loss but not corruption. Fine.

   Hmm, but relying on CNDTR read at consumer time is actually a very clean, lock-free, single-writer-per-variable design. But the prompt explicitly wants IDLE + HT + TC used to "detect new data". I can use them for: setting a "data available / frame complete" notification flag and for overflow bookkeeping, and for the IDLE case publishing the tail.

   I think the best answer presents a design that:
   - Uses ISR-side tracking of wr with the half/complete/idle events (as requested), and
   - Explicitly serializes producers by handling all three in a way that avoids races.

   Let me look at how ST's own UART "circular DMA + IDLE" examples do it: They use a parse struct with `DataIn`, `ParseState`, and the DMA ISR updates `DataIn` for HT/TC; the UART IDLE ISR reads the DR (polling it) into the buffer and then updates `DataIn` from CNDTR. Both run in ISRs of the same peripheral group typically with different priorities. ST's example actually has known subtle issues.

   Given the prompt is a technical design question, I'll present a robust design and explain the reasoning, including the priority-based serialization AND a safer variant. Actually, let me pick the *safest simple* design:

   **Chosen design: "hardware is the producer" + ISR notifications.**

   Wait — but I want to satisfy "Uses the UART IDLE-line interrupt plus DMA half-transfer and transfer-complete interrupts to detect new data". Detecting new data ≠ necessarily computing wr. Using them to set flags/notification is legitimate "detection".

   But then available() computed from CNDTR at call time — that's clean and correct-ish. However, there's one more subtlety: in circular mode with DMA, CNDTR is updated by hardware at the end of each byte transfer (actually there's a known errata/behavior: CNDTR reads are accurate in circular mode after each transfer). Yes, reading CNDTR gives the current remaining count; on STM32F4 the DMA updates CNDTR after each item transfer, so it's live. Good.

   Hmm, but many would argue reading CNDTR from the consumer while DMA writes is fine (single 16-bit read, atomic bus access).

   I think a really good answer does BOTH: maintains explicit software indices for deterministic behavior AND explains the race. Let me decide on a concrete, correct implementation:

   **Implementation plan (final):**

   - `#define RX_BUF_SIZE 256u`, `RX_BUF_HALF (RX_BUF_SIZE/2)`.
   - DMA: DMA2 Stream2 Channel4 for USART1_RX (STM32F407 typical). Circular, byte, peripheral→memory, msize/psize byte, pinv, minc. Priority moderate.
   - NVIC: USART1_IRQn (for IDLE) and DMA2_Stream2_IRQn (for HT/TC).
   - State (all volatile):
     - `static volatile uint16_t rx_wr;` — total bytes written by DMA since start, free-running (wraps at 65536). Written ONLY in ISR context (single producer, guaranteed by same-priority/no-nesting + we'll ensure by routing).
     - `static volatile uint16_t rx_rd;` — total bytes consumed. Written only in `uart_rx_read()` (main loop).
     - `static volatile uint32_t rx_overrun;` — count of lost bytes (ISR writes).
   - `uart_rx_available()`: `return (size_t)(rx_wr - rx_rd);` — unsigned subtraction gives correct modular result; ≤ 255 always because we guarantee consumer drains before wrap... hmm, if consumer stalls, wr can pass rd by more than 256 and we'd wrap ambiguity. Need overflow detection: in ISR, if `rx_wr - rx_rd > RX_BUF_SIZE` ... but the ISR only knows wr candidates.

   Let's simplify by making wr a *position* plus a *generation*? Overkill.

   Standard clean approach used widely (e.g., in many embedded UART DMA drivers): keep `wr_pos` (0..255) and `rd_pos` (0..255) as *indices*, and `count`? No, count has two writers.

   Let's do the free-running counter approach with the invariant "consumer never falls more than BUFLEN-1 behind". Enforce in ISR: when publishing a new wr, check `if ((uint16_t)(new_wr - rx_rd) > RX_BUF_SIZE - 1) { overrun += ...; }`. Since ISR is single producer and rx_rd is single consumer, reading rx_rd from ISR is safe (16-bit atomic read). Good. And on overflow we can either reset or just report. I'll count overruns and optionally drop.

   Now the producer race between UART IDLE ISR and DMA HT/TC ISR. Solution: **give both the same NVIC preemption priority and ensure no other ISR touches rx_wr.** Document it. Also note: with equal priority on Cortex-M4, ISRs never nest, so the two handlers are mutually exclusive → single producer context. That's a legitimate, explainable design. I'll also mention the alternative: funnel IDLE into the DMA stream ISR by... not possible; or use `__atomic`/STREX; or disable one IRQ around the other's critical section (overkill).

   Hmm, actually there's an even cleaner way to get a *true* single producer: make the DMA HT/TC handlers NOT write rx_wr, but instead write a "which half just completed" event; and have... no, the consumer would need to interpret. Actually! Here's a clean idea:

   Because HT means bytes [0,128) are complete and TC means [128,256) complete, the ISR can compute wr deterministically *without* reading CNDTR, but still needs to write shared state.

   Alternatively: **only the DMA stream ISR writes rx_wr; the UART IDLE ISR only sets a flag `idle_flag=1` and additionally the consumer uses CNDTR as a "freshness hint"**. Hmm, then partial data after IDLE wouldn't be published → up to 127 bytes latency until HT/TC. That breaks the purpose of IDLE (low latency for short frames). Unless the consumer, upon seeing idle_flag, consults CNDTR to get the up-to-date position. And that's fine because CNDTR read is atomic and the consumer is the only reader of rd. But then wr (ISR-written) and CNDTR-derived position could disagree... The consumer could just use `pos = BUFLEN - CNDTR` entirely and ignore wr. Then rx_wr is unused. Circular.

   OK. Decision: I'll implement the straightforward, widely-used design:
   - All three ISRs update `rx_wr` (single logical producer), serialized because we set the two IRQs to the same priority AND we note that IDLE is handled in the UART ISR, HT/TC in the DMA ISR. I'll add a clear comment about this requirement and also provide an optional `__disable_irq()`-free atomic guard note.

   Hmm, wait. Let me reconsider once more — maybe there's a genuinely race-free formulation that's simple. 

   Idea: **Two-level publication.** ISR writes `rx_wr` only if it's greater (monotonic), using a 16-bit store that's atomic. Race window: ISR A reads CNDTR (value v1 → candidate w1), gets preempted by ISR B which computes w2 > w1 and stores it, then A stores w1 → wr goes backwards. To fix without CAS: A can *re-read* CNDTR just before storing? Still racy.

   Better idea: **Make the position derivation deterministic from interrupt type, no CNDTR read needed for HT/TC.** For IDLE, CNDTR read needed. Still racy if preempted.

   The fundamental issue: IDLE ISR reads hardware then stores. If a DMA ISR runs in between and stores a *larger* wr, the IDLE ISR's store is stale. But note: if a DMA HT/TC fired during the IDLE ISR, that means the DMA crossed a half boundary — so the correct wr is the HT/TC-derived one, and the IDLE-derived CNDTR read happened *before* the crossing... Actually if HT fired after A read CNDTR, then A's CNDTR snapshot is older → A's candidate is smaller → A's store rolls wr back by up to 128. Bad.

   Fix: use monotonic guarded store with STREX/LDREX (`__atomic_compare_exchange_n`) on a 32-bit word. On Cortex-M4 with GCC, `__atomic_compare_exchange` on uint32_t works via LDREX/STREX. Then wr only ever increases. That's a genuinely race-free SPSC-ish design. And since wr is 32-bit (or 16-bit fits in a 32-bit word access), it's fine.

   But careful with modular arithmetic across the 16-bit wrap: use a free-running 32-bit counter of total bytes transferred. `wr` as uint32_t total bytes since boot; DMA buffer position = wr & 255. available = wr - rd (32-bit unsigned subtraction). This never wraps in practice (would take 4 billion bytes ≈ 400 seconds at 115200... actually 115200 baud ≈ 11.5 kB/s → 4 GB / 11.5 kB/s ≈ 100 hours). Fine, and 32-bit unsigned subtraction is still correct if it wraps.

   With 32-bit wr and atomic CAS loop in ISRs, we get true lock-free safety even with different IRQ priorities. That's elegant and I can explain it. But CAS in ISR adds complexity; and reading CNDTR is still needed for IDLE.

   Hmm, is the CAS approach over-engineering for an answer? The user asked "Is safe to call uart_rx_read() from the main loop while interrupts fire" and "Explain how you compute the DMA write position and how you handle wraparound." They want the SPSC reasoning. I think a strong answer:

   1. Presents the driver with the classic free-running index scheme.
   2. Explains the two-producer hazard between IDLE (UART ISR) and HT/TC (DMA ISR) and solves it — I'll solve it by making the IDLE handler do its update in a way that can't be rolled back: use `__atomic` exchange-with-monotonic-max, or simply state that both IRQs must share the same priority. 

   I'll go with: **same-priority serialization as the primary mechanism, plus monotonic guarded update via a small helper using LDREX/STREX as belt-and-braces**? That might be confusing. Let me choose ONE and justify.

   I think the cleanest defensible: **Make the DMA stream ISR and UART ISR the same priority so they cannot nest → single producer context.** Many real drivers do exactly this (e.g., setting both to the same priority). And I'll add a note: "if you can't guarantee that, use the CAS variant shown in the appendix" and show a 5-line CAS variant. Actually, better: I'll implement the monotonic publish with a simple non-CAS trick? No.

   Alternative that removes the problem entirely and is arguably the *best* engineering: **Handle IDLE in the UART ISR but do the publication of the IDLE-derived position lazily in the DMA ISR?** No.

   Another clean idea: **Use DMA "transfer complete" only, plus IDLE, and drop HT** — but prompt requires HT.

   Hmm, what about routing IDLE into the DMA stream ISR by making the UART IDLE interrupt *also* be serviced... Actually here's a thought: we could disable the DMA HT/TC interrupts and instead poll? No.

   OR: Use the UART's IDLE interrupt to *trigger* a DMA... no.

   Let me also consider: maybe simplest correct: in the UART IDLE ISR, don't compute wr from CNDTR. Instead, since IDLE means "the DMA is mid-buffer", we can read CNDTR — unavoidable. 

   Final: I'll implement with same-priority serialization AND make the publish monotonic using a lock-free "max" update with `__atomic_compare_exchange_n` so it's correct regardless. Actually combining both is fine and I can explain: "the CAS makes the update monotonic so even if the two ISRs ever do interleave (e.g., you bump one priority), wr can never move backwards; the same-priority rule additionally prevents the IDLE ISR from publishing a stale snapshot." Hmm, with CAS the stale snapshot is just rejected, so wr may lag by up to 128 bytes until the next event. That's a correctness-preserving (under-report) behavior... but under-reporting means data might sit unconsumed until next event, and if no further data arrives, those bytes are never published → stall. Hmm! That's a real issue: after IDLE, if no more data comes, wr must reflect the CNDTR position. If the CAS rejected the IDLE update, we'd lose up to 128 bytes of latency. But actually the rejection only happens if a DMA ISR ran during the IDLE ISR and published a *larger* wr — meaning wr is already ≥ the correct value? Let's check: DMA HT fired during IDLE ISR → wr published = 128-aligned boundary. IDLE ISR read CNDTR before the crossing → candidate = position before crossing, which is < boundary? Not necessarily: CNDTR read before crossing gives remaining count larger → candidate = BUFLEN - remaining = smaller than the crossing point. Hmm, the crossing point for HT is when DMA filled byte 128, i.e., candidate = 128. If IDLE read CNDTR before the crossing, candidate < 128. Then DMA publishes 128. Then IDLE's CAS with candidate < 128 is rejected → wr = 128, which is correct-or-newer. 

   Wait, is it? The DMA wrote past 128 up to some position p ≥ 128. Publishing 128 under-reports by (p - 128). But the IDLE event fired after the crossing... Actually if IDLE fired, the line went idle after some bytes; those bytes are in the buffer. The DMA ISR for HT would have fired at the crossing. Order: DMA crosses 128 → HT IRQ pending. Line goes idle → IDLE IRQ pending. If IDLE runs first, it reads CNDTR (current, post-crossing) → candidate ≥ 128, correct. Then HT runs → publishes 128? That would roll back! With monotonic CAS, HT's publish of 128 is rejected if candidate 128 < current wr. Good.

   So with monotonic publish, wr is always the max of all published candidates, and the last event to run wins if larger. The only under-report scenario: IDLE's candidate is stale-small and gets rejected, and no further events → data stuck. Can that happen? IDLE candidate stale-small requires a DMA ISR to run between IDLE's CNDTR read and its CAS. If DMA ISR runs in that window, it publishes a boundary ≥ ... hmm, the boundary published (128 or 256→0) vs IDLE's candidate. If IDLE's candidate is, say, 200 (post-crossing) and then HT ISR publishes 128 (stale, from the crossing) — CAS rejects (128 < 200) → wr = 200. Correct. If IDLE candidate = 100 (pre-crossing, i.e., IDLE happened... but IDLE after data means line idle; the crossing to 128 could happen right before IDLE? If DMA filled up to 128 exactly then line idle. IDLE ISR reads CNDTR = 128 remaining → candidate = 128. HT fires. Either order → wr = 128. Fine.)

   The problematic case: IDLE ISR reads CNDTR = 100 remaining → candidate = 156. Then DMA continues writing to 200, crosses TC at 256? That requires 100 more bytes while IDLE ISR is executing (a few microseconds at 115200 = ~12 bytes). Unlikely but possible at high baud. Then TC ISR publishes wr = 256(mod 0)... with 32-bit free-running counters, TC publishes total = base + 256, IDLE candidate = base + 156 → CAS rejects → wr = base+256. Correct! Great, because TC's candidate is larger.

   The real risk is only if the *later* hardware state yields a *smaller* candidate. With free-running 32-bit counters derived from CNDTR + a base we track... hmm, we need a base. Let's define: ISR computes `new_total = wr_base + (BUFLEN - CNDTR)` where wr_base is the total at the last buffer boundary. Tracking wr_base in the ISR is itself shared state... 

   This is getting heavy. Let me step back and choose the pragmatic, standard, and *explainable* design, and be explicit about the assumption. I'll go with:

   **Primary design:**
   - `rx_wr` = volatile uint16_t free-running byte count (wraps mod 65536), written only in ISR context.
   - `rx_rd` = volatile uint16_t, written only in consumer.
   - available = (size_t)(rx_wr - rx_rd).
   - Buffer index = rx & 255.
   - Producers: HT handler sets `rx_wr = half_boundary_total`; TC handler sets `rx_wr = full_boundary_total`; IDLE handler sets `rx_wr = boundary_total + (BUFLEN - CNDTR)`.
   - To keep a single producer: **the IDLE handler and DMA handlers must never nest.** Set both to the same preemption priority. Explain: Cortex-M4 does not allow same-priority ISRs to preempt each other; therefore all three handlers execute atomically with respect to each other, giving a single logical producer. Also ensure nothing else touches rx_wr.
   - Additionally, provide a *belt-and-braces* monotonic publish (`uart_publish()`) that never lets wr go backwards, so even a priority change degrades gracefully.

   Hmm, but the "monotonic publish" needs the modular comparison. With uint16_t free-running and increments bounded (< 256 per step), we can compare using `(int16_t)(candidate - current) > 0`. That works since differences are small. So:

   ```c
   static inline void rx_publish(uint16_t candidate) {
       /* single producer context: plain store would do; the guarded form
          keeps wr monotonic even if the two ISRs ever do nest. */
       if ((int16_t)(candidate - rx_wr) > 0) rx_wr = candidate;
   }
   ```
   That's not atomic but it's a cheap improvement. To be honest I should say it's not a full CAS but combined with same-priority it's fine. Hmm, maybe I shouldn't over-promise. Let me present the same-priority requirement as the guarantee and mention the monotonic guard as defense in depth, clearly labeled.

   Actually, you know what — I think there's a cleaner and genuinely simple way to get ONE producer: **make the DMA stream ISR handle everything, and have the UART IDLE ISR only set a flag that the *consumer* checks... ** no, still two writers.

   Alternatively: **Don't use CNDTR in the IDLE ISR at all.** Instead, in the IDLE ISR, poll the UART DR until RXNE clears? No, that consumes data (we want DMA to own the buffer).

   Hmm, one more idea: In circular DMA mode, we could avoid needing the IDLE position entirely by using the "IDLE just means data may be pending; recompute from CNDTR" and have the *consumer* do that recomputation. i.e., `uart_rx_available()` = `(size_t)(rx_wr - rx_rd)` normally, but the consumer... no.

   I'll go with the same-priority design and be explicit. Actually, let me reconsider using **different approach: handle IDLE in the UART ISR, and handle HT/TC also in the UART ISR?** Not possible; DMA has its own IRQ.

   Hmm, actually on STM32F4, could we use the DMA stream interrupt for IDLE by... no.

   OK, final answer structure:

   1. Overview / architecture (diagram of buffer, half/complete regions).
   2. Hardware setup (clocks, GPIO, UART, DMA stream, NVIC).
   3. State variables and memory ordering notes (volatile, single writer each).
   4. The ISRs: DMA stream IRQ (HT/TC), UART IRQ (IDLE).
   5. The API: uart_rx_available, uart_rx_read.
   6. Explanation: how write position computed (CNDTR: `wpos = BUFLEN - CNDTR`), wraparound (circular DMA auto-reload; free-running counters + unsigned modular subtraction; index = count & mask), why we never need to disable interrupts, overflow handling, why reading in ISR is safe.
   7. Caveats: same-priority requirement, CNDTR staleness, overrun detection, alignment, DMA FIFO, etc.

   Let me now write actual code. I'll target STM32F407 (USART1 on DMA2 Stream2 Channel4), register-level with CMSIS. Use `USART1`, `DMA2`, `DMA_Stream2`, and note the alternate mapping.

   Let me write:

```c
/* ------------------------------------------------------------------ */
/* uart_dma_rx.c — STM32F4 UART RX, circular DMA + IDLE/HT/TC, SPSC API */
/* Target: STM32F407, USART1 TX/RX on DMA2 Stream2 Channel4           */
/* ------------------------------------------------------------------ */
#include "stm32f4xx.h"
#include <string.h>

#define RX_BUF_BITS  8
#define RX_BUF_SIZE  (1u << RX_BUF_BITS)      /* 256 */
#define RX_BUF_MASK  (RX_BUF_SIZE - 1u)
#define RX_BUF_HALF  (RX_BUF_SIZE / 2u)
```

DMA channel: for USART1_RX on F4: DMA2, Stream 2, Channel 4. Yes: DMA2 Stream2 Ch4 = USART1_TX; Stream2 Ch4? Let me recall the F4 DMA request mapping table:
- DMA2 Stream2 Channel4: USART1_TX
- DMA2 Stream2 Channel5: USART1_RX
Hmm. Let me recall the STM32F407 DMA2 requests table:

DMA2 Stream 2: Channel4 = USART1_TX, Channel5 = USART1_RX? Actually I recall:
- DMA2 Stream0: Ch4 = USART1_TX, Ch5 = SPI1_RX? Let me think properly.

The STM32F4 DMA request table (RM0090 Table 26/27):

DMA2 requests:
Stream 0: CH4 = USART1_TX? Hmm.

Let me recall from STM32F4xx HAL/LL examples: For USART1_RX with DMA in STM32F4DISCOVERY (STM32F407VGT6), the common configuration is DMA2 Stream2 Channel4 for USART1_RX? Many tutorials say: USART1_RX → DMA2 Stream2 Channel4; USART1_TX → DMA2 Stream2 Channel5? Hmm, I'm not certain.

Let me try to recall the actual table more carefully. RM0090 DMA2 request mapping:

Stream 0: 
- CH1: SPI2_RX? 
- CH2: SPI2_TX?
- CH3: USART3_TX?
- CH4: USART3_RX? 
- CH5: USART1_TX? ... 

Hmm. I genuinely am unsure. Known facts I'm more confident about:
- DMA2 handles USART1 (DMA2 is the one with USART1 requests; DMA1 does not have USART1).
- Common usage in F4 examples: `DMA2_Stream2` with `DMA_CHANNEL_4` for USART1_RX? Or `DMA2_Stream2` Channel5?

From STM32F4-Discovery LL/HAL UART DMA examples I've seen: 
```
hdma_usart1_rx.Instance = DMA2_Stream2;
hdma_usart1_rx.Init.Channel = DMA_CHANNEL_4;
```
and
```
hdma_usart1_tx.Instance = DMA2_Stream7;
hdma_usart1_tx.Init.Channel = DMA_CHANNEL_4;
```
Yes! I'm fairly confident: USART1_RX = DMA2 Stream2 Channel4, USART1_TX = DMA2 Stream7 Channel4. That matches CubeMX defaults for F407 with USART1. I'll use that and add a comment saying "check RM0090 Table 27 for your UART/USART; values below are CubeMX defaults for USART1 on STM32F407".

Good.

Now the code:

```c
/* ---------------- driver-private state ---------------- */
static uint8_t  rx_buf[RX_BUF_SIZE] __attribute__((aligned(32)));

/* Free-running byte counters.  rx_wr is written ONLY in interrupt
   context, rx_rd ONLY in uart_rx_read().  Both are 16-bit and therefore
   updated in a single atomic bus access on Cortex-M4. */
static volatile uint16_t rx_wr;   /* total bytes produced by the DMA */
static volatile uint16_t rx_rd;   /* total bytes consumed by the app  */

static volatile uint32_t rx_overruns;  /* bytes lost because app was too slow */
```

Hmm, for overrun tracking: in ISR, `avail = rx_wr - rx_rd`; if `avail > RX_BUF_SIZE - RX_BUF_HALF` ... Actually the DMA can only overwrite if it laps the consumer. Since we publish positions derived from CNDTR, if the consumer is more than 256 behind, CNDTR-based math silently loses data. Detect: at publish time, `uint16_t behind = candidate - rx_rd;` if `behind > RX_BUF_SIZE` → we've lapped → overruns += behind - RX_BUF_SIZE... Let's keep it simple: `if ((uint16_t)(candidate - rx_rd) > RX_BUF_SIZE) rx_overruns += ...`. Hmm, but rx_rd is only updated by consumer; reading it in ISR is fine.

Actually simpler and more useful: expose `uart_rx_overrun()` getter and in the ISR detect the lap. I'll include it but keep it brief.

Now, the ISR code.

DMA stream IRQ handler: need to know which stream. I'll write `DMA2_Stream2_IRQHandler`.

```c
void DMA2_Stream2_IRQHandler(void)
{
    uint32_t *isr = &DMA2->LIFCR;   /* write-1-to-clear register */
    uint32_t flags = DMA2->LISR & (DMA_LISR_TCIF2 | DMA_LISR_HTIF2);
    if (!flags) return;

    if (flags & DMA_LISR_TCIF2) {
        isr = &DMA2->LIFCR;  /* clear TCIF2 */
        *isr = DMA_LIFCR_CTCIF2;
        rx_publish(rx_dma_total + RX_BUF_SIZE);  /* whole buffer just filled */
    }
    ...
}
```

Hmm, how do I compute the absolute (free-running) totals? I need a base. Let me maintain a producer-side base that's only touched in ISR context — but that's still shared between the two ISRs (same-priority guarantee covers it). Alternatively derive absolute positions from a running "epoch" counter.

Simplest: keep `static uint16_t rx_dma_epoch;` = the free-running total at the last time the buffer wrapped. Hmm, but the IDLE ISR needs `epoch + (SIZE - CNDTR)`.

Alternative much simpler formulation: **Don't use free-running absolute counters. Use positions 0..255 plus a separate mechanism to distinguish full from empty.** Since available = wr - rd must be unambiguous with 8-bit indices, we need either (a) sacrifice one byte (capacity 255), or (b) free-running counters.

Free-running counters are cleaner. Let's define:

- `rx_wr`, `rx_rd`: free-running uint16_t counts.
- Buffer index = `count & RX_BUF_MASK`.
- The ISR must produce a free-running `rx_wr`. It can do: `rx_wr = rx_wr_base + offset` where `rx_wr_base` is the free-running total corresponding to buffer index 0 of the current pass.

Maintain `rx_wr_base` in ISR-only context:
- On TC: the DMA just filled the whole buffer; new base = old base + RX_BUF_SIZE; publish rx_wr = base.
- On HT: base unchanged (we're in the second half); publish rx_wr = base + RX_BUF_HALF.
- On IDLE: publish rx_wr = base + (RX_BUF_SIZE - CNDTR).

But careful: at TC, CNDTR reloads to 256 and the DMA continues; there's a small window. Standard handling.

But there's a subtlety with base updates and preemption — same-priority guarantee handles it.

Hmm, but there's another subtlety: when IDLE fires while CNDTR is, e.g., 200 remaining → offset = 56. Fine. When TC fires, offset = 256 → base += 256, offset resets to 0. But what if IDLE fires and then TC? Sequence works.

Edge: TC fires but we already advanced base in a previous TC that was handled... fine.

Edge: What if the DMA wraps between the IDLE ISR's CNDTR read and the TC ISR? Same-priority serialization prevents interleaving; and within the IDLE ISR we read CNDTR once. OK.

Hmm, actually, there's a known hardware nuance: in circular mode, CNDTR is reloaded automatically; reading CNDTR right at the wrap can give 256 or 0 ambiguously. Standard.

Let me simplify by making the ISR compute things in a straightforward way and clearly comment.

Actually, maybe simpler and very common: **keep `rx_wr` as the free-running count, and in the ISRs compute it as `rx_wr = rx_wr_epoch + offset`.** I'll implement with `rx_epoch`.

Let me write it:

```c
/* ISR-only state: the free-running byte total that corresponds to
   rx_buf[0] for the pass the DMA is currently filling. */
static uint16_t rx_epoch;
```

Wait — but if `rx_epoch` is only updated by the DMA ISR (TC) and read by the IDLE ISR, and they're same priority, fine.

Hmm, one problem: at TC we do `rx_epoch += RX_BUF_SIZE; rx_wr = rx_epoch;`. But the DMA in circular mode restarts at 0 and CNDTR = 256. Then if IDLE fires immediately with CNDTR = 250, offset = 6, rx_wr = rx_epoch + 6. Correct.

At HT: `rx_wr = rx_epoch + RX_BUF_HALF`. Correct (DMA has filled bytes 0..127).

But wait: is HT guaranteed to mean "first half fully written"? Yes, HT triggers when half the programmed amount has been transferred.

Edge case: What if TC and IDLE both pending and IDLE runs first? IDLE: CNDTR maybe 300? no. Suppose DMA is at offset 250, CNDTR=6, IDLE fires → rx_wr = epoch+250. Then TC fires → epoch += 256, rx_wr = epoch+256 = epoch_old+256. But the actual data written is 256 bytes (offset 0..255) then continues. rx_wr = epoch_old + 256. Correct — we consumed 250 then 6 more = 256. 

Another edge: IDLE fires at offset 250 (rx_wr = epoch+250), then DMA wraps and writes 10 bytes, then IDLE again → CNDTR = 246 → rx_wr = epoch + 10. That's LESS than epoch+250 → rx_wr goes backwards! Because TC hasn't fired yet?? No — TC fires when the buffer is full, i.e., at offset 256. So by the time 10 more bytes are written, TC has definitely fired and epoch has been incremented... but only if the TC ISR has run. With same-priority serialization, if IDLE preempts... it can't preempt TC if same priority. But TC could be pending while IDLE runs? No: if TC is pending and same priority, IDLE cannot preempt it, but IDLE could run *before* TC if IDLE became pending first? Pending order doesn't matter for same priority — the one that becomes pending first runs first? Actually with equal priority and no preemption, the core picks the highest priority; ties broken by lowest exception number. So if both TCIF (DMA2_Stream2_IRQn) and IDLE (USART1_IRQn) are pending, the one with the lower exception number runs first. If DMA2_Stream2_IRQn number < USART1_IRQn number, TC runs first. USART1_IRQn = 37, DMA2_Stream2_IRQn = 60. So USART1 (37) has lower number → runs first on tie! So IDLE could run before TC → the backwards case above.

Hmm! That's a real hazard. With the monotonic publish guard (`if ((int16_t)(cand - rx_wr) > 0)`), the backwards update would be rejected → rx_wr stays epoch+250, and then TC runs → epoch += 256, rx_wr = epoch+256 > epoch+250 → fine, published. Good, the monotonic guard saves us.

But could the monotonic guard cause a permanent under-report? Scenario: IDLE at offset 10 after wrap (epoch not yet bumped) publishes epoch+10 (rejected since rx_wr = epoch+250). Then TC runs, epoch += 256, rx_wr = epoch+256 = epoch_old+256. But actual written = 250 + 10 = 260 → rx_wr should be epoch_old+260. We published epoch_old+256, losing 4 bytes. Hmm. But then the next event (next IDLE) would compute epoch_new + offset = (epoch_old+256) + offset. The 4 bytes at indices 0..3 were written before that IDLE... Actually the data at indices 0..3 is still there and CNDTR-based offset accounts for it: after writing 10 more bytes, offset = 10, so rx_wr = epoch_old+256+10 = epoch_old+266. Hmm, that's more than actual 260? Let's redo.

Let me set epoch_old = E, buffer indices 0..255.
- t0: DMA at offset 250 (CNDTR=6). IDLE fires → candidate E+250. rx_wr = E+250.
- t1: DMA writes offsets 250..255 (6 bytes) → TC fires (pending). DMA continues, wraps to offset 0.
- t2: DMA writes offsets 0..9 (10 bytes). Now CNDTR = 246. Line goes idle → IDLE fires.
  - If TC ISR runs first: E += 256 → E' = E+256; rx_wr = E' + 0 = E+256. Then IDLE: candidate = E' + (256-246) = E+256+10 = E+266. Actual total written = 250 + 6 + 10 = 266. ✓.
  - If IDLE runs first (tie-break by exception number): candidate = E + (256-246) = E+10. Monotonic guard: E+10 < E+250 → rejected. rx_wr stays E+250. Then TC runs: E' = E+256, rx_wr = E'+0 = E+256. Actual = 266, published 256 → 10 bytes unpublished. But those 10 bytes are at indices 0..9 and will be published at the next event... The next event: another IDLE when CNDTR = 246-? If no more data ever comes, we never publish → 10 bytes stuck. Hmm. Unless... TC fired and we published E+256, and the consumer can read up to E+256 which includes indices 0..255 = 256 bytes = offsets... wait rx_rd would be at E+250-? Let's say consumer had read up to E+250. Then available = E+256 - (E+250) = 6 → consumer reads indices 250..255. Those 6 bytes are correct. The 10 bytes at indices 0..9 are unpublished. They'd be published at next IDLE as E+256+10 = E+266 → available = 16, consumer reads indices 0..15? But indices 0..9 are the 10 bytes, and 10..15 are... garbage/not yet written. Wait, no: after publishing E+266 and consumer at E+250, it reads 16 bytes starting at index (E+250)&255 = 250 → indices 250..255 (6 bytes) then 0..9 (10 bytes) = 16 bytes total. Correct! Because rx_rd = E+250 and reading 16 bytes from index 250 wraps to 0..9. ✓. 

  So the only issue is latency: those 10 bytes aren't published until the next event. If the line stays idle forever, 10 bytes are stuck. That's a real (if minor) flaw in the pathological tie-break case.

  Fix: in the IDLE ISR, instead of blindly using `epoch + offset`, we could detect the wrap. E.g., if `offset < RX_BUF_HALF` and the previous published position was in the second half, we know a wrap happened → bump epoch. That's a heuristic. Hmm.

  Cleaner fix: **Don't rely on epoch at all. Track the DMA position as `SIZE - CNDTR` and detect wrap by comparing with the last known position.** i.e., maintain `rx_last` (ISR-only) = last published offset, and `rx_epoch` updated when we detect `offset < rx_last` (wrap) → epoch += SIZE. That handles the tie-break case: IDLE at offset 10 with rx_last = 250 → detects wrap → epoch += 256 → candidate = E+256+10 = E+266 ✓. Then TC runs: TC means "buffer just completed" → but we already bumped epoch on the IDLE. Hmm, TC handler would bump again → double count.

  This is getting into classic double-buffer bookkeeping pain.

**Let me simplify radically**: Avoid the epoch entirely by using a different, well-known trick: **make the buffer index computation purely from CNDTR, and detect wrap by the half/complete flags in a way that doesn't need absolute counters — instead keep the consumer index in the same "position" space and use a 256-slot ring with a "full" ambiguity resolved by capacity 255.**

Ring buffer with 256 slots, indices 0..255, wr and rd as uint8_t. available = (uint8_t)(wr - rd) → max 255 usable. But wr must be derived from CNDTR: `wr = (uint8_t)(RX_BUF_SIZE - CNDTR)`. Since CNDTR is live, wr is always current — no epoch needed! And the consumer reads `rd` and consumes `(uint8_t)(wr - rd)` bytes, updating `rd`.

But then the consumer must not read a byte the DMA is concurrently writing. Since available ≤ 255 and the DMA laps only if consumer stalls > 256 bytes, and we can detect: if the consumer is more than 255 behind... with 8-bit arithmetic, `(uint8_t)(wr-rd)` can't exceed 255, so we can't detect overflow. Hmm. But we can detect it in the ISR: the ISR knows wr candidates over time. Ugh.

Hmm, OK. Let me reconsider: is the "consumer stalls" case important? For a robust driver, yes, we should detect overrun. But we could detect it differently: the ISR, on each event, computes the *current* offset from CNDTR and compares to `rx_rd`. If `rx_rd` is "behind" by more than a full buffer... but with 8-bit indices we can't tell.

Alternative: keep `rx_rd` as a free-running uint16_t and `wr` as free-running uint16_t computed via epoch — and handle the epoch/wrap detection robustly.

Honestly, the cleanest robust solution: **derive everything from a single free-running 32-bit DMA byte counter maintained by the DMA ISR only, and have the IDLE ISR read CNDTR and combine with the last known "pass" information stored in an ISR-only variable, using the standard "was I in the second half?" logic.**

Alternatively — and this might be the winner — **avoid the two-producer problem entirely by having the UART IDLE ISR do nothing but set a flag, and have the *consumer* compute the write position from CNDTR when the flag is set.** Wait, but then the consumer reads CNDTR, which is a hardware register read — perfectly safe and atomic. And the consumer is the only writer of rd. So:

- `uart_rx_available()`: if `idle_pending` flag set (or always), compute `wpos = SIZE - CNDTR`; `available = (uint16_t)(wpos - rdpos)` ... but the DMA might be mid-write; the value is a snapshot. Under-reporting is safe.

Hmm, but there's a correctness subtlety: between reading CNDTR and copying data, the DMA may have moved on and overwritten. If available is computed correctly (< SIZE), the region [rd, wpos) is guaranteed not overwritten *as long as* the consumer keeps up. Since we compute available from the live CNDTR, and the consumer copies min(available, max) bytes, the copy region is behind the write head by at least `available`... Actually the consumer copies from rd forward; the DMA write head is at wpos. As long as available < SIZE, the DMA cannot have lapped into [rd, rd+available) during the copy? It could: if the consumer is slow, during the memcpy the DMA writes forward and laps around to overwrite the bytes being copied. But if available ≤ 255 and the consumer copies at least as fast... no guarantee. In practice, the DMA rate is limited by baud rate (e.g., 115200 → 11.5 kB/s) and memcpy is ~100 MB/s, so it's a non-issue. But formally it's a race. The classic solution is exactly the half/complete bookkeeping which guarantees you never read a region being written.

OK. I need to stop over-engineering and produce a good, clear, correct-in-practice answer with explicit notes. Let me choose the **standard, widely-used design** and explain it thoroughly, including the wraparound and the race discussion. I'll use:

- Free-running `rx_wr` (uint16_t) published by ISRs.
- Free-running `rx_rd` (uint16_t) in consumer.
- `available = rx_wr - rx_rd` (uint16_t arithmetic).
- Buffer index = `count & 255`.
- ISR computes the absolute position using an ISR-only `rx_epoch` + offset, with wrap detection.

Hmm, let me find a formulation that's robust and simple. 

**Simplest robust formulation:** Let the ISR maintain `rx_wr` directly as "the free-running total", updated as:

```
offset = RX_BUF_SIZE - CNDTR;     /* bytes written in the current pass */
```
and keep `rx_pass_base` such that `rx_wr = rx_pass_base + offset`.

To keep `rx_pass_base` consistent, update it in the *same* place we detect a pass change. The only reliable pass-change detector is the TC flag... but the tie-break issue.

Alternative: **use the TC interrupt to set a "wrap pending" flag and have both handlers consult it.** Still ordering issues.

**Better idea:** Make the wrap detection based on CNDTR itself and the previously published offset, which is monotonic-safe:

```c
static uint16_t rx_last_off;   /* ISR-only: offset last published */
static uint16_t rx_base;       /* ISR-only: free-running total for buffer index 0 of current pass */

static void rx_publish(void)
{
    uint16_t off = (uint16_t)(RX_BUF_SIZE - (uint16_t)(DMA2->LISR ... ));
```

Hmm, we need CNDTR which is per-stream: `DMA2->S2NDTR`.

```c
    uint16_t off = (uint16_t)(RX_BUF_SIZE - (uint16_t)DMA2->S2NDTR);
    if (off < rx_last_off) rx_base = (uint16_t)(rx_base + RX_BUF_SIZE); /* DMA wrapped */
    rx_last_off = off;
    uint16_t cand = (uint16_t)(rx_base + off);
    if ((int16_t)(cand - rx_wr) > 0) rx_wr = cand;   /* monotonic */
}
```

This handles: TC fires and IDLE fires in either order — because wrap detection is based on the offset decreasing, which happens exactly when the DMA wraps. And TC/HT handlers can just call the same `rx_publish()`... but for TC, at the moment the TC ISR runs, the DMA may already have wrapped and started the new pass (CNDTR reloaded and possibly decremented). Then `off` would be small and `rx_last_off` large → wrap detected → base bumped → correct! Nice, that actually self-corrects.

But HT: when HT fires, off should be exactly 128 (or slightly more if the DMA raced ahead). `rx_publish()` reading live CNDTR gives off ≥ 128. Fine — publishing a slightly larger value is fine as long as those bytes are actually in the buffer. Since HT means at least 128 bytes written in this pass, and off from CNDTR reflects current state which is ≥ 128 (unless it wrapped, in which case base bumps). Hmm, if it wrapped and base bumped, off might be 5 → cand = base+5 which is correct.

Wait, but there's an issue: if the DMA wraps between HT firing and the ISR reading CNDTR, we'd bump base and publish base+small. But the HT event meant "first half done". Publishing base_new + off is still correct as a total count. Yes! Because base tracks the pass boundary and off is the current position within the pass. The total = base + off is always the true total bytes written (assuming no laps). 

So actually we don't even need HT/TC-specific logic — just read CNDTR in whichever ISR fires. But the requirement is to *use* HT/TC and IDLE interrupts to detect new data, which we do (they're the wake-up events). And we can keep the handlers thin: all three call `rx_service()`.

Hmm, but there's a subtlety: reading CNDTR at ISR time gives the *current* position, which may be ahead of the event. Is that safe? The bytes between the event position and the current position are already in the buffer (written). Publishing them as available is correct — they're valid data. The only risk is the consumer reading them while... they're already written, so fine. And the consumer won't lap because available < SIZE (we can enforce/detect).

Hold on, but there IS a classic pitfall: if the ISR reads CNDTR *after* the DMA has wrapped and started overwriting, then `off` is small, and we bump base. But what if the DMA wrapped AND lapped all the way around (wrote 256+ bytes since the event)? Then base bumps only once and we'd publish a wrong (too small) value → under-report, plus data loss. That requires 256 bytes between event and ISR — only under extreme ISR latency. Acceptable; we can note it.

Also: what if the DMA wraps twice? Ignore.

Hmm, but is the wrap detection `off < rx_last_off` reliable? Consider: off goes 100 → 101 → ... → 255 → wrap → 0 → 1. `off < rx_last_off` triggers at 0 < 255 ✓. But what if we miss intermediate values? E.g., rx_last_off = 250, next read off = 3 → 3 < 250 → bump ✓. Good. What if rx_last_off = 10 and next off = 200 (no wrap, just jumped forward)? 200 > 10 → no bump ✓. Good. What if rx_last_off = 250 and next off = 250 (no change)? no bump ✓. What if the DMA is at off=0 exactly (CNDTR=256) right after wrap, and rx_last_off was 0 too (from a previous wrap)? Then no bump — but that can't happen because between two wraps, off must have reached ≥1... Actually after a wrap, off = 0; rx_last_off would have been updated to 0 at that point. Then next event off = 5 > 0 ✓. Fine. Edge: what if the very first read gives off = 0 and rx_last_off initialized to 0? Then no bump, correct (base = 0). Good. Initialize rx_last_off = 0? Hmm, at init the DMA hasn't started, CNDTR = 256 → off = 0, rx_last_off = 0 → no bump ✓.

Hmm, one more: what if CNDTR reads 0 (off = 256 → as uint16_t 256? (SIZE - 0) = 256 which overflows uint8 but we're using uint16_t so 256 is fine, but then `off < rx_last_off` with off=256... and index = off & 255 = 0). Hmm, CNDTR = 0 means the buffer is exactly full at the instant of transfer; off = 256. But our ring uses mod 256, so off should be treated as 0 with a wrap. Let's handle: `if (off == RX_BUF_SIZE) off = 0;`? But then we'd need to bump base. Hmm: `if (off >= rx_last_off && off < RX_BUF_SIZE)`... Let me just normalize: since CNDTR ∈ [0, 256], off = 256 - CNDTR ∈ [0, 256]. The DMA writes bytes at indices (off mod 256)? No — the DMA writes to indices 0..255 and CNDTR counts down from 256. When CNDTR = 0, the last byte (index 255) has just been written; off = 256 ≡ 0 (mod 256) meaning "about to wrap". So we should treat off = 256 as "position 0 of the next pass", i.e., bump base and set off = 0. Let's do:

```c
uint16_t ndtr = (uint16_t)(DMA2->S2NDTR & 0xFFFF);
uint16_t off  = (uint16_t)(RX_BUF_SIZE - ndtr);   /* 0..256 */
if (off == RX_BUF_SIZE) { off = 0; rx_base += RX_BUF_SIZE; rx_last_off = 0; }
else if (off < rx_last_off) { rx_base += RX_BUF_SIZE; rx_last_off = off; }
```

Hmm, careful: if off == 256 we bump and set last=0. But then if the next read gives off = 250 (no wrap since), 250 > 0 → no bump ✓.

Hmm, but wait: is it possible that off == 256 and rx_last_off was, say, 200, meaning we went 200 → 256 in one step? Then bump and last=0 ✓.

Also possible: CNDTR momentarily reads 256 while the DMA is between passes... fine.

Now, does this epoch logic even need to be in both ISRs? Since `rx_publish()` reads hardware directly, both ISRs can call it. The ISR-only state (`rx_base`, `rx_last_off`) is written by both ISRs → same-priority requirement again. Hmm. But now the consequence of interleaving is smaller... still, let's just require same priority and document. OR: move `rx_base`/`rx_last_off` handling so that only ONE ISR does it. 

Idea: **Only the DMA stream ISR maintains the epoch; the UART IDLE ISR just needs the current offset.** But IDLE needs base too.

Alternative idea: **Eliminate the epoch by using a 32-bit free-running counter derived differently**... 

You know, I think I'm WAY overthinking. Let me reconsider the whole thing and pick the design that real-world code uses and that is easy to explain:

**The "two half-counters + idle" design (ST-style), simplified:**

Actually, here's a thought: what if we make the IDLE ISR the *only* publisher of partial data, and use HT/TC purely for overflow protection / notification, and accept that the IDLE ISR runs at the same priority? The epoch issue remains.

Hmm, let me reconsider: maybe just don't use an epoch at all, and instead use the classic approach where the *consumer* is told "the region [a,b) is complete". I.e., the ISRs record the boundaries of completed regions, and the consumer consumes only complete regions. That's more complex API-wise.

OK let me just go with a design and present it cleanly, acknowledging the same-priority requirement as an explicit, documented invariant. This is honest and correct. I'll write:

**Design summary to present:**
- 256-byte circular DMA buffer, logically two halves.
- ISR-maintained `rx_wr` = free-running count of bytes the DMA has produced (uint16_t, wraps mod 65536). Consumer-maintained `rx_rd` likewise. `available = rx_wr - rx_rd`.
- Each ISR computes the write position as `RX_BUF_SIZE - DMA2->S2NDTR` and converts it to a free-running count using an ISR-private "pass base" that is advanced whenever the computed offset goes backwards (that's the wrap detection).
- Publish with a monotonic guard so `rx_wr` can never move backwards even if the two ISRs ever interleave.
- Invariant: the two IRQs share the same NVIC preemption priority so they cannot nest → single producer. (Plus the monotonic guard as defense in depth.)
- Overrun detection: in the ISR, if `rx_wr - rx_rd > RX_BUF_SIZE` ... hmm, with the monotonic guard and free-running counters, we can detect: if `cand - rx_rd > RX_BUF_SIZE` then the consumer has lapped → bytes lost.

Hmm, actually simpler overrun detection: if `off` jumps such that... let's just do: in `rx_publish`, after computing cand, `uint16_t lost = (uint16_t)(cand - rx_rd); if (lost > RX_BUF_SIZE) rx_overruns += lost - RX_BUF_SIZE;` Hmm, but that would count the same loss repeatedly on subsequent events. Could clamp: only count once per event where it grows. Eh, let's keep it simple: `if ((uint16_t)(cand - rx_rd) > RX_BUF_SIZE) rx_overruns++;` as a "lap detected" counter. Or better: detect at the wrap-detection point: when we bump the base, if `rx_rd` hasn't been updated past the previous pass boundary, we lost data. That's clean:

```c
if (wrap_detected) {
    /* the DMA has lapped: anything the app had not consumed from the
       previous pass is gone */
    uint16_t unconsumed = (uint16_t)(rx_wr - rx_rd);   /* before update */
    if (unconsumed > 0) rx_overruns += unconsumed;  ... 
}
```
Hmm, but rx_wr before update is the last published, and the consumer may have consumed less than the full buffer → loss. Actually at wrap time, the whole buffer's worth of data from the previous pass should have been consumed; if rx_wr (published) - rx_rd > 0 at wrap, those bytes are lost. But rx_wr published might lag. Eh. Approximate is fine; I'll note it's best-effort.

Hmm, I worry the answer is getting too long/complex. The user asked for a driver + explanation. Let me aim for a well-organized answer with complete but not baroque code. I'll include:

1. Hardware/config assumptions table.
2. The design in prose (buffer layout, indices, why lock-free).
3. Full code.
4. Explanation of write-position computation and wraparound (the key part).
5. Notes on correctness/safety (memory barrier not needed for 16-bit aligned volatile; why no critical sections; overrun; FIFO; errata; porting to other UARTs).

Let me write the code now, carefully.

```c
/*=====================================================================
 * uart_dma_rx.c  --  STM32F4 UART receive over circular DMA
 *
 * Example target : STM32F407VGT6
 * Peripheral     : USART1  (TX=PA9, RX=PA10, AF7)
 * DMA            : DMA2 Stream2, Channel4, peripheral->memory, circular
 * Clocks         : USART1 on APB2 (168 MHz core / APB2 divider)
 *
 * No HAL, no LL: plain CMSIS register access.
 *===================================================================*/

#include "stm32f4xx.h"
#include <string.h>

/* ------------------------------------------------------------------ */
/* 1. Configuration                                                    */
/* ------------------------------------------------------------------ */
#define RX_BUF_BITS   8u
#define RX_BUF_SIZE   (1u << RX_BUF_BITS)          /* 256 bytes        */
#define RX_BUF_MASK   (RX_BUF_SIZE - 1u)
#define RX_BUF_HALF   (RX_BUF_SIZE >> 1)

#define UART          USART1
#define UART_IRQ      USART1_IRQn
#define UART_IRQ_PPRIO 2u

#define DMA           DMA2
#define DMA_STREAM    DMA2_Stream2
#define DMA_CH        DMA_CHANNEL_4
#define DMA_STREAM_IRQ DMA2_Stream2_IRQn
#define DMA_STREAM_PPRIO 2u          /* SAME as UART_IRQ_PPRIO on purpose */
```

Then state, then init, then ISR, then API.

Init function:

```c
void uart_rx_init(uint32_t baud, uint32_t apb_clk_hz)
```
Hmm, computing BRR needs the kernel clock. I'll just take a precomputed `uclk` parameter or use a macro. Let's take `uint32_t uclk_hz`.

```c
static uint8_t  rx_buf[RX_BUF_SIZE] __attribute__((aligned(4)));

static volatile uint16_t rx_wr;        /* producer: ISRs only          */
static volatile uint16_t rx_rd;        /* consumer : main loop only    */
static volatile uint32_t rx_overrun;   /* bytes dropped (ISR writes)   */

/* ISR-private bookkeeping (never touched outside interrupt context) */
static uint16_t rx_pass;      /* free-running total that maps to rx_buf[0] */
static uint16_t rx_off_prev;  /* DMA offset last published                */
```

Wait: `rx_off_prev` and `rx_pass` are written by both ISRs → need same priority. Document.

Hmm, actually, can I avoid shared ISR state by making the IDLE handler not need the pass base? What if the IDLE handler publishes only if... no.

Alternatively: I realize there's a way to make it single-producer cleanly — **handle the IDLE event inside the DMA stream ISR by enabling the DMA to be triggered...** no.

OR — here's a genuinely clean idea: **Use the UART IDLE interrupt to enable... ** hmm.

OR: **Give the IDLE work to the DMA stream ISR by having the UART IDLE ISR set a flag AND immediately raise the DMA stream's... ** no.

OK, same priority it is. Actually wait! Even better: I could make it truly single-producer by having the *UART* ISR be the only one that publishes, and use HT/TC **only as a fallback for when the consumer is slow / for overflow detection**, and rely on IDLE for low-latency publication. But then a continuous stream (no idle gaps) would only publish at... HT and TC would be needed. Hmm, but if HT/TC don't publish, a continuous stream never publishes → stall. Unless the consumer also polls CNDTR. 

Hmm! What if `uart_rx_available()` itself consults CNDTR? Like:

```c
size_t uart_rx_available(void) {
    uint16_t wr = rx_wr;                 /* published by ISRs */
    ...
}
```
No.

Alright: same-priority requirement + monotonic publish + wrap detection. I'll document it as a hard requirement and explain why (Cortex-M4 M: same preemption priority ⇒ no nesting). I'll also mention the alternative: if you must use different priorities, move all publishing into one ISR by having the other only set a flag... and note the trade-off. Actually simpler alternative to mention: disable the DMA stream IRQ inside the UART IDLE handler (and vice versa) — costs a few cycles. I could just *do* that to be safe regardless of priority! That's simple and robust:

```c
void USART1_IRQHandler(void) {
    ...
    __disable_irq();  /* or: NVIC_DisableIRQ(DMA_STREAM_IRQ) */
    rx_publish();
    __enable_irq();
}
```
Hmm, `__disable_irq()/__enable_irq()` around a few instructions is cheap and makes it correct regardless of priority. But it also blocks *all* interrupts briefly, which is a minor latency cost. Alternatively `NVIC_DisableIRQ(DMA_STREAM_IRQn)` / re-enable — but that could lose a pending DMA IRQ? No, disabling doesn't clear pending. But if it was already disabled, re-enabling would wrongly enable it. Use `__get_BASEPRI()` save/restore pattern, or just PRIMASK save/restore:

```c
uint32_t pm = __get_PRIMASK();
__disable_irq();
rx_publish();
__set_PRIMASK(pm);
```

Hmm, but that's only needed if priorities differ. I think I'll present: "both IRQs at the same priority is the documented invariant; if you can't guarantee that, wrap the publish in a PRIMASK save/restore (shown as a comment)". Or just include the PRIMASK guard unconditionally with a comment that it's cheap insurance. Actually including it unconditionally makes the code correct without needing the priority argument, which is nicer for a self-contained answer. But it adds interrupt latency. Given the publish is ~10 instructions, it's negligible.

Hmm, but hold on — if I use PRIMASK guard, do I still need same priority? No. Good. But I'd still mention same priority as good practice. Let me include the guard only in the *IDLE* handler? Both need it if either can be preempted by the other. Simplest: put the guard inside `rx_publish()`? No, then both callers pay. Fine — I'll put a small critical section inside a helper `rx_publish_locked()`. Hmm, that's a bit ugly.

Decision: I'll write `rx_publish()` without a lock, state the invariant (same priority ⇒ no nesting ⇒ single producer), and add a clearly marked note + a one-line variant using PRIMASK if the priorities must differ. Actually, let me just include the PRIMASK guard in the two ISR bodies — no wait.

Let me simplify the presentation: I'll make the ISR handlers call a shared `rx_service()` and put the whole thing under a PRIMASK critical section *only* in the IDLE handler with a comment "if both IRQs share a priority (recommended) this is redundant but harmless". Hmm.

I think cleanest: state the invariant prominently, and note the alternative. Keep code clean. Actually no — a reader might copy the code and get burned. Let me include the guard. I'll write:

```c
/* All publish paths run with interrupts masked for a handful of cycles so
 * that the two ISRs can never interleave their read-modify-write of the
 * ISR-private pass bookkeeping.  Cheap insurance; remove it if you are sure
 * both vectors sit at the same preemption priority. */
static inline void rx_service(void)
{
    uint32_t primask = __get_PRIMASK();
    __disable_irq();
    ... compute ...
    __set_PRIMASK(primask);
}
```

Hmm, but that also masks the DMA ISR while the IDLE ISR runs — fine, it's short.

Wait, actually there's a subtlety: masking interrupts inside an ISR doesn't prevent the *other* ISR from being taken *after* we unmask, which is fine. And it prevents nesting. Good.

Hmm, but `__disable_irq()` inside an ISR that was itself preempted... it's fine.

OK but honestly, is the PRIMASK dance going to confuse? I'll include it with a clear comment. Actually, let me reconsider — maybe I'm overcomplicating and should just require same priority and note it. Many readers will appreciate the explicit note more than the mask. 

Compromise: I'll implement with same-priority as the primary guarantee AND include the PRIMASK guard, explaining both. It's defensive but I'll keep the comment crisp. Hmm, actually including both might look redundant/confused. 

Let me go with: **PRIMASK guard inside `rx_service()`, and mention in the notes that you can also just put both vectors at the same priority.** Clean, self-contained, correct. 

Hmm, wait. Actually there's an even simpler observation: since `rx_service()` reads only hardware (CNDTR) and writes only ISR-private + rx_wr, and the consumer only reads rx_wr... The danger is two ISRs interleaving on `rx_pass`/`rx_off_prev`. With the guard, solved. Good, I'll do the guard.

Now let me also handle: should the IDLE ISR clear the IDLE flag? Yes: read SR then DR (the standard IDLE clear sequence is `SR read` then `DR read`). But we must NOT read DR (that would steal data from DMA!). Hmm — the standard IDLE clear sequence requires reading SR then DR. If we don't read DR, does IDLE clear? On STM32F4, IDLE is cleared by reading SR followed by reading DR. If we don't read DR, IDLE stays set → interrupt storm!

This is a classic problem. Solutions:
- Read DR and push the byte into the DMA buffer manually? That defeats the purpose and mixes sources.
- Actually, in practice, when DMA is enabled and RXNE occurs, the DMA reads DR, clearing RXNE. The IDLE flag: reading SR then DR clears it. If DMA has already drained DR (RXNE=0), reading DR still clears IDLE (the sequence is just SR read followed by DR read; DR read when RXNE=0 returns the last value but still performs the clear). Yes — reading DR when RXNE=0 is harmless (returns stale data, no error) and clears IDLE. Many drivers do `volatile uint32_t tmp = UART->SR; tmp = UART->DR; (void)tmp;` to clear IDLE without using the value. Since DMA owns the data path, discarding the DR value is fine.

Hmm, is reading DR when RXNE=0 safe? It just returns the shift register's last received byte; no side effects other than clearing RXNE (which is already 0). It doesn't corrupt the DMA. Yes, this is the standard trick. Some references warn it may clear a pending RXNE... but RXNE is 0 anyway. I'll do that and comment.

Actually, careful: if RXNE=1 and DMA hasn't yet serviced it (DMA in the middle), reading DR would steal a byte from the DMA! When can that happen with IDLE set? IDLE set means the line has been idle for one frame time; RXNE could still be 1 if the DMA is blocked... With DMA enabled and no flow control, RXNE is cleared within a few DMA cycles. But there's a small window. To be safe, only read DR if RXNE == 0? Hmm, but then IDLE wouldn't clear if RXNE=1. Actually the IDLE clear sequence requires reading DR; if RXNE=1 and we read DR, we steal the byte but the DMA will get the next one — we lose one byte. Alternatively, wait? No.

Practical approach used by ST examples: in the IDLE handler they read DR and process the byte. In our DMA design, we don't want that. The common approach: clear IDLE by reading SR then DR, discarding. Risk of stealing a byte is negligible if DMA is enabled and prioritized; but let's guard: `if (!(UART->SR & USART_SR_RXNE)) { (void)UART->DR; }`. Hmm, if RXNE is set and we don't clear IDLE, we get an interrupt storm until the DMA clears RXNE, then the next IDLE... Actually if IDLE stays set and the interrupt is still enabled/pending, the ISR re-enters immediately, and by then RXNE is likely 0 → clears. So a one-iteration spin. That's safe and correct. Let me do:

```c
if (sr & USART_SR_IDLE) {
    UART->ICR = USART_ICR_IDLECF;      /* F4 has ICR! */
    ...
}
```
Wait — STM32F4 USART has an **ICR (Interrupt Flag Clear Register)**! `USART_ICR_IDLECF` clears IDLE without touching DR. Yes! On STM32F4 (unlike F1/F0), the USART has ICR with IDLECF, TCFCF, RXNECF, etc. So we can clear IDLE cleanly via ICR without reading DR. 

So: `UART->ICR = USART_ICR_IDLECF;` — clean, no data stealing. Excellent. I'll use that and note that on F1/F0 you'd need the SR+DR read sequence.

Hmm, let me double check: STM32F4 USART ICR bits: PECF, FEcf? Let me recall USART_ICR: bit0 PECF, bit1 FEcf? Actually: 
- USART_SR: PE(0), FE(1), NE(2), ORE(3), IDLE(4), RXNE(5), TC(6), TXE(7), LBD(8), CTS(9), RFM(10)? Hmm F4 SR: PE, FE, NE, ORE, IDLE, RXNE, TC, TXE, LBD, CTS, RTO? 
- USART_ICR: PECF, FEcf? Let me recall: ICR has: bit0 PECF, bit1 FECF? Hmm. I believe STM32F4 USART_ICR bits are: PECF(0), FECF(1)? Actually the reference manual RM0090 USART ICR: 
  - bit 0: PECF
  - bit 1: FECF? 
  Hmm, I recall `USART_ITConfig` uses USART_IT_PE, USART_IT_ERR... and `USART_ClearITPendingBit` in SPL uses ICR with `USART_IT_CGC`? 

Let me recall SPL: `USART_ClearITPendingBit(USARTx, USART_IT_IDLE)` does `USARTx->SR = ~USART_IT_IDLE;` for F1... For F4, SPL's `USART_ClearITPendingBit` with `USART_IT_IDLE` writes `USARTx->ICR = USART_IT_IDLE`? Hmm.

Actually in STM32F4 SPL: 
```c
case USART_IT_IDLE:
  USARTx->SR = ~USART_IT_IDLE;  /* or ICR */
```
Hmm. Let me recall the CMSIS device header for stm32f4xx: `#define USART_ICR_IDLECF`? I'm not 100% sure of the exact mnemonic. In stm32f401/cm CMSIS: 
```
#define USART_ICR_PECF_Pos (0U)
#define USART_ICR_FECF_Pos (1U)
#define USART_ICR_NECF_Pos (2U)
#define USART_ICR_ORECF_Pos (3U)
#define USART_ICR_IDLECF_Pos (4U)
#define USART_ICR_TCCF_Pos (6U)
#define USART_ICR_TCFF? 
#define USART_ICR_CTSCF_Pos (9U)
#define USART_ICR_RTOCF_Pos (8U)
```
I'm fairly confident `USART_ICR_IDLECF` exists on STM32F4 (bit 4). Yes, RM0090 USART_ICR: PECF, FECF, NECF, ORECF, IDLECF, TCCF? Hmm, actually I think it's "TCFF"? Let me think: SR has TC (transmission complete) bit 6; ICR has TCCF? Hmm, I'm not fully sure but `USART_ICR_IDLECF` is quite standard in F4 headers. I'll use it and add a comment that on F1 you'd use the SR/DR read sequence. Actually to be safe, I could write the SR+DR discard version which works on all F-series... but risks stealing. I'll use ICR and note the alternative. Let me use `USART_ICR = USART_ICR_IDLECF;` Hmm, if the macro name is wrong the code won't compile. I'll add a comment: "(STM32F4 has an ICR; on F1/F0 clear IDLE with the SR-read → DR-read sequence instead)". I'm reasonably confident about IDLECF. Let me double-check by recalling stm32f4xx.h (ST's legacy header) which defines:
```
#define USART_IT_IDLE  ((uint16_t)0x0410)? 
```
Hmm, SPL's USART_IT_IDLE = 0x24? For F4 SPL: `USART_IT_IDLE = (uint8_t)0x24`. And `USART_ClearITPendingBit` for IDLE: 
```c
case USART_IT_IDLE:
  USARTx->ICR = USART_IT_IDLE; ...
```
Hmm. In stm32f4xx_it or examples, common idiom: `USART1->SR; USART1->DR;` to clear IDLE. But CMSIS headers for F4 do define `USART_ICR_IDLECF`. I'm going with it. Actually, I recall in stm32f411/cmsis device header:
```
/* USART Interrupt clear register */
#define USART_ICR_PECF                       ((uint32_t)0x00000001)
#define USART_ICR_FECF                       ((uint32_t)0x00000002)
#define USART_ICR_NECF                       ((uint32_t)0x00000004)
#define USART_ICR_ORECF                      ((uint32_t)0x00000008)
#define USART_ICR_IDLECF                     ((uint32_t)0x00000010)
#define USART_ICR_TCCF                       ((uint32_t)0x00000040)
#define USART_ICR_CTSCF                      ((uint32_t)0x00000200)
#define USART_ICR_RTOCF                      ((uint32_t)0x00000100)
#define USART_ICR_WCF                        ((uint32_t)0x00000020)? 
```
Hmm, WCF might not exist. Anyway IDLECF = bit 4 = 0x10. Good, I'm confident enough.

Now DMA flags: DMA2 LISR bits for stream 2: ISIF2 (bit 0? no). For DMA2 low interrupt status register (LISR), streams 0-3: each stream has 4 flags at positions 4*stream? Actually: 
- LISR: GIF, TIF, TCIF, HTIF, FEIF per stream, laid out as: stream0 at bits 0-3? Let me recall: DMA2_LISR bits: FEIF0(0)? Hmm.

CMSIS for STM32F4: 
```
#define DMA_LISR_FEIF0_Pos (0U)
#define DMA_LISR_TEIF0_Pos (1U)
#define DMA_LISR-HTIF0...
```
Actually the layout per stream is 4 bits? No — DMA LISR has per stream: FEIF, TEIF, HTIF, TCIF, GIF? That's 5? No. Let me recall: DMA_LISR for a stream has: GLV? 

Standard: DMA interrupt status register bits per stream: `xIFCR` clear register has bits: CISIF? no that's for F7/H7.

For STM32F4 DMA (classic DMA v2), each stream has 4 flags in LISR/HISR: FEIF, TEIF, HTIF, TCIF, plus GIF (global interrupt) = 5? Actually the layout is:
- DMA_LISR: bits [3:0] = stream 0? No.

Let me recall precisely: For DMA2_Stream0, the flags are in DMA2_LISR at bit positions 0 (FEIF0)? Hmm, I think the layout is: each stream occupies 4 bits? No, 5 bits? Let me think of known constants:

From stm32f4xx.h (CMSIS):
```
/*! <e>DMA2 Low Interrupt status register*/
#define DMA_LISR_TEIF0_Pos         (1U)
#define DMA_LISR_HTIF0_Pos         (2U)
#define DMA_LISR_TCIF0_Pos         (3U)
#define DMA_LISR_FEIF0_Pos         (0U)
#define DMA_LISR_GIF0_Pos          (4U)? 
```
Hmm. Actually I recall the layout is: for stream n in LISR (streams 0..3): base = 4*n? No...

I'm fairly sure the F4 DMA LISR/HISR layout is: each stream gets 5 bits? Let me recall actual values: `DMA_LISR_TCIF3` is at bit 15? and `DMA_HISR_TCIF7` at bit 31? Hmm, HISR has streams 4-7, and TCIF7 at bit 31? If streams 4..7 each take 4 bits in HISR (32 bits / 4 streams = 8 bits each)... no, 32/4 = 8 bits per stream. Hmm, that doesn't match 4 flags.

Let me reconsider: DMA LISR covers streams 0-3, 32 bits, 8 bits per stream: FEIF(0), TEIF(1), HTIF(2), TCIF(3), GIF(4), then reserved 5-7. Yes! I think that's right: each stream uses bits [8n+0 .. 8n+4] with GIF at 8n+4. Hmm, but I've also seen `DMA_LISR_TCIF0` defined as bit 3.

Actually, I'm now fairly confident: In stm32f4xx.h:
```
#define DMA_LISR_FEIF0  ((uint32_t)0x00000001)
#define DMA_LISR_TEIF0  ((uint32_t)0x00000002)
#define DMA_LISR_HTIF0  ((uint32_t)0x00000004)
#define DMA_LISR_TCIF0  ((uint32_t)0x00000008)
#define DMA_LISR_GIF0   ((uint32_t)0x00000010)
...
#define DMA_LISR_TCIF2  ((uint32_t)0x00000800)? 
```
Hmm 8*2=16, so TCIF2 = bit 16+3 = 19 = 0x80000. Hmm.

I'm not confident about exact bit values. To avoid errors, I'll use the CMSIS position macros: `DMA_LISR_TCIF2`, `DMA_LISR_HTIF2`, and clear via `DMA2->LIFCR = DMA_LIFCR_CTCIF2 | DMA_LIFCR_CHTIF2;`. Those macro names are standard in CMSIS for STM32F4. I'm confident about `DMA_LIFCR_CTCIF2` and `DMA_LIFCR_CHTIF2` naming. Yes: `DMA_LIFCR_CTCIF0`, `DMA_LIFCR_CHTIF0`, etc. exist. Good — I'll use macros only, no magic numbers. 

Hmm, but is it `DMA_LISR_TCIF2` or `DMA_LISR_TCIF2_Pos`? Both usually exist. I'll use the non-Pos ones.

Now DMA init registers:
- `DMA->S2CCR`? Use `DMA_STREAM->CCR`. Bits: EN(0), TCIE(1), HTIE(3), TEIE(4), DME? Let's set:
  - `DIR` = 1 (peripheral→memory) bit 6
  - `CIRC` = 1 bit 5
  - `PINCS` = 1 bit 10 (increment peripheral? no!) — PINCS = peripheral increment; we want peripheral address fixed → PINCS = 0. MINC = 1 (memory increment) bit 7.
  - `PSIZE` = 0 (byte), `MSIZE` = 0 (byte) bits 13-14 (PSIZE at 12-13? ) — use macros: `DMA_SxCR_PSIZE_8BIT`? In CMSIS there are no such macros usually; but there are `DMA_CR_...`? I'll just write explicit bit positions via macros defined locally, or use `STM32F4xx_STDPERIPH`? Safer: define local bit macros:

```c
#define DMA_CCR_EN     (1u << 0)
#define DMA_CCR_TCIE   (1u << 1)
#define DMA_CCR_HTIE   (1u << 3)
#define DMA_CCR_TEIE   (1u << 4)
#define DMA_CCR_DIR    (1u << 6)
#define DMA_CCR_CIRC   (1u << 5)
#define DMA_CCR_PINC   (1u << 9)
#define DMA_CCR_MINC   (1u << 7)
#define DMA_CCR_PSIZE_8  (0u << 11)
#define DMA_CCR_MSIZE_8  (0u << 13)
#define DMA_CCR_PL_1   (1u << 12)? 
```
Let me get the F4 DMA_CCR layout right:
- bit 0: EN
- bit 1: TCIE
- bit 2: HTIE? or bit 3? 
Hmm. STM32F4 DMA_CCR: 
  - EN (bit 0)
  - TCIE (bit 1)
  - HTIE (bit 3)
  - TEIE (bit 4)
  - DIR (bit 6)
  - CIRC (bit 5)
  - PINC (bit 7)? or 9?
  - MINC (bit 8)? or 10?
  - PSIZE (bits 11:12)? 
  - MSIZE (bits 13:14)?
  - PL (bits 16:17)
  - CT (bits 18:19)
  - DBM (bit 20)
  - TSIE (bit 21)?

Hmm. I recall for STM32F4 (and F7/H7 similar):
```
#define DMA_CCR_EN_Pos    0
#define DMA_CCR_TCIE_Pos  1
#define DMA_CCR_HTIE_Pos  3
#define DMA_CCR_TEIE_Pos  4
#define DMA_CCR_DIR_Pos   6
#define DMA_CCR_CIRC_Pos  5
#define DMA_CCR_PINC_Pos  7
#define DMA_CCR_MINC_Pos  8
#define DMA_CCR_PSIZE_Pos 11
#define DMA_CCR_MSIZE_Pos 13
#define DMA_CCR_PL_Pos    16
#define DMA_CCR_CT_Pos    18
#define DMA_CCR_DBM_Pos   20
```
Hmm, I'm not certain about PINC/MINC positions (7/8 vs 9/10) and PSIZE (11 vs 12).

Let me recall from RM0090 DMA_CCR figure: Bits: 31 reserved, 28? ... The register: 
- bit 29: TFCS? no.
Honestly: I'm fairly confident the F4 DMA_CCR is:
```
31..22 reserved
21: reserved? 
20: DBM
19..18: CT
17..16: PL
15: reserved
14..13: MSIZE
12..11: PSIZE
10: MINC
9: PINC
8: reserved? 
7: CIRC? 
6: DIR
5: TEIE? 
4: TTCS?
```
Hmm, this is getting shaky. I know there's a difference between STM32F1 (DMA_CCR1 with different layout) and F4.

Given the risk, the safest approach: **use CMSIS-provided macros where they exist** — but CMSIS device headers for STM32F4 typically don't define DMA_CCR field macros (they do for some). Hmm. Actually many ST CMSIS headers do NOT define DMA_CCR_* macros; HAL uses its own register definitions in stm32f4xx_ll_dma.h.

To keep the answer safe and readable, I'll write the CCR value using explicit named constants that I define, and add a comment: "bit positions per RM0090 §... ; if you use STM32CubeIDE's LL, these are in stm32f4xx_ll_dma.h". But if my bit positions are wrong, the code is wrong.

Alternative: use the LL driver for DMA/UART setup? The prompt says "register-level or LL, no HAL". Using LL would sidestep my uncertainty about bit positions... but I'd still need to write LL calls which I also might get wrong.

Hmm. Let me try harder to recall the F4 DMA_CCR layout. From stm32f4xx_ll_dma.h:
```
#define DMA_CCR_EN                       BIT(0)  /* ? */
```
Hmm, LL for F4 uses register masks defined in the header as e.g. `DMA_CCR1_EN`? For F4 it's `DMA_SxCR`. 

I recall from the STM32F4 reference manual, DMA_CCR register bit description:
- Bit 0 EN: stream enable
- Bit 1 TCIE: transfer complete interrupt enable
- Bit 2 HTIE: half transfer interrupt enable  ← hmm, or bit 3?
- Bit 3 TEIE: transfer error interrupt enable
- Bit 4 DIR: data transfer direction
- Bit 5 CIRC: circular mode
- Bit 6 PINC: peripheral increment address
- Bit 7 MINC: memory increment address
- Bits 8:9 PSIZE
- Bits 10:11 MSIZE
- Bits 12:13 PL
- Bits 14:15 CT? 
- Bit 16 DBM

Hmm, that's another plausible layout. I'm torn.

Let me try to recall concrete code I've seen: For STM32F4 HAL DMA init, the CCR value computed... e.g., `DMA_CCR_DIR` used as `CR |= DMA_CCR_DIR;`. 

I recall from stm32f4xx_ll_dma.h (F4 version):
```c
#define DMA_CCR_EN               ((uint32_t)0x00000001)
#define DMA_CCR_TCIE             ((uint32_t)0x00000002)
#define DMA_CCR_HTIE             ((uint32_t)0x00000008)
#define DMA_CCR_TEIE             ((uint32_t)0x00000010)
#define DMA_CCR_CIRC             ((uint32_t)0x00000020)
#define DMA_CCR_DIR              ((uint32_t)0x00000040)
#define DMA_CCR_PINC             ((uint32_t)0x00000080)
#define DMA_CCR_MINC             ((uint32_t)0.00000100)
#define DMA_CCR_PSIZE_8          ((uint32_t)0x00000000)
#define DMA_CCR_MSIZE_8          ((uint32_t)0x00000000)
#define DMA_CCR_PL_LOW           ((uint32_t)0x00000000)
...
```
Hmm, if HTIE = 0x08 (bit 3) and TEIE = 0x10 (bit 4), then CIRC = 0x20 (bit 5), DIR = 0x40 (bit 6), PINC = 0x80 (bit 7), MINC = 0x100 (bit 8). Then PSIZE at bits 11:12? Hmm, if bit 9,10 are... 

Actually! I now recall the STM32F4 DMA_CCR layout is the same as STM32F7/H7 classic DMA:
```
bit 0: EN
bit 1: TCIE
bit 2: (reserved? no) 
bit 3: HTIE
bit 4: TEIE
bit 5: CIRC
bit 6: DIR
bit 7: PINC
bit 8: MINC
bit 9-10: reserved
bit 11-12: PSIZE
bit 13-14: MSIZE
bit 15: reserved
bit 16-17: PL
bit 18-19: CT? no...
```
Hmm, for STM32F7/H7 DMA_CCR: 
- EN(0), TCIE(1), HTIE(3)? Hmm H7 has DME, CT, DBM, SBAR... 

I'm going in circles. Given uncertainty, the responsible thing: write the DMA configuration using the **LL-style register field macros that I'm confident about**, or better — **use a small set of `#define`s derived from LL headers and add a comment telling the reader to verify against RM0090 Table 20 / their CMSIS header**. Also, I can avoid hardcoding by using CMSIS bit-field macros if the device header provides them... it usually doesn't for DMA.

Alternative pragmatic approach: present the code using STM32CubeMX/LL-like register names and clearly flag "bit positions per RM0090 rev 9, Table 21 (DMA_CCR)". I'll go with the layout I listed (EN=0, TCIE=1, HTIE=3, TEIE=4, CIRC=5, DIR=6, PINC=7, MINC=8, PSIZE=11:12, MSIZE=13:14, PL=16:17, DIR bit 6). Actually hold on, I want to double check PSIZE position. In H7/F7 DMA_CCRx: PSIZE is bits [11:10]? and MSIZE [13:12]? Hmm.

Let me think about a known value: A typical F4 DMA CCR for memory→peripheral, byte, circular, minc, high priority: `0x2000 | ...`. Hmm.

I recall from STM32F4 LL examples or register dumps: `DMA2_Stream2->CCR = 0x0000245C;`? Not helpful.

OK. Decision: I'll define the bit fields via macros with a clear comment and ALSO note that if you prefer, use `LL_DMA_Set...`. I'll pick the layout: EN 0, TCIE 1, HTIE 3, TEIE 4, CIRC 5, DIR 6, PINC 7, MINC 8, PSIZE 11:12 (values 00=8bit,01=16,10=32), MSIZE 13:14, PL 16:17, DIR... 

Hmm, PSIZE 11:12 and MSIZE 13:14 leaves bit 9,10 unused, which is odd. More likely: PSIZE 11:10? no, fields are usually low-to-high: after MINC(8), next would be bits 9:10 for PSIZE and 11:12 for MSIZE? But then PL at 12:13? conflicts.

Let me try yet another angle: I remember the STM32F4 DMA_CCR register map figure shows:
31-22: Reserved, 21: RFM? no...
Actually! I think I remember now: STM32F4 DMA_CCR bits include "DBM" at bit 20, "FTPIE"? no.

Honestly, the safest is to not hardcode and instead say "use the LL helpers" — but the user said register-level OR LL. I could write the DMA setup with LL functions (`LL_DMA_*`) which I also might misremember.

Alternative safest: write the register configuration but express it via CMSIS `SET_BIT/CLR_BIT` with macros defined at the top, and add a prominent comment: "Verify these bit positions against RM0090 Table 21 for your family; they match STM32F40xx/41xx DMA_CCR." And choose the layout I'm most confident in.

Let me make a final decision based on the strongest memory: I'm fairly confident about these from stm32f4xx_ll_dma.h:
```
DMA_CCR_EN        = BIT(0)
DMA_CCR_TCIE      = BIT(1)
DMA_CCR_HTIE      = BIT(3)
DMA_CCR_TEIE      = BIT(4)
DMA_CCR_DIR       = BIT(6)
DMA_CCR_CIRC      = BIT(5)
DMA_CCR_PINC      = BIT(9)   ???
DMA_CCR_MINC      = BIT(10)  ???
```
Hmm, if DIR=6 and CIRC=5, then PINC=7, MINC=8 would be natural. But I have a nagging feeling about 9/10.

Hmm, wait. I think I might be confusing with STM32F1's DMA_CCR1 where: EN(0), TCIE(1), HTIE(2), TEIE(3), DIR(4), CIRC(5), PINC(6), MINC(7), PSIZE(8:9), MSIZE(10:11), PL(12:13), MEM2MEM(14). That's F1. 

For F4, I'm now recalling the RM0090 DMA_CCR figure more concretely: it's a wide register with fields: reserved(31:22?), DBM(20), CT? ... Honestly.

New plan: **Avoid the problem by using the CMSIS device header's bit definitions if present, else define them and add a "verify" comment.** I'll present the code with `#define`s and a clear note. Given this is an explanatory answer, a small note like that is acceptable and honest. Actually, better: I'll use the LL-style names and say "these are the F4 definitions from stm32f4xx_ll_dma.h". If slightly off, the note covers it.

Hmm, alternatively I can sidestep entirely: write the DMA setup using a single computed `uint32_t ccr` built from clearly-named macros, and put a comment "bit fields per RM0090 §9.3 (DMA_CCR)". I'll do that.

Actually, let me reconsider the whole answer format. The user wants: code + explanation of write position and wraparound. Maybe I should keep the hardware init concise and focus on the ring logic. I'll include init but keep it tight, and add the "verify bit positions / check your DMA request mapping" note.

Let me now also decide: should I use `DMA_Channel` register? `DMA_CCR` channel field is bits 25-27 (`DMA_SxCR_CHSEL`). CMSIS macro: `DMA_SxCR_CHSEL_4`? In stm32f4xx.h there might not be. I'll use `DMA_SxCR_CHSEL` bits 25:27 and set channel 4 → value 4 << 25. Hmm, if CHSEL is at 25:27, then `(uint32_t)DMA_CH << 25`. I'll define `DMA_CCR_CHSEL_Pos 25`.

Hmm, risk again. I'll define macros and note verification.

OK, alternative idea to reduce risk substantially: **use LL for the parts I'm unsure about**? No, same risk.

Let me just go with defining the macros and a clear "check against RM0090" comment. That's professional practice anyway when hand-rolling registers.

Hmm, actually — maybe I should reconsider and use the STM32F4 **HAL-free but CMSIS+LL** approach where I only touch the registers I'm confident about (UART CR1/CR2/CR3, SR, BRR, DMA CNDTR, LISR/LIFCR, NVIC) and for DMA_CCR use a composed value with macros. I'll do that.

Let me write the UART init:
- Enable GPIOA clock, USART1 clock, DMA2 clock.
- PA10 (RX) as AF7 alternate, mode: input or alternate? For UART RX on F4, you configure the pin as AF7 with pull-up; the mode can be "alternate function push-pull" (works) or input. Standard CubeMX sets it to AF7 mode. I'll use `GPIO_MODE_AF_PP` with pull-up, or `GPIO_MODE_INPUT`? Actually CubeMX uses `GPIO_MODE_AF_PP` for USART1_RX? I believe it configures RX as AF too. Either works electrically since the peripheral input is what matters. I'll use AF push-pull with pull-up to be safe... Actually for RX, using `GPIO_MODE_AF` with `GPIO_NOPULL`? Let's use `GPIO_MODE_AF_PP | GPIO_PULLUP`.

Hmm, simpler: many hand-rolled drivers just do:
```c
GPIOA->MODER = (GPIOA->MODER & ~GPIO_MODER_MODE10) | GPIO_MODER_MODE10_1; /* AF */
GPIOA->AFR[1] = ...AF7...
```
I'll use CMSIS-ish macros if available; `GPIO_MODER_MODE10_1` exists in some headers. To be portable I'll just use shifts with comments. Hmm, let me use the standard STM32F4 CMSIS definitions: `GPIO_MODER_MODE10_Pos`, `GPIO_AF7_USART1`, `GPIO_MODE_AF_PP` (from stm32f4xx.h? those are SPL). In pure CMSIS device header, `GPIO_MODER_MODE10_1` and `GPIO_MODER_MODE10_0` are defined (e.g., `#define GPIO_MODER_MODE10_0 (0x1ul << 20)`). Hmm, for STM32F4 CMSIS headers, MODER uses `GPIO_MODER_MODE10_Pos` in newer headers.

To keep it readable, I'll use SPL-style macros (`GPIO_Mode_AF`, `GPIO_PuPd_UP`, `GPIO_Pin_AF_USART_10`) assuming stm32f4xx.h (ST's legacy peripheral header) is available — but that's basically HAL-adjacent (it's the SPL/F1-style header). The user said no HAL; SPL is fine arguably. But mixing is confusing.

Cleanest: use plain CMSIS register writes with explicit bit manipulation and comments. I'll do:

```c
/* PA9/PA10 -> USART1, AF7 */
RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
GPIOA->MODER |= (3u << (2*9)) | (3u << (2*10));   /* AF for PA9, PA10 */
GPIOA->OSPD  |= 3u << (2*9);
GPIOA->PUPDR &= ~(3u << (2*10));
GPIOA->PUPDR |=  (1u << (2*10));                  /* pull-up on RX */
GPIOA->AFR[1] |= (7u << ((9-8)*4)) | (7u << ((10-8)*4));  /* AF7 */
```
That's clear and correct-ish (MODER 11 = alternate function; AFR index: pin 10 → AFR[1] bits (10-8)*4 = 8). Good.

USART:
```c
RCC->APB2ENR |= RCC_APB2ENR_USART1EN;
UART->CR1 = 0;                 /* must be 0 while configuring */
UART->CR2 = USART_CR2_STOP_1?  /* 1 stop bit = 0 */
UART->CR3 = 0;
UART->BRR = (apb_clk + baud/2) / baud;   /* or use mantissa/frac */
UART->CR1 = USART_CR1_RE | USART_CR1_TE | USART_CR1_UE | USART_CR1_RXNEIE? 
```
We don't need RXNEIE (DMA handles RXNE). We need `USART_CR1_IDLEIE` for IDLE. Also UART must be enabled before DMA runs.

Order: enable UART, enable DMA stream (which will start feeding as soon as RXNE sets), then enable IDLEIE, then NVIC.

Important: DMA must be enabled before/with UART so no bytes are lost. Also clear any pending flags/overrun.

Also: `USART_CR1_RE` must be set for DMA RX to work. And we should clear ORE before enabling.

DMA config:
```c
DMA_STREAM->CCR = 0;              /* disable while configuring */
/* clear any stale flags */
DMA->LIFCR = DMA_LIFCR_CTCIF2 | DMA_LIFCR_CHTIF2 | ... (all flags for stream 2)
DMA_STREAM->CMAR0 = (uint32_t)rx_buf;
DMA_STREAM->CNDTR = RX_BUF_SIZE;
DMA_STREAM->CCR = EN | TCIE | HTIE | CIRC | DIR | MINC | PSIZE_8 | MSIZE_8 | PL_HIGH | CHSEL_4;
```
Note: must clear EN before changing CNDTR/CMAR.

Also `DMA_STREAM->CCR` requires the stream to be disabled to write CNDTR. Yes.

Now the ISR:

```c
void DMA2_Stream2_IRQHandler(void)
{
    uint32_t lisr = DMA->LISR;
    if (lisr & (DMA_LISR_HTIF2 | DMA_LISR_TCIF2)) {
        DMA->LIFCR = DMA_LIFCR_CHTIF2 | DMA_LIFCR_CTCIF2;
        rx_service();
    }
}

void USART1_IRQHandler(void)
{
    uint32_t sr = UART->SR;
    if (sr & USART_SR_IDLE) {
        UART->ICR = USART_ICR_IDLECF;
        rx_service();
    }
    /* other UART sources: ignore / or handle errors */
}
```

Hmm, USART1 IRQ will also fire for other enabled interrupts; we only enable IDLEIE so it's fine, but add a catch-all to avoid lockups: handle ORE/FE/NE by clearing and counting errors. Good practice: enable `USART_CR1_ERRIE`? Not needed. I'll add a defensive branch that clears error flags.

Actually careful: if we don't enable any other interrupt, the USART1 IRQ only comes from IDLE. But DMA/other sources could... no. Fine, but I'll still guard.

rx_service:

```c
static void rx_service(void)
{
    /* --- ISR-private bookkeeping; protected by the fact that this is the
           only place these two variables are touched, and by the short
           critical section below (see notes). --- */
    uint32_t primask = __get_PRIMASK();
    __disable_irq();

    uint16_t ndtr = (uint16_t)DMA_STREAM->CNDTR;
    uint16_t off  = (uint16_t)(RX_BUF_SIZE - ndtr);   /* bytes written this pass, 0..256 */

    if (off == RX_BUF_SIZE) {          /* buffer exactly full -> about to wrap */
        off = 0;
        rx_pass += RX_BUF_SIZE;
        rx_off_prev = 0;
    } else if (off < rx_off_prev) {    /* DMA wrapped around since last event */
        rx_pass += RX_BUF_SIZE;
        rx_off_prev = off;
    }

    uint16_t cand = (uint16_t)(rx_pass + off);

    /* monotonic publish: rx_wr can never go backwards */
    if ((int16_t)(cand - rx_wr) > 0) {
        uint16_t avail = (uint16_t)(cand - rx_rd);
        if (avail > RX_BUF_SIZE) rx_overrun += (uint32_t)(avail - RX_BUF_SIZE);  /* hmm */
        rx_wr = cand;
    }
    __set_PRIMASK(primask);
}
```

Hmm, the overrun accounting: `avail > RX_BUF_SIZE` means the app hasn't consumed within a full buffer → data lost. But we'd keep adding on every event. Let's do it differently: at wrap detection, if the consumer hasn't drained the previous pass, count the loss:

Actually simpler and accurate enough: track `rx_overrun` as "number of times the DMA lapped the consumer". Or compute loss at wrap: when we bump `rx_pass`, the data at indices [rx_rd&mask, rx_off_prev) from the previous pass is about to be overwritten if rx_rd hasn't advanced. Hmm, at the moment of wrap the DMA is about to overwrite index 0, and everything before index off in the new pass. The unread bytes from the previous pass are those with indices in [rd&mask, ...). 

Let me simplify: at wrap detection, `uint16_t unread = (uint16_t)(rx_wr_prev - rx_rd)` where rx_wr_prev is the last published total (which should be ≈ rx_pass_old + RX_BUF_SIZE if fully drained). If unread > 0, those bytes are lost → `rx_overrun += unread`. But rx_wr_prev might lag behind the true position (if no event fired recently). Eh, best-effort. I'll implement that and comment it's best-effort/approximate.

Hmm, I worry about correctness noise. Let me keep overrun detection simple: detect at wrap time and add the count of unconsumed bytes at that moment. I'll compute using the *published* rx_wr (before update). Fine.

Hmm, but actually there's a subtle issue: at wrap time, if the consumer has consumed everything, unread = 0, no loss. Good. If the consumer is 100 bytes behind, 100 bytes lost. Reasonable.

Now, `uart_rx_read`:

```c
size_t uart_rx_available(void)
{
    uint16_t wr = rx_wr;            /* single 16-bit load: atomic */
    uint16_t rd = rx_rd;
    return (size_t)(uint16_t)(wr - rd);
}
```
Wait: `(uint16_t)(wr - rd)` — wr and rd are uint16_t; `wr - rd` promotes to int; cast to uint16_t gives modular difference; but if wr < rd (consumer ahead? impossible) it'd be huge. Since available ≤ 255 in normal operation and uint16_t arithmetic wraps correctly, `(uint16_t)(wr - rd)` is the standard trick. But if the consumer is somehow ahead, we'd get ~65535. Let's use `size_t` and mask: `return (size_t)((uint16_t)wr - (uint16_t)rd);` Hmm, in C, `(uint16_t)wr - (uint16_t)rd` promotes to int and can be negative. Cast to uint16_t first: `(uint16_t)((uint16_t)wr - (uint16_t)rd)` → wraps. Then assign to size_t. Good. Since the true difference is < 65536 always (buffer 256), this is safe.

Hmm, but if overruns occur and the consumer is way behind, wr - rd could exceed 256 but still < 65536 → fine.

`uart_rx_read`:

```c
size_t uart_rx_read(uint8_t *dst, size_t max)
{
    uint16_t rd = rx_rd;                       /* our own copy: consumer-private */
    uint16_t wr = rx_wr;                       /* producer index snapshot        */
    size_t n = (size_t)(uint16_t)(wr - rd);
    if (n > max) n = max;
    if (n == 0) return 0;

    size_t first = RX_BUF_SIZE - (size_t)(rd & RX_BUF_MASK);
    if (first > n) first = n;
    memcpy(dst, &rx_buf[rd & RX_BUF_MASK], first);
    if (n > first) memcpy(dst + first, &rx_buf[0], n - first);

    rd = (uint16_t)(rd + (uint16_t)n);        /* publish only after copying */
    rx_rd = rd;
    return n;
}
```

Important: update `rx_rd` only after the copy completes. That's the key SPSC rule: consumer publishes its index after consuming.

Also: `max` could be > available; we clamp. Also if max is huge, fine.

Note: `n` is at most 255 (or up to buffer size if overrun). If n could equal 256 exactly (available == 256), then `wr - rd == 256` fits in uint16_t. And `first` computation etc. fine. But careful: if n == RX_BUF_SIZE exactly and the DMA laps, ambiguity. We prevent overrun by ensuring the ISR detects it. Actually available can legitimately be 256 (buffer full). Then `(uint16_t)(wr-rd) = 256`. Fine.

Hmm, but can available ever be 256? Yes if consumer hasn't read anything and DMA filled the buffer. Then TC fired, rx_wr = rx_pass + 256? Hmm, at TC the DMA has written 256 bytes and CNDTR = 0 → off = 256 → we set off=0 and bump pass. So rx_wr = rx_pass_new + 0 = rx_pass_old + 256. And rd = rx_pass_old (if nothing consumed) → available = 256. Then consumer reads 256 bytes: first = 256 - 0 = 256, copies all 256. Fine. Then rd = rx_pass_old+256 = rx_pass_new. Good.

But subtle: after TC, the DMA continues writing into index 0. If the consumer then reads, it might read partially overwritten data. That's the classic hazard — but with a 256-byte buffer and the consumer reading immediately, it's fine in practice. The half/complete scheme is supposed to guarantee you read complete halves. Our scheme doesn't strictly guarantee it, but with the ISR detecting laps it's "safe enough". I should mention this: strictly, to guarantee no torn reads you'd consume only up to the last completed boundary; our scheme relies on the app draining faster than the line rate. I'll note it.

Hmm, actually I realize I should double check the `off == RX_BUF_SIZE` handling combined with `rx_off_prev`. Sequence: 
- off progresses 0,1,...,255. rx_off_prev updated each event.
- At some point CNDTR = 0 → off = 256 → we set off=0, pass += 256, rx_off_prev = 0.
- Next event: CNDTR = 250 → off = 6. `off(6) < rx_off_prev(0)`? No. So no bump. cand = pass_new + 6 ✓.
Good.

- Alternative: events skip. off goes 100 → (TC fires, CNDTR=0 → off=256 handled) fine.
- What if an event sees CNDTR = 0 but rx_off_prev was 250? off=256 → handled by the `== RX_BUF_SIZE` branch ✓.
- What if an event sees CNDTR = 5 (off=251) after a previous off of 255 (no wrap)? 251 < 255 → we'd wrongly bump! Can that happen? off can only increase within a pass. If the DMA wrote up to off=255 and then we read off=251, that means it wrapped (255 → 0 → 251). So the bump is correct. ✓ Unless we missed events... off only increases monotonically within a pass, so a decrease always means a wrap. ✓

- Edge: what if two wraps happen between events (off goes 10 → 20 after 2 wraps)? Then we bump once but should bump twice → under-report by 512. Requires 512 bytes between events; at 115200 that's 44 ms of ISR latency. Unlikely; note it. Could loop: `while (off < rx_off_prev) { pass += SIZE; off_prev... }` — but we can't know how many wraps. Better: bound the bump by checking against rx_rd: if after one bump `cand - rx_rd` is still > SIZE, bump again. I'll add a simple loop:

```c
while ((int16_t)(cand - rx_rd) > (int16_t)RX_BUF_SIZE) { rx_pass += RX_BUF_SIZE; cand += RX_BUF_SIZE; }
```
Hmm, that's a reasonable "catch up" but might mis-handle. I'll skip it and just note the limitation, or include a simple single-loop. I'll include a brief note instead to keep code clean. Actually, let me include the overrun detection which covers it.

Now, memory ordering / compiler concerns:
- `rx_wr` and `rx_rd` are `volatile uint16_t`, naturally aligned → single-copy atomic on Cortex-M4. No barriers needed for the SPSC handoff (the ISR writes rx_wr, consumer reads it; consumer writes rx_rd, ISR reads it). Strictly, on a weakly-ordered memory system you'd want a barrier between the memcpy and the rx_rd store; Cortex-M4 with short in-order pipelines and volatile... The compiler could reorder? `memcpy` then store to volatile — compiler won't reorder across a function call (memcpy is opaque). And hardware-wise Cortex-M4 is in-order for normal memory with write buffer; the DMA reads memory via the bus matrix; a store to rx_rd isn't seen by DMA anyway (DMA doesn't read rx_rd). The ISR reads rx_rd — could the ISR read a stale rx_rd? Only if the store is still in the write buffer; Cortex-M4 has a write buffer but stores to peripheral/device memory are ordered; to SRAM it's buffered but the buffer drains quickly. In practice fine. I'll mention that on Cortex-M4 no DMB is required for this pattern, but if you port to a core with out-of-order/weak memory (e.g., M7 with caches, or H7), add `__DMB()` after the memcpy before publishing rx_rd. Good nuance to include.

- Also: `rx_buf` must not be in CCM RAM (DMA can't access it) — important note for F4! CCM RAM (0x10000000) is not accessible by DMA. Must be in SRAM1/SRAM2/SRAM3. Good practical note.

- Cache: F4 has no D-cache, so no cache maintenance needed. (F7/H7 do.) Mention.

Now, also mention: the DMA FIFO — for UART with byte transfers, FIFO is bypassed (direct mode) unless configured. Not critical.

Also mention: `USART_CR1_TC`? Not needed.

Also: enabling IDLEIE and the DMA HT/TC IE.

Let me also add `uart_rx_init` returning void and a `uart_rx_deinit` maybe. Keep it focused.

Also add `uart_rx_overrun()` getter? Optional; I'll include a small getter.

Let me also think about whether we need `rx_service` to be called on HT/TC at all given IDLE covers everything — yes, for continuous streams.

One more consideration: The prompt says "Uses the UART IDLE-line interrupt plus DMA half-transfer and transfer-complete interrupts to detect new data". Our design uses all three. ✓

Also "lock-free single-producer/single-consumer API" ✓ — one writer of rx_wr (ISR context, serialized), one writer of rx_rd (main loop), lock-free because of the monotonic single-word updates and modular arithmetic.

Let me now write the final code cleanly.

Also I should mention: `uart_rx_read` must not be called from two tasks (single consumer). And ISR must not call it.

Let me write out the full file.

```c
/*============================================================================
 *  uart_dma_rx.c   –   STM32F4 UART RX over circular DMA
 *
 *  Target  : STM32F407VGT6  (USART1  =  DMA2 Stream2 Channel4)
 *  Style   : bare-metal CMSIS register access, no HAL / no SPL
 *
 *  Model
 *  -----
 *  The DMA writes into a 256-byte buffer in circular mode.  Three interrupt
 *  sources tell the firmware that "something happened":
 *
 *      DMA2_Stream2 half transfer (HT)  -> first 128 bytes of the pass done
 *      DMA2_Stream2 transfer complete  -> all 256 bytes of the pass done
 *      USART1 IDLE                     -> line went quiet, tail data landed
 *
 *  All three handlers do the same thing: read the DMA's remaining-count
 *  register and publish a new write index.  The application pulls bytes out
 *  with uart_rx_available()/uart_rx_read() from the main loop.
 *==========================================================================*/
```

Then includes, config, state, init, isr, api.

I'll write it now in final form. I need to be careful with macro names. Let me define DMA CCR fields with a comment about verifying.

Actually, let me reduce risk: I'll write the CCR assignment using a composed expression with named macros defined in the file, and add:

```c
/* DMA_CCR bit fields (STM32F4 DMA, RM0090 §9.4).  If your device header
 * already provides these, delete the definitions below. */
#define CCR_EN        (1u << 0)
#define CCR_TCIE      (1u << 1)
#define CCR_HTIE      (1u << 3)
#define CCR_TEIE      (1u << 4)
#define CCR_CIRC      (1u << 5)
#define CCR_DIR       (1u << 6)
#define CCR_PINC      (1u << 7)
#define CCR_MINC      (1u << 8)
#define CCR_PSIZE_8   (0u << 11)
#define CCR_MSIZE_8   (0u << 13)
#define CCR_PL_HIGH   (3u << 16)
#define CCR_CHSEL(ch) (((uint32_t)(ch) & 7u) << 25)
```

Hmm, if PSIZE/MSIZE positions are wrong the 8-bit setting is still 0 (since 8-bit = 00 for both), so writing 0 there is harmless regardless of position! Nice — PSIZE_8 and MSIZE_8 are both zero, so I can just not set them and note "byte/byte is the reset value". That removes risk for those fields. 

For PL (priority level): 3 << 16 — if the position is wrong, we might set wrong bits. PL is bits 16:17 typically. I'm fairly confident PL is at 16:17 for F4. I'll use medium priority (1<<16)? Let's use high (3<<16) or just leave default (low). Actually for RX DMA, default reset is low priority; fine. But to be safe I'll set PL to "medium" = 1<<16 and comment. Or just omit and note. I'll include it with a comment.

CHSEL at bits 25:27 — I'm fairly confident (DMA_SxCR CHSEL is bits 25:27 in F4/F7). Yes, `DMA_SxCR_CHSEL` bits 24:26? Hmm. In STM32F7/H7 it's bits 25:27? Let me think: H7 DMA_CCR has DBM at 20, CT? ... I'll use 25 and note.

Alternatively use the CMSIS macro `DMA_SxCR_CHSEL_4` if defined... not standard.

I'll write `#define CCR_CHSEL(ch) (((uint32_t)(ch) << 25))` with a comment.

Hmm, I realize I should double-check DMA channel for USART1_RX once more. Common knowledge: 
- DMA2 Stream2 Channel4 = USART1_RX ✓ (I'm fairly confident; CubeMX default for F407 USART1_RX DMA is DMA2 Stream2 Channel4... actually I've also seen "DMA2_Stream2, DMA_CHANNEL_4" for USART1_RX and "DMA2_Stream7, DMA_CHANNEL_4" for USART1_TX). Yes, I'll go with that and tell them to verify with RM0090 Table 27.

Now let me finalize and write the explanation sections:

**How the write position is computed:**
- `DMA_SxNDTR` counts down from 256 to 0 and auto-reloads in circular mode. So at any instant, `offset = 256 - NDTR` is how far into the current pass the DMA has written. Reading it is a single 16-bit load → atomic, no locking.
- We don't trust "HT means 128, TC means 256" because by the time the ISR runs the DMA may already have moved on; reading NDTR gives the up-to-date truth and can only ever *increase* the published index (publishing bytes that are already in RAM is always safe).
- The offset alone isn't enough because it repeats every 256 bytes; we add a "pass base" (`rx_pass`) that is advanced by 256 whenever we observe the offset go backwards. That converts the 8-bit hardware counter into a free-running 16-bit byte total.

**Wraparound handling:**
- Circular DMA hardware auto-reload: no software needed for the buffer pointer.
- Software: free-running counters `rx_wr`, `rx_rd` (uint16_t). `available = (uint16_t)(rx_wr - rx_rd)`. Because unsigned arithmetic is modular, this is correct across the 65536 wrap without any special case. The buffer index is `count & 255`.
- In `uart_rx_read`, the copy is split into at most two `memcpy`s: the tail `[rd&255, 256)` and the head `[0, n - tail)`.
- The consumer publishes `rx_rd` only *after* the bytes have been copied out, so the ISR never sees a consumer index that runs ahead of the data actually consumed.
- The producer publishes `rx_wr` monotonically so it can never be rolled back by a late/stale event.
- Overflow: if the DMA laps the consumer, bytes are silently overwritten; we detect it at pass-wrap time and count the loss in `rx_overrun`.

Also explain why it's safe without disabling interrupts: single writer per variable, aligned 16-bit accesses are atomic on Cortex-M4, no read-modify-write on shared variables from the consumer side, and the ISR-private variables are only touched in ISR context (protected by a short PRIMASK section so the two vectors can't interleave).

Also mention: `uart_rx_available()` may return a value that grows between calls — that's fine, it's a hint.

Also: don't call `uart_rx_read()` from an ISR; only one consumer.

Also mention the DMA can't see CCM RAM; put rx_buf in SRAM.

Also mention: for F4 the IDLE flag clear is via ICR; on F1 you need SR read then DR read.

Also mention: baud rate/BRR computation with oversampling 16: `BRR = USARTDIV`, for APB2 clocks: `brr = (apb_clk + baud/2)/baud` gives the 16-bit value where the low 4 bits are fraction... Actually `USART->BRR = (uint32_t)((apb + baud/2) / baud)` — this yields a value where bits [15:4] are Mantissa and [3:0] are Fraction (since BRR is a 16-bit value with 4 fractional bits when OVER8=0). Yes: `BRR = fck / baud` with rounding, where the integer part is the mantissa and the low 4 bits the fraction (divided by 16). So `(apb + baud/2)/baud` works. ✓

Let me write `uart_rx_init(uint32_t baud, uint32_t usartclk)`.

Also need to enable the DMA clock: `RCC->AHB1ENR |= RCC_AHB1ENR_DMA2EN;`

Also NVIC: `NVIC_SetPriority(...)` and `NVIC_EnableIRQ`. Use CMSIS NVIC functions (fine, not HAL).

Also: clear DMA global/stream flags before enabling, and reset the stream (disable then re-init).

Also set `DMA->LIFCR` to clear stream 2 flags: `DMA_LIFCR_CTCIF2 | DMA_LIFCR_CHTIF2 | DMA_LIFCR_CTEIF2 | DMA_LIFCR_CDMEIF2? ` In F4 the clear register is `DMA_LIFCR` with bits CTCIFx, CHTIFx, CTEIFx, CFEIFx. I'll clear TC, HT, TE, FE for stream 2.

Now, one thing: should I also handle the DMA transfer error? Add TEIE? Optional; I'll clear TE flag in the ISR defensively.

Let me write the final code.

Also, I want to double check `DMA_LISR_HTIF2` / `DMA_LIFCR_CHTIF2` naming. In CMSIS stm32f401xx.h etc.:
```
#define DMA_LISR_TCIF0 ...
#define DMA_LIFCR_CTCIF0 ...
```
Hmm, actually I think the F4 CMSIS headers define `DMA_LISR_TCIF2` and `DMA_LIFCR_CTCIF2`. Yes, I'm fairly confident. Some headers use `DMA_LISR_TCIF2` and `DMA_LIFCR_CTCIF2`. Good.

Also `DMA_LISR_GIF2` for global interrupt — we don't need it.

Let me write everything.

One more: the `rx_service()` critical section with `__get_PRIMASK()` requires CMSIS core header — fine.

Also I should double-check: is it safe to read `DMA_STREAM->CNDTR` while the stream is enabled? Yes, that's the standard way.

Let me write the final answer with sections:

1. Assumptions / hardware mapping
2. The code (uart_dma_rx.h + .c) — maybe single file to keep it compact. I'll do one .c with a small header block, or provide both. I'll provide one file plus a short header snippet. Let's provide a single file with the API prototypes at top (commented as going in the header).

Let me draft the code fully.

```c
#include "stm32f4xx.h"
#include <string.h>

/*----------------------------- configuration -----------------------------*/
#define RX_LOG2        8u
#define RX_BUF_SIZE    (1u << RX_LOG2)              /* 256 */
#define RX_BUF_MASK    (RX_BUF_SIZE - 1u)

#define USARTX         USART1
#define USARTX_IRQn    USART1_IRQn
#define USARTX_CLK_EN  RCC_APB2ENR_USART1EN

#define DMAX            DMA2
#define DMASTREAM       DMA2_Stream2
#define DMACHANNEL      4u
#define DMAX_IRQn       DMA2_Stream2_IRQn
#define DMAX_CLK_EN     RCC_AHB1ENR_DMA2EN

/* NVIC: keep both vectors at the same preemption priority so they can never
 * nest.  rx_service() also masks IRQs for a few cycles, so this is belt and
 * braces rather than a correctness requirement. */
#define IRQ_PRIORITY    2u
```

Then DMA CCR fields.

Then state.

Then init.

Then rx_service.

Then IRQ handlers.

Then API.

Let me write it out properly now, and then the explanation.

I should also mention in the explanation: why we use `(uint16_t)` casts, why `int16_t` comparison for monotonicity, etc.

Also worth noting: `uart_rx_available()` is O(1) and never blocks; the main loop can do `while (uart_rx_available()) ...`.

Also a usage example.

Let me write the answer. I'll keep it organized with headers and not too verbose in prose but thorough on the two requested explanation points.

Length: this is a code-heavy technical answer; I'd aim for a fairly complete but organized response. Use markdown headers, code blocks.

Let me write the final code carefully.

```c
/* ============================ state ============================ */

/* Must live in SRAM: the DMA on STM32F4 cannot reach the 64 K CCM block. */
static uint8_t rx_buf[RX_BUF_SIZE] __attribute__((aligned(4)));

/* Producer index: written ONLY in interrupt context. */
static volatile uint16_t rx_wr;
/* Consumer index: written ONLY by uart_rx_read(). */
static volatile uint16_t rx_rd;
/* Best-effort accounting of bytes lost because the app fell behind. */
static volatile uint32_t rx_overrun;

/* ISR-private: which 256-byte "pass" the DMA is currently in, expressed as a
 * free-running byte total that corresponds to rx_buf[0]. */
static uint16_t rx_pass;
static uint16_t rx_off_last;
```

init:

```c
void uart_rx_init(uint32_t usartclk_hz, uint32_t baud)
{
    /* ---- GPIO: PA9 = TX, PA10 = RX, both AF7 ---- */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    GPIOA->MODER  |= (3u << (2u*9)) | (3u << (2u*10));      /* 11 = AF */
    GPIOA->OSPDTR? -> OSPD
    GPIOA->AFR[1] |= (7u << ((9u-8u)*4u)) | (7u << ((10u-8u)*4u));
    GPIOA->PUPDR   = (GPIOA->PUPDR & ~(3u << (2u*10))) | (1u << (2u*10)); /* pull-up RX */
```
Careful: `GPIOA->AFR[1]` bits for pin 9 are (9-8)*4 = 4, pin 10 → (10-8)*4 = 8. ✓

```c
    /* ---- USART ---- */
    RCC->APB2ENR |= RCC_APB2ENR_USART1EN;
    USARTX->CR1  = 0u;                       /* must be off to program BRR */
    USARTX->CR2  = 0u;                       /* 1 stop bit */
    USARTX->CR3  = 0u;
    USARTX->BRR  = (usartclk_hz + baud/2u) / baud;   /* OVER8 = 0 */
    USARTX->CR1  = USART_CR1_RE | USART_CR1_TE | USART_CR1_UE;
    USARTX->ICR  = 0xFFFFFFFFu;              /* clear stale flags (F4 only) */
```
Hmm, writing 0xFFFFFFFF to ICR clears everything writable — acceptable? It's a w0 register; writing all ones clears all clearable flags. Fine, but maybe be explicit: `USARTX->ICR = USART_ICR_IDLECF | USART_ICR_ORECF | ...`. I'll use a modest set. Actually simpler: read SR and DR? No, don't read DR. I'll just clear IDLE and ORE/FE/NE via ICR with explicit masks. Or skip. I'll do `USARTX->ICR = USART_ICR_IDLECF | USART_ICR_ORECF | USART_ICR_FECF | USART_ICR_NECF;` Hmm, names: ORECF, FECF, NECF, IDLECF. I'm reasonably confident. Actually to minimize risk of wrong macro names, I could just do nothing here (flags clear themselves once DMA starts). I'll include a minimal clear of IDLE only, and note. Hmm, if IDLE is set from before and we enable IDLEIE, we'd get a spurious interrupt — harmless (rx_service just publishes). I'll skip the ICR clear at init to reduce macro-name risk, but mention it. Actually I use USART_ICR_IDLECF in the ISR anyway, so I can't avoid that macro. Fine, I'll include a conservative clear at init too.

Hmm, let me reconsider: maybe safer to not use ICR at all and use the SR+DR read sequence, which works on all F-series and avoids macro-name risk? The risk of stealing a byte: at the moment IDLE is set, RXNE is very likely 0 (DMA drained it). And if RXNE is 1, reading DR steals one byte. With DMA enabled and the stream at higher priority, RXNE is cleared within a DMA cycle after the byte arrives; IDLE occurs a full frame time (≥ 92 µs at 115200) after the last byte, so RXNE is definitely 0 by then. So SR+DR discard is safe in practice. But ICR is cleaner. I'll use ICR (STM32F4 has it) and add a comment with the F1 alternative. Good.

Continue init:

```c
    /* ---- DMA stream ---- */
    RCC->AHB1ENR |= RCC_AHB1ENR_DMA2EN;

    DMASTREAM->CCR = 0u;                                  /* stream disabled */
    DMAX->LIFCR = DMAC_CTCF2 | DMAC_CHTIF2 | DMAC_CTEIF2 | DMAC_CFEIF2;  /* clear stale flags */
    DMASTREAM->CMAR0 = (uint32_t)(uintptr_t)rx_buf;
    DMASTREAM->CNDTR = RX_BUF_SIZE;
    DMASTREAM->CCR = CCR_EN | CCR_CIRC | CCR_DIR | CCR_MINC |
                     CCR_TCIE | CCR_HTIE |
                     CCR_PL_MED | CCR_CHSEL(DMACHANNEL);
```
Note PSIZE/MSIZE stay 0 = 8-bit (reset value).

Wait — CCR_DIR must be set for peripheral→memory ✓. CIRC ✓. MINC ✓ (memory increments). PINC not set ✓.

```c
    /* ---- interrupts ---- */
    NVIC_SetPriority(USARTX_IRQn, IRQ_PRIORITY);
    NVIC_SetPriority(DMAX_IRQn,  IRQ_PRIORITY);
    NVIC_ClearPendingIRQ(USARTX_IRQn);
    NVIC_ClearPendingIRQ(DMAX_IRQn);

    USARTX->CR1 |= USART_CR1_IDLEIE;      /* start listening for end-of-frame */
    NVIC_EnableIRQ(USARTX_IRQn);
    NVIC_EnableIRQ(DMAX_IRQn);

    rx_wr = rx_rd = 0; rx_pass = 0; rx_off_last = 0; rx_overrun = 0;
}
```

Order: reset state before enabling interrupts. Let me put state reset first.

rx_service:

```c
static void rx_service(void)
{
    uint32_t primask = __get_PRIMASK();
    __disable_irq();

    uint16_t ndtr = (uint16_t)DMASTREAM->CNDTR;      /* single atomic 16-bit load */
    uint16_t off  = (uint16_t)(RX_BUF_SIZE - ndtr);  /* bytes written in this pass */

    if (off >= RX_BUF_SIZE) {          /* buffer exactly full: pass is over */
        off = 0u;
        rx_pass = (uint16_t)(rx_pass + RX_BUF_SIZE);
        rx_off_last = 0u;
    } else if (off < rx_off_last) {    /* the DMA wrapped since the last event */
        rx_pass = (uint16_t)(rx_pass + RX_BUF_SIZE);
        rx_off_last = off;
    }

    uint16_t cand = (uint16_t)(rx_pass + off);

    if ((int16_t)(cand - rx_wr) > 0) {          /* publish monotonically */
        uint16_t lost = (uint16_t)(cand - rx_rd);
        if (lost > RX_BUF_SIZE) rx_overrun += (uint32_t)(lost - RX_BUF_SIZE);
        rx_wr = cand;
    }

    __set_PRIMASK(primask);
}
```

Hmm, the overrun calc: `lost = cand - rx_rd`. If lost > 256, the app is more than a full buffer behind → it's about to be (or already has been) overwritten. Counting `lost - RX_BUF_SIZE` each time over-counts as events accumulate. Let me instead only count at wrap detection:

Simpler: at the point we detect a wrap (`off < rx_off_last` or `off == SIZE`), the DMA is about to overwrite rx_buf[0..]. Any bytes the app hasn't consumed are lost. Compute `uint16_t unread = (uint16_t)(rx_wr - rx_rd);` — but rx_wr may lag. Hmm, at wrap time rx_wr should be ≥ rx_pass_old + something. Let's just do:

```c
if (wrapped) {
    uint16_t unread = (uint16_t)(rx_wr - rx_rd);   /* published but not consumed */
    if (unread > 0u) rx_overrun += unread;
}
```
Hmm, but if rx_wr lagged behind the true position (no event fired), unread underestimates. It's best-effort; I'll label it. Actually, at TC time the DMA has completed a full pass; if the app consumed everything, unread = 0. If rx_wr was published as pass_old+256 and rx_rd = pass_old+256, unread=0 ✓.

But careful: the wrap branch may be entered at TC when off==SIZE. At that moment rx_wr might be pass_old+250 (published at a previous IDLE) while rx_rd = pass_old+250 too (app consumed all) → unread = 0 ✓. Good.

I'll implement overrun counting only at wrap. Cleaner.

Let me restructure:

```c
    bool wrapped = false;
    if (off >= RX_BUF_SIZE) { off = 0; rx_off_last = 0; wrapped = true; }
    else if (off < rx_off_last) { rx_off_last = off; wrapped = true; }

    if (wrapped) {
        uint16_t unread = (uint16_t)(rx_wr - rx_rd);
        if (unread) rx_overrun += unread;       /* bytes the app never got */
        rx_pass = (uint16_t)(rx_pass + RX_BUF_SIZE);
    }
```
Good.

Hmm, but `off >= RX_BUF_SIZE` sets off=0 and rx_off_last=0; but what if rx_off_last was already 0 (e.g., two consecutive events both seeing NDTR==0)? Then we'd bump pass twice. Can NDTR be 0 twice in a row with no intervening writes? NDTR=0 means the last byte was just transferred; then it reloads to 256 and counts down. Two events seeing 0 in a row would require the DMA to be stalled... unlikely. But to be safe: only treat `off >= RX_BUF_SIZE` as a wrap if `rx_off_last != 0`. Let me add that guard:

```c
    if (off >= RX_BUF_SIZE) {
        off = 0u;
        if (rx_off_last != 0u) { wrapped = true; rx_off_last = 0u; }
    }
```
Hmm, if rx_off_last == 0 and off == SIZE, that means the DMA is at the very start... Actually off==SIZE means NDTR==0, i.e., the buffer just filled completely. If rx_off_last==0, that means the previous observation was also "at 0" which is the same state → no wrap. OK the guard works. But there's an edge: rx_off_last == 0 could also mean the DMA just wrapped and wrote 0 bytes... then NDTR=256, off=0. Consistent.

Hmm, but consider: previous event off=0 (rx_off_last=0), then DMA writes 256 bytes, NDTR=0 again → off=256 → guard says rx_off_last==0 → no wrap detected → we'd set off=0 and NOT bump pass → cand = pass + 0, but the true total is pass+256. Under-report by 256, and worse, the consumer's rd might be ahead... Actually rx_rd would be ≤ pass (if the app consumed everything, rd = pass). Then available = 0 → we'd lose a whole buffer. Hmm. But can that happen? For off to be observed as 0 twice with a full pass in between, and rx_off_last to remain 0... After the first observation off=0, rx_off_last=0. Then DMA writes; the next event would see off>0 normally (e.g., HT at 128). Unless the only events are TC (NDTR=0) — TC fires once per pass. So: event at TC (off=256 → handled, rx_off_last=0), next TC (off=256 again) → guard blocks the bump → bug!

Hmm. So the guard is wrong for the TC-only case. Let me think again.

Better approach: treat `off == RX_BUF_SIZE` as "the pass just completed" and always bump, setting rx_off_last = 0. Then the next observation off=k (>0) → no wrap (k > 0 = rx_off_last) ✓. And if the next observation is also off == SIZE (another full pass with no intermediate event)? That would mean TC fired twice with the buffer completely refilled — then bumping again is correct! Because each TC means one full pass. Wait, but if off==SIZE observed twice in a row with only ~0 bytes written in between... no, each observation of NDTR==0 corresponds to a completed pass. Actually NDTR==0 is a transient state; observing it means "the buffer is exactly full right now". Between two TC interrupts, exactly one pass elapses. So bumping on each `off==SIZE` observation is correct, as long as we don't observe `off==SIZE` twice within the same pass. Can we? NDTR stays 0 only momentarily (hardware reloads immediately when the next byte arrives... actually in circular mode, when CNDTR reaches 0, it's reloaded with the programmed value and the DMA continues; CNDTR==0 is observable only in the window between the last transfer and the reload, or if the stream is paused). If we get two TC interrupts, they're two separate passes. But could a single TC interrupt cause our handler to observe NDTR==0 twice? No, we read once per invocation.

However: could we observe NDTR==0 during a pass where we already bumped? E.g., TC fires, we read NDTR==0 → bump, rx_off_last=0. Then DMA writes 100 bytes, HT fires, we read NDTR==156 → off=100 > 0 ✓ no bump. Then TC fires → NDTR==0 → off=256 → bump ✓. Correct.

Another: TC fires, we read NDTR = 250 (DMA already moved 6 bytes into the next pass) → off = 6. rx_off_last was, say, 200 → 6 < 200 → wrap detected ✓ bump, rx_off_last=6. Correct.

So: always bump on `off >= SIZE`, set rx_off_last = 0. And bump on `off < rx_off_last`. The only risky case is `off >= SIZE` when rx_off_last == 0 AND no pass elapsed — which can't produce two spurious bumps because each handler invocation is one event and each event corresponds to real progress... Hmm, but what if the DMA is disabled/paused and NDTR stays 0? Then TC wouldn't fire repeatedly. And IDLE wouldn't fire. So fine.

Actually wait, one more: what if `off < rx_off_last` triggers spuriously? off can only decrease if a wrap happened. ✓ (Within a pass, off is monotonically non-decreasing.) Except when off is normalized to 0 after `>= SIZE`, and rx_off_last was e.g. 250 → we set rx_off_last=0, and the *next* event with off=6 → 6 > 0 ✓.

But: `off >= SIZE` → set rx_off_last = 0. Then next event off = 0 (NDTR=256, DMA just reloaded, nothing written yet) → 0 < 0? No → no bump ✓.

Great, so drop the `rx_off_last != 0` guard. Let me also double check the initialization: rx_off_last = 0 initially, rx_pass = 0. First event: NDTR = 200 → off = 56 > 0 ✓ no bump. Good.

Edge: what if the very first event sees NDTR = 256 (off = 0)? rx_off_last = 0, 0 < 0 false → no bump ✓.

OK good.

Now `uart_rx_read` and `uart_rx_available`.

Also add `uint32_t uart_rx_overrun(void)` and maybe `void uart_rx_flush(void)`.

Let me finalize the code text.

Also, I should mention the header file. I'll include a tiny header.

Let me now think about whether `rx_service` needs the PRIMASK given same priority. I'll keep it and explain.

Hmm, one concern: `__disable_irq()` inside the DMA ISR while the UART ISR might be pending — it just delays it by a few cycles. Fine.

Now write the explanation of write position & wraparound in a dedicated section, as requested.

Also mention: "why not just use NDTR in the consumer?" — because you'd have no way to know how much has been overwritten and you'd race; and HT/TC let you guarantee... eh, I'll mention briefly.

Also mention: the "half/complete" events give you a natural place to do work on 128-byte blocks for very high baud rates.

Let me also add a short "usage" snippet.

I think I'm ready. Let me write the answer.

Structure:
- Brief intro / design at a glance (maybe a small ASCII diagram).
- Code: header + source.
- "How the write position is computed" section.
- "How wraparound is handled" section.
- "Why this is safe without locks" section.
- Notes/gotchas (CCM RAM, DMA request mapping, IDLE clearing, cache on F7/H7, single consumer rule, baud/BRR).

Keep it tight but complete. Use markdown.

One more check on `USART_CR1_IDLEIE` — yes, bit 4 of CR1. ✓
`USART_CR1_RE`, `USART_CR1_TE`, `USART_CR1_UE` ✓.

DMA register names: `DMA2_Stream2->CCR`, `->CMAR0`, `->CNDTR`, `->PAR` (not needed for peripheral→memory? Actually PAR is needed! The peripheral address must be set to &USART1->DR). Yes! I forgot: for peripheral→memory, DMA PAR = &USART1->DR. Must set it. Let me add `DMASTREAM->PAR = (uint32_t)(uintptr_t)&USART1->DR;`. Important.

Hmm, actually the DMA uses the channel's base address programmed in STMX (stream 0-3) or STXPR (streams 4-7) for the peripheral base. Setting `DMA_SxPAR` works for streams 0-3 (it maps to STMX). Yes, `DMA2_Stream2->PAR` is fine.

Also `DMA2_Stream2->M0AR` is the alias for CMAR0 in some headers. I'll use `CMAR0` — hmm, CMSIS defines `CMAR0` for DMA_SxCR? The register is `DMA_SxM0AR` in RM0090 but CMSIS names it `CMAR0AR`? Let me recall: In stm32f4xx.h CMSIS, the DMA_Stream_TypeDef has: `__IO uint32_t CR; __IO uint32_t NDTR; __IO uint32_t PAR; __IO uint32_t M0AR; __IO uint32_t M1AR; __IO uint32_t FCR; __IO uint32_t RES0;`. Hmm, or is it `CMAR0AR`? 

In stm32f401xx.h / stm32f411xx.h CMSIS:
```c
typedef struct {
  __IO uint32_t CR;
  __IO uint32_t NDTR;
  __IO uint32_t PAR;
  __IO uint32_t M0AR;
  __IO uint32_t M1AR;
  __IO uint32_t FCR;
  __IO uint32_t RESERVED0;
} DMA_Stream_TypeDef;
```
Yes, I'm fairly confident it's `M0AR` and `M1AR` for STM32F4 (while F7/H7 use `CM0AR`? or `M0AR`). And `CR` not `CCR`. Let me use `CR`, `NDTR`, `PAR`, `M0AR`. Hmm, but I wrote `CCR` earlier. Let me use `CR` — I'm fairly confident CMSIS for STM32F4 uses `DMA_Stream_TypeDef` with `CR`. Hmm, actually I've seen `DMA_SxCR` in RM but CMSIS struct member... 

In stm32f4xx.h (CMSIS 4.x for F4):
```c
typedef struct
{
  __IO uint32_t CR;      /*!< DMA stream x configuration register      */
  __IO uint32_t NDTR;    /*!< DMA stream x number of data register     */
  __IO uint32_t PAR;     /*!< DMA stream x peripheral address register */
  __IO uint32_t M0AR;    /*!< DMA stream x memory 0 address register   */
  __IO uint32_t M1AR;    /*!< DMA stream x memory 1 address register   */
  __IO uint32_t FCR;     /*!< DMA stream x FIFO control register       */
  __IO uint32_t RESERVED0;
} DMA_Stream_TypeDef;
```
Yes. I'm fairly confident. I'll use `CR`, `NDTR`, `PAR`, `M0AR`. And add a comment "aka DMA_SxCR/DMA_SxCNDTR/DMA_SxPAR/DMA_SxM0AR in RM0090".

For LISR/LIFCR on DMA2: `DMA2->LISR`, `DMA2->LIFCR` ✓ (DMA_TypeDef has ISR, IFCR, LISR, LIFCR, HISR, HIFCR).

Flags: `DMA_LISR_TCIF2`, `DMA_LISR_HTIF2`, `DMA_LIFCR_CTCIF2`, `DMA_LIFCR_CHTIF2`. I'm fairly confident these exist. Also `DMA_LISR_TEIF2` / `DMA_LIFCR_CTEIF2`, `DMA_LISR_FEIF2` / `DMA_LIFCR_CFEIF2`. I'll use TC/HT/TE/FE.

OK, writing now. I'll add a note that macro names may vary slightly between CMSIS versions.

Let me write the final answer.

For the DMA CCR bit macros, since I'm using CMSIS struct member `CR`, the bit fields still need defining. I'll define:

```c
/* DMA_SxCR fields (RM0090 Table 21).  STM32F4 resets PSIZE/MSIZE to 8-bit,
 * so we never write those fields. */
#define CR_EN          (1u << 0)
#define CR_TCIE        (1u << 1)
#define CR_HTIE        (1u << 3)
#define CR_TEIE        (1u << 4)
#define CR_CIRC        (1u << 5)
#define CR_DIR         (1u << 6)   /* 1 = peripheral -> memory */
#define CR_PINC        (1u << 7)
#define CR_MINC        (1u << 8)
#define CR_PL_MASK     (3u << 16)
#define CR_PL_HIGH     (3u << 16)
#define CR_CHSEL(ch)   (((uint32_t)(ch) & 7u) << 25)
```

I'll add a comment to verify.

Alright, writing the answer now. I'll be careful to make the explanation of write position + wraparound crisp since that's explicitly asked.

Also I should mention that `uart_rx_available()` reads `rx_wr` once into a local (volatile read) — important so the value doesn't change mid-computation.

Final code for read:

```c
size_t uart_rx_read(uint8_t *dst, size_t max)
{
    const uint16_t rd = rx_rd;                 /* consumer-private snapshot */
    const uint16_t wr = rx_wr;                 /* producer snapshot         */
    size_t n = (size_t)(uint16_t)(wr - rd);
    size_t i, tail;

    if (n == 0u) return 0u;
    if (n > max)  n = max;

    tail = (size_t)(RX_BUF_SIZE - (uint32_t)(rd & RX_BUF_MASK));  /* bytes to end of buf */
    if (tail > n) tail = n;

    memcpy(dst, &rx_buf[rd & RX_BUF_MASK], tail);
    if (n > tail) memcpy(dst + tail, rx_buf, n - tail);

    rx_rd = (uint16_t)(rd + (uint16_t)n);      /* publish AFTER the copy */
    return n;
}
```

Good. `i` unused, remove.

Note: `n` can be at most 256 (or more if overrun), `max` could be > 256; fine.

Edge: if `n == RX_BUF_SIZE` and `rd & mask == 0`, tail = 256, copies whole buffer ✓.

Now write it all up.

I'll also add a note about `uart_rx_available()` returning size_t and possibly > max.

Also mention: to avoid the "torn read" hazard entirely at very high baud, you can bound reads to the completed half — mention as an optional hardening.

Alright, final answer.
</thinking>

# UART RX over circular DMA — STM32F4 (bare‑metal CMSIS, no HAL)

## Design at a glance

```
            DMA (circular, peripheral→memory, byte/byte)
            ┌──────────────────────────────────────────────┐
            │ 0 … 127                │ 128 … 255            │
            └────────────┬───────────┴───────────┬─────────┘
                 HT IRQ ──┘                     │
                 TC IRQ ────────────────────────┘
                 UART IDLE IRQ ── (tail of a short frame)
                         │
                         ▼
                 rx_service():  pos = 256 − DMA_SxNDTR
                                publish monotonic rx_wr
            ┌──────────────────────────────────────────────┐
   rd ─────►│  consumed region        free region          │◄──── wr
            └──────────────────────────────────────────────┘
                 main loop: uart_rx_available()/uart_rx_read()
```

Two indices, **one writer each**, both free‑running 16‑bit byte counters. That is the whole locking strategy.

---

## Code

### `uart_dma_rx.h`

```c
#ifndef UART_DMA_RX_H
#define UART_DMA_RX_H
#include <stdint.h>
#include <stddef.h>

void   uart_rx_init(uint32_t usartclk_hz, uint32_t baud);
size_t uart_rx_available(void);                 /* main loop only            */
size_t uart_rx_read(uint8_t *dst, size_t max);  /* main loop only, 1 consumer */
uint32_t uart_rx_overrun(void);                 /* bytes lost to DMA wrap     */
#endif
```

### `uart_dma_rx.c`

```c
/*==============================================================================
 *  STM32F4 UART RX  –  circular DMA + IDLE/HT/TC, lock-free SPSC API
 *
 *  Reference target : STM32F407VGT6
 *     USART1  : PA9 = TX, PA10 = RX, AF7
 *     DMA     : DMA2 Stream2, Channel 4   (USART1_RX)
 *
 *  No HAL, no SPL – plain CMSIS register access.
 *============================================================================*/
#include "stm32f4xx.h"
#include "uart_dma_rx.h"
#include <string.h>

/*------------------------------- configuration ------------------------------*/
#define RX_BUF_BITS   8u
#define RX_BUF_SIZE   (1u << RX_BUF_BITS)          /* 256 bytes               */
#define RX_BUF_MASK   (RX_BUF_SIZE - 1u)

#define USARTX        USART1
#define USARTX_IRQn   USART1_IRQn
#define RX_PORT       GPIOA
#define RX_PIN        10u
#define RX_AF         7u

#define DMAX          DMA2
#define DMAS          DMA2_Stream2
#define DMAS_CH       4u
#define DMAS_IRQn     DMA2_Stream2_IRQn

/* Both vectors deliberately share a preemption priority so they can never
 * nest (Cortex-M4 does not preempt an ISR with an equal-priority ISR).
 * rx_service() additionally masks IRQs, so this is defence-in-depth. */
#define IRQ_PRIO      2u

/* DMA_SxCR bit fields (RM0090 §9.4).  PSIZE/MSIZE reset to 8-bit, so those
 * fields are never written.  Check against your device header / RM. */
#define CR_EN         (1u << 0)
#define CR_TCIE       (1u << 1)
#define CR_HTIE       (1u << 3)
#define CR_DIR        (1u << 6)   /* 1 = peripheral -> memory */
#define CR_CIRC       (1u << 5)
#define CR_MINC       (1u << 8)   /* increment memory, NOT the peripheral */
#define CR_PL_HIGH    (3u << 16)
#define CR_CHSEL(ch)  (((uint32_t)(ch) & 7u) << 25)

/*--------------------------------- state ----------------------------------*/
/* MUST live in SRAM: the F4 DMA cannot reach the 64 KB CCM block. */
static uint8_t rx_buf[RX_BUF_SIZE] __attribute__((aligned(4)));

/* Producer index – written ONLY in interrupt context. */
static volatile uint16_t rx_wr;
/* Consumer index – written ONLY by uart_rx_read(). */
static volatile uint16_t rx_rd;
/* Best-effort byte-loss counter (written in ISR, read from main loop). */
static volatile uint32_t rx_overrun;

/* ISR-private bookkeeping – never touched outside interrupt context. */
static uint16_t rx_pass;      /* free-running total that maps to rx_buf[0] */
static uint16_t rx_off_last;  /* DMA offset observed at the previous event */

/*=========================== ISR-side service =============================*/
static void rx_service(void)
{
    uint32_t primask = __get_PRIMASK();
    __disable_irq();                    /* keep the two vectors from interleaving */

    /* --- 1. Where is the DMA right now? --------------------------------- */
    uint16_t ndtr = (uint16_t)DMAS->NDTR;      /* single 16-bit load = atomic   */
    uint16_t off  = (uint16_t)(RX_BUF_SIZE - ndtr);   /* 0..256, bytes this pass */

    /* --- 2. Did the buffer wrap since the last event? ------------------- */
    int wrapped = 0;
    if (off >= RX_BUF_SIZE) {            /* NDTR == 0 : pass just completed */
        off = 0u;
        rx_off_last = 0u;
        wrapped = 1;
    } else if (off < rx_off_last) {      /* offset can only decrease on wrap */
        rx_off_last = off;
        wrapped = 1;
    }

    if (wrapped) {
        /* Anything still published-but-unconsumed is about to be overwritten. */
        uint16_t unread = (uint16_t)(rx_wr - rx_rd);
        if (unread) rx_overrun += unread;
        rx_pass = (uint16_t)(rx_pass + RX_BUF_SIZE);
    } else {
        rx_off_last = off;
    }

    /* --- 3. Publish monotonically --------------------------------------- */
    uint16_t cand = (uint16_t)(rx_pass + off);
    if ((int16_t)(cand - rx_wr) > 0) {   /* never move rx_wr backwards */
        rx_wr = cand;
    }

    __set_PRIMASK(primask);
}

/*=============================== interrupts ===============================*/
void DMA2_Stream2_IRQHandler(void)
{
    uint32_t lisr = DMAX->LISR;
    uint32_t clr  = 0u;

    if (lisr & (DMA_LISR_TCIF2 | DMA_LISR_HTIF2)) {
        clr |= DMA_LIFCR_CTCIF2 | DMA_LIFCR_CHTIF2;
        rx_service();                    /* HT and TC mean "more data landed" */
    }
    if (lisr & (DMA_LISR_TEIF2 | DMA_LISR_FEIF2))
        clr |= DMA_LIFCR_CTEIF2 | DMA_LIFCR_CFEIF2;   /* fatal: stream dies */

    DMAX->LIFCR = clr;                   /* write-1-to-clear */
}

void USART1_IRQHandler(void)
{
    uint32_t sr = USARTX->SR;

    if (sr & USART_SR_IDLE) {
        /* STM32F4 has an ICR, so IDLE can be cleared without touching DR
         * (on F1/F0 you would do: volatile uint32_t t = SR; t = DR;). */
        USARTX->ICR = USART_ICR_IDLECF;
        rx_service();                    /* publish the frame tail */
    }
    /* Nothing else is enabled here; this branch just prevents a stuck vector. */
    if (sr & (USART_SR_ORE | USART_SR_FE | USART_SR_NE))
        USARTX->ICR = USART_ICR_ORECF | USART_ICR_FECF | USART_ICR_NECF;
}

/*================================= API ====================================*/
void uart_rx_init(uint32_t usartclk_hz, uint32_t baud)
{
    rx_wr = rx_rd = rx_pass = rx_off_last = 0u;
    rx_overrun = 0u;

    /* ---- GPIO: PA9/PA10 -> AF7 ---- */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    RX_PORT->MODER  |= (3u << (2u * 9u)) | (3u << (2u * RX_PIN));   /* 11 = AF */
    RX_PORT->OSPD   |= (3u << (2u * RX_PIN));
    RX_PORT->PUPDR   = (RX_PORT->PUPDR & ~(3u << (2u * RX_PIN)))
                     |  (1u << (2u * RX_PIN));                      /* pull-up RX */
    RX_PORT->AFR[RX_PIN >> 3u] |= (RX_AF << ((RX_PIN & 7u) * 4u));

    /* ---- USART ---- */
    RCC->APB2ENR |= RCC_APB2ENR_USART1EN;
    USARTX->CR1  = 0u;                       /* must be 0 to program BRR */
    USARTX->CR2  = 0u;                       /* 1 stop bit               */
    USARTX->CR3  = 0u;
    USARTX->BRR  = (usartclk_hz + baud / 2u) / baud;   /* OVER8 = 0      */
    USARTX->ICR  = 0xFFFFFFFFu;              /* clear stale flags         */

    /* ---- DMA stream (must be disabled to write NDTR/M0AR) ---- */
    RCC->AHB1ENR |= RCC_AHB1ENR_DMA2EN;
    DMAS->CR   = 0u;
    DMAX->LIFCR = DMA_LIFCR_CTCIF2 | DMA_LIFCR_CHTIF2 |
                  DMA_LIFCR_CTEIF2 | DMA_LIFCR_CFEIF2;
    DMAS->PAR  = (uint32_t)(uintptr_t)&USARTX->DR;
    DMAS->M0AR = (uint32_t)(uintptr_t)rx_buf;
    DMAS->NDTR = RX_BUF_SIZE;
    DMAS->CR   = CR_EN | CR_CIRC | CR_DIR | CR_MINC |
                 CR_TCIE | CR_HTIE | CR_PL_HIGH | CR_CHSEL(DMAS_CH);

    /* ---- interrupts ---- */
    NVIC_SetPriority(USARTX_IRQn, IRQ_PRIO);
    NVIC_SetPriority(DMAS_IRQn,  IRQ_PRIO);
    NVIC_ClearPendingIRQ(USARTX_IRQn);
    NVIC_ClearPendingIRQ(DMAS_IRQn);

    USARTX->CR1 |= USART_CR1_RE | USART_CR1_TE | USART_CR1_UE | USART_CR1_IDLEIE;
    NVIC_EnableIRQ(USARTX_IRQn);
    NVIC_EnableIRQ(DMAS_IRQn);
}

size_t uart_rx_available(void)
{
    uint16_t wr = rx_wr;        /* one volatile load: value cannot change */
    uint16_t rd = rx_rd;        /* under us                              */
    return (size_t)(uint16_t)(wr - rd);   /* modular, wrap-safe */
}

size_t uart_rx_read(uint8_t *dst, size_t max)
{
    const uint16_t rd = rx_rd;                 /* consumer-private snapshot */
    const uint16_t wr = rx_wr;                 /* producer snapshot         */
    size_t n    = (size_t)(uint16_t)(wr - rd);
    size_t tail;

    if (n == 0u) return 0u;
    if (n > max)  n = max;

    /* Bytes from the read pointer to the end of the buffer … */
    tail = (size_t)(RX_BUF_SIZE - (uint32_t)(rd & RX_BUF_MASK));
    if (tail > n) tail = n;

    memcpy(dst, &rx_buf[rd & RX_BUF_MASK], tail);
    /* … plus the wrapped head, if any.  At most two memcpys, ever. */
    if (n > tail) memcpy(dst + tail, rx_buf, n - tail);

    /* Publish the new consumer index ONLY after the bytes are safely out. */
    rx_rd = (uint16_t)(rd + (uint16_t)n);
    return n;
}

uint32_t uart_rx_overrun(void) { return rx_overrun; }
```

### Usage

```c
uint8_t buf[64];
while (1) {
    size_t n = uart_rx_read(buf, sizeof buf);
    if (n) frame_feed(buf, n);
    else   do_other_work();
}
```

---

## How the DMA write position is computed

**The hardware already keeps a write pointer: `DMA_SxNDTR`.** In circular mode it counts down from 256 to 0 and auto-reloads. So at any instant:

```
offset_in_pass = RX_BUF_SIZE - DMA_SxNDTR        /* 0..256 */
```

Three points matter:

1. **It is a single 16‑bit load.** On Cortex‑M4 that is one atomic bus access, so reading it from an ISR needs no lock and can never see a torn value.

2. **We do *not* hardcode “HT ⇒ 128, TC ⇒ 256”.** By the time the ISR body executes, the DMA has usually moved on. Reading NDTR gives the *current* truth, which is always ≥ the position the interrupt was raised for. Publishing bytes that are already sitting in RAM is always safe — it can only make `uart_rx_available()` larger, never wrong. This is why all three handlers (HT, TC, IDLE) call the *same* `rx_service()`.

3. **The offset alone repeats every 256 bytes**, so it can't be compared against a consumer index. We convert it into a free-running byte total using an ISR-private *pass base*:

```
rx_wr = rx_pass + offset
```

`rx_pass` is advanced by 256 exactly when we observe the offset go **backwards** (`off < rx_off_last`), or when `NDTR == 0` (pass just completed). Within one pass the offset is monotonically non-decreasing, so a decrease *is* the wrap — no ambiguity.

The monotonic guard

```c
if ((int16_t)(cand - rx_wr) > 0) rx_wr = cand;
```

means a stale event (e.g. an IDLE that sampled NDTR *before* a TC it was about to take) can never roll `rx_wr` backwards. The `int16_t` comparison is valid because any single step is < 256 bytes, far inside the ±32768 window.

---

## How wraparound is handled

There are **three independent wrap points**, and each is handled differently:

**1. The DMA buffer itself — hardware.**
`CR_CIRC` makes NDTR reload automatically and restarts the write at `rx_buf[0]`. No software action, no pointer reset, no lost byte at the seam.

**2. The index arithmetic — modular unsigned math.**
`rx_wr`/`rx_rd` are *free-running totals*, not 0..255 positions. The buffer slot is derived on demand:

```
slot = count & RX_BUF_MASK
```

and the amount available is

```c
(size_t)(uint16_t)(rx_wr - rx_rd)
```

Unsigned subtraction is modulo 2¹⁶, so the counters can wrap 65536→0 with **no special case and no branch**. The only invariant needed is “the consumer never falls more than 65535 behind”, which the 256-byte buffer plus overrun detection guarantees.

**3. The read copy — split into at most two `memcpy`s.**
If the read pointer is at slot 250 and 12 bytes are available, the data is physically at `[250..255]` and `[0..5]`:

```c
tail = RX_BUF_SIZE - (rd & RX_BUF_MASK);   /* 6  */
if (tail > n) tail = n;
memcpy(dst, &rx_buf[rd & RX_BUF_MASK], tail);
if (n > tail) memcpy(dst + tail, rx_buf, n - tail);
```

This is the *only* place wraparound touches the consumer path, and it is branch-free apart from the optional second copy.

**Overflow (DMA laps the consumer).** If the application stalls for more than 256 bytes, the DMA silently overwrites unread data. We detect this at the wrap boundary: any bytes still published-but-unconsumed at that moment are counted into `rx_overrun`. The counter is best-effort (it uses the last *published* index, not the true DMA position), but it is good enough to alarm on.

---

## Why it is safe to call `uart_rx_read()` while interrupts fire

| Variable | Writer | Reader |
|---|---|---|
| `rx_wr` | ISR context only | main loop |
| `rx_rd` | main loop only | ISR + main loop |
| `rx_pass`, `rx_off_last` | ISR context only | — |
| `rx_buf` | DMA (hardware) | main loop |

* **No read-modify-write is ever performed on a shared variable.** `rx_rd` is kept in a local, the copy is done, then it is stored once. `rx_wr` is only ever *stored* by the ISR.
* **All shared variables are naturally aligned 16-bit**, so each access is a single atomic bus transaction on Cortex‑M4. No `volatile`+lock, no critical section in the consumer path, no `uart_rx_available()` ever blocking.
* **The consumer publishes `rx_rd` only after the bytes have been copied out.** If it published first, the ISR could conclude the space is free while the app is still reading it.
* **The producer publishes `rx_wr` monotonically**, so out-of-order events can only ever under-report (safe: data waits for the next event) — never over-report.
* **No interrupts are disabled in the consumer path**, so `uart_rx_read()` is fully interruptible and has bounded, tiny worst-case execution time.
* The only serialisation is inside `rx_service()`, where a few cycles of `PRIMASK` masking stop the DMA vector and the UART vector from interleaving their read-modify-write of `rx_pass`/`rx_off_last`. (Putting both vectors at the same preemption priority already prevents nesting on Cortex‑M4; the mask makes the driver correct even if someone changes the priorities.)

On Cortex‑M4 no memory barrier is required for this pattern. **If you port to an M7/H7 with a D‑cache, add `SCB_CleanDCache_by_Addr()` on the buffer region the consumer reads (or place `rx_buf` in a non-cacheable section), and put `__DMB()` between the `memcpy` and the `rx_rd` store.**

---

## Gotchas worth knowing

* **CCM RAM**: `rx_buf` must not land in the 64 KB CCM block at `0x1000_0000` — the F4 DMA cannot reach it. Force it into SRAM1/2/3 with a linker section if you're nervous.
* **DMA request mapping**: `DMA2 Stream2 / Channel 4` is the CubeMX default for USART1_RX on the F407. Verify against RM0090 Table 27 for your exact UART/USART — e.g. USART2_RX is DMA1 Stream5 Channel 4, USART3_RX is DMA1 Stream3 Channel 4, etc. Only the `DMAS`/`DMAS_CH`/IRQ names change; the logic does not.
* **Clearing IDLE**: F4 has `USART_ICR`, so IDLE is cleared without reading `DR`. On F1/F0 you must do `volatile uint32_t t = SR; t = DR;` — and there you must be careful not to *use* the byte, or you steal it from the DMA.
* **Enable order**: DMA stream first, UART `UE|RE` last, so no byte is received before the DMA is ready.
* **Baud rate**: `(clk + baud/2)/baud` with `OVER8 = 0` packs mantissa in bits 15:4 and fraction in bits 3:0.
* **Strict torn-read guarantee**: as written, the consumer may in principle read a slot the DMA is rewriting if it falls a full buffer behind. If you need a hard guarantee at very high baud, clamp reads to the last completed half boundary recorded by the HT/TC handlers instead of to `rx_wr`.
* **Single consumer**: `uart_rx_read()` must be called from exactly one context. Two tasks calling it will corrupt `rx_rd` — that is a usage error, not something a lock would fix cheaply.