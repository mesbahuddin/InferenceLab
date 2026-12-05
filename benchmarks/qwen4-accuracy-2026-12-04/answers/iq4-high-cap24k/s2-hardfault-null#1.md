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
- HFSR bit 30 VECTTBL = 1: a bus error occurred on an exception vector fetch (or, in some implementations, indicates the hard fault was taken because of a fault during exception entry/exit). Actually the ARM ARM says: "VECTTBL, bit [30]: Vector table read hard fault. Indicates the entry-level exception ... occurred because of a bus fault on an exception vector table read." Also note: it's set when an exception return's stack unstacking? Let me recall exact text:

ARMv7-M ARM, HFSR:
- Bit[30] VECTTBL: "Vector table read hard fault. Indicates the exception entry or exception return sequence resulted in a bus fault on the vector table read. ... This bit is set to 1 when a bus fault occurs on a vector table read during exception entry/exit. ... The HardFault is taken even if..." Hmm.

Actually I recall: "VECTTBL: set to 1 when the processor attempted to load an exception vector from a location that returned a bus error. This can only happen if VTOR points to invalid memory, or if the vector table location is not accessible." And importantly, when VECTTBL causes a hard fault, the stacked frame is the pre-exception context? Hmm, actually the details: if the vector fetch faults during exception entry, the HardFault is taken; if that also fails (nested), lockup.

But here's the thing: with CFSR showing PRECISERR with BFARVALID and the faulting instruction being the NULL deref, the more coherent story is:

The fault is a precise bus fault from the NULL-pointer ldr. Then, because... hmm, why HardFault with HFSR.VECTTBL set and FORCED clear? That combination is architecturally inconsistent-ish. Actually wait: There's a known case! If a BusFault is taken as a precise bus fault (enabled) but then... no.

Alternatively, consider: BusFault enabled → BUSFAULT handler entered → but wait, the stacked registers show PC = 0x08001A3C which is the faulting instruction (the ldr). In a BusFault with PRECISERR, the stacked PC is the faulting instruction itself. In a HardFault escalated from a fault with BFARVALID, the stacked PC would also be the faulting instruction for precise faults. OK.

Hmm, but the question says "Why did this escalate to HardFault instead of BusFault?" — implying BusFault wasn't enabled (SHCSR.BUSFAULTENA = 0, default). But then HFSR.FORCED should be set (bit 1), not VECTTBL.

So there is a deliberate inconsistency, OR the intended interpretation: This is a trick/teaching point: the HFSR value given (0x40000000) is VECTTBL, which is NOT set by a forced escalation; so either the capture is inconsistent, or... Hmm.

Hmm, maybe I should handle this thoughtfully: decode both, note that the given HFSR bit 30 is VECTTBL, and that the expected bit for escalation is bit 1 (FORCED). Point out the discrepancy: a NULL deref escalated to HardFault would set HFSR.FORCED = 0x00000002. The presence of VECTTBL alone is inconsistent with a data-bus fault on `ldr r3,[r0,#8]` unless the vector table is at 0x00000000 and... 

Wait wait. Actually, hold on. There IS a scenario where these are consistent-ish: If VTOR = 0x00000000 and there's no memory there, then at reset... no, at reset VTOR=0 and on many devices the alias at 0 exists. Here the problem states no memory at 0x00000000. So the vector table would be garbage/inaccessible and exception entry would fail. But the primary fault here is the NULL deref.

Hmm, alternatively — maybe the intended answer is that the HardFault escalation happened, and then the HardFault handler itself... no.

Another thought: perhaps the question is testing whether the candidate notices that HFSR bit 30 = VECTTBL is set, meaning the hard fault occurred during exception entry due to a bad vector fetch — and BFAR = 0x8 would then be the vector fetch address (second entry of vector table = Reset vector at offset 0x8? no, offset 0x0 = initial SP, 0x4 = Reset, 0x8 = NMI). So BFAR = 0x8 = NMI vector fetch. Hmm, but then PC = 0x08001A3C with the ldr instruction wouldn't make sense... unless PC is the faulting instruction inside a handler.

Hmm, let's think: could the story be: NMI/exception occurs, vector fetch at 0x8 fails → VECTTBL hard fault, BFAR = 0x8? But then CFSR would show PRECISERR with BFAR = 0x8 too? Actually for a vector fetch bus error, BFAR may or may not be valid. And PC would be the address... hmm, for VECTTBL, the stacked PC is... The ARM says when a fault occurs on exception entry vector fetch, the HardFault is taken and the stacked context is that of the instruction that was executing before the exception? I'm not 100% sure.

Given the ambiguity, the best answer: decode rigorously, explain what each bit means, note the apparent inconsistency and how to resolve it (check SHCSR, VTOR, whether the fault was actually escalated; the definitive evidence for the NULL deref is CFSR.BFARVALID + BFAR matching R0+8 and the disassembly). And answer the questions:

1. Decode bits:
   - HFSR 0x40000000: bit 30 VECTTBL. Note: FORCED (bit 1) is clear. Explain what VECTTBL means and flag the inconsistency: an escalated data bus fault should show HFSR bit 1 (FORCED) = 0x2, not 0x40000000. So either (a) the register dump has an error/typo (0x40000000 vs 0x00000002), or (b) there's an additional vector-table problem (VTOR pointing at unmapped 0x00000000), or (c) the fault was taken during exception entry. Good to mention: also check that HFSR bits 25-29 reserved. Also mention DEBUGEVT bit 31 (v8-M) clear.
   - CFSR 0x00008200: UFSR = 0x0000 (no usage faults), BFSR = 0x82 → PRECISERR (bit 9) + BFARVALID (bit 15); MMFSR = 0x00 (no MemManage). Explain precise means the faulting instruction is the one in the stacked PC and BFAR is exact; contrast with imprecise (async, e.g., write buffer) where stacked PC is off by a few instructions.

2. Root cause: sensor_t *s == NULL (or an all-zero struct / uninitialized pointer / object erased), so s->cb is read from address 0x00000008 → decode error / no slave at that address → precise bus fault. How to find the caller: stacked LR = 0x08001B21. Cortex-M LR in an exception frame has bit0 = 1 (EXC_RETURN, 0xFFFFFFFD-ish) — but here the stacked LR = 0x08001B21, which means it's NOT an EXC_RETURN, meaning the frame we have is a "basic frame" whose LR is the link register value at the time of the fault, i.e., the return address of the caller's caller? Hmm. Careful.

