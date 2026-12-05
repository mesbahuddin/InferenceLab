<thinking>
The user asks a detailed Cortex-M4 fault analysis question. Let me work through it.

HFSR = 0x40000000 → bit 30 VECTTBL? Let's check. HFSR bits:
- bit 31: ECHOCCVF? Actually HFSR bits: 30 VECTTBL, 1 FORCED, others DEBUG_V (bit 31)? Let me recall precisely.

HFSR (Configurable Fault Status... no, HFSR = HardFault Status Register), 32-bit:
- Bit 31: DEBUGEVT (Debug event) — ARMv8-M only
- Bit 30: VECTTBL — Vector table read hard fault (occurred because an exception dispatch was reading a vector from an invalid location)
- Bit 29–8: reserved
- Bit 1: FORCED — hard fault caused by a bus fault or other fault being escalated/forced to hard fault (e.g., a fault on a memory-mapped access to a peripheral that doesn't exist, or a BusFault with precision error? Actually FORCED means the fault was forced to hard fault because either the corresponding fault was not enabled or the fault occurred with the priority elevation... Standard: "This bit indicates that a fault has been forced to a hard fault from a programmable priority fault. This is because either the core is not configured to enable the fault, or the fault has a priority too high to be handled as a separate exception, or the fault occurred while executing an exception handler with a priority... " Let me state: FORCED = 1 means the HardFault was escalated from another configurable fault (BusFault/MemManage/UsageFault) that was either unenabled or not allowed to be escalated separately.

So HFSR = 0x40000000 → bit 30 only = VECTTBL. Wait, 0x40000000 = bit 30. Yes. So VECTTBL is set.

Hmm, that's interesting. VECTTBL set means the hard fault occurred because the processor was fetching an exception vector from an invalid address (vector table fetch fault) during exception entry. Actually VECTTBL: "Vector table read error. Indicates that a bus fault occurred during an exception entry/exit vector fetch." Hmm — but the question says "no memory mapped at 0x00000000–0x00FFFFFF" and BFAR = 0x00000008. So vector table base is presumably 0x00000000 (VTOR = 0). The fault happened while fetching a vector? But then CFSR = 0x00008200.

CFSR = 0x00008200. Let's decode. CFSR is a 32-bit register composed of UFSR (bits 0–15), BFSR (bits 16–23), MMFSR (bits 24–31).

0x00008200 = 0x8200 = binary 1000 0010 0000 0000.
Bits: bit 15 = 1 (0x8000), bit 9 = 1 (0x0200).

UFSR bits 0–15:
- bit 16... no wait. UFSR: DIV_0_TRP bit 16? No — UFSR is bits [0:15] of CFSR? Let me get exact: CFSR: MMFSR bits [31:24], BFSR bits [23:16], UFSR bits [15:0].

Hmm, actually the ARM reference: CFSR bit fields: MMARVALID bit 15? No. Let me be careful.

Standard CMSIS CFSR fields:
- MMFSR (bits 31:24): IACCVIOL bit 31, DACCVIOL 30, MMARVALID 7? No...

Let me recall properly. In CMSIS core_cm4.h:

```
typedef struct
{
  __IOM uint32_t ESR;  /* 0x00 */
  __IOM uint32_t CFSR; /* 0x04 */
  ...
}
```
and
```
typedef struct
{
  __IM  uint32_t MEM Fault Status...
```

The bit definitions:
```
#define SCB_CFSR_MEMFAULTSR_Pos (24)  -> MMFSR bits 24-31? 
```
Hmm, actually CMSIS: 
- SCB_CFSR_MMFSR_Pos = 24, bits 24–31? Let me check: MMFSR fields: SCB_CFSR_IACCVIOL_Pos = 31, DACCVIOL = 30, MMARVALID = 15? That can't be since MMARVALID is bit 15 in MMFSR (bits 0-7 of MMFSR = CFSR bits 24-31). Hmm.

Correct: The MMFSR occupies CFSR bits [7:0]? No...

Let me recall the actual memory map of CFSR per ARMv7-M ARM (B1.5.7):
CFSR:
- Bits [31:24]: MemManage fault status register? Actually I recall: "Configuration Fault Status Register" — bits [31:24] Memory Management Fault Status, bits [23:16] Bus Fault Status, bits [15:0] Usage Fault Status. Hmm, that would give MMARVALID at bit 31? Let me verify with known values.

Known typical: A usage fault like undefined instruction gives CFSR = 0x00000200? Undef instruction UFSR bit 8? Hmm.

Common example: CFSR = 0x02000000 → INVSTATE? Let me recall documented examples:
- STKERR (bus fault on stacking) is BFSR bit 10? and BFARVALID bit 15?

I recall: BFSR: IBUSERR bit 16? Let's think about the CMSIS header values:

From core_cm4.h:
```
/** \brief BFSR, Bit 16: Instruction bus error */
#define SCB_CFSR_IBUSERR_Pos (16)
#define SCB_CFSR_IBUSERR_Msk (0x1ul << SCB_CFSR_IBUSERR_Pos)
/** \brief BFSR, Bit 17: Precise data bus error */
#define SCB_CFSR_PRECISERR_Pos (17)
/** \brief BFSR, Bit 18: Imprecise data bus error */
#define SCB_CFSR_IMPRECISERR_Pos (18)
/** \brief BFSR, Bit 19: Data bus error on vector fetch? no */
...
/** \brief BFSR, Bit 24: BFARVALID? */ 
```
Hmm, I recall:
- IBUSERR = bit 16
- PRECISERR = bit 17
- IMPRECISERR = bit 18
- UNSTKERR = bit 19
- STKERR = bit 20
- LSPERR = bit 21
- BFARVALID = bit 15

Yes! BFARVALID is CFSR bit 15. And MMFSR: IACCVIOL bit 0, DACCVIOL bit 1, MMARVALID bit 7. And UFSR: UNDEFINSTR bit 16? No — UFSR bits 8-9? Hmm.

Let me reconstruct: CFSR layout (ARMv7-M):
- Bits [31:24] ... hmm if BFARVALID is bit 15 and MMFSR is bits [7:0]... Actually I now recall the layout: CFSR bits [7:0] = MMFSR, bits [15:8] = BFSR, bits [31:16] = UFSR.

Check: MMFSR: IACCVIOL(0), DACCVIOL(1), MMARVALID(7). BFSR: IBUSERR(8), PRECISERR(9), IMPRECISERR(10), UNSTKERR(11), STKERR(12), LSPERR(13), BFARVALID(15). UFSR: UNDEFINSTR(16), INVSTATE(17), INVPC(18), NOCP(19), UNALIGNED(24), DIV_0_TRP(25), ... BHFMIE? etc.

Yes! That matches: MMFSR bits 0–7, BFSR bits 8–15, UFSR bits 16–31. That's the actual ARMv7-M layout. Good, I'm fairly confident: CFSR = MMFSR[7:0] | BFSR[15:8] | UFSR[31:16].

So CFSR = 0x00008200:
- Bits 16–31 (UFSR) = 0x0000 → no usage faults.
- Bits 8–15 (BFSR) = 0x82 → 0x82 = 1000 0010: bit 9 set (0x02) and bit 15 set (0x80). Bit 9 = PRECISERR, bit 15 = BFARVALID.
- Bits 0–7 (MMFSR) = 0x00 → no MemManage faults.

So CFSR: PRECISERR (bit 9) + BFARVALID (bit 15) = precise data bus fault, BFAR valid = 0x00000008.

HFSR = 0x40000000 → VECTTBL (bit 30) set. Hmm, but wait — with PRECISERR + BFARVALID and no FORCED bit... That's odd. Let's reconsider: if a BusFault occurs with precise error and BusFault is enabled in SHCSR (BITENA), then BUSFAULT exception taken, HFSR unchanged. If BusFault disabled, the fault escalates to HardFault, and HFSR.FORCED (bit 1) gets set. So HFSR = 0x40000000 with only VECTTBL is weird for a data bus fault at BFAR=8 with PC at ldr r3,[r0,#8].

Hmm — but actually there's a subtlety: FORCED bit... Let me double check HFSR bit definitions:
- Bit 30: VECTTBL
- Bit 1: FORCED
- Bit 31: DEBUGEVT (ARMv8-M)

So 0x40000000 = bit 30 only = VECTTBL. Hmm.

Wait — maybe the intended answer: The scenario is that VTOR points at 0x00000000 (or the vector table is at 0), the exception vector fetch from 0x00000008 fails → VECTTBL. Hmm, BFAR = 0x00000008. And the faulting instruction is ldr r3, [r0,#8] with R0=0. Hmm, both point to 0x8.

Interesting: This question seems designed so that the naive reading "BFAR=0x8 because we dereferenced NULL+8" collides with VECTTBL meaning vector fetch fault at 0x8. Hmm, but which is intended?

Let me reconsider. Actually there's an important architectural detail: when a fault occurs during exception entry (vector fetch), the stacked PC/LR etc. Hmm.

Let me think about what the question wants. The question says "A Cortex-M4 (no memory mapped at 0x00000000–0x00FFFFFF; flash at 0x08000000) hits HardFault." So they explicitly rule out the alias. BFAR = 0x00000008. CFSR: PRECISERR + BFARVALID. HFSR: VECTTBL.

Hmm, but with PRECISERR and BFARVALID set, and the faulting instruction `ldr r3, [r0, #8]` with R0=0, the address 0x8 = 0 + 8 matches exactly. So the fault is the NULL pointer dereference of s->cb at offset 8. That's a precise bus error (decode error / no master for that address region → precise external abort → BusFault PRECISERR). BFARVALID=1, BFAR = 0x8.

But then why is HFSR.VECTTBL set? That doesn't fit. Unless... hmm. Maybe the question intentionally includes VECTTBL as a red herring or as the "escalation" reason? Let's think: VECTTBL is set when "the exception entry or exception return vector fetch encountered a bus fault" — i.e., the processor tried to read the vector table at VTOR (0x00000000?) and got a bus error. But the described fault instruction is at PC=0x08001A3C in flash.

Alternatively, maybe the question's author intended HFSR bit 30 to be... hmm, many people mistakenly think bit 30 is FORCED. Actually let's double check: FORCED is bit 1. Some might mistakenly say HFSR 0x40000000 = "forced hard fault". Hmm, in many blog posts, HFSR = 0x40000000 is reported and described as "Forced hard fault" incorrectly? Actually I recall people reporting HFSR=0x40000000 with imprecise bus errors... Hmm.

Let me think about what a rigorous answer should be: Decode honestly:
- HFSR bit 30 VECTTBL = 1: a bus error occurred on an exception vector fetch (or, in some implementations, during exception entry/exit). This is important: it means the HardFault was itself triggered while the core was trying to fetch a vector.

Hmm, but that contradicts the rest. Let me consider: maybe the scenario is the classic "stacked context is from the interrupted thread, and the fault occurred during exception entry" — no.

Alternatively: could the VECTTBL bit be set because a prior fault (the precise bus fault) was taken, and then... no, VECTTBL only set on vector fetch failure.

Actually — here's a coherent story: The NULL deref happened. BusFault with PRECISERR, BFARVALID. If BusFault is enabled (SHCSR.BUSFAULTENA), BUSFAULT handler runs. But wait — maybe the vector table is at 0x00000000 (default VTOR=0 with boot pins mapping flash to 0). Hmm, but the prompt says no memory at 0x00000000. So VTOR = 0 → the vector table itself is unmapped. Then at reset, SP and PC loads from 0x00000000/0x00000004 would fail immediately. So VTOR must be 0x08000000. So the vector table is fine.

So how could VECTTBL be set? Possibly the question is a trap/consistency test: The correct rigorous answer notes that HFSR=0x40000000 (VECTTBL) is *inconsistent* with the CFSR picture, OR interpret it as the author intended FORCED.

Hmm, let me reconsider whether HFSR bit 30 is VECTTBL or FORCED. ARMv7-M ARM, HFSR:
- [31] DEBUG_EVT (only ARMv8-M)
- [30] VECTTBL
- [29:2] reserved
- [1] FORCED
- [0] VECTACTIVE? no, that's HFSR? Actually HFSR bit 0? Hmm. In ARMv6-M HFSR: bit 1 FORCED, bit 0 ... nothing. In ARMv7-M, HFSR: 31 DEBUG_EVT? Let me just be sure about VECTTBL = bit 30 and FORCED = bit 1. Yes, I'm confident: HFSR bits: 30 VECTTBL, 1 FORCED, 0 ... Actually I recall HFSR bit 30 VECTTBL "Vector Table fetch error: indicates the exception entry or exit vector fetch has been incorrectly specified, e.g., because of an error in VTOR." Yes.

So a truly rigorous answer: HFSR = 0x40000000 → VECTTBL set, FORCED clear. And that's an inconsistency worth flagging: FORCED clear means the BusFault was NOT escalated by the "disabled fault" mechanism; instead, the hard fault came from a vector-fetch bus error. But BFAR=0x8 and PRECISERR point to the ldr.

Hmm, hold on. There's another possibility that reconciles everything: The NULL deref `ldr r3, [r0,#8]` — wait, actually in `s->cb(s->id)`, the sequence would be: load r3 = s->id (ldr r3, [r0]), then load cb... Actually the disassembly shows `ldr r3, [r0, #8]` which loads the callback pointer into r3. So the faulting access is at 0x00000008 → matches BFAR exactly, and it's precise (the load's address is the faulting one). Good.

So maybe the intended narrative from the question author: the author wrote the register values somewhat loosely. But a good answer should decode accurately AND note the discrepancy. Actually, maybe the author intends: HFSR.VECTTBL... hmm, no. Let me reconsider: maybe the author intended "0x40000000 = FORCED" because many people confuse. But the question also asks "Why did this escalate to HardFault instead of BusFault?" — implying the escalation, which is signaled by HFSR.FORCED. The expected answer: because BusFault is disabled by default (SHCSR.BUSFAULTENA = 0) — and also because MemManage is not configured (no MPU regions) so nothing enabled it — a precise bus error on a disabled fault escalates to HardFault, and HFSR.FORCED is set. The author believes 0x40000000 = FORCED.

Given the conflict, the best answer: decode accurately (bit 30 = VECTTBL, and note FORCED is bit 1 and is clear), explain both: strictly per ARM, HFSR=0x40000000 means VECTTBL — which is a vector-fetch error, inconsistent with the stacked PC/BFAR. Point out: either the capture is mislabeled, or... Actually let me consider a scenario where VECTTBL is set and the rest is consistent: 

Scenario: Thread mode code faults on NULL deref → BusFault (precise) escalated to HardFault. HardFault handler... no.

Another scenario: an exception occurred, and during exception entry the vector fetch failed → VECTTBL hard fault, and the "stacked" frame is the pre-exception context, with PC = the interrupted instruction (the ldr that hadn't completed?). Hmm, but if the vector fetch fails during entry, the stacked PC would be the instruction being interrupted, i.e., the ldr at 0x08001A3C. And BFAR would be the vector address, not 0x8... unless VTOR = 0 and the faulting vector is at offset 8 (the initial SP is at 0x0, reset at 0x4, NMI at 0x8!). Wait! Vector table offset 0x8 = NMI vector! If VTOR = 0x00000000 and the core tries to fetch the NMI vector at 0x00000008, BFAR = 0x00000008 and PRECISERR (instruction fetch bus error is precise? IBUSERR would be bit 8, not PRECISERR bit 9). Hmm, an instruction fetch bus error sets IBUSERR (bit 8) usually, or PRECISERR? On Cortex-M, imprecise/precise: prefetch faults may be reported as imprecise or as IBUSERR. Actually for Cortex-M, an instruction access error at the same address as the stacked PC... hmm. The spec: for instruction bus errors, IBUSERR is set. PRECISERR is "precise data bus error".

So VECTTBL + BFAR=0x8 (NMI vector slot) + PRECISERR is a bit incoherent, but there's a coherent variant: if the vector table fetch fails, VECTTBL is set and BFAR holds the failing address. Some implementations report the vector fetch error with... hmm.

I think the strongest answer: Present the accurate decode; then explicitly flag the inconsistency and give the two readings, with the "practical" interpretation. Actually, wait. Let me reconsider the possibility that the intended answer is that the escalation happened because of VECTTBL — i.e., the real story: something in the code jumped/called through the NULL-ish pointer? No, PC is in flash.

Hmm, hold on, another thought: What if the fault escalated because of *priority*? On Cortex-M, if a configurable fault (BusFault) has a priority... no, faults are all fixed. Actually there is one more escalation path: a fault occurring while the BusFault is enabled but with... no.

There's also: if the fault happens while in HardFault handler → lockup. And "escalation to hard fault" also happens if a fault is disabled, or if the fault occurs at a priority level... Let me recall the ARM rules for when a configurable fault becomes a HardFault:
1. The fault is not enabled (SHCSR bit clear) — e.g., BUSFAULTENA=0, MEMFAULTENA=0, USAGEFAULTENA=0.
2. The fault occurs while the corresponding handler is already active? No — actually a fault during handling of the same fault type at the same or lower priority? Hmm, "If a fault occurs while executing the corresponding exception handler, ... " Actually escalation happens if a configurable fault occurs while the current exception priority is ... Hmm: For synchronous faults during exception processing, if the fault occurs while the processor is running at a priority level that would mask... I recall: "A configurable fault is taken as a HardFault if the fault is disabled, or if it occurs when the processor is running at a priority level higher than or equal to the fault handler's priority (i.e., can't be taken)". Also "if a BusFault occurs during the exception entry/exit stacking (unstacking) — STKERR/UNSTKERR — it escalates."
3. Imprecise bus errors that get escalated.
4. A fault during the vector fetch (VECTTBL) always goes to HardFault.
5. Also: usage faults are always enabled? UsageFault can be disabled too (USAGEFAULTENA), and then escalates.
6. Also, if a MemManage fault occurs during BusFault handling → lockup? Actually if a HardFault occurs while handling a fault of same/higher priority... The rule: if a fault occurs and the resulting exception can't be taken because of priority masking or the handler is already active for the same exception... For HardFault specifically: "a bus fault occurring during the handling of a bus fault with the same or lower... " Let me not over-elaborate.

For question 3, the answer: On a bare-metal Cortex-M4 with a fresh startup, SHCSR = 0 by default: MEMFAULTENA, BUSFAULTENA, USAGEFAULTENA all clear. So the precise bus error on the NULL+offset load, which would have been a BusFault (PRECISERR) with BFARVALID, gets routed to HardFault and HFSR.FORCED set. Also, even with MemManage enabled, an MPU could catch this earlier with DACCVIOL/MMARVALID if region 0 were configured as no-access; but by default there's no MPU region covering 0x0, so no MemManage fault. Also note: nothing in the code enables the fault handlers, so the default handler (infinite loop in startup) would... well.

But wait, the given HFSR doesn't have FORCED. Hmm. So how to reconcile question 3? The question asks "Why did this escalate to HardFault instead of BusFault?" The expected answer given HFSR=0x40000000... If FORCED isn't set, then per spec the hard fault wasn't from a disabled BusFault escalation. Hmm.

I think the best, most expert answer: 
1. Decode: CFSR 0x00008200 → BFSR bits: PRECISERR (bit 9) and BFARVALID (bit 15). Everything else clear (no MMFSR bits, no UFSR bits). HFSR 0x40000000 → VECTTBL (bit 30); FORCED (bit 1) is NOT set.
2. Note the inconsistency and give both interpretations: The physically consistent story from CFSR+BFAR+stacked regs+disassembly is a NULL (or bad) `sensor_t*` → load of `cb` at offset 8 from address 0x8 → precise decode/external bus error. The VECTTBL bit says a vector fetch also faulted. Two ways to reconcile:
   (a) The register snapshot was taken after the core had already tried to vector to the BusFault/HardFault handler from a bogus VTOR — e.g., a previous corrupted VTOR or a bad vector; or the capture routine read HFSR late/after a second fault.
   (b) Actually, hmm, could VECTTBL be set from an earlier event and never cleared? Yes! Important: HFSR/CFSR bits are "write-1-to-clear" (W1C) and are sticky. If a previous, unrelated vector-table bus error occurred earlier (e.g., during boot before VTOR was set to the flash vector table, or after a corrupted VTOR write) and nobody cleared HFSR, the VECTTBL bit would still be set when you read it in the HardFault handler. That's a very plausible and expert answer! Sticky bits. Good.
   Also note: on some parts, at reset VTOR=0 and BOOT0/boot pins map flash to 0; if code re-maps... Anyway.

   Also (c): the author may have intended bit 30 as FORCED. I can note that many tools/mistakenly label 0x40000000 as "FORCED", but per the ARM ARM, FORCED is bit 1 (0x00000002).

Hmm, but maybe I should be careful not to be pedantic to the point of being unhelpful. I'll decode accurately, flag the discrepancy clearly but briefly, and answer all four questions with the most useful engineering content.

Actually, wait. Let me reconsider — is there any chance the intended reading is that this is an imprecise bus error that got deferred? PRECISERR is precise. With a precise error, the fault is taken synchronously at the offending instruction, so the stacked PC is the faulting instruction (or the next one? For precise bus faults on Cortex-M, the stacked PC is the address of the instruction that caused the fault — actually for Cortex-M, PRECISERR means the stacked PC points to the faulting instruction. For UsageFaults like UNDEFINSTR, PC points to the instruction. For precise bus error, PC = faulting instruction. Yes, generally the stacked PC for a synchronous precise fault is the faulting instruction itself (unlike ARM A32/T32 pipelines). Hmm, careful: for Cortex-M, the stacked PC for a precise data fault points to the instruction that generated the fault. For imprecise (IMPRECISERR), the stacked PC is unreliable — you have to find the likely culprit by scanning backwards. That's why question 2 says "how do you find the caller?" Hmm, "how do you find the caller?" — maybe they mean: the stacked LR = 0x08001B21 → this is the return address; subtract 1 (it's the LR with bit0 set for Thumb) → 0x08001B20 → disassemble around there to find the call site; the actual caller instruction is a `bl`/`blx` a couple of bytes back. Also, xPSR = 0x21000000 → EPSR bits: IPSR = 0x21000000 & 0x1FF = 0 → Thread mode (exception number 0). Bit 24 = T (Thumb) bit set = 1 → 0x01000000. Yes T=1. Bits 20-16 = ISRC? EPSR fields: N Z C V Q (27-23), ICI/ITP[6:0] (20:16), T (24)? Wait.

EPSR layout: bits [31:27] = N,Z,C,V,Q flags (for Thumb state); bit 24 = T? Hmm: In ARMv7-M, xPSR = APSR (bits 31-28: N=31, Z=30, C=29, V=28, Q=27) + EPSR (bits 26-15 ICI/ITP, bit 10 reserved, bit 9 reserved?, bits 8:0 IPSR) + EPSR bit 24 = T (Thumb bit)? Let's recall: xPSR = 0x61000000 at reset: 0x60000000 = N/A? Reset xPSR is 0x01000000 (T bit) with IPSR=0 → 0x01000000. Hmm, ARM says at reset xPSR = 0x01000000. Yes: T=1 (bit 24). And exception entry sets IPSR. EPSR ICI bits are [20:16]? Actually EPSR: bits [26:25] RES? Let's see standard: EPSR = bits[15:0]? 

ARMv7-M EPSR: 
- bits [26:25]: ICI/ITP? 
Standard breakdown of xPSR: 
- 31 N, 30 Z, 29 C, 28 V, 27 Q, 
- 26 ICI[7]? Hmm, actually: bits [26:24] = ICI[7:5]? No.

Let me recall the CMSIS: PSR: IPSR bits [8:0], EPSR bits [26:9]? plus T bit at 24? Actually I recall: "EPSR: bits 26:25 RES0, bit 24 T? " Hmm.

The commonly cited layout of xPSR:
- Bit 31: N
- Bit 30: Z
- Bit 29: C
- Bit 28: V
- Bit 27: Q
- Bits 26:25: ICI/ITP high? 
- Bit 24: T (Thumb, always 1)
- Bits 23:22: RES? 
- Bits 20:16: ICI[7:0]? that's 8 bits: 20:13? 

Hmm. Let me recall from ARMv7-M ARM B1.4.2 "Program status registers": xPSR = APSR[31:27] | EPSR[26:9]? | IPSR[8:0]. Hmm, that gives EPSR bits 26:9? Actually I think it's: xPSR bits [31:28] APSR flags, [27] ... 

Known: xPSR at reset = 0x01000000? Hmm, but some references say the initial xPSR is 0x01000000 (T=1). And T is bit 24. So xPSR & (1<<24) = T. And ICI/ITP bits are 26:25 and 20:16. Indeed: EPSR = {ICI[7:5]? }. 

The standard: EPSR bits [26:25] = ICI[7:6]... this is getting deep. The important part for the answer: IPSR = xPSR & 0x1FF = 0 → Thread mode, so the fault happened in normal code, not in an ISR (well, exception number 0 = Thread mode). T bit (bit 24) = 1 → Thumb state, consistent with 0x08001A3C being even? Actually for Thumb, PC bit0 is ignored in the stacked value. PC = 0x08001A3C, which is 4-byte aligned — ldr r3,[r0,#8] is a 4-byte instruction, so it could be at 0x...3C which is 4-aligned; fine (16-bit ldr would be 2-aligned). Also ICI bits (bits 20:16) = 0 → not in an IT block. And Q/C/Z/N flags are 0.

Also note xPSR = 0x21000000: bit 24 set = 0x01000000, bit 29 = 0x20000000 = C flag set! 0x21000000 = bit 29 + bit 24. Bit 29 = C (carry). So flags: C=1. Not very meaningful. IPSR=0 → Thread mode.

Hmm wait, maybe the author intended 0x21000000 to encode "IPS = 0x21 = 33 = SVC"? If IPSR were 0x21=33 that would be SVC (exception 11 = 0x0B). 33 = 0x21 → exception 33 which doesn't exist on Cortex-M4 (only 1-15 core + external). Hmm, if someone thinks the low byte holds... no, IPSR is bits 8:0, so 0x21000000 has IPSR = 0. If the author wanted to say "thread mode, Thumb bit set," they'd write 0x01000000. 0x21000000 sets bit 29 (C flag) too. Eh, whatever. I'll decode it as: IPSR = 0 (Thread mode), T=1, C=1. And note that a common misreading is to think 0x21 is the exception number — it isn't; the exception number is the low 9 bits.

Now question 2: root cause and how to find the caller.

Root cause: `s` is NULL (or the object's `cb` field was never initialized / the struct was freed / the pointer came from a failed lookup). R0 = 0x00000000 at the faulting instruction. Note the sequence: `s->cb(s->id)` compiles to something like:
```
ldr r3, [r0]      ; r3 = s->id   (if it loads id first)
ldr r2, [r0, #8]  ; r2 = s->cb
blx r2
```
But here the fault is on [r0,#8], and R0=0. So the very first access already faulted, meaning it loaded the cb first (or the compiler reordered). Either way, R0 == 0 → the caller passed NULL. So sensor_poll is a leaf function with no prologue check; the bug is upstream: whoever called sensor_poll(NULL). Possibly:
- A static initializer / registration list where the pointer wasn't set (e.g., table entry allocated with calloc but never assigned, or an enum-driven array indexed out of range yielding 0).
- The struct lives in a section not initialized (e.g., `.bss` not cleared, or a RAM region not present).
- Use-after-free where memory was zeroed.

How to find the caller:
- Stacked LR = 0x08001B21. This is the return address with the Thumb bit set (bit 0 = 1). Clear bit 0 → 0x08001B20 is the instruction *after* the BL/BLX (i.e., the return address). Since BL is 4 bytes and the following instruction... The call site is typically at 0x08001B20 - 4 = 0x08001B1C (if the BL is immediately followed by the return point) — more precisely, disassemble backwards from 0x08001B20 to find the `bl sensor_poll`. Note if the function was inlined or tail-called, LR may hold a different frame.
- Note: LR being a code address (not 0xFFFFFFFD EXC_RETURN pattern, and bit0 set) means sensor_poll was called from Thread/handler mode normally, not from an exception return.
- Also check whether sensor_poll's frame... sensor_poll is a leaf so it doesn't push anything; the stacked frame is the caller's context, so R0-R3, R12, LR, PC are the caller's live registers. R0=0 was the argument (and per AAPCS, R0 holds `s`). But careful: R0 could have been clobbered if there were earlier instructions; here PC is the first faulting instruction so R0 is likely still the argument. Verify by disassembling the caller around the call: check what's loaded into R0 before the BL.
- Practical steps: dump 0x08001B00–0x08001B24 from the .elf/hex (or use `arm-none-eabi-objdump -d`), find the BL to sensor_poll, then read the preceding instructions to see where R0 came from (e.g., a `ldr r0, [r5, #...]` from a table). Then set a hardware data watchpoint/address comparator on the NULL store, or use a memory map/`.map` file to see which object should be there.
- Also: since the fault is a *precise* bus error, the stacked PC is exact (unlike IMPRECISERR where you'd have to guess). So the PC is trustworthy. If CFSR had IMPRECISERR instead, you'd have to scan backwards for stores/loads.
- Also check the register dump for R1-R15? We only have some. In practice dump the whole stack frame: the caller's stack may contain saved registers, and you can walk the frame chain if the caller has a frame pointer.

Also: mention that because the fault occurred on the *first* member access, we can conclude the whole pointer is bogus, not just the cb field; and mention that with -O2 the compiler may have loaded both fields, so R1/R2 might tell more.

Additional root-cause hypotheses worth listing: `sensor_t *s` from `calloc` unchecked; a sensor handle from a driver API returning NULL; a static const table with a missing initializer (designated-initializer gap → NULL cb); a struct in flash that got erased? no. Also could be an unaligned/wild pointer. But R0=0 exactly → NULL.

Question 3: Why HardFault instead of BusFault?
Because:
- A load from 0x00000008 is a *bus* fault (the bus/interconnect has no decoder for that region → decode error slave response / ERROR response), not a MemManage fault (the MPU isn't configured, and even if it were, no region covers 0x0 by default — default background is "all memory is accessible" when the MPU is off).
- On reset, SHCSR = 0x00000000: MEMFAULTENA, BUSFAULTENA, USAGEFAULTENA all 0. Any configurable fault that isn't individually enabled is escalated to HardFault (and, per spec, HFSR.FORCED is set).
- Also there's no BusFault handler installed; even if enabled, the default weak handler is an infinite loop (or in some startups, a `b .`). Enabling BusFault gives you CFSR.BFARVALID + the exact BFAR, which is much more useful.
- The "escalation" chain: also note that if a fault occurs while the corresponding handler is disabled, or if a fault of higher/equal priority is already active (can't be preempted/taken), or during vector fetch/stacking, it becomes HardFault. HardFault has priority -1, always takeable; if a HardFault occurs while already in HardFault → Lockup.
- Also note MemManage would be the "right" mechanism if you wanted a clean, portable NULL check: enable the MPU, add a region covering 0x00000000–0x01FFFFFF as no-access (or just rely on the fact that MPU is off), set MEMFAULTENA, and you'd get DACCVIOL with MMARVALID + MMFAR.
- Practical: in a HardFault handler you should decode CFSR (as here) and, because FORCED/VECTTBL tell you whether the source was escalated. And you can enable BUSFAULTENA to get better diagnostics.

But given HFSR = 0x40000000 with VECTTBL and no FORCED — hmm. I need to handle this well. Options for the answer:

I'll say: strictly decoded, HFSR bit 30 = VECTTBL, and FORCED (bit 1) is clear. Two possible readings:
(A) If you read the register literally, VECTTBL means the last hard-fault event was a *vector fetch* error (bad VTOR, or a vector table in a region that isn't accessible) — that doesn't match the CFSR/BFAR/PC evidence, so it's most likely a stale/sticky bit from an earlier event that was never W1C-cleared (HFSR/CFSR bits are sticky, write-1-to-clear). E.g., a fault during early boot before VTOR was relocated, or a corrupt VTOR write elsewhere in the program. Clear HFSR/CFSR at the top of your fault handler (or in the startup code) and re-capture.
(B) The common convention/typo: many people expect 0x40000000 to be the "forced" bit; the actual FORCED bit is 0x00000002. If the intended capture was HFSR = 0x00000002 (FORCED) or 0x40000002, then the story is textbook: a precise bus fault escalated because BUSFAULTENA = 0.

Then answer Q3 covering both: the primary reason is BUSFAULTENA=0 (default), and (if VECTTBL is real and current) a vector-fetch error can *only* be reported as a HardFault — there's no separate "vector fault" exception, and VECTTBL hard faults are always forced (they're not routable to BusFault since the BusFault couldn't be taken reliably).

Question 4: On STM32F4 with flash aliasing at 0x00000000 — would the same bug fault?

Key points:
- The STM32F4 memory map: 0x00000000 is the "code" region which aliases either the main Flash (via BOOT pins: 0x00000000 = flash when BOOT0=0), ITCM RAM (0x01000000...), or system memory. So 0x00000000 is a valid, decoded address — the internal flash (or ITCM at 0x01000000). Reading 0x00000008 would succeed: it returns the NMI vector contents (or whatever word lives at flash offset 8), i.e., the NMI handler address.
- So NO fault. Silent data corruption instead: r3 = whatever 32-bit value is at flash offset 0x08 = the NMI vector. Then `blx r3` jumps to a valid-looking but wrong address. Actually — interesting! Flash offset 0x08 holds the NMI vector = the address of the NMI handler, which is a valid Thumb code address with bit0 = 1. So `blx r3` would jump into the NMI handler! That would "work" in the sense that the NMI handler runs, then executes an `bx lr`? Actually NMI handler in startup is `b .` (infinite loop) typically, so it would hang there — appearing as a hang, not a fault. Or if the code at that offset happened to be data, an INVPC/INVSTATE/UNDEFINSTR UsageFault → which itself may escalate to HardFault (if USAGEFAULTENA=0) or an INVPC hard fault.
- Also note: the value read at 0x08 is *bit0 = 1* (Thumb vectors have bit 0 set), so blx would enter Thumb state fine. If it were 0 (erased flash = 0xFFFFFFFF typically, or 0x00000000 for unprogrammed) — erased flash reads 0xFFFF_FFFF → blx 0xFFFFFFFF → PC = 0xFFFFFFFE → not a valid code region → IBUSERR/PRECISERR → HardFault. Actually on STM32 the flash is programmed; at offset 8 there's the NMI vector.
- More importantly: the bug still exists, it's just silent. The NULL pointer becomes a wild read of the alias region, and you get "impossible" behaviour: reading from flash treated as a sensor struct. id = flash word 0, flags = flash word 4, cb = flash word 8 (NMI vector). It's the classic "aliasing hides NULL-deref bugs" — plus the general class of bugs where a NULL read on a part with 0x0 aliasing silently succeeds. On STM32F4, the *writes* to 0x00000000 would go to flash and be ignored (or cause a flash programming fault), and the CFSR would stay clean.
- Also mention: on STM32F4 the MPU is present and can be used to catch this: configure region 0 as no-access, or better, note that with the MPU off the alias exists. Also, on STM32F7/H7 the same aliasing exists; on some parts (e.g., STM32L4/G0? no, they also alias) ... On parts where 0x0 is not decoded, you'd get a fault. Also note Cortex-M parts with TCM: ITCM at 0x00000000 on some (L4+ has ITCM/RAM at 0x00000000? Actually STM32L4: 0x00000000 = flash? STM32L4 maps flash at 0x08000000 and 0x00000000 aliases it too, plus 0x10000000 for some; STM32H7 has ITCM at 0x00000000 (AXI/RAM) hmm — on H7, 0x00000000 is... ITCM RAM is at 0x00000000! Yes, Cortex-M7 ITCM at 0x00000000 and DTCM at 0x20000000. So on H7, reading 0x8 reads ITCM RAM.) I should be careful: STM32F4 has ITCM at 0x01000000, not 0x00000000. The 0x00000000 region on F4 is the "code" area aliasing Flash/System memory/FSMC bank? Per RM0090 Table 1 (memory map): 
  - 0x0000_0000–0x0007_FFFF: "Code" region — main Flash memory alias? Let me recall: RM0090 memory map: 
    - 0x0000 0000 – 0x0001 FFFF: Reserved? Hmm.
  Actually the STM32F4 memory map (RM0090 Rev, Figure 4 "Memory map"):
  - 0x0000_0000–0x0FFF_FFFF? No.
  Let me recall the classic STM32F4 map:
  - ICODE: 0x0000_0000 – 0x0007_FFFF (2MB? no)...
  Hmm. The classic F4 map:
  - 0x00000000 - 0x0007FFFF: Reserved? No...
  
  Known regions on STM32F401/407 (RM0090):
  - Boot memory (system memory): 0x1FFF0000 – 0x1FFF77FF? For F407 system memory is 0x1FFF0000-0x1FFF77FF? Something like that.
  - Flash: 0x08000000 – 0x080FFFFF (1MB)
  - FSMC Bank1 NOR/PSRAM: 0x60000000
  - FSMC Bank2 NAND: 0xD0000000
  - FSMC Bank3/4 PC card: 0x70000000 / 0x80000000? 
  - SRAM1: 0x20000000 (112KB + ...), SRAM2 at 0x2001C000, CCM SRAM 0x10000000 (64KB), BKPSRAM 0x40024000? 
  - Peripherals: 0x40000000-0x50000000, 0xE0000000-0xE0100000 (PPB).
  - And the "ICODE/DODE" aliasing region: 0x00000000-0x0FFFFFFF is aliased to either Flash (0x08000000), System memory (0x1FFF0000), or... Per the reference manual, "The code bus (ICODE) ... The memory map: 0x0000 0000 – 0x0007 FFFF? " Hmm.
  
  I recall the RM0090 table:
  | 0x0000_0000 – 0x000F_FFFF | Reserved (OS memory?) |
  Hmm, honestly: the commonly cited STM32F4 map has:
  - 0x00000000–0x01FFFFFF? no.
  
  Let me use the well-known statement: "The CPU can access the internal SRAM and Flash at address 0x00000000 due to the internal aliasing when BOOT0/BOOT1 pins are set accordingly. The memory map shows: 0x0000 0000 - 0x0007 FFFF: Reserved? " 

  Better: I know for STM32F4 the region 0x00000000 is documented as "CODE" region that is a *bit-band/alias* region: "ICODE and ICODE..." Hmm.

  Actually I'm fairly confident about RM0090 Table 3 "STM32F405xx/407xx and STM32F415xx/417xx memory map":
  ```
  0x0000_0000 – 0x000F_FFFF  Reserved? 
  ```
  Hmm no. Let me think about the F1 vs F4. On STM32F1 the map is: 0x00000000 aliases Flash (1MB? 0x08000000) when BOOT0=0. On STM32F4, per RM0090, the memory map figure shows:
  - 0x2000_0000 SRAM1, 0x1000_0000 CCM, 0x0800_0000 FLASH, 0x1FFF_0000 System flash/boot, 0x4000_0000 APB/APB1, 0x5000_0000 APB2? Hmm, F4: APB1 0x40000000-0x50017FFF, APB2 0x40010000... whatever.
  - And the low region: "0x0000_0000 – 0x07FF_FFFF? " 
  
  I'll just state the functional fact: on STM32F4 the low 2 GB region beginning at 0x00000000 is the "code" (ICODE) window that can be aliased to the internal flash, the system memory (boot loader), or, depending on BOOT0/BOOT1 and the SYSCFG/CMU? (on F4 it's just the boot pins, fixed at reset, and can't be changed at runtime except... on some families you can remap via SYSCFG? On F4 there's "FPU"? no). Actually on STM32F4 there's no runtime remap of 0x00000000 (unlike F1's AFIO MAPR? F1 had DBGMCU? Hmm, F1 had memory mapping controlled by BOOT1 and the SYSMAP bits? No — F1 had "memory mapping" via BOOT1 pin only).

  Also relevant: VTOR default = 0, and STM32 startup code doesn't set VTOR (it relies on 0x0 aliasing). Hmm, actually ST's startup for F4 sets nothing; the vector table is at 0x08000000 and connected via the alias, OR the linker places the vector table at 0x08000000 and the hardware fetches from 0x00000000 which aliases flash. Right: On STM32, VTOR stays 0 and the vector table is fetched from 0x00000000, which is aliased to 0x08000000 flash. Some ST code (and FreeRTOS ports) do set VTOR = 0x08000000 explicitly (actually CMSIS/ST does not; but some RTOS do). Actually STM32F4 HAL doesn't set VTOR by default; the vector table is at 0x08000000 in flash and the reset fetches from 0x00000000 (aliased).

  Hmm, careful: I recall that on STM32F4 the flash at 0x08000000 is accessible and 0x00000000 is an alias. Yes — RM0090 says: "The main flash memory is organized as ... It is accessible in data/instruction memory at the base address 0x0800 0000 ... Note: The Flash memory can also be accessed at address 0x0000 0000 when BOOT pins select..." Something like: "ICODE: This memory represents the main Flash memory ... accessed via the ICode bus at addresses 0x0000 0000 to 0x000F FFFF (alias)". Hmm, but on F4 the alias region size... In RM0090 the memory map shows:

  0x0000_0000 - 0x0001_FFFF? 

  OK. I'll keep it functional and not quote exact address ranges I'm unsure about: "the low code window at 0x00000000 (the 'CODE'/'ICODE' region in the STM32F4 memory map) is an alias of the internal flash when BOOT0=0 (or of system memory when BOOT0=1)". And note 0x00000008 = the NMI vector word of the flash image. That's the key insight: reading 0x8 gives you the NMI vector, which is a valid code pointer (odd), so blx jumps to the NMI handler → typically the weak `b .` loop → hang. That's the "what would actually happen" answer. And also mention: on F4 the flash read at 0x00000008 requires the flash to be powered; fine.

  Also mention: the bug would then manifest as an intermittent hang, or if the read returned a garbage value (e.g., from an erased/unprogrammed region = 0xFFFFFFFF, or if the alias is to system memory), you'd get an INVPC/INVSTATE/UNDEFINSTR UsageFault on the blx (stacked PC = the blx, and if USAGEFAULTENA=0 → HardFault; if INVPC with... note INVPC always causes a hard fault? No: INVPC sets UFSR.INVPC and if USAGEFAULTENA=1 → UsageFault; else HardFault. Note also: an invalid EXC_RETURN on exception return always forces a HardFault regardless (lockup if in HardFault)).
  
  Also: the aliasing means you can't use a NULL check as a safety net; and this is exactly why parts differ and why you should enable the MPU with a no-access region at 0x0 (FreeRTOS/STM32Cube does configure an MPU region sometimes; also `-fwaddress-sensitivity`? no).

  Also worth mentioning: on F4, writes to 0x00000000 go to flash and are silently dropped (unless you're doing a flash program operation) — so a NULL *write* corrupts nothing visibly.

Also I might add a "how to make this diagnosable" section: enable MPU with no-access region at 0, enable BUSFAULT/MEMFAULT handlers, clear CFSR/HFSR early, use a fault handler that prints CFSR/BFAR/stacked frame, use `-fno-omit-frame-pointer` + a proper backtrace via unwinding the stacked frame and the caller's frame, use a data watchpoint on the NULL source, use static analysis/MISRA checkers, assert non-NULL in debug builds, etc.

Let me also address the "how do you find the caller" more concretely with the numbers:
- Stacked LR = 0x08001B21. Mask off bit 0 → 0x08001B20 = the return address (the instruction after the call). 
- The BL that called sensor_poll is 2 or 4 bytes earlier: disassemble 0x08001B18–0x08001B20; you'll find `bl 0x8001a1d` (or `blx r3`). Note: 0x08001A3C is inside sensor_poll; sensor_poll's start is probably around 0x08001A30 or so.
- Actually careful: `ldr r3, [r0,#8]` at 0x08001A3C is presumably near the start of sensor_poll (offset +0xC or so). Fine.
- Then in the caller, look for how R0 was set. Also R1-R3/R12 in the stacked frame give the caller's live values; the stacked frame base = the exception stack pointer; the 8 words are R0,R1,R2,R3,R12,LR,PC,xPSR. If you saved the full frame you can also look at the caller's stack for saved LR/registers.
- If inlining happened (LR is not sensor_poll's caller because sensor_poll was inlined), LR would be the caller's caller. Check the .map/disassembly.
- Also mention the alternative: if the fault had been IMPRECISERR (bit 10), the stacked PC would be several instructions past the real culprit and you'd have to scan the preceding stores; here PRECISERR (bit 9) means PC is exact.

Also, root cause: is R0=0 definitely NULL? R0 = 0x00000000 → yes. But note an alternative: `s` might be a valid pointer and the compiler could have done something else... no, [r0,#8] is s->cb with s in r0 and r0==0. So s == NULL. The bug: caller passed NULL. Possible upstream causes list.

Hmm, one more consideration: could the compiler have hoisted `s->id` into r3 already? The disassembly shows the faulting instruction loading into r3 at [r0,#8]. If the source is `s->cb(s->id)`, a typical -O2 sequence is:
```
ldr r3, [r0]      @ s->id
ldr r2, [r0, #8]  @ s->cb
mov r0, r3
blx r2
```
Here the fault is on [r0,#8] loading into r3, so maybe the order is:
```
ldr r3, [r0, #8]  @ s->cb
ldr r0, [r0]      @ s->id  (overwrites r0, fine since s no longer needed)
blx r3
```
That's plausible. Or the faulting instruction is the second access if the first was `ldr r3,[r0]`... but the disassembly given says [r0,#8]. Either way, if the first load had been [r0] it would have faulted there. So the faulting one is the first. So s->cb read faulted first. Fine — mention that if the compiler had touched s->id first, we'd see [r0] fault; the exact field order tells you little about the cause.

Another thought: could this be a *valid* pointer whose struct is at 0xffffffF8? No, r0 = 0.

Let me also mention: check whether `sensor_t` has size 12 (id 4 + flags 4 + cb 4), alignment 4. cb at offset 8. Yes matches. Good sanity check confirming the disassembly matches the struct layout. Also note: on a target where `void(*)(uint32_t)` is 4 bytes, offsetof(cb) = 8. Consistent.

Also mention: 0x00000008 is the address of the *NMI vector* on a Cortex-M — a nice coincidence that BFAR=0x8 is what you'd get from a NULL->cb deref, and also what you'd get from a vector table at VTOR=0 with a broken fetch. This is why I flag the VECTTBL ambiguity.

Now let me also consider: is there any chance the intended "root cause" involves the flags/id? No.

Structure of the answer:

**0. Quick verdict** (one paragraph)

**1. Register decode** — table for HFSR and CFSR with bit positions, plus the stacked-frame decode (PC/LR/xPSR) and the sanity check on the struct layout. Include the note about the inconsistency (VECTTBL vs FORCED, sticky bits).

**2. Root cause & caller hunt** — NULL s, precise fault so PC is exact, LR-1 → call site, how to read R0 provenance, alternative hypotheses, how to confirm (watchpoint, map file, -O0 repro).

**3. Why HardFault not BusFault** — escalation rules, SHCSR default 0, MemManage not configured, decode error → BusFault class, and the VECTTBL-only-goes-to-hardfault rule; also note that if BusFault were enabled you'd get a nicer trap with BFAR; and the MPU option.

**4. STM32F4 aliasing** — no fault; what actually happens (reads NMI vector → blx into NMI handler → hang or INVPC/UNDEFINSTR UsageFault → HardFault if USAGEFAULTENA=0); silent corruption class; also 0x08000000 vs alias; note VTOR=0 default on STM32 relies on alias; note the practical implication (same bug, different symptom: hang vs fault; harder to debug); note on M7/H7 ITCM at 0; note that enabling MPU no-access region at 0x0 restores the fault.

**5. Fixes / hardening** — short checklist.

Keep it organized with headers, tables where useful. Length: this is a technical deep question; a fairly detailed answer is appropriate but not bloated. I'll aim for a well-structured, moderately long answer.

Let me double check CFSR bit numbering once more, since everything hinges on it.

ARMv7-M CFSR (0xE000ED28):
- Bits [7:0]: MMFSR (MemManage Fault Status Register)
  - [0] IACCVIOL, [1] DACCVIOL, [2] MMARVALID? 
  
Hmm! Is MMARVALID bit 7 or bit 1? I recall MMARVALID is CFSR bit 7. Let me verify with a known real-world value: A common MemManage fault on Cortex-M for a stack overflow / MPU violation gives CFSR = 0x00000082 (DACCVIOL bit1 + MMARVALID bit7)? I've seen CFSR = 0x82 for MemManage. Yes! I'm fairly confident: 0x82 = DACCVIOL (bit 1) + MMARVALID (bit 7). And IACCVIOL = bit 0, so instruction access violation gives 0x81. Yes, that's a well-known value: CFSR = 0x82 → "precise? no, data access violation with valid MMAR". Good, MMARVALID = bit 7.

- Bits [15:8]: BFSR
  - [8] IBUSERR, [9] PRECISERR, [10] IMPRECISERR, [11] UNSTKERR, [12] STKERR, [13] LSPERR, [15] BFARVALID.
  Known: a stack overflow bus fault gives CFSR = 0x00008200? Let's check: 0x8200 → BFSR byte (bits 15:8) = 0x82 → bit 9 (PRECISERR, since 0x02 within the byte = bit 9 overall) and bit 15 (BFARVALID). Yes! And I recall that "CFSR = 0x00008200" is indeed the classic stack-overflow / invalid precise bus access signature reported in ST forums. And a common imprecise bus error gives 0x00010200? Hmm: IMPRECISERR bit 10 → 0x0400 in the byte → 0x00040000 overall. So imprecise = CFSR 0x00040000 + BFARVALID maybe 0x8000 → 0x00048000. Hmm, whatever.

  So CFSR = 0x00008200 = PRECISERR | BFARVALID. 

- Bits [31:16]: UFSR
  - [16] UNDEFINSTR, [17] INVSTATE, [18] INVPC, [19] NOCP, [24] UNALIGNED, [25] DIV_0_TRP, [26]? etc.
  Known: INVSTATE usage fault gives CFSR = 0x00020000. Yes, that's the classic (branch to a non-Thumb address → INVSTATE = 0x00020000). Good, confirms UFSR starts at bit 16.

Great, so my decode is right: CFSR = 0x8200 → PRECISERR (bit 9) + BFARVALID (bit 15). No MemManage, no UsageFault.

HFSR (0xE000ED2C):
- [30] VECTTBL, [1] FORCED. 0x40000000 → bit 30 only. Confirmed.

Note: HFSR bit 31 on ARMv7-M is RES0? Actually ARMv7-M HFSR: bit 31 = DEBUG_EVT? In ARMv7-M the HFSR has "Bit [31]: DEBUG_EVT"? Hmm, ARMv7-M added a DEBUG_EVT? I think in ARMv7-M, HFSR bits [31:31] is RES0 and DEBUG_EVT was added in ARMv8-M. Let me not claim; I'll just say bit 30 = VECTTBL is the only set bit, bit 1 (FORCED) is clear, and note that on ARMv8-M bit 31 is DEBUGEVT (not relevant on M4). Actually I'm not 100% sure DEBUGEVT is v8-M only... In ARMv8-M, HFSR bit 31 DEBUGEVT exists. For ARMv7-M, bit 31 is res0. I'll phrase carefully: "bit 31 is reserved on ARMv7-M (DEBUGEVT exists on ARMv8-M)". Hmm, safer to just not mention bit 31 or mention briefly. I'll mention it in a parenthetical to be safe but flag uncertainty? Better: just skip. Actually I'll mention "bits 29:2 and 31 are RES0 on ARMv7-M" — I'm fairly confident that's right (some parts implement DEBUG_EVT at 31? no). I'll say bits [29:2] and [31] are reserved/RAZ on ARMv7-M. Hmm, I'd rather be slightly vague: "everything else reads as zero, which is expected."

Let me now also reconsider the VECTTBL question once more, because I want to give the user the most useful interpretation. Let me think about whether there's a legitimate single-fault story where HFSR = 0x40000000 exactly (VECTTBL, no FORCED) and CFSR = 0x00008200 with BFAR = 0x8.

Story attempt: VTOR = 0x00000000 (default). The core is executing thread code from... no, PC=0x08001A3C is flash. If VTOR=0 and there's nothing at 0, the core couldn't even boot. Unless the core booted with BOOT0=1 (system memory) and then... no.

Story attempt 2: The code writes a bogus VTOR (e.g., VTOR corruption via a wild write) → next exception's vector fetch from 0x00000000 fails → VECTTBL hard fault, and BFAR = the failing vector address. But then CFSR.PRECISERR wouldn't be set (IBUSERR would be, bit 8) — although some implementations do set PRECISERR for an instruction fetch? The ARM says IBUSERR "Instruction bus error". And BFARVALID would be set for VECTTBL. Then the stacked frame would be the context at the time of the *pending* exception, and PC would be the instruction that was interrupted. Hmm! That's actually interesting: if a vector fetch fails during exception entry, the stacked frame contains the pre-exception context: R0=0, PC=0x08001A3C, LR, xPSR — i.e., the interrupted thread was about to execute `ldr r3,[r0,#8]` with r0=0 — no wait, the stacked PC is the instruction that would execute next, which is the ldr. But the ldr hadn't executed yet, so R0=0 could be its not-yet-used argument... and BFAR=0x8 would be the *vector* address (offset 8 = NMI slot). Hmm! This is actually a *coherent* alternative story: an NMI (exception 2) was pending; VTOR is broken/unmapped; the vector fetch for the NMI at 0x00000008 failed → VECTTBL hard fault; BFAR = 0x00000008; the stacked frame shows the interrupted thread code at 0x08001A3C with R0=0 about to do the NULL deref. But then CFSR should have IBUSERR (bit 8, 0x0100) set rather than PRECISERR (bit 9). Given CFSR has PRECISERR not IBUSERR, and BFARVALID... The ARM says for VECTTBL, "the corresponding bus fault status is set"? Hmm. Honestly the combination PRECISERR+BFARVALID+VECTTBL is unusual.

Given the ambiguity, the professional answer: decode the bits precisely, then say "as captured, these two registers don't tell a single consistent story; here's the dominant evidence and here's how to disambiguate (clear HFSR/CFSR at handler entry, check VTOR, check for sticky bits, check whether the fault is reproducible)." And note the extremely common real-world gotcha: HFSR/CFSR are sticky W1C, so if you read them in a HardFault handler *after* something else has already touched them (or if a previous fault was handled by a handler that didn't clear them), you get a mixture. Also: many debug/printf-in-fault-handler routines themselves fault again.

Also very common: the HardFault handler in ST's CubeMX/`HardFault_Handler` prints registers; if a second fault occurs while in HardFault → Lockup, and HFSR keeps bits.

I think I should lead with the decode, flag the anomaly crisply (it's the kind of thing an expert reviewer would catch), and then answer 2–4 assuming the dominant, physically consistent evidence (NULL deref, precise bus fault, escalated because BUSFAULTENA=0), while explaining what VECTTBL would imply if it were current.

One more: the question 3 "Why did this escalate to HardFault instead of BusFault?" — with FORCED clear, the literal answer is "because VECTTBL is set — vector-fetch faults are always HardFault." But the intended answer is BUSFAULTENA=0. I'll give both, and list the full escalation rule set. Good.

Also worth mentioning in Q3: even with BusFault enabled, if the fault occurred during exception entry/exit stacking/unstacking, or if the BusFault handler itself faults, you get HardFault/Lockup. And note that on Cortex-M4, a BusFault is *synchronous* here so it would have precise context; HardFault loses nothing except the ability to have separate handlers/priorities. Also note the practical point: HardFault is priority -1 (highest), non-maskable, and if it re-faults you get Lockup (needs SYSRESETREQ).

Also for Q4, mention that on STM32F4 the CFSR/BFAR would remain clean and the bug becomes "silent misbehavior", which is worse; and that ST's own startup vectors + VTOR=0 rely on the alias, so if you *did* set VTOR=0x08000000 you'd break nothing. Also: to make the F4 behave like the "no alias" part, enable the MPU and add a region covering 0x00000000–0x07FFFFFF as no-access (or use `ARM_MPU_Disable`/`enable` with background disabled? Note: with the MPU enabled, regions not covered by any region are... For ARMv7-M PMSA, when the MPU is enabled, any access to a region not covered → fault (IACCVIOL/DACCVIOL) if... Actually the rule: "If no region matches, the access generates a Permission fault" — for instruction accesses, if no region matches, IACCVIOL; for data, if no region matches, DACCVIOL with default (background) mapping being "default memory map, but execute-never"? Let me get this right: In ARMv7-M with MPU enabled, if an address isn't covered by any enabled region, the access faults (uses the background region attributes: default is XN for instruction and ... hmm). ARM ARM B3.5.3: "If the MPU is enabled and no region matches an access, the access generates a Permission fault" — the background map: for instruction accesses, execute-never; for data accesses, the access is allowed?? 

I recall: "When the MPU is enabled, the memory map is: regions with the enable bit set are checked; accesses to addresses not covered by any enabled region generate a fault (Permission fault) — with the exception that... " Actually the precise rule (ARMv7-M ARM, B3.5.4 "Memory region attributes" / "MPU access control"): "If an access is not covered by any region, then: for instruction accesses → IACCVIOL fault; for data accesses → if the region... " Hmm, I believe the background region for data is "no access" as well, i.e., all accesses fault. Let me recall FreeRTOS-CM4 MPU configs: they define regions covering everything they want, and rely on unmatched = fault. Yes: "If the MPU is enabled and an address is not covered by any region, an MPU fault is generated" — I'm fairly confident that's the behavior for Cortex-M (the "background region" is disabled/no access). Hmm, actually there's a subtlety: ARMv7-M says with MPU enabled, if no region matches the access, then: instruction fetch → IACCVIOL, data access → DACCVIOL (with MMARVALID). But some implementations treat unmatched data accesses as "default map, full access"? No — the standard advice for Cortex-M MPU is "any access outside the defined regions faults". I'll state it as: with the MPU enabled, addresses not covered by an enabled region fault (IACCVIOL/DACCVIOL) — which is exactly what you want for catching NULL derefs, but be careful because the stack/heap/vector table must all be covered.

Hmm, to be safe I'll phrase: "enable the MPU with a no-access region (or simply rely on the 'uncovered address' rule) covering 0x00000000–0x01FFFFFF". I'll mention it's a common hardening technique (some RTOSes do it) and note the caveat about covering everything else.

For Q4 I should also mention the specific value: what's at flash offset 8? The vector table: word0 = initial SP, word1 = Reset, word2 = NMI, so offset 8 = NMI vector. So r3 = &NMI_handler (Thumb, odd). Then the compiler's `blx r3` jumps to the NMI handler. On ST startup, NMI_Handler = `b .` (infinite loop) → hang (watchdog may or may not fire). If it's not `b .` but something else, you execute unrelated code with a garbage context. If the flash image's offset 8 were erased (0xFFFFFFFF) → blx 0xFFFFFFFF → PC=0xFFFFFFFE, invalid → Precise/Imprecise instruction bus error → HardFault (or UsageFault? No: instruction fetch from an invalid location → BusFault IBUSERR/PRECISERR, or VECTTBL-ish. Actually taking an exception to a non-Thumb address → INVSTATE UsageFault; fetching from an unmapped region → IBUSERR BusFault, escalated to HardFault). Nice contrast: on the no-alias part you get a fault; on the F4 you either hang or get a much more confusing failure.

Also mention: on STM32F4 the same NULL-deref bug through a *pointer into flash* is fine, but a NULL *write* (`s->flags = x`) would attempt a flash write via the alias → the write is ignored (flash controller rejects) → silent. Some parts (e.g., those with write buffers) may raise a fault.

One more nuance for Q4: "flash is aliased at 0x00000000" — the alias is *the whole 0x00000000 region mapping to flash* only for the portion that exists; e.g., on STM32F407 (1MB flash), 0x00000000–0x000FFFFF aliases 0x08000000–0x080FFFFF, and above that... reads may return garbage or fault? RM0090 says accesses beyond are... I'll avoid detail. Also note the alias only exists when BOOT0=0; if BOOT0=1 the low region aliases system memory (the bootloader), where offset 8 is some bootloader code/data → jump into the bootloader → even weirder behavior.

Also: mention the "0x00000000 alias" fact applies to many STM32 families and also to Cortex-M0+/M3 parts with similar maps; and that Cortex-M7 (H7) has ITCM/DTCM at 0x00000000/0x20000000 so a NULL read hits ITCM RAM (which may be zero or stale) → silent.

Also worth adding: "the bug is the same; the symptom changes; portability testing on a part without the alias (or with the MPU on) is how you catch these."

Let me also include a short "what I'd change in the code" list:
- Validate at the API boundary: `if (s == NULL || s->cb == NULL) return;` or assert.
- Don't store function pointers in tables that can be NULL; use a sentinel or check.
- Enable MPU no-access region at 0x0 in debug builds → instant DACCVIOL with MMARVALID.
- Enable BUSFAULTENA + MEMFAULTENA + USAGEFAULTENA in debug builds so you get the precise status and separate handlers.
- Clear CFSR/HFSR at fault-handler entry (and record them first!).
- Fault handler: dump the stacked frame (use the EXC_RETURN in LR to pick MSP/PSP and the right stack), print CFSR/BFAR/MMFAR, then decode.
- Static analysis / MISRA / -Wnull-dereference (GCC 12+ has -Wnull-dereference), unit tests with NULL.

Also, note about `-fno-omit-frame-pointer` and using the stacked frame + unwinding for backtrace.

Let me write the answer now. Use headers, tables, concise bullet points. Include exact bit names and values.

One more detail for Q2: "how do you find the caller?" Should mention: LR = 0x08001B21 → the *return address*, so the caller's code is around 0x08001B1C–0x08001B20. Since sensor_poll is a leaf, the stacked frame *is* the caller's context; you don't need to walk further to find "who called sensor_poll". If you want "who called the caller", you need to unwind: sensor_poll didn't push anything, so the caller's LR/registers are on the stack above/below the fault frame? Careful: the exception stacked the *current* context. sensor_poll is a leaf and hasn't modified the stack, so the stacked frame = the caller's register state at the point of the BL (well, at the point of the fault inside sensor_poll, but sensor_poll only touched r0/r2/r3). So R0-R3, R12, LR in the stacked frame are the caller's live values (LR = caller's return address). To go one level up you'd need the caller's frame: look at the stack memory below (lower address than) the stacked frame? No — the stacked frame is at the top of the stack (lowest addresses) at fault time. The caller's own frame is at *higher* addresses (older pushes). If the caller set up a frame (PUSH r4-r7, sub sp), then its saved registers and its LR are just above the fault frame. So you can walk: at [SP+... ] hmm, the stacked frame is what the hardware pushed at the exception boundary; the caller's frame contents are at higher addresses starting right after xPSR (i.e., at the fault-time SP + 0x20 ... which equals the caller's SP if the caller had no further pushes after? Actually the exception pushed 8 words starting at the current SP; the current SP = the caller's SP at the BL (sensor_poll is a leaf and didn't push). So the caller's frame is at addresses above SP_fault+0x20. So reading [SP+0x20 ...] gives the caller's locals/saved regs. Yes! That's a nice concrete detail: dump 0x20 words above the stacked frame to see the caller's stack frame.

Careful with direction: stack grows down. The exception frame occupies [SP, SP+0x20). Anything the caller pushed *before* the BL is at higher addresses, i.e., ≥ SP+0x20. Correct.

Also mention: check if the caller had `PUSH {r4, lr}` etc. by disassembling.

I'll also give the concrete arithmetic: LR & ~1 = 0x08001B20; BL is 32-bit so the call instruction likely occupies 0x08001B1C–0x08001B1F; verify by disassembling with objdump and searching backwards for `bl` targeting sensor_poll's entry.

Also mention that if the compiler had tail-called (`b sensor_poll`), LR would be the caller's caller.

Alright. Also the xPSR: IPSR=0 → Thread mode. If IPSR were 2/3 (NMI/HardFault), the fault happened in an ISR — relevant for stack-overflow hypotheses. Good detail.

Let me write it.

Format: Markdown with headers, a couple of small tables, code blocks for the decode. Moderate length — this deserves thoroughness but I'll keep bullets tight.

I'll structure:

**TL;DR**

## 1. Register decode
### CFSR
table
### HFSR
table + anomaly note
### Stacked frame
### Consistency check on the struct

## 2. Root cause and finding the caller
### What the evidence says
### Finding the caller (step by step)
### Other hypotheses to rule out

## 3. Why HardFault, not BusFault
### Escalation rules
### What to change

## 4. On STM32F4 with the 0x00000000 alias
### No fault
### What actually happens (two cases)
### Why it's worse
### Restoring the fault

## 5. Hardening checklist

Let me make sure about "no memory mapped at 0x00000000–0x00FFFFFF" — the fault address 0x8 is in that region, so it's a decode error → external abort → BusFault. Good.

Also: BFAR validity — for a precise bus fault, BFARVALID=1 and BFAR is exact. Good.

I'll note: 0x00000008 is also the NMI vector slot — a red herring/coincidence worth calling out since VECTTBL is set.

Write it now.
</thinking>

## TL;DR

`CFSR = 0x8200` = **precise data bus fault (`PRECISERR`) with a valid `BFAR`** → the `ldr r3, [r0,#8]` at `0x08001A3C` tried to read `s->cb` from address `0x00000008`, i.e. **`s == NULL`**. The fault was routed to HardFault (not BusFault) because nothing enabled BusFault (`SHCSR` is 0 after reset). The one thing that *doesn't* fit is `HFSR = 0x40000000`: bit 30 is `VECTTBL`, not `FORCED` — see the anomaly note in §1.

---

## 1. Decoding the registers

### CFSR = 0x00008200

Layout on ARMv7-M: `MMFSR[7:0] | BFSR[15:8] | UFSR[31:16]`.

| Field | Value | Set bits |
|---|---|---|
| MMFSR (`0x00`) | bits 7:0 = 0 | none → no MemManage fault (MPU is off / no region matched a violation) |
| BFSR (`0x82`) | bits 15:8 | **bit 9 `PRECISERR`**, **bit 15 `BFARVALID`** |
| UFSR (`0x0000`) | bits 31:16 = 0 | no `UNDEFINSTR`/`INVSTATE`/`INVPC`/`UNALIGNED`/`DIV_0_TRP` |

Decoded: *"a precise data bus error occurred; `BFAR` holds the exact faulting address."* Precise means the fault was taken synchronously at the offending instruction, so **the stacked PC is trustworthy** — no "scan backwards for the culprit" business you'd need with `IMPRECISERR` (bit 10).

Note what is *not* set: no `IBUSERR` (bit 8), no `STKERR`/`UNSTKERR` (bits 12/11) → this is not a stack-overflow-on-exception-entry case.

### HFSR = 0x40000000

| Bit | Name | State |
|---|---|---|
| 30 | `VECTTBL` — bus error during an exception entry/exit **vector fetch** | **set** |
| 1 | `FORCED` — a configurable fault was escalated to HardFault | **clear** |
| others | RES0 on ARMv7-M | clear |

**Anomaly worth flagging:** with `FORCED` clear and `VECTTBL` set, the literal reading is "the HardFault came from a bad vector-table fetch", which contradicts `PRECISERR` + `BFAR=0x8` + a perfectly good flash PC. Two realistic explanations:

1. **Sticky bit.** `HFSR`/`CFSR` are write-1-to-clear and accumulate. A *previous* unrelated vector-fetch error (early boot before `VTOR` was relocated, a wild write to `VTOR`, or a fault-handler that itself re-faulted) can leave bit 30 latched. Always snapshot **and W1C** `HFSR`/`CFSR` at the top of the fault handler, and record `VTOR` too.
2. **Mislabelled capture.** `0x40000000` is very often *written down* as "forced hard fault" in forum posts; the actual `FORCED` bit is `0x00000002`. If the intended value was `0x00000002` (or `0x40000002`), everything below is the textbook story.

Also note the coincidence that makes this confusing: `0x00000008` is simultaneously `NULL + offsetof(cb)` **and** the NMI vector slot. Check `VTOR` before trusting `VECTTBL`.

### Stacked frame

| Reg | Value | Meaning |
|---|---|---|
| R0 | `0x00000000` | the `sensor_t *s` argument (AAPCS: `s` in R0) |
| PC | `0x08001A3C` | the faulting instruction itself (precise fault) |
| LR | `0x08001B21` | bit0 = 1 → **Thumb + a real code return address**, not an `EXC_RETURN` (`0xFFFFFFFD`/`...F9`) → we were in normal code, not nested in an ISR |
| xPSR | `0x21000000` | `IPSR = xPSR & 0x1FF = 0` → **Thread mode**; bit 24 `T` = 1 (Thumb); bits 20:16 `ICI` = 0 → not in an IT block; bit 29 `C` = 1 (incidental). Don't misread `0x21` as an exception number — the exception number is the *low 9 bits*. |

### Layout sanity check

`offsetof(sensor_t, cb) == 8` (id@0, flags@4, cb@8, size 12, 4-byte align) — exactly matches `[r0, #8]`. So the disassembly and the struct agree; there's no packing/ABI surprise.

---

## 2. Root cause, and how to find the caller

### What the evidence proves

* The faulting access is `s->cb` with **`s == NULL`** (R0 = 0, not a wild value, not near-NULL).
* It faulted on the **first** member touch. (`s->cb(s->id)` may compile to `ldr r3,[r0,#8]` first, or `ldr r3,[r0]` first; here the `#8` load faulted first, so nothing else is implied about ordering.)
* Therefore the bug is **not in `sensor_poll`** — it's in whoever passed NULL. `sensor_poll` is a leaf that trusts its argument.

Likely upstream causes, in rough order of frequency:
* Driver/registry lookup returned NULL and was unchecked (`sensor_get(id)` → NULL).
* A table/array of `sensor_t *` indexed out of range, or a designated-initialiser gap leaving a NULL entry.
* `calloc`/`malloc` result never checked; or a `struct` in a section that isn't initialised (`.bss` not cleared, RAM region absent, `__attribute__((section))` misuse).
* Use-after-free where the block was zeroed/poisoned.
* An unregistered callback slot (`cb == NULL`) — but that would fault at `blx`, not at the load.

### Finding the caller

1. **LR is the return address.** `0x08001B21 & ~1 = 0x08001B20` = the instruction *after* the call.
2. **The call site is 2–4 bytes earlier.** `BL` is a 32-bit instruction, so it most likely occupies `0x08001B1C–0x08001B1F`. Disassemble backwards from `0x08001B20` and look for `bl`/`blx` targeting `sensor_poll`'s entry:
   ```
   arm-none-eabi-objdump -d --start-address=0x08001B00 --stop-address=0x08001B24 firmware.elf
   ```
   (Caveats: if `sensor_poll` was **inlined**, there is no `bl` and LR is the caller's *caller*; if the call was a **tail call** (`b sensor_poll`), LR is also one level too high.)
3. **The stacked frame *is* the caller's live context.** `sensor_poll` is a leaf and pushed nothing, so the hardware-stacked R0–R3/R12/LR are the caller's registers at the `bl`. Dump all eight words, not just the four you have — R1–R3/R12 often still hold the object handle, an index, or the table pointer.
4. **Read R0's provenance** in the caller's disassembly: `mov r0, r5` / `ldr r0, [r5, #...]` / `ldr r0, [pc, #...]` tells you *which* variable was NULL. Cross-reference its address with the `.map` file to name the object.
5. **Unwind one more level if needed:** the caller's own frame sits at *higher* addresses than the hardware frame, i.e. at `fault_SP + 0x20` upward. Read those words (saved R4–R11, saved LR, locals). With `-fno-omit-frame-pointer` this becomes a real backtrace.
6. **Confirm dynamically:** put a hardware watchpoint / data-address-comparator on the *source* (the pointer variable, or the table slot) rather than on 0x8, and re-run; or reproduce at `-O0 -g` so R0 is unambiguously the argument.

---

## 3. Why HardFault and not BusFault?

A read of `0x00000008` in a region with **no decoder/slave** produces an ERROR response on the bus → architecturally this is a **BusFault** (`PRECISERR`), which is exactly what CFSR says. It reached HardFault because of the escalation rules:

* **`SHCSR` is 0x00000000 after reset.** `MEMFAULTENA` (bit 16), `BUSFAULTENA` (bit 17), `USAGEFAULTENA` (bit 18) are all clear. **Any configurable fault whose enable bit is clear is taken as a HardFault** (and `HFSR.FORCED` is set). This is the overwhelmingly common reason, and it's why "I got a HardFault and no information" is the default Cortex-M experience.
* **MemManage couldn't have caught it first.** With the MPU disabled, the background map permits everything, so there's no access-violation; and no region is configured to make `0x00000000` no-access. MemManage would have given you `DACCVIOL | MMARVALID` + `MMFAR`, which is the *nicest* trap of the three.
* **`VECTTBL` faults have nowhere else to go.** If that bit is genuinely current (bad `VTOR` / vector table in an inaccessible region), a vector-fetch error can only be reported as HardFault — there is no separate "vector fault" exception, and the core can't reliably vector to a BusFault handler when vectoring itself is broken.
* Other escalation paths, for completeness: a fault during exception entry/exit stacking or unstacking (`STKERR`/`UNSTKERR`), a fault raised while the corresponding handler is already active or masked, and — if a HardFault occurs *while already in HardFault* — **Lockup** (needs `SYSRESETREQ`, external reset, or a watchdog).

**Practical fix:** in debug builds set `SHCSR |= MEMFAULTENA|BUSFAULTENA|USAGEFAULTENA`, install real handlers, and read `CFSR`/`BFAR`/`MMFAR` there. You get the same information with a better-named exception, per-fault priorities, and no risk of the "HardFault inside HardFault → Lockup" cascade.

---

## 4. Same bug on an STM32F4 (flash aliased at 0x00000000)

### Would it fault? **No.**

On STM32F4 the low "CODE" window at `0x00000000` is a legitimate, decoded alias (of main Flash when BOOT0=0; of system/boot memory when BOOT0=1 — this is also why ST's default image works with `VTOR = 0`). `ldr r3, [r0, #8]` with R0=0 simply **succeeds**. `CFSR` stays clean, no fault, no `BFAR`. The bug becomes **silent misbehaviour**, which is strictly worse than the fault.

### What actually happens

Flash offset `0x08` in the vector table is the **NMI vector**. So:

* `r3` = `&NMI_Handler` — a valid, Thumb-set (`bit0=1`) code address.
* The subsequent `blx r3` **jumps into your NMI handler** with a nonsense context.
  * ST's weak `NMI_Handler` is `b .` → the firmware **hangs** (looks like a dead board or a watchdog reset later). No fault, no registers, no CFSR — you get a JTAG stall and guesswork.
  * If something else lives there, you execute unrelated code with R0 = the fake `id`, corrupting whatever global state that code touches.
* If the alias instead resolves to system memory (BOOT0=1), you jump into the **bootloader** — behaviour changes depending on a *boot pin*, which is a delightful class of field failure.
* If the target word were erased/unprogrammed (`0xFFFFFFFF`), `blx` to `0xFFFFFFFE` is an invalid instruction fetch → *that* finally faults (`IBUSERR`/`PRECISERR` → HardFault since `USAGEFAULTENA`/`BUSFAULTENA` are 0), or `INVSTATE` (`CFSR = 0x00020000`) if you land on an even/odd-inconsistent address.
* A NULL **write** (`s->flags = x`) is also silent: it targets flash through the alias and is dropped by the flash controller.

Same class of bug on other parts: on Cortex-M7/H7, `0x00000000` is **ITCM RAM**, so a NULL read returns stale/zeroed RAM — again silent.

### The real lesson

The alias is a *masking* mechanism, not a fix. Two consequences:

* **You cannot rely on NULL-deref faults as a safety net** across STM32 families; the same binary can fault on one board and hang on another depending on `BOOT0` and the memory map.
* **Restoring the fault on an aliased part:** enable the MPU and add a region covering `0x00000000–0x07FFFFFF` as no-access (with the MPU enabled, accesses not covered by an enabled region fault — so make sure stack, heap, vector table and all peripherals are covered). You then get `DACCVIOL | MMARVALID` with `MMFAR = 0x8`, identical diagnostic value to the non-aliased part. Many RTOS ports and all "safety" builds do exactly this.

---

## 5. Hardening checklist

* Validate at the API boundary: `if (s == NULL || s->cb == NULL) return;` (or an `assert` in debug builds); better, don't allow a NULL-carrying `sensor_t *` to exist — fail the registration instead.
* Enable `MEMFAULTENA | BUSFAULTENA | USAGEFAULTENA` in debug builds; add an MPU no-access region at `0x0`.
* Fault handler: snapshot **and W1C** `HFSR`/`CFSR` first, capture `VTOR`, pick MSP vs PSP from the `EXC_RETURN` in LR, then print the 8-word stacked frame plus ~8 words above it.
* Build with `-Wnull-dereference` (GCC 12+), keep `-fno-omit-frame-pointer` for backtraces, and run static analysis over the table-registration paths.
* Unit-test the poll path with a NULL handle — it's a one-line test that would have caught this before it ever reached hardware.