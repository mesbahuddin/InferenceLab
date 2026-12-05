<thinking>
We need to answer carefully.

HFSR = 0x40000000 → bit 30 VECTTBL? No: HFSR bits: MEMMANAGE bit1, DERRDIS bit2, UNDFLAGE? Actually HFSR: FORCED (bit31), VECTTBL (bit30), DERRDIS (bit2), DIV0ERR? Let me recall properly.

HFSR (0xE000ED2C): bit 31 FORCED, bit 30 VECTTBL, bit 24..? Bits 18-16 DEBUGEVT, bit 11 NOCB? Actually HFSR bits: FORCED[31], VECTTBL[30], DEBUGEVT[8:0] (bits 0-8: FAULTMASK? no). Let's be precise: HFSR register:
- Bit 31: FORCED
- Bit 30: VECTTBL
- Bits 24–30? No.
- Bits 8:0: DEBUGEVT
- Bit 2: DERRDIS (valid on ARMv7-M only? Actually DERRDIS is bit 2, "Implementation defined; in ARMv7-M reserved"? Hmm, DERRDIS bit 2 exists in ARMv7 debug; in v8-M it's reserved)
- Bits 18:16 DEBUGEVT? 

Standard: HFSR fields: FORCED (31), VECTTBL (30), DEBUGEVT (8:0) — actually DEBUGEVT is bits 8:0 with subfields. Also NOCB (bit 11), DERRDIS (bit 2). Anyway 0x40000000 = bit 30 = VECTTBL, which means "vector table hard fault" — but wait, VECTTBL is set when a bus error occurs during vector table read (exception entry/exit stacking). Hmm.

But CFSR = 0x00008200: CFSR is 32-bit at 0xE000ED28, composed of UFSR (bits 0-15), BFSR (bits 16-31)? Actually CFSR: MMFSR bits 0-7, BFSR bits 8-15, UFSR bits 16-31. So 0x00008200: UFSR = 0x0000? Let's compute: value 0x00008200 → bits: 0x8200 = 1000 0010 0000 0000 in bits 15..0 → bit 15 and bit 9. Bit 15 is in UFSR range (16-31)? No, UFSR is bits 16-31, BFSR is bits 8-15, MMFSR bits 0-7. So 0x8200: bit 15 → BFSR bit 7? Hmm that's odd. Wait 0x8200 = bit 15 (0x8000) and bit 9 (0x0200). BFSR occupies bits 8..15: so BFSR value = 0x82. BFSR: bit 8 IMPRECISERR, bit 9 PRECISERR, bit 16? No BFSR: IBUSERR bit8, PRECISERR bit9, IMPRECISERR bit10, UNSTKERR bit11, STKERR bit12, UNLSTKERR? ... BFARVALID bit15. So BFSR = 0x82 → PRECISERR (bit 9) and BFARVALID (bit 15). So precise bus error, BFAR valid = 0x00000008.

Hmm wait but 0x00008200 as 32-bit: 0x0000_8200 → bits 16-31 = 0x0000, so UFSR = 0, MMFSR = 0x00, BFSR = 0x82. Yes. Good — so PRECISERR + BFARVALID, BFAR=0x8.

Now HFSR bit 30 VECTTBL set: means bus error on vector table access. Hmm, that's inconsistent with a simple null pointer deref. Actually let's reconsider: maybe the question intends HFSR=0x40000000 as FORCED? 0x80000000 is FORCED. 0x40000000 is VECTTBL. Hmm. The question says "decode every set bit". So set bit is 30 = VECTTBL. Hmm, but then question 3 "why did this escalate to HardFault instead of BusFault" — answer: because BFARVALID/PRECISERR... Actually escalation to HardFault happens when BusFault is not enabled (BFSR... no, SCB->SHCSR BUSFAULTENA clear) — then any bus fault is escalated to HardFault. Also if BusFault enabled but BFARUNMANAGED? Escalation occurs when the fault is disabled in its own handler.

But VECTTBL: hmm. Actually if VECTTBL is set, the hard fault was caused by a bus fault during exception entry/exit (vector table fetch from a faulting address). But BFAR = 0x8 which matches the ldr [r0,#8] with r0=0. There's a contradiction. Let me think: maybe the question is a trick: VECTTBL set indicates vector-table fetch bus error; combined with the stacked PC/LR... Hmm. Actually maybe I misremember bit numbering: HFSR bit 30 VECTTBL, yes. Let's double-check CMSIS: 
#define HFSR_VECTTBL_Pos (30U) HFSR_VECTTBL_Msk (1UL<<30) "Vector table read bus error on exception processing".
FORCED 31. DEBUGEVT bits 8:0. NOCB bit 11. DERRDIS bit 2.

So the answer: VECTTBL set → the bus error happened during an exception entry/exit vector fetch. That suggests the vector table is at a bad address? Hmm, but that conflicts with the ldr instruction. Alternatively, the intended answer might be that VECTTBL is set... Hmm, perhaps the intended design of this question: the faulting access is precise (BFAR valid, PRECISERR), but HFSR bit 30 also... 

Wait—maybe I should double check: is 0x40000000 bit 30? 0x40000000 = 1<<30. Yes.

Hmm. Possibly the question author intended HFSR=0x40000000 to be FORCED mislabeled? Common real-world capture: HardFault with HFSR=0x40000000 and CFSR=0x00008200... Actually a very common real capture is HFSR=0x00000000 or 0x20000000... Hmm.

I think the honest expert answer: bit 30 VECTTBL means the fault arose from a failed vector-table read — i.e., during exception entry the processor tried to load the exception's stack frame/vector from a base address that is not accessible. But wait: BFAR=0x8 with PRECISERR. Hmm — vector table fetch: if VTOR is bogus... Actually consider: VTOR points to something like 0x00000000 (not mapped on this device). Then vector table reads at 0x00000000 (initial SP) and 0x00000004 (reset). A fetch at 0x8? Hmm, that's the 3rd entry, which is not used for reset. But VECTTBL arises on exception entry reading vectors at offset 4*exception number. E.g., SVCall = 11 → 0x2C. Hmm.

Alternatively, BFAR = 0x8 could be from a vector fetch if... not likely.

Actually there's another reading: maybe VECTTBL is set as a "residual" from an earlier fault? No, HFSR is sticky but you'd see it.

Hmm, maybe better approach: The question is a puzzle where the trap is precisely this: the analyst looks at PC and BFAR and says "null pointer at offset 8 in sensor_t", but VECTTBL says the actual bus error occurred on a vector fetch. But the stacked frame PC=0x08001A3C with ldr r3,[r0,#8] and r0=0 — that's a genuine precise bus fault from the NULL sensor pointer. BFAR=0x8 matches exactly (flags? no, cb at offset 8: id 0-3, flags 4-7, cb 8-11). So the faulting instruction is the cb load from NULL+8.

Wait — sensor_poll: s->cb(s->id). Compiler loads cb (offset 8) then id, then blx. So ldr r3,[r0,#8] faults on NULL. Consistent.

So VECTTBL seems contradictory. Options: (a) note the inconsistency and explain both; (b) interpret VECTTBL as evidence that the fault happened while already in an exception? No, that's not what it means.

Hmm, one plausible real explanation: the exception was taken (interrupt), and during exception entry the processor read the vector from a bad VTOR → VECTTBL set, and BFAR... but BFAR would be the vector address. 0x8? Not a vector address for a valid exception number (0x8 = IRQ0 entry? Exceptions: 0 initial SP, 4 Reset, 8 NMI, 12 HardFault...). BFAR=0x8 would be NMI vector! So if VTOR = 0x00000000 (unmapped) and an NMI occurs, the vector fetch at 0x8 → precise bus error during exception entry → VECTTBL + PRECISERR + BFARVALID + BFAR=0x8, and escalated to HardFault. But then the stacked frame wouldn't exist for the NMI... Actually on exception entry with a fault during vector fetch, no frame is stacked (or a corrupted frame). Hmm, the stacked PC = 0x08001A3C would then be... no.

Given the stacked frame is coherent and PC matches source, I think the intended answer is: VECTTBL... hmm. Actually let me reconsider: maybe the question intends HFSR bit 30 as "FORCED"? Many people misremember. The question asks "decode every set bit" — expecting FORCED and PRECISERR/BFARVALID? If the author intended 0x40000000 = FORCED they'd be wrong (FORCED is 0x80000000). A good answer should point out: 0x40000000 is VECTTBL, NOT FORCED — a common misreading. And then explain the implications.

I think the best answer is a careful, expert one that:
1. Decodes: HFSR bit30 VECTTBL (vector-table read bus error during exception processing). CFSR: MMFSR=0, UFSR=0, BFSR=0x0082 → PRECISERR (bit9), BFARVALID (bit15). BFAR=0x00000008.
2. Root cause: NULL sensor pointer (s == 0) passed to sensor_poll; the faulting access is s->cb at offset 8. Finding caller: stacked LR = 0x08001B21 has bit0 set (Thumb), so actual return address is 0x08001B20; disassemble around 0x08001B20 to find the BL/BLX; then walk up: at the caller frame, find where its frame pointer/stack-allocated frame stored s; use EXC_RETURN? Actually the stacked frame gives the caller's context: LR stacked is the caller's return address into sensor_poll's caller. Then to find how the NULL got there: look at caller's R0 usage, check stack for the pointer, examine the table of sensor_t pointers, find unregistered/optional pointer, add assertion. Also can use addr2line with .elf for 0x08001A3C and 0x08001B20.
3. Escalation: BusFault is only taken independently if SCB->SHCSR.BUSFAULTENA=1 (and CFSR.UNASSIGNED? no) and not BFARUNMANAGED... Escalation rules: a fault escalates to HardFault when its own enabled bit is 0, or when the fault handler returns/locks up, or when a fault occurs while handling the same exception (or during stacking of that exception). Also note VECTTBL is always HardFault by definition. So: because BUSFAULTENA=0 (default at reset), the precise bus error is forced into HardFault; HFSR bit 30 additionally indicates the bus error occurred on a vector-table read, which by definition can only be reported as HardFault. Should mention: if BusFault were enabled you'd get BFARVALID and a precise BFAR, and can even enable IMPRECISERR... Also mention CFSR write-1-to-clear.
4. STM32F4 aliasing: 0x00000000 is boot memory alias (flash/ISR alias) — reads of 0x00000008 return the NMI vector value (flash contents), so no bus fault. But writing to SRAM alias region 0x20000000... The null deref would silently read garbage — the flash image's vector table content at offset 8 = NMI vector (an address, e.g. 0x0800xxxx odd). Then s->cb(s->id) branches to that address: R0 for the call = s->id = *(uint32_t*)0 = initial stack pointer value (0x2000xxxx typically). So it would "work" by calling the NMI handler with garbage argument → likely corrupts the stack or triggers misuse fault, or jumps into the middle of code. Actually careful: with aliasing, reading 0x0 gives initial MSP value as s->id, and cb = NMI_Handler address. Calling NMI handler with garbage arg. Also, since VTOR probably = 0x08000000 or 0x20000000, the vector table isn't necessarily at 0. But the alias maps boot memory to 0 regardless of VTOR, so yes readable. So the bug becomes silent corruption: wrong behavior, maybe an unexpected fault later, or infinite loop, or stack corruption. Also note SRAM alias at 0x20000000 is aliased to 0x00000000 — writes to 0x00000000 would be writes to... boot alias is read-only (writes ignored for flash alias, but for the SRAM alias at 0x20000000 writes go to SRAM). Writing to 0x00000000 region: writes to flash alias are ignored (may set error?) Generally flash alias is read-only; writes are discarded (some parts generate an error/bus fault? On STM32F4, writes to flash alias are ignored silently). Anyway mention.

Also worth noting: the region 0x00000000-0x01FFFFFF unmapped on this M4 → bus error (DECERR from the bus matrix, no slave). Good.

Also mention MPU could be used to trap NULL accesses (enable region 0 with no access) → precise bus fault even on aliased devices, and it's the standard way to catch null derefs on F4.

Also mention: xPSR=0x21000000 → EPSR: bits 24-26 IPSR = 0 (thread mode), T bit bit24 = 1 → 0x01000000 set, plus 0x20000000 = bit 29? EPSR: bits 24-26 IPSR, bit 24 T (Thumb), ICI bits 16-25, ge bits, Q flag bit 25? Let's compute 0x21000000: bit 29 set and bit 24 set. EPSR bit 29 is reserved/? xPSR upper bits 31-28 are zero normally. Hmm, 0x20000000 = bit 29 — in xPSR the reserved bits 27-31... Actually in ARMv7-M, xPSR bits 31-28 read as zero; bit 29 might be part of ICI? ICI is bits 16-25 in ARMv8-M. In ARMv7-M EPSR: N, Z, C, V at 31-28, then reserved bits, Q at 27, ICI at 24-16, IT status, T bit 24. Hmm: T is bit 24. IPSR bits 26-24? No: IPSR is bits 0-8, and the T bit is bit 24 (EPSR[24]). Bits 25-26 reserved? Actually EPSR: [16:26] ICI? Let me recall ARMv7-M EPSR:
- Bits 31-28: GE? no... In ARMv7-M, xPSR = APSR (N=31,Z=30,C=29,V=28,Q=27, reserved) | EPSR (ICI[8:0] at 16-24? , T=24, IT[7:0] at 10-15? , reserved) | IPSR (0-8).
Hmm the T bit: EPSR bit 24 is T. ICI is bits 16-25? Overlapping is wrong. Real layout: xPSR bits: [31]N [30]Z [29]C [28]V [27]Q [26:25] reserved [24] T [23:16] ICI [15:10] reserved [9:0] ISRNUMBER? Roughly: ISR number bits 0-8, bits 9-15 reserved? Actually EPSR bits 10-15 = IT state, bits 16-25 = ICI, bit 24 = T conflicts again. Let me just say: 0x21000000 has bit 24 (T, Thumb state) set and bit 29 (C flag, carry) set, and IPSR = 0 meaning we were in thread mode (not in a handler), which is important: the fault happened in normal code context, so the stacked frame is the interrupted application context and LR/PC are trustworthy. Hmm but 0x20000000 bit29 = C flag = 1 plausible.

Actually careful: in ARMv8-M-Mainline, xPSR bit 24 is T, bits 27-16 ICI? Whatever. I'll say bit 29 = C (carry) set, bit 24 = T set, IPSR = 0 → thread mode. Fine. That's a nice detail: IPSR=0 confirms not in a handler; combined with VECTTBL, one must reconcile.

Now regarding VECTTBL: I should handle it honestly. Two interpretations:
(A) Strict reading: VECTTBL set means the bus error occurred during an exception entry/exit vector fetch, i.e., a bogus VTOR/unmapped vector table, and the "stacked" frame is the frame of the exception being taken... but then PC/BFAR=0x8 coincidence? Actually BFAR=0x8 could literally be a vector fetch for exception #2 = NMI if VTOR=0 and VTOR region unmapped. That is a fully consistent alternative story! And the stacked PC=0x08001A3C / LR would be... hmm, when VECTTBL occurs the processor may still push a frame? In ARMv7-M, if a bus error occurs during exception entry stacking/vector fetch, the HardFault is taken; the stacked frame for the pending exception might be partially written. Hmm.

Actually, hmm: another key point: BFARVALID/PRECISERR with BFAR=0x8 combined with the disassembly is a strong coherent story: the NULL deref. VECTTBL then is inconsistent... unless: HFSR was left over? HFSR is write-1-to-clear except FORCED which clears when HardFault returns. So a previously-cleared... no.

Wait, there's actually a real scenario where both are true and consistent: The exception entry that led to HardFault. Hmm, VECTTBL is set when the bus fault occurred on a vector table read during exception processing (entry or exit). Not applicable.

Alternatively maybe I'm wrong about bit 30 and it's actually FORCED at bit 31 while bit 30 is VECTTBL — I'm confident. Let me double check CMSIS HFSR_Msk definitions:
HFSR_VECTTBL_Pos 30, HFSR_FORCED_Pos 31, HFSR_DEBUGEVT_Pos 8 (bits 8:0? DEBUGEVT_Msk 0x1FF? Actually HFSR_DEBUGEVT_Msk = (0x1FFUL << 8)? Hmm: HFSR_DEBUGEVT_Pos = 8, HFSR_DEBUGEVT_Msk = (0x1FFUL << HFSR_DEBUGEVT_Pos)? That would be bits 8-16. Also HFSR_NOCB_Pos 11? Let me recall: 
- HFSR_DIV0ERR_Pos 18 (ARMv8-M), HFSR_NOCB_Pos 11, HFSR_INFPE? 
Whatever, only bit 30 is set here.

So I'll present: HFSR bit30 = VECTTBL. And note this is suspicious/inconsistent with a pure NULL deref, and give the diagnostic reasoning: the two candidate stories and how to disambiguate (check SCB->VTOR, check IPSR, check if stacked PC is valid Thumb instruction & matches source, check for a preceding fault). And note: if the capture is genuine, likely a *second* fault: the primary precise bus fault at 0x8 was escalated to HardFault, and then during HardFault entry... no, that would set VECTTBL only if vector fetch failed. Hmm! That's a thought: if the first fault escalated to HardFault, the HardFault vector fetch would come from VTOR; if VTOR is bad you'd get a nested fault which locks up. But VECTTBL set with BFAR=0x8 (not a vector-table address consistent with VTOR=0x08000000 unless VTOR=0). If VTOR=0 and unmapped, then HardFault vector fetch would be at 0x1C (exception 7) → BFAR 0x1C. So not 0x8.

Given the puzzle, I think the expected "gotcha" answer is: VECTTBL is set, meaning the fault happened on a vector-table read, but the more informative data (BFAR + PC + disasm) points at the NULL pointer. I'll give a nuanced answer: the definitive evidence for root cause is BFAR=0x8 + PC + r0=0; VECTTBL indicates the bus error was observed on the vector-fetch path — which on many parts also gets set when... hmm.

Alternative: maybe some cores set VECTTBL for "fault on exception stacking"? No, that's separate.

Honest approach: I'll flag it as an internal inconsistency worth resolving, and say the practical conclusion doesn't change: null pointer at offset 8. And note that if VECTTBL is genuinely set, check VTOR and the boot-alias config; a plausible sequence is: null deref escalated to HardFault (BUSFAULTENA=0) → HardFault handler itself is broken/uses the same bad pointer → nested fault → LOCKUP. Also mention that HFSR/CFSR are sticky and write-1-to-clear, so leftover bits from an earlier fault can be present if the code doesn't clear them at boot — actually a good point: VECTTBL might be a stale bit from an earlier VECTTBL event that was never cleared.

Also note the "escalation" answer: default at reset SHCSR=0 so BusFault/MemManage are disabled → escalate to HardFault. Also, if the fault occurs while in HardFault handler or during exception stacking, it goes to Lockup. Also VECTTBL by definition can only be reported as HardFault (it's an HFSR-only bit).

Let me also cover: how to find the caller. Stacked LR = 0x08001B21 → strip thumb bit → 0x08001B20 → the instruction after the BL (i.e., LR = return address). Find the enclosing function via symbol table (fromelf/addr2line/arm-none-eabi-addr2line -e fw.elf 0x08001A3C 0x08001B20). Then look at the caller to see where the sensor_t* came from — likely an array/table entry that was never initialized, or an optional pointer, or a use-after-free, or an uninitialized struct pointer. Check the stack: at HardFault time, SP points at the stacked frame; below it are the caller's locals/args — scan the stack for the value 0x00000000 or for a plausible sensor_t pointer. Also check whether the compiler inlined sensor_poll (PC/LR present suggests a real call). Also check R0-R3, R12 at fault. Also: use the "0x21000000 xPSR" to confirm thread mode. Also: enable precise fault handling to get the caller chain via unwinding (frame pointers, .ARM.exidx unlikely on M4 without -funwind-tables? Actually .ARM.exidx is generated for C++ and can be enabled with -funwind-tables? For C on M4, addr2line works via debug info).

Also worth noting: how to make the bug visible at compile/link: MPU region at 0x0 size 1? Standard trick: define an MPU region covering 0x00000000 with no access → precise bus fault at the faulting instruction even on alias-capable parts. Also -Wnull-dereference, static analysis, initializing pointers, assert(s != NULL).

For part 4 detail: STM32F4 memory map: ICode bus at 0x00000000 aliases Flash (or System memory or SRAM depending on BOOT pins), DCode at 0x08000000. So reads at 0x00000008 return flash word = NMI handler address (0x0800xxxx|1). So: no fault. Then:
- r3 = 0x08000xxx (NMI_Handler vector value, with Thumb bit)
- s->id = *(uint32_t*)0x0 = initial MSP value from vector table = e.g. 0x20020000 → passed as argument in R0 to NMI_Handler.
- So you call NMI_Handler(garbage). NMI handler typically does an infinite loop or blink; if it uses the stack, it just pushes onto the current stack — could corrupt nothing immediately, but the program now sits in NMI handler forever (watchdog), or if the garbage value happens to be an actual function expecting a struct pointer, it dereferences 0x20020000-ish... Actually it will just return eventually? NMI_Handler in CubeMX is `while(1)`. So symptom: system hangs / watchdog reset instead of HardFault; or if the vector at offset 8 is something else. Interesting: no fault, silent misbehavior — hardest class of bug. Also note if the flash content at offset 8 were 0xFFFFFFFF (blank) → PC=0xFFFFFFFF → fault later (INVPC/usage fault? branching to non-Thumb → branch to odd address → UsageFault/ HardFault? Actually load of a non-halfword-aligned/odd branch target triggers... "Branch to odd address" → UsageFault INVSTATE? It's a Lockup-ish: branching to an odd address causes a lockup? For BLX with odd address... Actually INVSTATE Usage fault on attempting non-Thumb instructions. If BusFault/Lockup.

Also mention: writes: s->id write via alias would be discarded (flash write) — not relevant here.

Also part 4: even on F4 the bug is not "safe": if the code writes through the pointer elsewhere, or if it's the SRAM alias (0x20000000) ... Keep it concise-ish but thorough.

Now also decode "every set bit" — I should note that HFSR=0x40000000 has exactly one bit; CFSR has two.

Also worth mentioning: PRECISERR vs IMPRECISERR implications for using BFAR: precise means the faulting instruction is exactly PC (no write-buffer ambiguity), so PC=0x08001A3C is authoritative — you can trust the disassembly. Good.

Let me structure the answer:

0. Quick verdict.
1. Register decode table.
   - HFSR 0x40000000: bit30 VECTTBL. Note NOT FORCED (that's bit31, 0x80000000). Meaning: bus error on vector table read during exception processing (entry/exit stacking or vector fetch). Also note DEBUGEVT/other bits clear, so no debug event.
   - CFSR 0x00008200: MMFSR=0x00 (no MMF), BFSR=0x0082 → bit9 PRECISERR, bit15 BFARVALID. UFSR=0 → no usage fault, so stack limits/unaligned/undefined instruction not involved. xPSR confirms IPSR=0.
   - BFAR=0x8 valid.
   - Address decode: offset 8 within sensor_t = the cb member (id 0-3, flags 4-7, cb 8-11 on 32-bit).
2. Root cause + caller hunt.
   - s == NULL (R0=0). ldr r3,[r0,#8] = load of s->cb. Precise fault → PC is the culprit.
   - Reconcile VECTTBL: two hypotheses; steps to check (VTOR value, whether HFSR was cleared at boot, nested fault, whether the frame is genuine). If VECTTBL is genuine and fresh, check VTOR (0x00000008 = vector slot #2 = NMI when VTOR=0) — but then the stacked PC/disasm wouldn't line up so well; most likely stale/un-cleared HFSR or a corrupted capture. The action is the same.
   - Caller: LR 0x08001B21 → &~1 → 0x08001B20. addr2line. Walk the frame; scan stack below SP; find origin of pointer (table of sensors, init order, dynamic alloc failing, etc.). Add assert/MPU.
3. Escalation.
   - SHCSR.BUSFAULTENA=0 default → escalate. Also CFSR no-... Also VECTTBL only reports as HardFault. Also BFARVALID etc. Recommend enabling BusFault + MemManage handlers to get precise context, and the rule about write-1-to-clear and NMI/HardFault always enabled.
   - Note also: if the fault had occurred during exception entry stacking, it goes to Lockup, not HardFault.
4. F4 alias.
   - Boot alias read-only, so 0x00000008 returns NMI vector; no fault; you call NMI_Handler(initial_MSP); hang/watchdog/silent corruption. Also mention MPU trick to catch, mention 0x20000000 SRAM alias writes, mention that on F0/F4 flash alias may be System memory (bootloader) depending on BOOT pins — so the value at 0x8 depends on boot config: could be a system bootloader vector, or 0xFFFFFFFF on some. Keep concise.

Also add practical hardening list.

Keep formatting reasonable: headers, tables, code snippets. Length: moderate-long but not bloated. Let's write.

One more: R0=0 means s=NULL. Also note that compiler loaded cb before id — consistent with `s->cb(s->id)`.

Also xPSR bit 29 = C flag: 0x20000000. And T bit set. IPSR = 0 → thread/handler mode 0. So the fault occurred in normal application code (or in the main stack context).

Wait: if IPSR=0 in the stacked frame, the fault happened in thread mode. Fine.

I'll also mention CFSR bit layout table to be explicit.

Also mention: BFAR is only valid for PRECISERR/IMPRECISERR; here BFARVALID=1.

For finding the caller in more depth: since LR is stacked (the caller's return address), the frame at SP..SP+0x1C is the interrupted context. The caller's own R0-R3, LR, and locals live above the stacked frame (higher addresses). If the caller set up a frame (PUSH {r4-r7, lr}) you can walk; otherwise use the .elf debug info: addr2line 0x08001B20 gives file:line of the call site, then read the source to see how the sensor pointer is obtained.

Also mention checking whether sensor_poll was called with a pointer from a fixed-size array with a count mismatch (classic off-by-one → reads NULL or garbage), or from a doubly-linked list where next==NULL.

Good. Write it.
</thinking>

## 0. Verdict up front

`s == NULL`. The faulting instruction is the load of `s->cb` (offset 8) through a null pointer, on an address the bus matrix has no slave for. Everything else in the capture is corroboration. There is one oddity in `HFSR` that you should chase (§2.3).

---

## 1. Bit-by-bit decode

### HFSR = 0x40000000 (0xE000ED2C)

| Bit | Field | Value | Meaning |
|---|---|---|---|
| 30 | **VECTTBL** | 1 | Bus error on a **vector-table read** during exception processing (vector fetch / stacking). |
| 31 | FORCED | 0 | Not set → this is *not* an escalated fault being reported "for forced reasons" only… (see §3: escalation sets the CFSR bit, and FORCED is set when a fault escalates *into* HardFault from a *disabled* fault — see the caveat below) |
| 8:0 | DEBUGEVT | 0 | No debug/EDBGRQ event involved |
| 11 | NOCB | 0 | Non-CB (normal) access, not an exclusive/uncached-path artifact |

**Important gotcha:** people reflexively read `0x40000000` as "FORCED". FORCED is bit **31** (`0x80000000`). `0x40000000` is **VECTTBL**, and that is *not* what you'd expect from a plain NULL dereference. Hold that thought for §2.3.

### CFSR = 0x00008200 (0xE000ED28) — split into its three sub-registers

| Sub-field | Bits | Value | Decoded |
|---|---|---|---|
| MMFSR | 7:0 | `0x00` | No MemManage fault at all (IACCV/DACCV/UNPRIV/MMARVALID clear) |
| **BFSR** | 15:8 | `0x82` | **bit 9 PRECISERR = 1**, **bit 15 BFARVALID = 1**; IBUSERR/IMPRECISERR/UNSTKERR/STKERR/BFARVALID-others = 0 |
| UFSR | 31:16 | `0x00` | No usage fault: no UNDEFINSTR, no INVSTATE, no INVPC, no NOCP, no UNALIGNED, no DIVBYZERO, no STKOF |

So exactly two CFSR bits are set: **PRECISERR** and **BFARVALID**.

- `PRECISERR` = the bus error is synchronous and attributable to a single instruction — no write-buffer/asynchronous ambiguity. **Therefore `PC` is authoritative**: `0x08001A3C` really is the offending instruction. (Contrast IMPRECISERR, where PC points to "somewhere after" the culprit and BFAR is a lie.)
- `BFARVALID` = `BFAR` may be trusted: **`0x00000008`**.

### Address decode

```
sensor_t layout (32-bit, 4-byte alignment, no padding needed):
  offset 0 : uint32_t id      -> 0x0
  offset 4 : uint32_t flags   -> 0x4
  offset 8 : void (*cb)(u32)  -> 0x8   <== BFAR
```

`0x00000008` is *exactly* `offsetof(sensor_t, cb)` with a null base. That is not a coincidence you can explain any other way.

### Stacked frame

| Field | Value | Note |
|---|---|---|
| R0 | `0x00000000` | the `sensor_t *s` argument — **NULL** |
| PC | `0x08001A3C` | `ldr r3, [r0, #8]` — loads `s->cb` before loading `s->id` and branching, exactly what `s->cb(s->id)` compiles to |
| LR | `0x08001B21` | Thumb bit set → real return address **`0x08001B20`** = the instruction after the `BL sensor_poll` |
| xPSR | `0x21000000` | IPSR = 0 → **thread mode** (not nested in a handler); bit 24 T = 1 (Thumb); bit 29 = C flag. IPSR=0 matters: the fault happened in ordinary application code, so the frame is a genuine interrupted context. |

Also: `0x00000000–0x00FFFFFF` has no slave on this part → the interconnect returns DECERR → precise bus error. Consistent.

---

## 2. Root cause and how to find the caller

### 2.1 The mechanism

`sensor_poll(NULL)` → `ldr r3, [r0, #8]` → DECERR → precise BusFault → (escalated, §3) → HardFault.

The classic upstream reasons `s` is NULL:

- a `sensor_t *` came out of a lookup/registry (`sensor_find(id)` returning NULL) and was passed without a check;
- array/index overrun or a `count` that doesn't match the initialized entries, so the loop read a zeroed slot;
- initialization-order bug: `sensor_poll()` runs from a timer/`init` path before the table is populated (struct in `.bss` → all-zero → `cb == NULL` too, but here the *pointer itself* is zero);
- failed `malloc`/`calloc` return not checked;
- doubly-linked list `next == NULL` walked one node too far.

### 2.2 Finding the caller (the actual procedure)

1. **Strip the Thumb bit:** `LR & ~1 = 0x08001B20`. Never disassemble `0x08001B21` — on Thumb you'll get garbage.
2. **Symbolize both addresses** from the *exact* build's ELF (check the map file / build ID, not a stale ELF):
   ```
   arm-none-eabi-addr2line -e fw.elf -f -i 0x08001A3C 0x08001B20
   ```
   `0x08001A3C` should land inside `sensor_poll`; `0x08001B20` gives the call site (file:line) in the caller. If `sensor_poll` got inlined you'd have no LR for it — the fact that there *is* a coherent LR means it's a real call here.
3. **Read the caller's source** at that line and work backwards to where the pointer is produced. That's where the NULL originates.
4. **Walk the stack for the rest of the context.** The stacked frame is at `SP..SP+0x1C`; the *caller's* registers and locals live at **higher** addresses. Dump `0x2000xxxx` around `SP+0x20 … SP+0x200` looking for (a) another `0x00000000` in an argument slot, (b) a plausible `sensor_t *`, (c) a saved `{r4-r7, lr}` frame you can keep unwinding. If you build with `-fno-omit-frame-pointer` (or `-funwind-tables` + `.ARM.exidx`), unwinding becomes mechanical.
5. **Confirm the diagnosis** cheaply: add `if (s == NULL) { trap; }` at the top of `sensor_poll`, or set a hardware watchpoint (`DBG` DWT comparator) on the address that produced the NULL pointer variable, and reproduce.

### 2.3 The one thing that doesn't fit: VECTTBL

`VECTTBL` says the bus error was seen on a **vector-table read**, not on a data load. Combined with `BFAR = 0x00000008` there are two candidate stories:

- **Story A (most likely):** `HFSR` is **sticky and write-1-to-clear** (FORCED excepted). If your startup/`HardFault` path never does `SCB->SHCSR = 0; SCB->CFSR = 0xFFFFFFFF; SCB->HFSR = 0xFFFFFFFF;`, a stale `VECTTBL` from an earlier event survives and pollutes the dump. Or the dump itself was assembled by hand/`memcpy` and a word got mangled.
- **Story B (genuine):** VTOR points at unmapped memory (`0x00000000` on *this* part — see §4), and an exception entry tried to fetch a vector. Note `0x00000008` is vector slot **#2 = NMI**, so `VTOR == 0` + NMI entry would give *exactly* `PRECISERR | BFARVALID, BFAR = 0x8` too.

Disambiguate:
- print `SCB->VTOR` in your fault handler; on this device it must be `0x08000000` (or a valid RAM address after relocation). If it's `0x0`, Story B is live and you have a *second* bug.
- Check whether your fault handler is itself re-entering / ending in `b .` (LOCKUP) — a nested fault during escalation looks confusing in a dump.
- The stacked PC/disassembly/source all lining up on the NULL deref is far too coherent to be an artifact, so fix that regardless. If VECTTBL turns out to be real, treat it as a separate (and probably more catastrophic) fault.

Practical habit: in your HardFault handler, **copy** `CFSR/HFSR/BFAR/MMFAR` into globals *before* clearing them, and also stash `SP` (the frame pointer) so you can post-process later.

---

## 3. Why HardFault and not BusFault

Three independent mechanisms can put this in HardFault; check which applies:

1. **BusFault is not enabled.** At reset `SCB->SHCSR == 0`: `MEMFAULTENA`, `BUSFAULTENA`, `USGFAULTENA` are all 0. NMI, HardFault and (optionally) SVCall/PendSV/SysTick are the only always-reachable ones. **Any** bus fault with `BUSFAULTENA == 0` escalates to HardFault, and the CFSR bits are still recorded — which is exactly the pattern you see (`BFSR` fully populated, yet you're in HardFault). This is the default for most bare-metal CubeMX projects that don't call `__enable_fault_irq(BusFault)`.
2. **VECTTBL is HardFault-only.** By definition, a bus error on a vector-table read can only be reported as HardFault — there's no "vector-fetch BusFault" to deliver. If the VECTTBL bit is genuine, escalation is unavoidable regardless of SHCSR.
3. **Escalation while already handling the same/related exception.** A fault occurring during exception *entry/exit stacking* of a fault whose handler is already active goes to **Lockup**, not HardFault. Not the case here (IPSR = 0), but it's the reason you'll sometimes see a dead chip with no dump at all.

Recommended configuration for exactly this class of bug:

```c
SCB->SHCSR |= SCB_SHCSR_MEMFAULTENA | SCB_SHCSR_BUSFAULTENA;  // get precise, local faults
// plus, ideally, MPU region at 0x00000000 with no access (see §4)
```
Then you get a `BusFault` handler with `BFARVALID` + `PRECISERR`, a proper stacked frame, and the fault doesn't destroy your HardFault path. Clear the status registers (write 1 to clear, `CFSR = 0xFFFFFFFF` / `HFSR = 0xFFFFFFFF`) after saving.

---

## 4. Same bug on an STM32F4 where 0x00000000 is aliased

**No, it would not fault — and that's much worse.**

On STM32F4, `0x00000000` is the **ICode/boot-memory alias**: it mirrors Flash (or System memory, or SRAM1) depending on `BOOT0/BOOT1` pins at reset. The ICode/DCode buses both reach it; there's no slave-less hole. So:

- `ldr r3, [r0, #8]` with `r0 = 0` **succeeds** and reads the flash word at offset 8 = the **NMI vector** (e.g. `0x0800_1235`, odd because of the Thumb bit).
- The compiler then loads `s->id` from `[r0]` = the word at offset 0 = the **initial MSP value** from the vector table (e.g. `0x2002_0000`).
- `blx r3` → you now **call `NMI_Handler` with `R0 = 0x20020000`**, i.e. you've silently jumped into a completely unrelated entry point.

Observable symptoms, in ascending order of nastiness:

1. CubeMX's `void NMI_Handler(void) { while(1) {} }` → the system **hangs** and the IWDG resets you. No HardFault, no CFSR, no BFAR, no dump. You spend a day on "random resets".
2. If the vector at offset 8 happens to be a real handler that touches its argument or assumes thread context, you corrupt state and fault *later, somewhere unrelated*.
3. If boot pins select **System memory** (the ROM bootloader) or **SRAM**, offset 8 contains something entirely different — possibly `0x00000000`, in which case you branch to address 0 → odd/invalid → UsageFault (INVPC/INVSTATE) or Lockup. Nondeterministic across boot modes and across blank vs. programmed parts.
4. Any *write* through the null pointer (`s->flags = x`, `s->id = y`) is silently discarded on the flash alias — data loss with zero diagnostics. (Writes to the SRAM alias at `0x20000000` do land in SRAM; writes to the flash alias are ignored.)

**The fix that makes F4 behave like the non-aliased part:** configure the MPU to make NULL a faulting address, so aliasing can't save you:

```c
// Region 0: 0x00000000, size 256 bytes (min 32), no access -> precise BusFault on any NULL deref
MPU->RNR = 0;
MPU->RBAR = 0x00000000;
MPU->RASR = (0 << 0)          // ENABLE
          | (7 << 1)          // PXN: no execute
          | (0 << 2)          // AP = no access
          | (7 << 5)          // size = 256 B
          | (1 << 16);        // valid, shareable
MPU->CTRL |= MPU_CTRL_ENABLE_Msk;   // + enable HardFault/MemManage handlers to catch it
```
(On Cortex-M4 the smallest region is 32 bytes and you need at least one region covering the NULL guard page; F7/H7 allow smaller regions.) With this, the identical `sensor_poll(NULL)` becomes a *precise* MemManage/BusFault with `BFAR = 0x8` and the offending instruction — i.e. you get the diagnosability of the non-aliased part on a device that has the alias.

**Belt and braces:** `-Wall -Wextra` plus `-Wnull-dereference` (GCC) catches many of these at build time; static analysis (Coverity/Cppcheck/Polyspace) catches the lookup-returns-NULL path; and `assert(s != NULL)` in the public entry point costs one compare and turns a memory-corruption class of bug into a deterministic, reportable one.