Actually: When an exception is taken, the processor stacks R0-R3, R12, LR, PC, xPSR, where the stacked LR is the value of LR at the time of the fault (which, if the caller used BL and hasn't pushed it, is the return address into the caller), and the stacked PC is the faulting instruction. If the function had pushed LR (PUSH {r4,lr}) or used a frame, LR would be an EXC_RETURN? No—EXC_RETURN in LR only happens... hmm, LR is used by the exception mechanism? Actually the stacked LR is whatever value LR held at the time of the exception. In normal code, inside sensor_poll after `bl sensor_poll`, LR = return address into caller (0x08001B20 + thumb bit = 0x08001B21). So stacked LR = 0x08001B21 → return address in caller, thumb bit set → caller code at 0x08001B20. So the caller is at 0x08001B20 (clear bit 0 to get an instruction address for disassembly). Then to go further up the stack: check if the frame is a basic frame (no active FPU context) → stack the exception frame from the MSP/PSP per SP in the exception stack frame; then scan for saved registers/stack frames, or walk with a debugger, or use the "unstack" of frames if the callee used PUSH. Also, note that because sensor_poll's LR = 0x08001B21 was live (not yet saved as EXC_RETURN), you can identify the caller by disassembling around 0x08001B20 and finding the BL to sensor_poll; check the .map file / addr2line with 0x08001B20 (or 0x08001B21 with the thumb bit stripped) to map to source line.

Also note the xPSR = 0x21000000: IPSR = 0x00 → Thread mode (not in an exception/handler); EPSR bits: T bit (bit 24) = 1 → Thumb state (0x01000000). 0x21000000 = bits 29 (0x10000000)? Let's compute: 0x21000000 = 0010 0001 ... bits: bit 29 = 0x20000000, bit 24 = 0x01000000. So bit 29 = Q? no. xPSR: bits [8:0] IPSR, bit 24 T, bit 25 IT[1]? Actually bits 25-26 IT[7:6]? Let's recall xPSR: bits [31:24]: N(31), Z(30), C(29), V(28), Q(27); bits [24]: T? Hmm no. Let's get this right: APSR = N (31), Z (30), C (29), V (28), Q (27), reserved bits [26:10]? and EPSR: bits [27:24]... hmm overlapping.

xPSR layout (32-bit):
- Bits [31:24]: APSR flags: N=31, Z=30, C=29, V=28, Q=27, then bits [26:24]: J? Actually bits 26:24 are part of EPSR? Let me recall the ARM ARM: xPSR: bits[31:24] = N,Z,C,V,Q + bits 26:24 = 0? Hmm.

Actually: APSR: bit 31 N, 30 Z, 29 C, 28 V, 27 Q, bits 26:10 GE[3:0]? no, GE bits are [19:16] in APSR (Saturation flags GE[3:0] bits 19:16), bits [15:10] reserved, bits [9:0] = ISR names? Hmm.

Precise xPSR:
- [31] N, [30] Z, [29] C, [28] V, [27] Q (APSR)
- [26:25] reserved / J-ES? 
- [24] T (Thumb bit)
- [20:16]? no...
- [15:0] = IPSR (exception number) — actually IPSR is bits [8:0]? Hmm, but the stacking frame's xPSR has IPSR in bits [8:0] plus bits [24:10]?

The standard: xPSR bits [8:0] = IPSR, bit [24] = T, bits [26:25] = IT[1:0]? , bits [15:10] = ... Let me just recall from CMSIS: 
```
#define IPSR = xPSR & 0x1FF
#define EPSR = xPSR & 0x1FE00000 ... 
```
EPSR bits: IT[10:0]? The EPSR contains ICI.IAT, ICI.IT[7:6] (bits 27:26?), T bit (bit 24).

Commonly: xPSR = 0x01000000 means Thumb state only (T bit set, IPSR=0). Here 0x21000000 = T bit (bit 24) + bit 29. Bit 29 in APSR is C (carry flag). So the state is: Thread mode (IPSR = 0), Thumb state, and C flag set — carry is just a leftover from previous arithmetic. Also note GE bits [19:16] = 0. So no exception was in progress: the fault happened in thread mode from normal code, not inside an ISR. Good detail: IPSR = 0 confirms it was main/thread code, so this is application code, not an interrupt handler.

Hmm, but hold on: if the fault escalated to HardFault, the stacked xPSR is the pre-fault xPSR = 0x21000000 → IPSR=0, thread mode. Right.

3. Why HardFault instead of BusFault: Because BusFault exceptions are disabled by default (SCB->SHCSR.BUSFAULTENA = 0 after reset), and per ARMv7-M, when a fault is not enabled (or MemManage disabled for a MemManage fault), the fault is escalated to HardFault (HFSR.FORCED set). Also note MemManage would only catch this if the MPU were configured to make address 0 no-access (e.g., disabling the bootstrap region at 0x00000000) — with an MPU region marked "no access" for 0x00000000, you'd get a MemManage fault (DACCVIOL/IACCVIOL) rather than a bus fault. Also: the fault is precise, so BFAR/PC are trustworthy. And: HardFault is always enabled and has the highest priority among these (priority -1).

Also, note: Even if the BusFault were enabled, the escalation question also involves: precise bus errors from a decode error on an unmapped region → the bus matrix returns an error response → PRECISERR.

4. On STM32F4, flash is aliased at 0x00000000 (and ITCMR aliasing). Would the same bug fault? The NULL deref reads address 0x00000008. On STM32F4 with boot pins configuring flash memory aliasing at 0x00000000, address 0x00000008 is inside the flash alias → the read succeeds and returns whatever is in flash at offset 8 — which is the NMI vector? Wait: at 0x00000000 the flash contains the vector table (if the code is linked there) — but if the code is linked at 0x08000000, then the alias at 0x00000000 shows the same physical flash contents, i.e., the vector table: word 0 = initial MSP, word 1 = Reset handler, word 2 = NMI... So reading 0x00000008 returns the NMI vector value = an address in flash like 0x08000xxx (or garbage if flash offset 8 isn't a vector, but it is, since the vector table is at 0x08000000 offset 0 and the alias maps 0x00000000 → 0x08000000). So s->cb would load to 0x08000xxx (the NMI_Handler address, e.g. 0x0800023D), and then s->id reads from 0x00000000 = initial MSP value (e.g., 0x20008000). Then the code calls r3 with r0 = that value → jumps to NMI_Handler → infinite recursion / repeated NMI → likely stack overflow → HardFault (STKERR/UNSTKERR) or lockup. So: silent corruption instead of a clean fault — arguably worse: "it works by accident" then blows up mysteriously. Also, calling a handler with wrong arguments can corrupt registers/state; and if the vector word happened to be a non-executable value or the flash content at that offset is data (e.g., if the vector table isn't there), you'd get an INVPC or a different fault.

Also mention: even if it faults, it would fault differently — you'd get whatever the aliased content is; also, if boot from SRAM1/System memory, the alias differs; also, STM32F4's aliasing means address 0 reads flash but writes go to SRAM? Actually: The alias at 0x00000000 is a read-only-ish alias depending on boot config; writing to flash alias may behave differently. Also note ITCMR (STM32F0/F7/L4 etc.) for enabling aliasing/bit-band swap.

Also mention best practice: enable MemManage + MPU to trap NULL (disable region 0 / set no-access at 0x00000000 with size 1MB or at least first words), or use `__set_FAULTMASK`/configure SCB->SHCSR to enable BUSFAULT and MEMFAULT for debugging, enable BFARVALID capture, use `arm_known`? Also, use compiler/linker hardening: `-fno-sanitize=...`, static analysis, MISRA, assert(s != NULL), place a guard region.

Also part 2: "how do you find the caller" — details:
- Stacked PC = 0x08001A3C = faulting instruction; disassemble from the .elf: `arm-none-eabi-addr2line -e firmware.elf -f -i 0x08001A3D` (note: add 1 for thumb? For addr2line you generally pass the address with the thumb bit or without; convention: PC value from stack has bit0 set; for addr2line use PC & ~1 or the raw value; gdb handles it). Use `objdump -d --start-address=...`.
- Stacked LR = 0x08001B21 → since bit0 = 1 (thumb) and it's not in the 0xFFFF_FFF0..0xFFFF_FFFF EXC_RETURN range, it's a real return address → caller's code is at 0x08001B20. Find the `BL`/`BLX` just before it. Then map with addr2line.
- Further up the chain: sensor_poll likely doesn't save LR, so the frame is "leaf-ish": to unwind, examine the exception stack (SP at fault time) for pushed registers by callers, or use CIEF/ARM EH / `.stack_usage`, or a stack scanner heuristic, or set a hardware watchpoint / data watchpoint on the pointer variable, or enable `-finstrument-functions`. Also: if the callee pushed r4-r7/lr, you can walk a chain of frames using the standard ARM "unwind" tables (`.ARM.exidx` + `.ARM.extab`) — that's the robust way (used by gdb backtrace).
- Also can use the DWT/PC sampler, or `SCB->SHCSR` config.

Also note: R0 = 0 is the faulting operand; R1/R2 etc. not stacked, so look at other regs via debugger; the pointer argument is R0 → NULL. Determine why NULL: caller passed NULL (uninitialized struct pointer), or a "sensor not found" return value unchecked, or the struct is in a region cleared, or a static const table entry with a missing callback, or double-free/use-after-free. Also possible: s is valid but the struct is at 0 — no, R0=0 means s == NULL.

Also mention: R0=0 also implies s->id read at [0x0] would have been the first fault... Actually the disassembly shows `ldr r3, [r0, #8]` first — the compiler loaded cb before id, so the first bad access is at 0x8. If it had loaded s->id first, BFAR would be 0x0.

Also worth noting: if MemManage/MPU not configured and bus error decoding is precise on this bus matrix → PRECISERR. If it were an imprecise bus error (buffered write), stacked PC would be unreliable.

Now also address the HFSR inconsistency more concretely, with possibilities:

(a) If HFSR really is 0x40000000 (VECTTBL only, FORCED clear), then architecturally the HardFault was NOT generated by escalating this BusFault; instead the vector fetch failed. Two candidate stories:
  1. VTOR = 0x00000000 (no remap/alias on this part) → any exception entry (including HardFault? no, HardFault vector fetch) faults → VECTTBL hard fault... but we're already in HardFault, so a nested fault → Lockup. Hmm, but the state captured is a HardFault with a stacked frame, so the HardFault entry succeeded.
  2. The dump is a corrupted/typo'd capture; the real value should be HFSR = 0x00000002 (FORCED).

I think the best approach: state both, note which is consistent, and recommend checking SHCSR and VTOR to disambiguate. Also note: if BUSFAULTENA=1 in SHCSR, CFSR PRECISERR would have vectored to BusFault, not HardFault — so SHCSR should read 0x00000000 (or at least BUSFAULTENA/MEMFAULTENA clear), which is itself evidence of the escalation path; and HFSR.FORCED should be set.

Hmm, one more consideration: There is a real scenario where VECTTBL + a data bus fault coexist: The NULL deref happens; HardFault is entered (FORCED). Inside HardFault handler (or a debugger), something... no. Or: the HardFault handler is at an address that... no.

Another real scenario: An imprecise bus error from an earlier write... no, we have PRECISERR.

Another: The code is executing from flash at 0x08001A3C; but wait — could the faulting access be an *instruction* fetch? No, `ldr r3,[r0,#8]` is a data load.

Alternatively: VECTTBL is also set when an exception *return* (stack unstacking / vector fetch) hits a bus fault? Actually VECTTBL covers "vector table read" for both exception entry and the "return" address? I believe VECTTBL is set for exception entry and exit vector fetches. Hmm.

OK. I'll present a clean, expert answer with:
1. Bit-by-bit decode tables.
2. Root cause + caller recovery recipe (with concrete commands).
3. Escalation explanation (SHCSR default, priority, MemManage alternative, why PRECISERR).
4. STM32F4 aliasing behavior — no fault, silent mis-execution, calling NMI handler, etc.

Also mention debugging hardening: enable MPU with no-access region at 0, enable MemManage+BusFault handlers, use `-Wall`, `__STATIC_ASSERT`, null checks, static analysis (MISRA C:2012 Rule 1.3 / 9.1), `assert`, unit tests, DWT comparator on the pointer, watchpoint on the struct.

Let me also double-check the exact meaning of some CFSR bits for the answer:
- BFARVALID (CFSR bit 15): "Indicates BFAR holds the exact fault address."
- PRECISERR (bit 9): "Indicates a precise data bus error: the access that caused the fault is identified by the stacked PC (an exact address); BFAR is valid." Note: On a precise error, the stacked PC points to the instruction that caused the fault.
- IMPRECISERR (bit 10): imprecise, can't be relied upon, no BFAR.
- STKERR (bit 12) / UNSTKERR (bit 11): error on stacking/unstacking during exception entry/exit.
- LSPERR (bit 13): floating-point lazy state preservation error.
- IBUSERR (bit 8): instruction bus error (instruction prefetch/ fetch aborted).
- MMFSR bits: IACCVIOL (0) instruction access violated MPU permission (or exec of non-executable region... actually "no MPU region matched for an instruction fetch in a region requiring one"), DACCVIOL (1) data access violation, MMARVALID (7).
- UFSR bits: UNDEFINSTR (16), INVSTATE (17), INVPC (18), NOCP (19), STKOF? no — UNALIGNED (24), DIV_0_TRP (25), Bit 26-27? BHFTIE? For ARMv8-M: unstacked? Also "BFI" hmm. Also NOCB (bit 19). And "UNPOP"? Not needed.
- HFSR: VECTTBL (30), FORCED (1), DEBUGEVT (31, Armv8-M only), and "DFSD"? no. Also HFSR bit 24..? Reserved.

Wait, HFSR also has bits for "VLDT"? no. Let me be careful: ARMv8-M.HFSR: bits [31] DEBUGEVT, [30] VECTTBL, [25:8]?? Hmm, in Armv8-M, HFSR bit [24]? There's "HFSR.LSPERR"? no. I'll just say bits 29:2 reserved, bit 1 FORCED, bit 30 VECTTBL, bit 31 DEBUGEVT (Armv8-M).

Note: In Armv8-M, FORCED is bit 1 as well. Good.

Also mention: for a Cortex-M4 with FPU, if the fault had been during FP context save, LSPERR would be set and an extended stack frame used.

Also part 3 detail: "Why did this escalate to HardFault instead of BusFault?" Three reasons possible:
1. SCB->SHCSR.BUSFAULTENA = 0 (reset default) → any bus fault, including precise, is forced to HardFault (HFSR.FORCED).
2. Priority: BusFault priority is configurable but HardFault is fixed at -1... Actually escalation isn't priority-based per se; it's enable-based. But there's a nuance: if a fault is enabled and has a priority... hmm, actually the ARM ARM says: "If a fault is enabled, the fault is taken as its own exception. Otherwise, escalated to HardFault." Also, if a MemManage fault occurs while the MPU is... And "if the fault occurs during exception entry with priority masking"? Not relevant. Also there's the case where a configurable fault's exception is disabled → forced hard fault. Also, if the BusFault handler itself takes a fault → lockup.
3. Also mention that even if BUSFAULTENA were 1, you'd want to distinguish: MemManage disabled means permission violations escalate too.

And: the escalation is why BFAR is still valid (BFARVALID stays set even for a forced HardFault) — a key debugging fact.

Also mention: HardFault escalation is not the reason BFAR is populated; BFARVALID would be set regardless.

Part 4 details for STM32F4:
- Boot modes: main flash & OTP at 0x08000000; its alias at 0x00000000 when BOOT0=0 (EXTRAM? no). STM32F4 memory map: 0x00000000 area can alias: ITCM RAM (0x00000000, 128KB... actually ITCM at 0x0000_0000 size 128K? F407 ITCM is 16KB at 0x0100_0000 and mirrored at 0x0000_0000), SRAM1 at 0x1000_0000 mirrored at 0x2000_0000; system memory at 0x1FFF_0000 mirrored at 0x0000_0000? Let me recall STM32F405/407 memory map:
  - 0x0000 0000 – 0x0007 FFFF: alias of ITCM? Hmm. The F4 reference manual (RM0090) Table 3 "Memory map": 
    - 0x0000_0000–0x0007_FFFF: Reserved? Actually it says: "Code area" 0x0800_0000–0x081F_FFFF: Internal Flash memory; "System memory" 0x1FFF_0000–0x1FFF_EFFF (bootloader) aliased to 0x0000_0000? and "Option bytes"...
  - ITCM RAM: 0x0100_0000–0x0101_FFFF (128KB), and its "CPU address" alias at 0x0000_0000–0x0001_FFFF.
  - The main flash aliasing at 0x0000_0000 depends on BOOT0/BOOT1: if BOOT0=0, "Main Flash memory (0x0800_0000) is mapped at 0x0000_0000 (aliasing)". Yes: RM0090 Figure 4 "Memory bus architecture" shows main flash aliased at S0 bus 0x0000_0000 when BOOT pins = 00. And System memory aliased at 0x0000_0000 when BOOT0=1? Actually system memory is aliased at 0x1FFF0000 region; when BOOT0=1 the boot memory is selected at 0x0000_0000.
  
So the premise "flash is aliased at 0x00000000" on STM32F4 (BOOT0=0, boot from flash) — reading 0x00000008 returns flash word at 0x08000008 = NMI_Handler vector (assuming the vector table is at 0x08000000 offset 0). Wait: is the vector table at offset 0 of the flash? Yes typically 0x08000000 holds the vector table (initial SP, Reset, NMI, ...). So 0x00000008 = NMI handler address (thumb, e.g. 0x08000ABC). So:
- `s->cb` (r3) = 0x08000ABC-ish = address of NMI_Handler in flash.
- `s->id` (r0 for the call) = word at 0x00000000 = initial MSP value (e.g., 0x2002_0000) — a garbage "id".
- Then `bx r3` (via blx r3) → branches to NMI_Handler with a bogus r0. NMI_Handler in a typical startup is `b .` (infinite loop) or calls a user handler. If it's `b .` → hang (watchdog eventually resets). If a user NMI handler runs, it may read/clear flags, then `bx lr` where lr = return address inside sensor_poll → returns fine, and sensor_poll returns a bogus result; the caller thinks the callback ran.
- Net: no fault at the load; you get silent data corruption / misbehavior; possibly a later fault (e.g., if the "callback" writes through registers, or if a real NMI fires and re-enters, or if the handler modifies shared state). And notably it's non-deterministic across board/boot config → "works on my dev board, dies in the field" classic.
- Caveats: writing to the flash alias may not behave like writing flash (writes to 0x00000000 region may be directed differently / error); if BOOT0=1 (system memory boot) the alias shows the ROM bootloader; if booting from RAM/SRAM, the alias shows SRAM1 or ITCM. Also, on some STM32 families (F0/F7/L4/G0/H7) you need to set ITCMR/CFGSYSCFG bits to enable the flash alias at 0x00000000, and bit-band swap etc. On F4 there's no ITCMR for aliasing? STM32F7 has FLASHCRYPT?; L4 has SYSCFG_CFGR1 with... hmm, L4 has "SYSCFG mem mode" (MEM_MODE) bits for RAM/flash aliasing? STM32L4: SYSCFG_CFGR3 MEM_MODE, and there's "FLASH aliasing" hmm. STM32F0 has ITCMR? Actually STM32F0/L0 have `SYSCFG_CFGR1` with `RAM_MODE`? Hmm. Let me just say: on some families the alias is configurable (e.g., STM32F0/L4/G0 ITCMR/MEM_MODE, STM32F7/H7 ITCMR "FIM" bit / flash remap), on F4 it follows the boot pin configuration. Keep it a bit general but accurate-ish, hedging: "the presence of the alias depends on boot configuration / a remap register on some families".

Also mention: the MPU approach makes the NULL deref deterministic regardless of aliasing: configure an MPU region covering 0x00000000–0x01FFFFFF (or at least 0x00000000–0x0000FFFF) as no-access → DACCVIOL MemManage fault on the first NULL deref, on both the dev board (with alias) and target. Actually careful: MPU regions must be aligned/power-of-2 size; a 256MB region at 0 is allowed (2^28 = 0x10000000; 0x20000000 = 512MB, also power of two). Region base 0x00000000 size 0x20000000 covers 0–0x1FFFFFFF. Note: the MPU background region map default. Also note the ITCM/alias nuance: the MPU sees the CPU address, so it will catch accesses to 0x0 regardless of aliasing. Good point — that's a strong argument.

Another approach: enable MemManage/BusFault, add HardFault handler that dumps and loops, put a `__asm("bkpt #0")`? Also, use `-Wl,--no-undefined`, link-time checks, `assert(s)`, MISRA.

Also for #2: How to find the caller — also mention that if the compiler inlined sensor_poll, PC would be in the caller; here it's an out-of-line function so LR works. Also mention the thumb bit; and how to detect EXC_RETURN vs real LR: values 0xFFFF_FFF1..0xFFFF_FFFD (and 0xFFFF_FFE1 etc.) are EXC_RETURN. Since stacked LR = 0x08001B21 is a code address, this is the return address into the caller. If LR had been 0xFFFFFFxx, then sensor_poll was called from an exception context or LR had been reloaded — then you'd need frame unwinding via the stack.

Also: "how do you find the caller" — maybe they want: use the stacked LR (0x08001B21), subtract the thumb bit → 0x08001B20, then use addr2line/objdump/map file to find the caller's source line; and walk further up using the MSP/PSP exception stack + `.ARM.exidx`. Let me include concrete commands:

```
arm-none-eabi-addr2line -afipe firmware.elf 0x08001A3C 0x08001B20
arm-none-eabi-objdump -d firmware.elf --start-address=0x08001B00 --stop-address=0x08001B30
```
Note about addr2line and thumb bit: passing 0x08001B21 usually works with addr2line (it masks the LSB)? GNU addr2line does handle thumb bit in some cases; safest is to strip it. Mention both.

Also, the "who passed NULL" question: search for `sensor_poll(` call sites; look for `sensor_find()`/`sensor_get()` returning NULL unchecked; check for a struct that was memset/never initialized; check for a vtable/callback field never set; check for a static object in .bss being used before init (init order), or a pointer to a struct that lives on a task stack that has gone away.

Let me also compute xPSR fully: 0x21000000 → IPSR = 0x000 (thread mode, no active ISR); bit 24 T = 1 (Thumb); bit 29 C = 1 (carry set — irrelevant, leftover); Q (bit 27) = 0; GE[19:16] = 0. So this happened in plain thread-mode application code. Also note: this means the fault did not occur inside an ISR, so the escalation wasn't caused by a fault-during-handler situation. Also: since IPSR = 0, the stacked SP is MSP (thread mode uses MSP unless an RTOS set PSP; can't tell from xPSR alone — need to check the EXC_RETURN / SCB->ICSR? Actually the stack pointer used is determined by the current mode/SPSEL which we can infer from the debugger). Note: we can determine which stack by checking the LR EXC_RETURN of the active frame... For the captured frame, the SP is in the hardware's stacked context; the debugger shows MSP/PSP. Mention it briefly.

One more: HFSR bit 30 VECTTBL — if the HardFault entry itself failed you'd get Lockup. Since we have a captured frame, entry succeeded.

Let me now also consider: should I claim the dump is internally inconsistent, or should I try to make VECTTBL fit? Let me think about whether there's a legitimate mechanism where a NULL-pointer data load leads to HFSR = VECTTBL with FORCED clear... 

Consider: BusFault enabled (BUSFAULTENA=1) with PRECISERR → BusFault taken. Then inside BusFault handler, maybe the handler is fine. But then HFSR would be 0 and CFSR would show PRECISERR — and we wouldn't be in HardFault. Not our case.

Consider: The NULL deref happened, BusFault disabled → HardFault. HFSR should have FORCED set. The ARM ARM states for HFSR.FORCED: "Forced hard fault. Indicates that a fault has been forced to a hard fault from a programmable priority fault, because either the [corresponding] fault was not enabled ... or ... The FORCED bit is set when a MemManage, Bus, or Usage fault is escalated." So HFSR = 0x00000002 expected.

So yes: 0x40000000 is not what you'd expect. I'll flag it and give the two or three plausible explanations, plus how to disambiguate (read SHCSR, VTOR, CFSR again, check if the dump routine itself is reliable, check whether the HardFault handler read HFSR after it had been modified, etc.). Also: VECTTBL alone with BFAR=0x8 would suggest the vector table fetch of the NMI/3rd entry from VTOR=0 failed — which would be a *second, independent* bug: VTOR left at 0x00000000 on a part with no memory there, meaning any interrupt would fail to vector. That's actually a great "two bugs" observation: if VTOR = 0 and there's nothing at 0x00000000, then the very first interrupt (SysTick!) would VECTTBL. And SysTick fires ~1ms in. Hmm! That's a coherent story: SysTick pending → vector fetch from 0x00000008? Wait, SysTick exception number 15 → vector at VTOR + 15*4 = 0x3C, not 0x8. BFAR=0x8 → exception #2 = NMI. Hmm, NMI at 0x8. So a vector fetch for NMI from VTOR=0 → BFAR=0x8, VECTTBL set, HardFault. But then the stacked PC would be the interrupted code, and CFSR would show PRECISERR? Hmm, for a vector fetch fault, the fault is recorded... The ARM says for VECTTBL, the fault may also set the corresponding CFSR bits? I think VECTTBL is set and BFAR may hold the faulting vector address, and the bus fault bits may or may not be set. Actually I recall the ARM: "VECTTBL: ... In addition, the BusFault status register may be updated (IBUSERR/PRECISERR)". Hmm, not sure.

But the stacked PC = 0x08001A3C, which disassembles to `ldr r3,[r0,#8]` — that's real application code, not a vector table. And R0=0, and the faulting instruction matches BFAR=0x8 exactly. The coincidence that 0x8 = NMI vector offset is suspicious but the instruction-level match is decisive: the faulting instruction is `ldr r3,[r0,#8]` with R0=0 → address 0x8. That's a data access, not an instruction fetch. So the primary event is the NULL deref. VECTTBL is the odd bit out.

So my answer will: 
- Decode all set bits honestly.
- Note the anomaly and give the resolution paths. I should be direct that HFSR=0x40000000 (VECTTBL, no FORCED) doesn't match the rest of the evidence, and that the expected value for an escalated precise bus fault is HFSR=0x00000002. Then say what to check.

Actually, hmm, maybe the question intends bit 30 to be interpreted by the candidate as "FORCED"? Some sources: HFSR bits: DEBUG_V (31), VECTTBL (30), FORCED (1). I'm confident. But there's a real chance the question author intended "FORCED" and mis-set the bit. A good expert answer decodes correctly AND notes the discrepancy — that demonstrates mastery. I'll do that, framed as "the dump has a wrinkle".

Alternatively I can present it as: "If the bit were 0x00000002 (FORCED), the story is textbook escalation. As written, bit 30 = VECTTBL, which means ... So either the capture is off, or you have a second, independent fault: VTOR pointing at unmapped 0x00000000." That's a strong answer.

Let me also mention priority/bits about how to verify: read SCB->SHCSR (expect 0x0 if nothing enabled), SCB->VTOR, SCB->CCR, and check ICSR/VECTACTIVE.

Structure the answer:

**0. TL;DR** — one paragraph.

**1. Register decode** — tables for HFSR and CFSR, with the layout reminder (MMFSR[7:0], BFSR[15:8], UFSR[31:16]), what's clear, what's set, and what each set bit implies. Plus stacked-frame decode (xPSR, LR, PC). Plus the anomaly note.

**2. Root cause & finding the caller** — NULL `s`; first bad access at offset 8 (cb) because compiler ordered loads cb-first; root cause candidates; caller-finding recipe with LR, thumb bit, EXC_RETURN discrimination, addr2line/objdump/map, unwinding for deeper frames, hardware watchpoint/DWT, and how to pin down *why* NULL.

**3. Why HardFault not BusFault** — SHCSR reset defaults, escalation rule, FORCED bit, MemManage/MPU alternative, always-on HardFault priority -1, BFARVALID preserved, lockup caveats (fault in HardFault handler or during escalation → Lockup), and how to enable BusFault for debugging. Also note the "precise" nature is why PC/BFAR are trustworthy.

**4. STM32F4 aliasing** — no fault; what actually happens (reads vector-table words → calls NMI_Handler with garbage arg; or hang in `b .`; or silent corruption); non-determinism across boot modes; why the bug is worse there; and how to make it deterministic (MPU no-access region at 0x00000000 works on CPU addresses regardless of aliasing; also enable MemManage; note region alignment; also can use `SCB->SHCSR` etc.). Mention writes to alias caveats and that on some families alias/remap is controlled by a register.

**5. Hardening / next steps** — short bullet list.

Keep it detailed but organized. Use tables and code blocks. Reasonable length — this is a technical deep-dive, so moderately long is fine. Use headers.

Let me write the numbers carefully.

CFSR = 0x00008200
- Binary: 0000 0000 0000 0000 1000 0010 0000 0000
- UFSR = bits[31:16] = 0x0000
- BFSR = bits[15:8] = 0x82 → 1000 0010: bit9 (PRECISERR) and bit15 (BFARVALID)
- MMFSR = bits[7:0] = 0x00

HFSR = 0x40000000 → bit30 VECTTBL.

Stacked: R0 = 0, PC = 0x08001A3C, LR = 0x08001B21, xPSR = 0x21000000.

xPSR: IPSR = xPSR & 0x1FF = 0 → Thread mode. T bit (24) = 1. C (29) = 1.

LR = 0x08001B21: bit0 = 1 → thumb; not in EXC_RETURN range (0xFFFF_FFE1–0xFFFF_FFFF) → it's a genuine return address; caller code at 0x08001B20; the BL that called sensor_poll is a few bytes before.

Also PC bit0: stacked PC on Cortex-M typically has bit0 = 0 or the LSB? The stacked PC for a fault usually has bit[0] as ... In practice, stacked PC values often have the low bit set for Thumb (because PC values loaded include it) — but for exception stacking, the PC value stacked is the address of the instruction, with bit[0] = 0 typically? Hmm. Empirically, stacked PCs from HardFault often show odd values (e.g., 0x08001A3C is even here). For precise bus faults, the stacked PC = address of the faulting instruction, and bit[0] may be 0 or 1 depending on implementation; commonly it's cleared. Here it's even, fine. For addr2line, I'd say use PC as-is (or strip bit 0). I'll say: use 0x08001A3C (strip bit0 if your tool complains); GNU addr2line generally wants the plain address.

Also note: because the exception was taken from Thread mode with IPSR=0, the frame is a "basic frame" if the FPU isn't in play (no EXC_RETURN with 0xFFFD? we don't have EXC_RETURN here anyway since LR held a return address). Actually careful: when an exception is taken, LR is overwritten with EXC_RETURN *after* stacking? The stacking happens with the old LR value, then LR ← EXC_RETURN. So the stacked LR = old LR = return address. Yes. Good. And the fact that stacked LR is not EXC_RETURN also confirms it's the caller's link value (i.e., sensor_poll was called with BL and the caller's LR chain is intact... well, sensor_poll's LR = return address into its caller).

Now, one more nuance for finding the caller: if sensor_poll had been called from an ISR, the LR would still be the ISR's return address (EXC_RETURN) only if the ISR was written in assembly or the caller's LR... Hmm: in a C ISR, when the ISR calls sensor_poll via BL, LR = return address inside the ISR. So still a code address. Only if we're looking at a frame stacked during exception entry from an ISR whose LR held EXC_RETURN. Fine, not important. I'll mention: if the stacked LR is in the 0xFFFFFFxx range, it's EXC_RETURN → you're unwinding from handler mode; then look at SCB->ICSR to see which exception, and use the stacked PC to find the interrupted code.

Deeper unwinding: use `.ARM.exidx`/`.ARM.extab` (gdb `bt`), or if you captured the raw stack, scan for the frame; or use a stack-scanning heuristic; or enable `-fno-omit-frame-pointer` + build a unwind chain next time. Also mention DWT PC sampler and `SCB->CFSR`-based handlers that dump the frame.

Also: hardware watchpoint on the pointer variable, or `DWT -> comparator` on the address 0x8? Data watchpoints on address 0 could trap the access before the fault: set an MPU region read-only/no-access at 0x00000000 → immediate MemManage at the moment of the bad access with a precise stacked PC. That's the cleanest.

Let me also address: "why offset 8 not 0?" Because `s->cb` load was scheduled first (or because the compiler loads the call target before computing the argument, or the `id` load got sunk). If it had loaded `id` first, BFAR would be 0x00000000. Also note: the struct layout is id@0, flags@4, cb@8 (no padding needed; 12 bytes). Good to spell out the layout to show that 0x8 = cb, consistent with `ldr r3, [r0,#8]` loading the callback pointer into r3 for a subsequent `blx r3`.

Also mention: after `ldr r3,[r0,#8]`, the next instruction would be `ldr r0,[r0]` and `blx r3` — so the fault is on the very first access. Also, since s->cb = the loaded value would be garbage, if it had succeeded you'd jump to garbage.

For part 4, let me be precise about what's at 0x00000000..0xB on an STM32F4 booting from flash: the vector table: [0]=initial MSP (e.g., 0x20020000 for F407 with 128K SRAM), [4]=Reset_Handler, [8]=NMI_Handler, [0xC]=HardFault_Handler. So:
- r3 = cb = word@0x8 = NMI_Handler|1 (thumb address, e.g. 0x080004B5)
- r0 = s->id = word@0x0 = initial MSP (e.g., 0x20020000)
- flags never used here.
Then `blx r3` → enters NMI_Handler with r0 = 0x20020000 and lr = return address in sensor_poll.
- If startup's NMI_Handler is `b .` → the CPU spins forever → IWDG resets the MCU (looks like a random reboot) or hangs.
- If the user defined NMI_Handler, it executes real code (maybe touching peripherals/flags), then returns to sensor_poll, which returns garbage to the caller. The "callback" silently never ran; the caller may then use uninitialized state → downstream corruption much later, far from the cause.
- If NMI re-triggers (nested NMI while already in NMI) → tail-chain / re-entrancy → possibly stack growth → STKERR/UNSTKERR → HardFault/Lockup.
- Also possible: if the vector table is not at flash offset 0 (e.g., a bootloader at 0x08000000 and app at 0x08004000), then 0x00000008 aliases the *bootloader's* vector word — so cb would be the bootloader's NMI vector, and things get even weirder. Nice detail.
- Also: with BOOT0=1 (system memory boot) the alias at 0x00000000 is the ROM bootloader, or if booting from SRAM, ITCM/SRAM — so behavior changes with board config → "works on the eval board, fails in production" or vice versa. Also, the same NULL deref could silently succeed and write? There's no write here. But if the code wrote through s, writes to the flash alias at 0x00000000 would go to flash (and possibly error/ignored, or corrupt the vector table!). That's a good warning: if the struct were being written (e.g., `s->cb = my_cb;` with s=NULL), on an F4 with the alias you could actually scribble over your own vector table at 0x08000000 — turning any later interrupt into a jump to garbage. That's a killer detail. (Whether writes to the flash alias are permitted: writes to the alias region are directed to flash memory; flash writes require unlocking (PROGRAM/LOCK) — with flash locked, a write is ignored/errored → could give a bus fault. Hmm, be careful: On STM32, writing to flash while locked results in... the write is ignored (no bus error) I believe, or a flash error flag (PGERR) is set. I'll hedge: "depending on flash lock state, either ignored (with a PGERR flag) or an error response.")

Better to hedge on that: "the write may be silently dropped (flash locked) or may actually reprogram your vector table if the flash is unlocked."

Now also the answer to "Would the same bug fault there?" — Answer: the load itself will not fault (unless the alias is disabled). What happens instead is silent misbehavior. And note: the same code on a part without the alias faults immediately → non-deterministic across targets, so you get Heisenbugs.

Also mention: on STM32F4 the alias only exists in the boot configuration; also note that Cortex-M's MPU/decode sees the alias transparently.

MPU hardening details: 
```c
MPU->RNR = 0;
MPU->RBAR = 0x00000000;             /* base 0 */
MPU->RASR = (0 << 28)               /* region enabled */
          | (28 << 1)               /* size = 2^(28+1) = 512 MB -> 0x00000000-0x1FFFFFFF */
          | (0 << 3)                /* XN = 1? */
          ...
```
Careful with RASR fields: bits [24:22]? Let me recall ARMv7-M MPU RASR:
- bit 31: ENABLE
- bits [30:29]: reserved? Actually: bit 31 ENABLE, bits [30:29] XN(0)/AP? Let me recall properly:
  - [31] ENABLE
  - [30:29] XN (bit 28?) hmm.
Standard ARMv7-M RASR layout:
- 31: ENABLE
- 30: reserved? 
Let me recall from CMSIS: `MPU_RASR_SIZE_Pos 1`, `MPU_RASR_XN_Pos 28`? Hmm.

ARMv7-M RASR: 
- bit[31] ENABLE
- bits[30:29] reserved (or XN at 28)
- bit[28] XN
- bits[27:26]? no
- bits[26:24] AP (2 bits: AP at [26:25]) and... 
Actually I recall: AP is bits [26:25]? and TEX is bits [20:18]? C,B at [18:17]? S at [16]? SRD bits [15:8]? XN at [5]? 

Let me look at it from known code snippets:
```c
MPU->RASR = (0x00 << 24)   /* TEX? */
```
Common snippet for no-access region:
```c
#define MPU_REGION_ENABLE   (1U << 0)? 
```
Hmm. Known CMSIS ARMv7-M MPU_RASR fields (from core_ip.h):
```
#define MPU_RASR_ENABLE_Pos        0U
#define MPU_RASR_SIZE_Pos          1U
#define MPU_RASR_XN_Pos            5U
#define MPU_RASR_AP_Pos            6U
#define MPU_RASR_TEX_Pos           7U
#define MPU_RASR_S_Pos             8U
#define MPU_RASR_C_Pos             9U
#define MPU_RASR_B_Pos             10U
#define MPU_RASR_SRD_Pos           11U
...
#define MPU_RASR_XN_Msk ... 
```
Hmm, that doesn't look right either. Let me recall the actual ARMv7-M RASR bit assignment:

ARMv7-M MPU RASR (32-bit):
- [31] ENABLE
- [30:29] reserved? 
- [28] XN
- [27:26] reserved? 
- [26:25]? 
Hmm.

I'm fairly confident about this layout from the ARMv7-M TRM:
RASR:
- bit 31: ENABLE
- bits 30:29: Reserved (or "SRD"? no)
- bit 28: XN
- bits 27:26: Reserved? no...
- bits 26:24: hmm, no.

Let me recall from actual FreeRTOS-CM4 / CMSIS code:
```c
/* Enable the memory region */
MPU->RASR = ((region_number) << 24) | ...
```
no, region number goes in RNR.

Common snippet (from embARC / various):
```c
MPU->RNR  = 0;
MPU->RBAR = addr | (attr << 2) | ...;
MPU->RASR = (size << 1) | (1 << 3) | ...;
```
Hmm, I recall: RBAR: bits [4:0] = ADDR? Actually RBAR: bits[31:5] = address bits [31:5], bits[4:1] = reserved, bit[0] = valid. RASR: bit[31] = enable, bits[30:29] = XN? no...

I think it's safer to not write exact register values, or write pseudo-code with clear field names and note "check the TRM for exact field positions". I'll give an illustrative snippet but flag that field encodings should be checked, or just describe it in words: "define a region covering 0x00000000–0x1FFFFFFF with AP=no-access, XN=1, and enable MemManage (SCB->SHCSR.MEMFAULTENA=1)". That avoids bit-position errors. Maybe I can give a mostly-right snippet with a caveat. I'll do: describe + a short illustrative snippet marked as illustrative.

Actually, let me try to remember correctly. ARMv7-M RASR:

From ARMv7-M ARM, B3.5.5 "Memory attribute register":
- [31] XN? Hmm! I now recall: XN is bit 28? or bit 5?

I'm going to recall concrete CMSIS core_m7.h definitions:
```c
/*! <h> MPU Region Region Number and Atomically set Enable Field Description </h> */
#define MPU_RNR_REGION_Pos            (0U)
#define MPU_RNR_REGION_Msk            (0xFUL << MPU_RNR_REGION_Pos)
#define MPU_RNR_ENABLE_Pos            (4U)
...
/* MPU RASR */
#define MPU_RASR_ENABLE_Pos           (0U)
#define MPU_RASR_SIZE_Pos             (1U)
#define MPU_RASR_TYPE_Pos             (5U)   /* Sub-region disable bits 5-7? */
#define MPU_RASR_TEX_Pos              (7U)
#define MPU_RASR_S_Pos                (8U)
#define MPU_RASR_C_Pos                (9U)
#define MPU_RASR_B_Pos                (10U)
#define MPU_RASR_SRD_Pos              (11U)  /* sub-region disable, 16 bits [26:11] */
#define MPU_RASR_AP_Pos               (24U)
#define MPU_RASR_XN_Pos               (28U)
#define MPU_RASR_ATTR_MASK ...
```
Yes! I'm now fairly confident: ENABLE bit 0, SIZE bits [5:1], SRD bits [26:11], AP bits [26:24]? no: AP bits [26:24]? If SRD is [26:11], then AP can't overlap. AP is bits [26:24]? conflict.

Let me settle: RASR fields: ENABLE[0], SIZE[5:1], SRD[26:11]? that's 16 bits: 11..26. Then AP[26:24] conflicts with SRD[26:24]. So SRD must be [26:11] = 16 bits (bits 11,12,...,26) — that's 16 values: 11 to 26 inclusive. And AP would then be [29:27]? Hmm no.

Alternative known layout (I'm now recalling the ARMv7-M TRM figure):
RASR:
- 31: XN? 
- 30: reserved? 
Hmm.

OK here's another angle: I've seen this code:
```c
MPU->RASR = MPU_RASR_ENABLE | MPU_RASR_SIZE_... | MPU_RASR_AP_NO | MPU_RASR_TEX_NORMAL | ...
```
and CMSIS values:
```c
#define MPU_RASR_ENABLE_Msk  (0x1UL << 0)
#define MPU_RASR_SIZE_Msk    (0x3FUL << 1)
#define MPU_RASR_XN_Msk      (0x1UL << 28)
#define MPU_RASR_AP_Msk      (0x7UL << 24)
#define MPU_RASR_TEX_Msk     (0x7UL << 7)
#define MPU_RASR_S_Msk       (0x1UL << 8)
#define MPU_RASR_C_Msk       (0x1UL << 9)
#define MPU_RASR_B_Msk       (0x1UL << 10)
#define MPU_RASR_SRD_Msk     (0xFFUL << 11)
```
This is consistent: SRD [18:11] (8 bits, one per sub-region, only used for small regions), TEX [9:7], S=8?? conflict: TEX [9:7] includes bits 8,9. Hmm, conflict again.

I'll avoid exact bit positions. Better: describe in words and give pseudo-code with named macros:

```c
/* illustrative – use CMSIS field macros, don't hardcode bit positions */
SCB->SHCSR |= SCB_SHCSR_MEMFAULTENA_Msk;      /* take MemManage faults */
MPU_Regions[0].base   = 0x00000000;
MPU_Regions[0].size   = 512 * 1024 * 1024;   /* 0x00000000–0x1FFFFFFF */
MPU_Regions[0].attr   = MPU_ATTR_AP_NOACCESS | MPU_ATTR_XN | MPU_ATTR_ENABLE;
MPU_Init(MPU_Regions, 1);
```
That's honest and useful.

Good. Now write the answer.

Length: This deserves a thorough answer but not bloated. I'll use headers, tables, code. Maybe ~1200-1600 words. Let's aim for clear, dense, expert.

One more check on "why escalate": also mention that HardFault's exception number is 3, priority fixed -1 (highest), always enabled; and that escalation happens when: (a) the fault's own exception is disabled in SHCSR, (b) the fault occurs while that exception is disabled/enabled-but-masked? The ARM: "If the fault is enabled and the corresponding exception is not... " Also: a fault that occurs while in the corresponding handler can't be re-taken → escalated? Actually, if a BusFault occurs while already in BusFault handler → escalated to HardFault? The ARM says: faults are escalated to HardFault if the corresponding fault is disabled, or if the fault occurs and the corresponding exception is currently active/enabled but... Also: "a BusFault occurring during the execution of the BusFault handler is escalated"? Hmm, I recall: "If a fault occurs and the corresponding exception is enabled but the processor is already handling that exception at the same or higher priority, the fault is escalated to HardFault"? Not exactly; I'll mention only the main rule (disabled → forced) plus "or the fault occurred while that exception was already active (or with equal/higher priority masking), which also forces escalation" — hedge as "in some implementations". Better to keep to the well-established: disabled in SHCSR → forced HardFault; also MemManage faults when the MPU is off can't be detected; also usage faults disabled (DIV_0_TRP, UNALIGNED) → those become UNDEF or are ignored.

Also: mention that if escalation happens *during* exception entry (e.g., stacking fault), you can get Lockup — relevant to VECTTBL discussion.

Write it.

For part 2, also add: "check whether the compiler reordered loads" and "the first faulting access is at +8, not +0, because cb was loaded first — don't be misled into thinking s->id was fine".

Also mention: verify with a watchpoint: `monitor` in OpenOCD/GDB: `watch *(void**)0x8` won't help for unmapped; better to set MPU.

Alright, compose.

Also for #1 "decode every set bit" — I should explicitly list set bits and also mention notable clear bits (FORCED clear, MMFSR all clear, UFSR all clear, IBUSERR clear, STKERR/UNSTKERR clear, BFARVALID set). Include the register layout so the decoding is auditable.

Let me write.
</thinking>

## 0. Short version

`s == NULL`. The first illegal access is `s->cb` at `0x00000008`, which is unmapped on this part → **precise data bus fault**, BFAR = 0x8, which escalated to HardFault because `SCB->SHCSR` has nothing enabled (reset default). The caller is in the stacked LR: `0x08001B20` (thumb bit stripped). One wrinkle in your dump: `HFSR = 0x40000000` is **VECTTBL**, not **FORCED** — that doesn't match the rest of the evidence and needs explaining (see §3).

---

## 1. Decoding the registers

### CFSR layout (so the decode is auditable)

`CFSR = MMFSR[7:0] | BFSR[15:8] | UFSR[31:16]`

`CFSR = 0x00008200`

| Field | Value | Set bits | Meaning |
|---|---|---|---|
| MMFSR | `0x00` | — | No MemManage fault → the MPU is off (or no region matched). Not an MPU permission violation. |
| BFSR | `0x82` | **bit 9 = PRECISERR**, **bit 15 = BFARVALID** | Data bus error on a *data* access, **precise**: the stacked PC is the faulting instruction and BFAR holds the exact faulting address. |
| UFSR | `0x00` | — | No usage fault: not `UNDEFINSTR`, not `INVSTATE`/`INVPC` (so no bogus branch to a bad address yet), not `UNALIGNED`, not `NOCP`, not `DIV_0_TRP`. |

Notable clears inside BFSR: `IBUSERR` (bit 8) clear → it was **not** an instruction fetch/prefetch abort. `UNSTKERR`/`STKERR`/`LSPERR` clear → stacking and FP lazy-state save were fine; this is a plain **basic (non-extended) stack frame**, i.e. the FPU wasn't live at the fault.

`PRECISERR` is the important one: it means the access retired into the bus fabric and got an error response *for that instruction only*. Contrast `IMPRECISERR` (async, write-buffer/AXI-decoder late error), where the stacked PC is useless — you'd only know "something around here broke".

### HFSR

| Bit | Name | Value here |
|---|---|---|
| 31 | DEBUGEVT (Armv8-M only) | 0 |
| **30** | **VECTTBL** | **1** |
| 29:2 | reserved | 0 |
| 1 | FORCED | **0** |

So HFSR has exactly one bit set: **VECTTBL** — "a bus error occurred on an exception vector-table read during exception entry/exit".

⚠️ That is *not* what an escalated data bus fault produces. Escalation sets **HFSR.FORCED (bit 1) = 0x00000002**. So `0x40000000` is inconsistent with `CFSR=0x8200 + BFAR=0x8 + R0=0 + ldr r3,[r0,#8]`. Either (a) the capture is wrong/typo'd (`0x2` vs `0x40000000`), (b) the HardFault handler re-read HFSR after something perturbed it, or (c) you have a **second, independent bug**: `VTOR` still pointing at `0x00000000` on a part with nothing there — in which case the vector fetch for NMI (exception #2 → `VTOR + 0x8`, which also matches BFAR = 0x8) would fault, and *that* is a "no interrupts can ever work, and the first one may Lockup the core" problem. Disambiguate by reading `SCB->SHCSR`, `SCB->VTOR`, `SCB->ICSR/VECTACTIVE` and re-reading `HFSR/CFSR`.

### Stacked frame

| Reg | Value | Reading |
|---|---|---|
| R0 | `0x00000000` | This *is* the `s` pointer → **NULL**. It's also the base register of the faulting load. |
| PC | `0x08001A3C` | Faulting instruction (valid because PRECISERR), in flash → app code, not the vector table. |
| LR | `0x08001B21` | bit0 = 1 → Thumb. **Not** in the EXC_RETURN range (`0xFFFF_FFE1…0xFFFF_FFFF`), so it is a genuine return address: `sensor_poll` was entered with `BL` and this is the caller's return site → caller code at **`0x08001B20`**. |
| xPSR | `0x21000000` | `IPSR = xPSR & 0x1FF = 0` → **Thread mode, no ISR active**; bit24 `T`=1 → Thumb; bit29 `C`=1 → leftover carry, irrelevant; `Q`/`GE` = 0. So this is ordinary application code, not a handler. |

Struct layout confirms the offset: `id@0`, `flags@4`, `cb@8`, size 12, no padding. `ldr r3,[r0,#8]` is loading the callback into `r3` for the upcoming `blx r3`. Note the compiler hoisted the `cb` load above the `id` load — that's why BFAR is `0x8` and not `0x0`. Don't conclude "the `id` access was fine".

---

## 2. Root cause and how to find the caller

**Root cause:** `sensor_poll()` was called with a NULL `sensor_t *`. The read of `s->cb` at `0x00000008` hits an address with no slave behind it on the bus matrix → error response → precise data bus fault. Nothing to do with the MPU (MMFSR clean) and nothing to do with usage faults.

Usual reasons for the NULL, in rough order of likelihood: unchecked "not found" return from a `sensor_get()/sensor_find()/dtable[i]` lookup; use of a pointer before the init order ran (`.bss` object still zeroed); a struct registered without its `cb` field set (that would fault on the *call*, not the load — different signature); use-after-free / stack-lifetime struct; a task that got a handle from a failed allocation.

**Finding the caller — mechanical recipe:**

1. **Immediate frame:** stacked LR = `0x08001B21`. Strip the Thumb bit → **`0x08001B20`** is the instruction after the `BL sensor_poll`. Disassemble backwards from there to see the call and what was in the argument register:
   ```
   arm-none-eabi-objdump -d firmware.elf \
       --start-address=0x08001AF0 --stop-address=0x08001B30
   ```
2. **Symbolize both addresses** (PC for the faulting line, LR for the caller line):
   ```
   arm-none-eabi-addr2line -a -f -i -e firmware.elf 0x08001A3C 0x08001B20
   ```
   (pass plain addresses; strip bit0. Cross-check against the `.map` file if `addr2line` disagrees.)
3. **Deeper frames:** `sensor_poll` is a leaf, so LR gave you one level for free. To go further you need unwinding — either let GDB/OpenOCD do it via `.ARM.exidx`/`.ARM.extab` (`bt`), or if you only have a raw stack dump, scan the exception stack for saved `r4–r7`/`lr` and walk frames. If you get to do it again: build with `-fno-omit-frame-pointer -g` (or `-funwind-tables`) so unwinding is deterministic instead of heuristic.
4. **Discriminating LR:** if the stacked LR had been `0xFFFFFFxx`, it's EXC_RETURN → you were faulting in handler mode; then use `SCB->ICSR.VECTACTIVE` to identify the ISR and the stacked PC to find the interrupted code.
5. **Nail down *why* it's NULL:** set a data watchpoint on the pointer variable, or better, make address 0 trap *at the source* (see §4/§5) so the stacked PC lands on the store/branch that produced the NULL rather than on the dereference.

---

## 3. Why HardFault and not BusFault

Because **BusFault is disabled by default.** After reset `SCB->SHCSR = 0`: `MEMFAULTENA = USGFAULTENA = BUSFAULTENA = 0`. Per ARMv7-M, when a configurable fault's exception is not enabled, the fault is *forced* to HardFault (that's the `HFSR.FORCED` bit's whole purpose). HardFault is always implemented, always enabled, and pinned at exception priority −1, so it is the catch-all last line.

Related points worth having straight:

* **BFAR/BFARVALID survive escalation.** The fault status registers are written regardless of which exception is finally taken. That's exactly why you can still recover the story from a HardFault — `PRECISERR + BFARVALID` is the payload, HardFault is just the delivery vehicle.
* **MemManage would have been the "nicer" fault.** An MPU region marked no-access over `0x00000000` turns the same NULL deref into `DACCVIOL` (MemManage) instead of a bus error — a semantically correct "you're not allowed to touch that", raised *synchronously at the instruction*, and independent of what the bus fabric happens to map.
* **Verification step:** `SCB->SHCSR` should read 0 (or at least have `BUSFAULTENA=0`). If it reads with `BUSFAULTENA=1`, then a precise bus fault would have vectored to `BusFault_Handler`, and you'd be looking at a different bug (e.g. a fault inside the BusFault handler → **Lockup**).
* **Back to the HFSR anomaly:** `VECTTBL` means the vector *fetch* failed. That's a distinct fault class from your data load; it also happens on the way *into* HardFault, and if the vector fetch fails during that entry you get **Lockup**, not a capturable frame. The fact that you captured a clean frame means the HardFault entry itself succeeded — so VECTTBL as the *only* HFSR bit is almost certainly a capture artifact, or evidence of a bad `VTOR`.

For debug builds, do enable the granular faults:
```c
SCB->SHCSR |= SCB_SHCSR_MEMFAULTENA_Msk
            | SCB_SHCSR_BUSFAULTENA_Msk
            | SCB_SHCSR_USGFAULTENA_Msk;
```
so you get `BusFault_Handler`/`MemFault_Handler`/`UsageFault_Handler` with precise CFSR instead of everything collapsing into one HardFault.

---

## 4. On an STM32F4 with the flash alias at 0x00000000

**No, the same bug will not fault at the load — and that is much worse.**

With the main flash aliased at `0x00000000` (F4: follows the BOOT0/BOOT1 configuration; on some other STM32 families it's a remap/ITCMR-type register you set explicitly), address `0x00000008` is a legal, readable flash word. Assuming the vector table lives at flash offset 0:

| Access | Alias address | Value returned |
|---|---|---|
| `s->id` | `0x00000000` | word 0 = initial MSP (e.g. `0x20020000`) |
| `s->cb` | `0x00000008` | word 2 = **NMI_Handler\|1** (e.g. `0x080004B5`) |

Then `blx r3` **jumps into `NMI_Handler`** with `r0 = 0x20020000` as the "id" and `lr` = return address inside `sensor_poll`. What happens next:

* Startup's `NMI_Handler` is usually `b .` → the core spins forever. Symptom: hang, or an IWDG reset that looks like a random reboot with no fault evidence at all.
* If you *defined* `NMI_Handler`, real code runs (maybe touching peripheral status flags, maybe taking locks), then returns "successfully". The callback silently never ran, the caller proceeds with whatever uninitialized state it assumed the callback would set up, and the failure surfaces much later somewhere unrelated. Textbook Heisenbug.
* If a real NMI arrives while you're inside the aliased NMI vector, you get re-entrancy/stack growth → eventually `STKERR`/`UNSTKERR` → HardFault or Lockup, with a completely misleading CFSR.
* If a bootloader occupies flash offset 0 and your app is at `0x08004000`, `0x00000008` is the *bootloader's* NMI vector — you jump into someone else's code entirely.
* Change the boot mode (BOOT0=1 → system-memory/ROM alias, or boot-from-RAM) and the alias returns different bytes, so the same firmware "works on the eval board, dies in production" or vice versa.

And the nastiest variant: if the code ever **writes** through that NULL pointer (`s->cb = my_cb;`), on an aliased F4 you can scribble over your **own vector table** (subject to flash lock state — with flash locked the write may be silently dropped and flagged `PGERR`, but if it's unlocked you have reprogrammed the vectors). Now every future interrupt goes wherever you wrote. That's a bug with no fault handler in sight.

**So: aliasing doesn't fix the bug, it converts a loud, precise, one-instruction-debuggable fault into silent corruption.** The absence of memory at 0x00000000 on your current part is the *feature* here — it's the environment giving you a free null-pointer detector.

**Make it deterministic on every target** — the MPU is the right tool because it keys off the *CPU address*, so it traps `0x00000000` regardless of whether the fabric aliases flash there:

```c
SCB->SHCSR |= SCB_SHCSR_MEMFAULTENA_Msk;      /* take MemManage faults */

/* Region covering 0x00000000 .. 0x1FFFFFFF: no access, never executable.
   Use CMSIS field macros for RASR; sizes are 2^(SIZE+1), power-of-two, base-aligned. */
static mpu_region_t regions[] = {
  { .base = 0x00000000, .size = SZ_512MB,
    .attr = MPU_ATTR_ENABLE | MPU_ATTR_AP_NOACCESS | MPU_ATTR_XN },
};
MPU_Init(regions, ARRAY_LEN(regions));
```
Now every NULL deref anywhere in the image raises `DACCVIOL` with a precise stacked PC, on the F4 *and* on the non-aliased part, with identical semantics.

---

## 5. Hardening checklist

* `assert(s != NULL)` / explicit guard at API boundaries; MISRA C:2012 Rule 1.3 & 9.1 compliance or a static analyzer (Coverity/Helianx/PC-lint) flagged this class of defect at build time.
* Never let a lookup result flow into a dereference unchecked; return `err_t` and force the caller to handle it.
* Ship a real `HardFault_Handler` that dumps `CFSR/HFSR/BFAR/MMAR` + the stacked frame to NVM/RTT and then breaks (`bkpt`) or resets — don't leave the default infinite loop.
* Enable MEMFAULT + BUSFAULT + USGFAULT in debug builds; keep the MPU guard region in release if you can afford it.
* Prefer a "guard at 0" MPU region over relying on the bus fabric's decode-error behaviour — the latter varies with the part, the boot mode, and whether the fabric even returns errors precisely.