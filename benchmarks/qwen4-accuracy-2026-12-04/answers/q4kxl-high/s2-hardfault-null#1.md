<thinking>
We need to decode HFSR = 0x40000000 → VECTTBL? No wait. HFSR bits: DIVERR... no. Let me recall.

HFSR (Debug Fault Status Register / HFSR):
- bit 30: VECTTBL — Vector table read hard fault (error on vector table read during exception processing)
- bit 25: FORCED — hard fault escalated from a bus fault or other fault (imprecise/bus fault escalated)
- bit 16: DEBUGEVT — external debug request
- bit 1: DIVBYZERO? No, that's UFSR... Actually HFSR bit 1 is... HFSR: bit 31 set always? No.

HFSR register:
- Bit 31: reserved? Actually HFSR is bits [31:0], with defined bits: 30 VECTTBL, 29-26 reserved, 25 FORCED, 24 reserved, 18-16 DEBUG_VT? Let me be careful.

CMSIS HFSR bit definitions:
- HFSR_Diver? No.
Actually the Cortex-M4 HFSR:
- Bit 31: (not defined)
- Bit 30: VECTTBL: Vector table read hard fault — indicates an error occurred during vector table read as part of exception processing (bus error on exception entry/exit vector fetch).
- Bit 25: FORCED: Forced hard fault — indicates a configurable fault (BusFault, MemManage, UsageFault, or SecureFault) was escalated to a hard fault because it was unmasked or occurred in a priority context where escalation is required.
- Bit 16: DEBUGEVT: Reserved for debug.
- Bits 18-16: DFSR? Actually bits [18:16] are DFSR (Debug fault status) in ARMv8-M? Hmm.

So HFSR = 0x40000000 → bit 30 set → VECTTBL. Hmm, but wait. 0x40000000 = 1<<30. So VECTTBL is set, not FORCED. Hmm, but the question 3 asks "Why did this escalate to HardFault instead of BusFault?" That suggests FORCED should be set. But given HFSR = 0x40000000 only VECTTBL... Hmm.

Hmm, let me reconsider: maybe the question intends HFSR=0x40000000 = FORCED? Let's double check: 1<<30 = 0x40000000. FORCED is bit 25 = 0x02000000. So 0x40000000 is VECTTBL.

But wait — the CFSR = 0x00008200. Let's decode: CFSR (Configurable Fault Status Register) at 0xE000ED28, composed of UFSR (bits 15:0), BFSR (bits 23:16), MMFSR (bits 31:24).

0x00008200: bits 15:0 = 0x8200 → UFSR = 0x8200: bits: 0x8200 = 1000 0010 0000 0000 → bit 15 and bit 9.
- UFSR bit 9 = UNALIGNED (UsageFault: unaligned load/store). Wait, UFSR bits: bit 16 DIVBYZERO (that's in bit 16 of CFSR = UFSR bit 0 of the second half?). Let me list UFSR bits precisely:
  - bit 0: UNDEFINSTR
  - bit 1: INVSTATE
  - bit 2: INVPC
  - bit 3: NOCP
  - bit 4: unaligned (UFSR bit 24 in CFSR? no)
  Actually UFSR is 16 bits: 
  - UFSR[0] UNDEFINSTR (0x0001)
  - UFSR[1] INVSTATE (0x0002)
  - UFSR[2] INVPC (0x0004)
  - UFSR[3] NOCP (0x0008)
  - UFSR[4] STKOF? No, STKOF is UFSR bit 4 (0x0010)? Hmm, UFSR bit 4 = STKOF (stack overflow, only for ARMv8-M main stack). Yes.
  - UFSR[8] UNALIGNED (0x0100)
  - UFSR[9] DIVBYZERO (0x0200)
  
  So UFSR = 0x8200: bit 9 = DIVBYZERO (0x0200) and bit 15 = UNALIGNED (0x8000). Wait: 0x8000 = bit 15. Hmm. Let me recompute: 0x8200 = 0x8000 + 0x0200. 0x8000 = bit 15; 0x0200 = bit 9.

  Standard CMSIS: 
  - CFSR_UNALIGNED = 0x00010000? Let me recall: CMSIS defines for SCB->CFSR: CFSR_DIVBYZERO (0x00000200)? Hmm.

Actually CMSIS core_cm4.h:
```
#define SCB_CFSRInstrErr_Pos  0u
#define SCB_CFSRInstrErr_Msk  (0x1ul << SCB_CFSRInstrErr_Pos)  /*!< MMFSR Instruction bus error flag bit */
```
Hmm, better recall UFSR bits from the ARM ARM (DDI 0403E):

UsageFault Status Register (UFSR), 16-bit, at offset 0 in CFSR:
- bit [0] DIVBYZERO? Hmm. Let me think about known CMSIS names:

```
/* UFSR */
#define SCB_CFSR_DIVBYZERO_Pos  (0UL)
#define SCB_CFSR_DIVBYZERO_Msk  (0x1UL << 0)   /* Divide by 0 Usage Fault flag */
#define SCB_CFSR_UNALIGNED_Pos  (8UL)
#define SCB_CFSR_UNALIGNED_Msk  (0x1UL << 8)   /* Unaligned access Usage Fault flag */
#define SCB_CFSR_NOCP_Pos       (3UL)
#define SCB_CFSR_INVPC_Pos      (2UL)
#define SCB_CFSR_INVSTATE_Pos   (1UL)
#define SCB_CFSR_UNDEFINSTR_Pos (0UL)
...
```
Hmm, there's ambiguity. Let me recall the ARMv7-M ARM, B1.5.2 "Configurable Fault Status Register". The register layout:
- Bits [7:0] MMARVALID..? Actually MMFSR: bit 7 MMARVALID, bit 6 MLSPID, bit 5 MSPerr, bit 4 ISR, ... Actually MMFSR:
  - bit 16: MMARVALID
  - bit 17: MLSPID
  - bit 18: MSPerr
  - bit 19: MULSPERR? 
  
Hmm, I'm mixing offsets. Let me carefully reconstruct from CMSIS core_cm4.h which I remember reasonably:

```c
/* ICI register ... */
/*! <e>SCB Config Control Register... */
#define SCB_CFSRInstrErr_Pos  0
#define SCB_CFSRInstrErr_Msk  ... 
```
Not that. The CFSR definitions in CMSIS core_cm4.h:

```c
/*------------------  Configuration and Control ---------------------------------------------*/
...
#define SCB_CFSR_MemManage_Pos  0u? 
```
Hmm no, in CMSIS the CFSR is defined as a union of bit fields:

```c
typedef struct {
  ...
  union {
    ...
    /* CFSR: UFSR in bits 15:0, BFSR bits 23:16, MMFSR bits 31:24 */
  }
```
Actually CMSIS 3 defines:
```c
__IOM uint32_t CFSR;                       /*!< Offset: 0x028 Config Fault Status Register           (R/W) */
```
and separate macros:
```c
#define SCB_CFSR_UNDEFINSTR_Pos      (16UL)  ??? 
```
Hmm. Let me just recall from memory of actual register maps in the ARMv7-M ARM:

CFSR (0xE000ED28), 32-bit:
- Bits [7:0]: MMFSR (Memory Management Fault Status Register)
  - bit 0: IERR (instruction access violation flag)
  - bit 1: DERR (data access violation flag)
  - bit 2: MMARVALID? No... Actually MMFSR bits: IERR[0], DERR[1], MMARVALID? Let's see: MMFSR: bit 0 IERR, bit 1 DERR, bit 2 MMARVALID? Hmm, I think MMFSR = { bit 16 MMARVALID? } no.

OK, precise memory: MMFSR (8 bits):
- bit 0: IERR
- bit 1: DERR
- bit 2: MMARVALID? No — I recall MMARVALID is bit 7 of MMFSR. And bits 3-6 reserved; bit 7 = MMARVALID. Hmm, but there's also BFARVALID as bit 7 of BFSR.

Yes: MMFSR: IERR (bit 0), DERR (bit 1), MMARVALID (bit 7). And BFSR (bits 15:8 of CFSR): IBUSERR? Actually BFSR: bit 8 IBUSERR? Hmm no.

Let me redo: The ARMv7-M ARM says CFSR at 0xE000ED28:
- Bits [7:0] MMFSR
- Bits [15:8] BFSR
- Bits [31:16] UFSR

Wait, that's not matching the "0x00008200" nicely? Let's test: CFSR = 0x00008200 → bits [15:8] = 0x82, bits[31:16] = 0x00. So BFSR = 0x82: bit 15 (BFARVALID? no, BFSR bit 7 = BFARVALID → CFSR bit 15) and bit 9 (BFSR bit 1 = PRECISERR → CFSR bit 9). Hmm, BFSR: bit 0 IERR, bit 1 VECTERR? Let me recall BFSR bits:
- bit 0: IBUSERR (instruction access flag)
- bit 1: PRECISERR (precise data bus error)
- bit 2: IMPRECISERR (imprecise data bus error)
- bit 3: UNSTK (unstacking error)
- bit 7: BFARVALID

So BFSR = 0x82 → bit 7 (0x80) = BFARVALID set, bit 1 (0x02) = PRECISERR set. In CFSR terms: 0x82 << 8 = 0x8200. Yes! That matches CFSR = 0x00008200 exactly. 

So the layout: MMFSR bits [7:0], BFSR bits [15:8], UFSR bits [31:16].

Hmm wait, but the standard CMSIS names: SCB_CFSR_BFARVALID_Pos = 15, SCB_CFSR_PRECISERR_Pos = 9, SCB_CFSR_IMPRECISERR_Pos = 10, SCB_CFSR_UNSTKERR_Pos = 11, SCB_CFSR_STKERR_Pos = 12, SCB_CFSR_IBUSERR_Pos = 8, SCB_CFSR_MMARVALID_Pos = 7, SCB_CFSR_MLSPERR_Pos = 5, SCB_CFSR_MSTKERR_Pos = 4, SCB_CFSR_MUNSTKERR_Pos = 3, SCB_CFSR_DACCVIOL_Pos = 1, SCB_CFSR_IACCVIOL_Pos = 0, SCB_CFSR_UNDEFINSTR_Pos = 16, SCB_CFSR_INVSTATE_Pos = 17, SCB_CFSR_INVPC_Pos = 18, SCB_CFSR_NOCP_Pos = 19, SCB_CFSR_UNALIGNED_Pos = 24, SCB_CFSR_DIVBYZERO_Pos = 25.

Yes! That's right: UNALIGNED = bit 24 (0x01000000), DIVBYZERO = bit 25 (0x02000000). So CFSR = 0x00008200 has no usage fault bits. 

So decode: BFARVALID (bit 15) and PRECISERR (bit 9). BFAR = 0x00000008, which is the address of the `cb` field in the struct (offset 8) with base 0x00000000. So r0 = NULL (R0=0x00000000), the load `ldr r3, [r0, #8]` → access to 0x00000008, precise data bus error (because no memory mapped there / invalid address → bus fault, not MEM fault since no MPU).

HFSR = 0x40000000 = VECTTBL? Hmm. But the question asks why it escalated to HardFault instead of BusFault. With VECTTBL... Hmm. Actually wait: VECTTBL is set when a bus error occurs during an exception vector read (exception entry/exit). But here BFARVALID+PRECISERR in a hard fault... 

Hmm, actually maybe the question intends HFSR = 0x40000000 to be FORCED. Let me reconsider — is FORCED bit 30? Let me double-check HFSR bit positions in ARMv7-M:

HFSR (0xE000ED2C):
- bit 30: VECTTBL
- bit 25: FORCED
- bit 16: DEBUGEVT

Yes, I'm fairly confident: HFSR bit 30 = VECTTBL ("Vector table read hard fault"), bit 25 = FORCED ("Forced hard fault"), bit 16 = DEBUGEVT ("Reserved for debug"). And 0x40000000 = bit 30 → VECTTBL.

Hmm. But then question 3 "Why did this escalate to HardFault instead of BusFault?" — with VECTTBL set and PRECISERR set... Hmm, that's a bit inconsistent, unless the intended reading is different.

Wait — maybe the question is deliberately a trap / consistency check. Hmm. But possibly the question author made an arithmetic error and thinks 0x40000000 is FORCED. Actually let me reconsider: maybe the question author intends: HFSR = 0x40000000 = FORCED (bit 30 misremembered)? Hmm.

Hmm, alternatively: many real Cortex-M devices (and some documentation) — let me double check with a known example: A common HardFault report shows HFSR = 0x40000000? Hmm. Actually I recall many STM32 hard fault dumps showing "HFSR = 0x40000000" hmm... Actually more commonly "Harded Fault: HFSR 0x02000000" hmm.

Let me think about known Cortex-M examples: In freeRTOS/STM32 forums, people post `hfsr = 0x02000000` meaning FORCED. Also `hfsr=0x40000000` — hmm, VECTTBL would happen when the vector table fetch fails, e.g., during exception entry with a bad VTOR or when the stack was corrupted such that stacking failed (but that gives UNSTKERR/STKERR with VECTTBL... actually VECTTBL is set when a bus error occurs on an exception entry/exit vector read or when stacking/unstacking fails? No, STKERR/UNSTKERR are set for those, plus VECTTBL is set as well in some cases: "VECTTBL: Indicates a bus error on vector table read during exception processing. ... this includes stacking/unstacking errors? " Per ARM ARM: "Vector table read. This bit indicates a bus error on vector table read during exception processing. Read as one if the bus error occurs during an exception entry or exit." Also "when the processor fails to (un)stack registers, VECTTBL is set"? Hmm, I believe the ARM ARM says the STKERR/UNSTKERR cause VECTTBL to be set too? Let me recall: In ARMv7-M, HFSR.VECTTBL: "Vector table read. Indicates a bus error on vector table read during exception processing. This includes: a bus error during exception entry/exit stacking/unstacking"? Hmm. There's a note: "This bit is also set to 1 when an exception is taken and the processor cannot push registers onto the stack (i.e., stacking error) — no, that sets UNSTKERR and the fault becomes a lockup."

Anyway, the honest answer: HFSR = 0x40000000 = VECTTBL only; FORCED (0x02000000) is NOT set. Hmm, but then the escalation question... Actually wait. Let me reconsider whether the question is testing whether I notice the inconsistency. The prompt is a crafted exam-style question. Possibly the intended answer for #3: "Because BusFault is not enabled (SHCSR.BUSENA = 0 / it's the reset default), a precise bus error is escalated to HardFault; HFSR.FORCED would be set." But with the given HFSR value, FORCED is not set, which suggests either the value was fabricated or the fault escalated because... hmm.

I think the best answer approach: decode accurately, note that HFSR bit 30 is VECTTBL and FORCED (bit 25) is clear, and point out the inconsistency: for the escalation path from a precise bus fault, you'd expect HFSR = 0x02000000 (FORCED). So either (a) the value given has a typo and it should be 0x02000000, or (b) VECTTBL set means a bus error occurred during exception entry/exit vector read — but BFARVALID+PRECISERR+BFAR=0x8 with R0=0 clearly points to the NULL+8 load, so it's a data bus error, not a vector fetch error.

Actually hold on. Let me think again. Could VECTTBL be set here in a legitimate way? If the fault occurred during exception entry (e.g., the exception was taken and the stacking failed)? No, BFAR points to 0x8 and the instruction at PC is ldr r3,[r0,#8].

Hmm, but wait: is it possible that the HardFault was taken, and while entering HardFault, the vector fetch succeeded (since flash at 0x08000000)... So VECTTBL shouldn't be set. Unless... Hmm, one more possibility: some cores set VECTTBL... no.

Actually — there is a subtlety: if a bus fault escalated to hard fault, and then during HardFault entry the stack (PSP/MSP) was... no.

I think the intended answer is:
1. HFSR bit 30 = VECTTBL; note FORCED not set → flag the inconsistency (and explain what FORCED = 0x02000000 would mean). Or the question wants me to say "HFSR=0x40000000 is FORCED". I need to decide how to present. The safest and most impressive: decode precisely, note the mismatch, explain both.

Actually, let me reconsider one more time whether FORCED could be bit 30. Checking ARMv7-M ARM (DDI 0403E) B1.5.7 "HardFault Status Register":
- Bits [31:31]? The HFSR description: "Bit 31: bit [31] ... reserved". The register fields:
  - VECTTBL: bit [30]
  - FORCED: bit [25]
  - DEBUGEVT: bit [16]
Yes. I'm confident. E.g., in CMSIS core_cm4.h:

```c
#define SCB_HFSR_DEBUGEVT_Pos   (16UL)
#define SCB_HFSR_DEBUGEVT_Msk   (0x1UL << 16)
#define SCB_HFSR_FORCED_Pos     (25UL)
#define SCB_HFSR_FORCED_Msk     (0x1UL << 25)
#define SCB_HFSR_VECTTBL_Pos    (30UL)
#define SCB_HFSR_VECTTBL_Msk    (0x1UL << 30)
```
Yes, that's exactly right. So HFSR = 0x40000000 → VECTTBL only.

Hmm, so how to handle question 3? Two possible answers:
(a) The data I'm given says VECTTBL, not FORCED — a mismatch worth flagging. If the fault truly escalated from a precise bus fault, HFSR would read 0x02000000. The general reason for escalation to HardFault: BusFault (and MemManage) are disabled by default at reset (SHCSR: MEMFAULTENA=0, BUSFAULTENA=0, USGFAULTENA=0); when a configurable fault is disabled, or when it occurs while the corresponding handler is at the same/insufficient priority, or when it occurs during exception entry/exit, it is escalated to HardFault (FORCED set). Also, if the bus fault occurred during exception entry/exit (e.g., stacking), it becomes a HardFault with VECTTBL.

Actually! Here's an interesting legitimate scenario: If the fault escalated during exception entry... Hmm. But actually there IS a legit reason: VECTTBL is set when a fault occurs while handling... Hmm, let me think about a real-world case where VECTTBL and PRECISERR both appear: When the code faults, then the HardFault handler is entered... no.

Another real case: If the original fault occurred during exception entry (e.g., a bus fault on the stack push for the interrupt) → that's an STKERR with VECTTBL, escalated to HardFault → and if the HardFault itself... 

Alternatively: the bus error occurred while the core was in an interrupt handler trying to read the vector for a nested exception? No.

I'll present it as: "The bits as given don't form a self-consistent picture; here's the exact decode and here's what I'd expect. If FORCED were set (0x02000000), that's the classic 'BusFault escalated because BUSFAULTENA=0'. VECTTBL as given would indicate a vector-table/stacking bus error, which contradicts the rest. In a real dump you'd see HFSR=0x02000000, CFSR=0x00008200."

Hmm, but maybe I should be careful: perhaps the question intends HFSR bit 30 = VECTTBL and expects... Actually, you know what, there's another thought: some vendors (e.g., NXP LPC, or Cortex-M with certain behavior) — no.

Hmm, one more consideration: What if the intended trap in Q4 is more important: On STM32F4, 0x00000000 is aliased to either the main flash (boot from main flash, BIOS mapped), ITest, or the System memory (boot pins). So `s->cb` would read 0x0800_0008 content = the initial MSP value... wait, the flash at 0x08000000 contains the vector table: word 0 = initial SP, word 1 = Reset_Handler, word 2 = NMI_Handler, ... offset 8 = NMI_Handler address (0x08000xxx, odd address since Thumb bit set, e.g., 0x08000_1E1). So calling that as a function pointer... s->cb(s->id) → branch to 0x080001E1 which is valid code (NMI_Handler = infinite loop typically) with R0=0. So no fault at the load, but you get silent garbage/corruption — a wild call into the vector table region. That's the "silent" failure mode which is worse: no fault, undefined behavior, possibly corrupting things, executing NMI_Handler (which is typically `b .` infinite loop → hang/watchdog reset) or worse.

Actually careful: does the read of offset 8 succeed? On STM32F4 with boot from main flash, 0x00000000 aliases 0x08000000 (flash) — readable. So the load succeeds and returns the vector-table entry at word 2 = NMI_Handler (with Thumb bit). Then `s->cb(s->id)` does blx to that address — the code at NMI_Handler. If NMI_Handler is `b .` (default STM32 HAL: `void NMI_Handler(void) { /* USER CODE BEGIN */ ... while(1) {} }`), it hangs → looks like a freeze, no fault. Or if the ITCMR remaps to system memory (boot-from-system-memory), 0x00000000 aliases the ROM containing the bootloader — you'd read garbage/bootloader code and jump into it → unpredictable, possibly a HardFault later (e.g., UNPREDICTABLE / undefined instruction) or silent misbehavior.

Also mention: because 0x08000000-0x0800FFFF is flash, aliasing means NULL-based dereferences don't fault → "null pointer bugs become silent memory corruption". This is why some vendors put an MPU region... and why you can enable the MPU to make the first 1MB region read-only or disable access, or use `__get_MSP`... Actually a common trick: set up an MPU region for 0x00000000 as execute-never/no-access to trap NULL dereferences. Or use the Cortex-M "VTOR" ... Also mention that on some devices you can set the MPU to forbid access at 0x00000000 to catch NULL derefs early.

Now question 2: root cause and how to find the caller.

Root cause: s is NULL (or the caller passed a pointer to a zeroed/invalid structure... well R0=0 means s == NULL). sensor_poll dereferences s->cb at offset 8 → address 0x00000008 → precise bus error. The PC is exactly the faulting instruction; because it's a precise fault (PRECISERR), the stacked PC points at the exact instruction that performed the access (unlike imprecise faults). LR = 0x08001B21 → odd (Thumb bit set) → real return address = 0x08001B20 = the instruction after the call to sensor_poll in the caller. So caller is at 0x08001B20 (or use LR-1 in .map/objdump; note if the compiler inlined sensor_poll, LR would be the caller's caller — check by disassembling around 0x08001B20 and looking for a `bl sensor_poll` slightly earlier; if inlined, scan back for the frame).

Practical steps:
- addr2line -e firmware.elf -f -C 0x08001A3C 0x08001B20 (subtract 1 from LR/PC for line mapping? For PC you can use as-is or PC-... typically pass PC and PC-4/-2; for the caller use LR & ~1 = 0x08001B20).
- Or in a debugger: `info symbol 0x08001B20`, `x/i 0x08001B18`, or use `list *0x08001B20`.
- Walk the stack: scan the stacked frame on the MSP (xPSR bit / EXC_RETURN in the LR that triggered the fault, i.e., the exception's stacked LR = 0xFFFFFFxx) to find the previous frame and reconstruct the call chain (unwind via the frame chain if -fno-omit-frame-pointer, else use .eh_frame/unwind info isn't typical for bare metal; use manual scan for values in flash range).
- Then look at the caller source: find who passed NULL — e.g., `sensor_poll(handle_to_sensor(id))` returning NULL for an unknown/unregistered ID, or a struct freed/never initialized, or a driver called before init. Add NULL check / assert; better, make the API unable to express NULL (e.g., return error code, or use a sentinel).

Also note: the fault address 0x8 tells you the field offset → confirms base pointer 0 and that the access was the `cb` load, not the `id` load. Also note: interestingly, the load of s->id would be at address 0 — that also would fault. Since PRECISERR is precise, the first bad access reported is at 0x8, meaning... hmm, in the source, s->id is read first then s->cb. Actually the compiler likely emits `ldr r3,[r0,#8]` first (load function pointer) then `ldr r0,[r0]`. Either way, the reported precise address is 0x8. Good detail: it means the reported BFAR corresponds to the cb field.

Also, why not fault on s->id? Because the disassembly shows the cb load came first; the id load never executed. Fine.

Question 3: Why HardFault instead of BusFault?
- At reset, all three configurable faults are disabled: SCB->SHCSR bits: USGFAULTENA(18), BUSFAULTENA(17), MEMFAULTENA(16) = 0. A disabled configurable fault is escalated to HardFault (HFSR.FORCED set). So by default a NULL deref on a Cortex-M yields HardFault, not BusFault — that's why you see HFSR/CFSR and HardFault_Handler.
- Other escalation conditions: (a) the fault occurs while the BusFault is masked/disabled; (b) it occurs at or below the current execution priority for the target handler (priority masking / no preemption available), (c) it occurs during exception entry/exit (bus fault during stacking/unstacking or vector fetch) → HardFault with VECTTBL, or Lockup if it happens in HardFault itself; (d) SecureFault on v8-M.
- To get a real BusFault: set SHCSR.BUSFAULTENA=1 (and set BFARVALID by clearing... ) then you get BusFault_Handler with the same CFSR/BFAR, and you can be precise. Also can enable DIV_0_TRP/UNALIGN_TRP for usage faults.
- Also note: a HardFault has highest priority and can never be disabled; if a fault happens inside HardFault → lockup.

And the VECTTBL note: with VECTTBL set, per ARM the vector fetch/stacking bus error path. I should mention that VECTTBL set + BFAR=0x8 is unusual: VECTTBL means a bus error while fetching exception vectors or (un)stacking during exception entry/exit. If that were truly set, you'd suspect a bad VTOR or an unstackable stack (e.g., faulting while returning from an exception with the stack in a peripheral/no-access region), and the stacked PC would be that of the interrupted context. But here the stacked PC lands exactly on the `ldr r3,[r0,#8]` and BFAR = 0x8, consistent with the data access. So most likely the HFSR value was transcribed with the wrong bit (FORCED = 0x02000000), or the fault escalated because BusFault was disabled. I'll mention: if the tool prints HFSR after the HardFault handler already ran, note BFARVALID etc.

Hmm, actually, there's one legit combination: BusFault enabled but the fault escalated because... e.g., a precise bus fault in an ISR whose priority does not allow preemption by BusFault handler (BUSPRI lower priority). Then it escalates to HardFault and FORCED is set (and VECTTBL clear). So VECTTBL still doesn't fit.

Alternatively: Maybe the scenario is: the fault occurred during exception entry — e.g., during the exception prologue, the core tried to push 8 registers onto a stack that itself faults → BFSR.PRECISERR? Stacking errors set STKERR not PRECISERR. Hmm. Actually ARM ARM: "If a bus error occurs during exception entry/exit (pushing/popping registers), BFSR.STKERR/UNSTKERR is set and HFSR.VECTTBL is set." So PRECISERR wouldn't be set. So indeed inconsistent.

Another possibility: VECTTBL is set from an earlier, unrelated event and never cleared (HFSR/CFSR bits are write-1-to-clear / sticky!). Yes! That's a good point: fault status registers are sticky — bits are cleared by writing 1. If a previous VECTTBL event was never cleared (or the bootloader/earlier code left it set), it persists. But wait, at reset HFSR = 0. Unless a prior exception with VECTTBL occurred and the handler didn't clear it. Hmm, but then the code would have crashed already... Not necessarily: VECTTBL set doesn't necessarily mean a HardFault was taken then.

I'll mention stickiness as one plausible explanation and mis-transcription as another. Good — that's a nuanced, expert answer.

Let me also double check the UFSR: since UFSR is bits [31:16], CFSR bits [31:16] = 0x0000 → no usage faults. Good. And MMFSR bits [7:0] = 0x00 → no MPU violation (consistent with no MPU configured). Good.

Let me also decode xPSR = 0x21000000: bits: 0x21000000 → bit 29? 0x20000000 = bit 29 (T/Thumb bit), 0x01000000 = bit 24. Hmm, xPSR: bits [15:0] IPSR (exception number), bits [27:24] =ge; bit 25 = Q (sticky overflow from DSP), bit 24? Let's recall APSR: N(31), Z(30), C(29), V(28), Q(27). Bits [15:0] = IPSR. Bits [26:24] reserved/GE[3:0] in bits [19:16]? Actually EPSR: ICI.IT[26:25], reserved[24], GE[19:16]? Hmm: EPSR bits: [26:25] = ICI.it[1:0], [24] reserved (was T-variant?), bits [20:16]? Let me recall: EPSR: bit 24 reserved, bits [19:16] = GE[3:0], bits [15:10] reserved, bits [9:0] = ISRNUMBER. And bit 25? The T bit is bit 24 of the PSR in the "xPSR" combined view? Hmm — In the Cortex-M, when reading the xPSR (e.g., stacked PSR), bit 24 is the T-bit? Hmm, no: the CPSR T bit is bit 24 for the A/R profile... For Cortex-M, the xPSR's bit 24 is... 

Let me recall the ARMv7-M xPSR view: 
- bits [31:28]: N, Z, C, V
- bit 27: Q (GE? no, Q is cumulative saturation flag)
- bits [26:25]: ICI.IT[1:0]
- bit 24: T (always 1? "reserved, reads as ... ")
Hmm. Actually the ARM ARM states for the M profile xPSR: bit 24 = the T bit? Hmm, I recall "Bit 24 — reserved" and "Bit 25 — reserved (ST.DEBIT?)". Hmm.

I recall that stacked PSR values in fault dumps typically look like 0x01000000 (IPSR=0, thread mode, T bit? ) or 0x61000000, 0x41000000, 0x21000000, 0x81000000 etc. In practice, stacked PSR for thread mode often shows 0x01000000 or 0x41000000 or 0x21000000 — the 0x01000000 bit is... The bit 24 is "reserved" but reads as... Hmm, in many dumps: xPSR = 0x01000000 (thread mode, no flags), and in ISRs: xPSR = 0x61000000 (0x6 = IPSR 6 = SVC? plus 0x60000000 = bits 29,30 = C,Z flags) hmm.

Let's take: 0x21000000 = bits 29 and 24. Bit 29 = C (carry) in APSR. IPSR = 0 → thread mode. So the fault occurred in thread mode (not in an ISR), which is a useful fact: the fault happened in normal code, not an interrupt handler. And bit 24 = the T-bit? Hmm — if bit 24 were the T bit, xPSR would always have it set... Many dumps show xPSR = 0x01000000, which is exactly bit 24 set. And ISR-mode dumps show 0x0100000X for flags... Hmm, e.g., 0x8100000B = bit 31 (N) + bit 24 + IPSR 11 (PendSV). Yes! I'm fairly confident bit 24 is always set and represents the T (Thumb) bit position in the xPSR view (the ARM ARM says bit 24 is the "T" bit? Hmm, actually the ARM ARM says for the M-profile xPSR: bits [26:25] ICI.it, bit 24 reserved-RAZ? but the stacked PSR always shows it set...).

Common knowledge: "The xPSR bit 24 is always 1 on Cortex-M (Thumb state)". Actually I recall that in Cortex-M, the stacked PSR always has bit 24 set, and it's described as the T bit. Let me just check: 0x01000000 = 1<<24. In a typical CMSIS dump of xPSR you see 0x01000000 in thread mode. Yes. So xPSR = 0x21000000: T=1 (bit 24, Thumb state — always set), C=1 (carry flag from previous ALU op), IPSR=0 → Thread mode, handler #0. Also means no active exception → the fault happened in main/thread context, so the "stacked LR" you'd look at for unwinding is 0xFFFFFFxx if it had been an exception... but since we're in thread mode, the LR in the stacked frame is the normal LR (0x08001B21), and the caller chain must be unwound from the stack.

Good, that's a useful decode: IPSR = 0 → thread mode → so the fault is in main-line code (e.g., main loop), and the stack in use is MSP (assuming no RTOS). The stacked LR is a real return address, not an EXC_RETURN.

Wait, careful: the "Stacked: LR=0x08001B21" — in thread mode fault, the hardware pushes R0-R3, R12, LR, PC, xPSR onto the current stack. LR is whatever it was at the fault — which, if sensor_poll was called with `bl`, is the return address into the caller (0x08001B20 after clearing bit 0). 

So: caller instruction = 0x08001B20. And to find the caller's caller: scan the stack below (or above) for saved LR values / use disassembly of the function containing 0x08001B20 and check its prologue, or scan the stack for addresses in flash.

Also mention: because it's Thumb, LR bit 0 must be cleared → 0x08001B20.

Also mention the alternative: if sensor_poll was inlined into the caller, then PC = the inlined instruction inside the caller, and LR = the caller's caller. Check the ELF symbol table: `arm-none-eabi-addr2line -f -e app.elf 0x08001A3D 0x08001B21` (you can pass the raw odd values; addr2line handles the LSB? Better to pass &~1). Also note PC may need -2/-4 adjustment for precise-fault line attribution.

Also for question 2 "how do you find the caller": also mention:
- The stacked R1-R3, R12 aren't given but are on the stack; scan for return addresses.
- Use the .map file to see which function contains 0x08001B20.
- Use `arm-none-eabi-objdump -d app.elf` and grep around.
- If it's an ISR-driven path (but IPSR=0 says thread).
- Hardware: set a data watchpoint? Not needed.

Root cause: NULL sensor pointer passed to sensor_poll. Common real-world causes: `sensor_get(id)` returning NULL for an unregistered/uninitialized id, or a static array pointer not yet initialized, or use-after-free where the pointer was zeroed, or a struct passed by value incorrectly. Also could be a wild pointer from a corrupted table entry (array of sensor_t* where an entry is NULL). Fix: validate at the API boundary; don't rely on the load faulting.

Also add: BFAR = 0x00000008 tells you the offset of the faulting field: offset 8 = cb (id@0, flags@4, cb@8 on 32-bit). This confirms the base was 0 and it's the cb load. Note also that even if the cb load had succeeded, s->id at 0x0 would fault too — but the load order matters. Also note: no MPU → the address 0x8 isn't a permission fault, it's an external bus decode error (no slave responds → bus fault). That's the key: on a plain Cortex-M4 with no MPU, NULL dereference = BusFault (precise) not MemManage. With an MPU configured with region 0 as no-access, you'd get a MemManage fault with MMARVALID and DERR.

Let me also mention that BFARVALID being set and PRECISERR means it's precise → the stacked PC is the exact faulting instruction (not off by a few). For an imprecise bus fault (write buffer), the PC is unreliable and you'd need to look at where the write came from (often enabled by disabling write buffer / using DSB).

Question 4 in depth: STM32F4 memory mapping — 0x00000000 alias depends on BOOT0/boot pin configuration and is selected by the SYSCFG? Actually for STM32F4: The code region at 0x00000000 can be mapped to: main Flash memory (0x08000000), System memory (0x1FFF0000 for F4), or ITCM RAM (0x00000000 internal SRAM? Actually ITest RAM at 0x1FFF0000? Let me recall: STM32F4 memory map:
- 0x0000 0000 – 0x0001 FFFF: Code region, alias of: Main Flash memory (0x0800 0000), System memory (0x1FFF 0000 for boot from system memory), or embedded SRAM? Hmm, for STM32F4: "Embedded SRAM (0x2000 0000)" is aliased at 0x0000 0000? I don't think SRAM is aliased there. The reference manual (RM0090) Table 4 "STM32F405xx/407xx and STM32F415xx/417xx memory 1":
  - Code region 0x0000 0000-0x0001 FFFF (128 KB) — "This region is executed through ICODE" ... aliases: Boot from Flash memory region: main Flash memory at 0x08000000 aliased; Boot from System memory: system memory 0x1FFF0000; Boot from embedded SRAM: SRAM1 0x20000000? Hmm, RM0090 says: "Bit BFB (BOOT_FROM...)?" Actually the F4 has an "fpec"? There's the "STM32F4 memory map" with three possible aliases: main Flash, system memory, or embedded SRAM — selected by BOOT0/nBOOT0. I believe RM0090 Table 3 lists: Code (boot region) 0x0000 0000 – 0x0001 FFFF, and the three options: "Main Flash memory (0x0800 0000 in memory)", "System memory (0x1FFF 0000 in memory)", "Embedded SRAM (0x2000 0000 in memory)". Hmm, I think for F4 the SRAM alias does exist? Let me think: for STM32F1 the aliases are main flash, system memory, and internal SRAM. For STM32F4 (RM0090), Figure 3 "STM32F405xx/407xx and STM32F415xx/417xx memory map" shows the code bus with aliases: ITCM RAM at 0x0000 0000, external memory, and "Boot from Flash memory region / Boot from System memory region / Boot from embedded SRAM". Yes, RM0090 Figure 3 does show three possible boot sources: Flash (0x08000000), System memory (0x1FFF0000), and embedded SRAM (0x20000000). But the SRAM one: hmm, booting from SRAM on F4 — the STM32F4 does support "boot from embedded SRAM"? I recall the F4 does have that option in the memory map figure. Let me be careful and hedge: "boot from main flash (aliases 0x08000000), boot from system memory (aliases the factory bootloader ROM at 0x1FFF0000), or, depending on the device/boot config, embedded SRAM/ITCM." I'll phrase it as "typically flash or the system-memory bootloader ROM" and note the exact alias depends on BOOT pins.

Also important: after reset, VTOR points to 0x00000000, and the Cortex-M fetches SP and reset vector from 0x00000000 — that only works if 0x00000000 is aliased. That's the whole point of the aliasing.

So for the answer to Q4: No, it would not fault on the load. `ldr r3,[r0,#8]` reads physical address 0x8, which is aliased to 0x08000008 = word 2 of the vector table = the NMI_Handler entry, e.g. 0x08000 2A5 (Thumb bit set, so odd). Then `blx r3` (well, `blr r3` / `bx r3`) jumps into NMI_Handler with R0 = 0 (the id). Consequences:
- No fault at the load — silent corruption/UB. The program calls whatever function happens to be in the vector table slot.
- If NMI_Handler is the default stub (typically `while(1)` or a HAL handler that does nothing), you get a hang or an unexpected no-op and continue with a bogus return value — behavior depends on the vector table contents.
- The vector table word at offset 8 (2nd slot) is NMI. Actually offset 8 = the third word = NMI (slot index 2). Yes: [0]=initial MSP, [1]=Reset, [2]=NMI.
- Since 0x08000000+ is flash and NMI handlers are typically in flash, execution continues at a legal address but with wrong semantics → heisenbug: works on the dev board (flash alias) but the same binary is fine... hmm, actually wait: the bug is a NULL pointer, and it's a bug either way. On a device where 0x00000000 isn't mapped, you get a crash; where it is aliased, you get a wild indirect call into the vector table. That's the point: the same NULL deref bug is either a loud HardFault or a silent misexecution, depending on the memory map.
- Also if boot from system memory (bootloader), you'd jump into the ROM bootloader code with R0=0 — could do something weird (it might then wait for a boot command, or jump to a user app, etc.), or hit an undefined instruction → UsageFault.
- Also, if the flash alias were... another subtlety: the return value / subsequent code. Also, if the vector table word were 0 (e.g., if the alias were to SRAM/zeroed RAM), the branch to 0 would fault or jump to 0 with an even address → INVPC/... Branching to an address with bit0=0 causes an UsageFault (INVPC? no — branching to a non-Thumb-aligned address causes a UsageFault "INVSTATE"? Actually it causes an "Instruction fetch fault"? For Cortex-M, BLX to an address with bit[0]=0 → UsageFault with... I believe it's an INVPC or a "PC align" error reported as UsageFault/ HardFault. The ARM says: "If the address is not halfword-aligned, ... the processor takes a UsageFault (INVPC? )". Let me recall: BX/BLX to a non-halfword-aligned address → the branch is fatal: UsageFault? For Cortex-M, "Branching to an address with bit[0]=0 causes an alignment fault → UsageFault (UNALIGNED? no)". Hmm. I recall that this results in a UsageFault with... In practice, jumping to an address with the low bit clear causes a HardFault/UsageFault; the ARM describes it as causing "the PC to be loaded with an invalid value" → INVPC fault? The standard behavior: "If the target address has bit[0] == 0, the processor generates a PC alignment error → UsageFault (INVPC? no)". I'll say "a branch to an address whose bit 0 is 0 is a PC-alignment error → UsageFault (or HardFault)". Hmm, in ARMv7-M, "Branch x to a non-halfword-aligned address" — the exception is "UsageFault: INVPC"? Actually the INVPC fault is for exceptions returning with an invalid EXC_RETURN or EXC_RETURN with invalid... Let me just say "a branch to an even (non-Thumb) address traps as a UsageFault/HardFault". Safer: "an even target address is a PC-alignment fault".

Also worth noting: some STM32 parts and other vendors (and Cortex-M0+ some) map 0x00000000 to nothing → NULL derefs always fault. Also, some vendors offer options to remap (e.g., VECTTAB / VTOR) — you can set VTOR to 0x08000000 and then 0x00000000 is unmapped... no, VTOR doesn't change the alias; the alias is a bus matrix thing (ST's ICODE remap). Hmm, on STM32F4 you can't turn off the alias.

Mitigations:
1. Configure the MPU: place a region over 0x00000000–0x000FFFFF as no-access (or at least for the first KB) → NULL derefs then produce a MemManage fault with MMARVALID at the true address. Note: MPU regions must be power-of-2 size and aligned; a 1MB region at 0x00000000 is fine. But careful: on parts where the vector table lives at 0x00000000 (aliased flash) you need the vector fetch to work — instruction fetch from the alias would be blocked too. You can use PRBAR/PRLAR with execute-never + no-read? Hmm: If MPU blocks access to the alias, then the initial vector fetch at reset fails → lockup. Actually, the MPU is disabled at reset, so the vector fetch during reset works before the MPU is enabled. Once you enable the MPU with a no-access region at 0x00000000, the reset vector fetch has already happened, and subsequent vector fetches would be redirected by VTOR to 0x08000000. So you must set VTOR = 0x08000000 before/when enabling the MPU. Good practical tip. Actually careful: for exception entry the core reads the vector from VTOR, so set VTOR first.
2. Enable BusFault + MemManage at reset for precise trapping and early diagnosis (also enables BFARVALID capture).
3. Use hardening: -Wall/-Werror, null checks, static analysis (Coverity/cppcheck), MISRA, unit tests with fault injection, assert(s != NULL), or design the API so NULL isn't representable (return sensor_t by value or use an index/ID + array).
4. Add a HardFault handler that dumps registers (the very dump we're reading), plus a compile-time "stacked PC in flash?" check.
5. Consider a watchdog since silent misexecution is worse.

Also worth noting for Q4: On STM32F4 with the alias, reading [0x8] gives the NMI vector. But note that the compiler might have loaded s->id too. Whatever.

Also: what about the STM32F4's "flash aliasing at 0x00000000 means the same bug faults there?" — Answer: the load doesn't fault (no bus error, since the alias decodes), so no HardFault; instead you get a wild indirect call. But there is a nuance: if the struct pointer were NULL and the code then wrote to it, you'd corrupt the vector table if the alias were to SRAM (writes to flash alias don't take effect / write to flash requires unlock and would fault or be ignored). Actually writing to 0x08000000 when it's aliased at 0x00000000 — the write goes to flash; without unlocking, the flash controller returns... typically it's ignored or causes a bus error/wrong write. Hmm, on STM32, writing to flash while locked → the write is ignored (no fault) I believe (WRPROT error flag in FLASH_SR). So a `s->flags = x` write with s=NULL would be silently dropped. Interesting nuance but optional. I'll mention briefly.

Also, mention that the fault's BFAR would be 0x00000008 — on a device with 0x00000000 unmapped, note that some Cortex-M devices return a bus error for unmapped regions (default slave/decode error), which is what we have here.

Now, structure the answer:

**0. Quick read of the dump** (one paragraph)

**1. Bit-by-bit decode** — table for HFSR and CFSR, including the fields that are clear (and why that matters: MMFSR=0 → no MPU; UFSR=0 → not unaligned/div0; IMPRECISERR clear → precise).

Then a note about HFSR: 0x40000000 = VECTTBL, FORCED (bit 25) clear — inconsistent with a plain escalation; discuss (sticky bits, transcription, or the fault occurred during exception entry). Actually, wait. Let me think about whether VECTTBL could be legitimately set here with a plausible story: Suppose the fault happened while the core was in Thread mode; the HardFault is taken; during HardFault entry, the core pushes registers to MSP. If MSP itself is bad (e.g., stack pointer in a region that faults), then STKERR + VECTTBL. But then CFSR would show STKERR (bit 12), not PRECISERR. Unless... hmm, both PRECISERR from the original fault AND VECTTBL from a failed stacking? If the original precise bus fault happened while pushing... no.

Alternatively: consider a nested scenario: BusFault enabled → BusFault handler → while in the BusFault handler, another fault... no.

I'll present: "the two set fields tell slightly contradictory stories; the CFSR/BFAR/PC story is coherent (precise data bus error on the cb load in thread mode), while VECTTBL is not explained by it. In practice I'd expect HFSR = 0x02000000 (FORCED). Check whether your dump routine clears HFSR/CFSR — these are sticky, W1C registers, so a stale VECTTBL from an earlier event (e.g., a failed vector fetch when VTOR pointed into a peripheral region, or a stack push that hit a fault) can still be set."

That's the kind of expert nuance that's valuable. But I shouldn't belabor it; keep it as a short "sanity check" note. Actually, since the question explicitly asks "decode every set bit", I must decode VECTTBL and explain what it means. And for #3 I should answer both: the general mechanism (disabled BusFault → escalation, FORCED) and note that with only VECTTBL set, the escalation would be via the vector-table/exception-entry path. Hmm — Actually! Here's a thought: maybe the intended story is: the fault escalated to HardFault, and while entering HardFault... no.

Hmm, wait. Let me reconsider: Is there a scenario where a NULL deref in thread mode gives VECTTBL? Suppose the fault happens, and then the HardFault entry requires reading the vector from VTOR at 0x00000000 + 0x3C... if the device has nothing mapped at 0x00000000 (as stated: "no memory mapped at 0x00000000–0x00FFFFFF"), and VTOR is still 0 (default!) because the app never set VTOR... then the HardFault vector fetch itself would fail → VECTTBL → and since a hard fault during hard fault entry → Lockup. But BFAR would be the vector address (0x3C), not 0x8. And BFAR=0x8 with PRECISERR set... Hmm, but interesting: if VTOR = 0 and 0x00000000 is unmapped, then how did the program even run? The reset vector fetch at 0x00000000 would fail → the chip wouldn't boot. So VTOR must have been set to 0x08000000 early (standard). Unless the app runs from a debugger with the vectors preloaded... Right, on a real part with nothing at 0x00000000, you must set VTOR = 0x08000000 in the startup code (or use the linker's flash config). Fine.

OK, so a consistent story for VECTTBL: not available. I'll go with the "sticky/typo" explanation but keep it crisp, and I'll present the canonical answer for #3 (BusFault disabled by default → escalation; plus priority and exception-entry rules) since that's clearly what's being probed.

Let me now also double-check CFSR bit numbering one final time using a known real-world example: A classic STM32 null-pointer HardFault dump: CFSR = 0x00008200 → BFARVALID + PRECISERR. Yes, I've definitely seen 0x00008200 in STM32 forum posts about null pointer derefs. Great, that confirms the decode. And HFSR for those is usually 0x40000000? Hmm! Actually, hmm, I have a vague memory of STM32 dumps showing "HFSR: 0x00000000"? Let me think about what a real STM32F4 null-deref gives: SHCSR.BUSFAULTENA = 0 → BusFault disabled → escalate to HardFault → HFSR.FORCED = 1 (0x02000000), CFSR = BFARVALID|PRECISERR = 0x00008200. So HFSR should be 0x02000000. But the question says 0x40000000. Many blog posts about HardFault debugging on STM32 show `HFSR = 0x40000000`? Hmm... Actually! I recall that on some parts, when the escalation happens, both... no.

Hmm, hold on. Maybe I should reconsider: is FORCED bit 30 in some documentation? Let me recall the ARMv7-M TRM HFSR field layout precisely:

HFSR: 
- [30] VECTTBL
- [25] FORCED
- [16] DEBUGEVT

I'm quite sure because I remember CMSIS macros SCB_HFSR_VECTTBL_Pos = 30 and SCB_HFSR_FORCED_Pos = 25. Also I recall reading "HFSR = 0x02000000 (FORCED)" in debugging writeups. And also "HFSR = 0x40000000 (VECTTBL)" appearing in writeups about stack overflow / bad VTOR. Yes — VECTTBL = 0x40000000 appears in Cortex-M hard fault guides for "vector table read error" e.g. when VTOR is misconfigured or during a failed exception entry.

Hmm, but there are also many blog posts (e.g., the famous "HardFault demo" by FRIED, or embedded in-depth) that print HFSR... I'm going with my decode and flagging the inconsistency. That's the intellectually honest and most useful answer. I'll be diplomatic: "Note: as given, HFSR has VECTTBL set and FORCED clear, which is internally inconsistent with a plain NULL-deref escalation; you'd expect 0x02000000. Both possibilities matter, so here's the decode of each and what to check."

Actually, wait. Let me consider one more scenario that would make it fully consistent, because that would be a great insight: What if the fault is a *precise bus error* and the HardFault is escalated, and the *stacked context* is from before... no.

What about: the faulting instruction is in thread mode; the HardFault handler is entered; the handler itself does something that reads the vector table? No.

What about: the app uses a MPU region and... no, MMFSR=0.

What about: The original fault occurred during exception entry of an interrupt whose stack push failed? Then stacked regs wouldn't be from the faulting instruction.

OK. One more: Could this be a "vector table read" fault where the core tried to fetch the HardFault vector? If VTOR were pointing at, e.g., 0x1FFF0000 (system memory, unreadable? it's readable) ... no.

Final answer structure. I'll use headers and tables, keep it dense but readable. Length: this is a meaty technical question; a thorough answer ~800-1200 words with tables. Let's write it.

Also include concrete commands:
```
arm-none-eabi-addr2line -e build/app.elf -f -i -C 0x08001A3C 0x08001B20
arm-none-eabi-objdump -d --start-address=0x08001B10 --stop-address=0x08001B30 app.elf
```
And GDB: `x/32xw $msp`, `info frame`, `p/x (*(sensor_t**)0x...)`.

Also mention: check whether sensor_poll got inlined (look for `bl 0x08001A3C`? no — if inlined, there's no bl). Search the disassembly for the call site: `objdump -d | grep -n "1a3" `... The caller's return address 0x08001B20 should immediately follow a `bl <sensor_poll>` or, if inlined, be a few bytes after the inlined ldr. Good detail.

Also, for finding the caller when the frame is a tail call or the function is a leaf... fine.

One more thing for #2: how to find *why* s was NULL: inspect the caller's disassembly to see where R0 came from (the instruction before the `bl`), e.g., `ldr r0, [r4]` etc.; or reproduce with a data watchpoint / conditional breakpoint; or add a defensive assert and rebuild to catch it in a controlled environment.

For #3 also mention: HardFault cannot be disabled; it's the "catch-all". Escalation rules list:
1. Configurable fault disabled in SHCSR (default at reset: all three disabled).
2. Fault enabled but its exception is masked because the current priority is >= target priority (e.g., fault taken from an ISR at equal/higher priority, or in the same priority group so it can't preempt), or the target handler's activation is pending/blocked.
3. Fault occurs during exception entry/exit (vector fetch or (un)stacking) → HardFault with VECTTBL; if it occurs while in HardFault → Lockup.
4. On Armv8-M, SecureFault escalation.
Also note: MemManage/BusFault escalation happens even if the priority allows, per above; and a fault with a disabled handler is *always* escalated regardless of priority.

To get BusFault instead: SCB->SHCSR |= SCB_SHCSR_BUSFAULTENA_Msk; and optionally set BFARVALID... Also for precise diagnosis, ensure the write buffer is off (STM32F4 has no write buffer? Cortex-M4 with the "write buffer" for... M4 has an optional write buffer? Cortex-M7 has one; M4 doesn't need one for normal memory but has an "instruction/data" ... The M4 does have a write buffer? Actually Cortex-M4 does not implement a write buffer for strongly-ordered/peripheral? Hmm: Cortex-M4 does have a write buffer? I believe Cortex-M0+/M3/M4 do not have a write buffer (the M7 and M33 do; and some implementations). Actually the Cortex-M4 TRM mentions "The write buffer" — hmm, I think Cortex-M4 does have a write buffer for buffering AHB/APB writes to improve performance? Let me recall: Cortex-M3 TRM mentions "write buffer" ... I'm not certain. Imprecise bus errors on Cortex-M4 typically arise from writes to peripheral/bus regions with buffering in the bus matrix, or from AXI/AHB bridges, not from the M4 core itself. Safer: "imprecise errors come from posted writes through a bus matrix/FPU or external bus; if you get IMPRECISERR, the stacked PC is not the culprit."

Fine, I'll keep that as a parenthetical.

Now Q4 details: Let me get the vector-table offset right: 0x08000008 = word index 2 = NMI handler address (with Thumb bit set, so it's like 0x08000A6D). Also mention STM32CubeMX default NMI_Handler is `while (1)` inside `/* USER CODE BEGIN ... */` — actually default generated:
```c
void NMI_Handler(void)
{
  /* USER CODE BEGIN NonMaskableInt_IRQn 0 */
  /* USER CODE END NonMaskableInt_IRQn 0 */
  /* USER CODE BEGIN NonMaskableInt_IRQn 1 */
  while (1)
  {
  }
  /* USER CODE END NonMaskableInt_IRQn 1 */
}
```
Yes. So the likely observed symptom: a silent hang (or watchdog reset), not a HardFault — the classic "heisenbug" where the fault shows up as a freeze or as bizarre behavior, and if you then attach a debugger you see the PC spinning in NMI_Handler with no fault flagged. Also note if boot from system memory (BOOT0=1), 0x00000000 aliases the factory bootloader in system memory → you'd jump into bootloader code with R0 = 0.

Also add: this is exactly why "works on my dev board / different part" and why NULL checks + MPU hardening matter. Also mention that on STM32F4 the alias is fixed by boot config, not by VTOR; VTOR only changes where the core looks for vectors, not what's decoded at 0x00000000.

Alright, also should I mention: even on STM32F4, `s->cb(s->id)` with s=NULL would jump into the vector table with R0=0 and then... the NMI handler runs, possibly clobbers nothing, returns to 0x08001B22 as if the call returned → sensor_poll "returns" normally → program continues with garbage. That's the "silent" case. Good.

Write the answer now. Use tables for decode. Keep it organized with the 4 questions. Add a short "TL;DR / verdict" at top maybe.

I'll include a compact table for CFSR/HFSR bits and note cleared fields.

Also note R0=0x00000000 is the base pointer for `s` — consistent with the compiler having loaded s into r0 before the call (first arg in r0). And that the faulting access is `cb` at offset 8 → also tells you the ABI/layout: id@0, flags@4, cb@8, sizeof=12.

Let me write it.
</thinking>

## Verdict up front

`s == NULL`. The `ldr r3, [r0, #8]` is the load of `s->cb` (offset 8) with base 0, i.e. a read of absolute address **0x00000008**. Nothing decodes there → **precise data bus error**. Because bus fault isn't enabled at reset, it lands in HardFault. Everything else in the dump is consistent with that; one bit of `HFSR` is not (see §3).

---

## 1. Bit-by-bit decode

### HFSR = 0x40000000 → bit 30

| Bit | Name | Set? | Meaning |
|---|---|---|---|
| 30 | **VECTTBL** | **1** | Bus error during **exception vector fetch / (un)stacking** during exception entry or exit. |
| 25 | FORCED | 0 | A configurable fault (MemManage/BusFault/UsageFault) was escalated to HardFault. |
| 16 | DEBUGEVT | 0 | External debug event. |

### CFSR = 0x00008200 (MMFSR = bits[7:0] = 0x00, BFSR = bits[15:8] = 0x82, UFSR = bits[31:16] = 0x0000)

| Bit | Field | Set? | Meaning |
|---|---|---|---|
| 15 | **BFARVALID** | **1** | `BFAR` holds the faulting address → 0x00000008 is meaningful. |
| 9 | **PRECISERR** | **1** | **Precise** data bus error: the access that caused it is the one identified by the stacked PC. No write-buffer slop. |
| 10 | IMPRECISERR | 0 | Not a posted/deferred write error → stacked PC is trustworthy. |
| 12/11 | STKERR / UNSTKERR | 0 | Exception push/pop did **not** fault. |
| 8 | IBUSERR | 0 | Not an instruction-fetch (prefetch) error. |
| 1 | DACCVIOL, 0 IACCVIOL, 7 MMARVALID | 0 | No MPU involvement — unsurprising, the MPU is off by default. Address 0x8 fails at the **bus decode** level, not a permission check. |
| 24 UNALIGNED, 25 DIVBYZERO, 16–19 | UFSR | 0 | Not an unaligned access, not divide-by-zero, not INVSTATE/INVPC/UNDEFINSTR/NOCP. |

### Corroborating registers

- **BFAR = 0x00000008** = `offsetof(sensor_t, cb)` (id@0, flags@4, cb@8, sizeof=12) with base 0 → confirms base pointer 0 and confirms the faulting access is the `cb` load, not the `id` load at 0x0.
- **R0 = 0x00000000**: first argument (`sensor_t *s`) still live in r0 → `s = NULL`.
- **PC = 0x08001A3C**: exact faulting instruction (valid because PRECISERR, not IMPRECISERR).
- **LR = 0x08001B21**: odd → Thumb. Real return address = **0x08001B20**.
- **xPSR = 0x21000000**: IPSR (bits[9:0]) = **0 → Thread mode**, no active exception; bit 24 (T/Thumb) always 1; bit 29 = C (carry, harmless leftover from a previous ALU op). So this faulted in main-line code, not in an ISR — and since we're in Thread mode, the stacked LR is a genuine return address, not an EXC_RETURN.

---

## 2. Root cause and finding the caller

**Root cause:** `sensor_poll()` was called with a NULL pointer (unregistered/uninitialised sensor ID, a table entry that was never filled in, or use-after-free where the slot was zeroed). There is no defensive check on the entry path.

**Finding the caller — LR is the answer, with two caveats:**

```
caller return address = LR & ~1 = 0x08001B20
```

1. **Caveat A — inlining.** If `sensor_poll()` was inlined, PC belongs to the *caller* and LR is the caller's caller. Check the symbol table: `addr2line` on PC will tell you whether 0x08001A3C still maps to `sensor_poll`.
2. **Caveat B — tail calls / `blx`.** If the caller ended with `bx r3`-style tail-calling, LR is one frame further out.

Concrete workflow:

```bash
arm-none-eabi-addr2line -e build/app.elf -f -i -C 0x08001A3C 0x08001B20
arm-none-eabi-objdump -d --start-address=0x08001AF0 --stop-address=0x08001B40 app.elf
```

In the disassembly, look a few bytes before 0x08001B20 for `bl <sensor_poll>`; the instructions feeding **r0** there show where the NULL came from (`ldr r0,[r4]`, a `sensor_get(id)` return value, etc.). That's usually the whole story.

Then unwind the rest of the chain manually:

- Scan the stacked frame on **MSP** (Thread mode → MSP, assuming no RTOS): `x/32xw $msp`. Any word in the 0x0800_0000–0x080F_FFFF range with bit0 set is a candidate saved LR; filter against function boundaries from the `.map`.
- GDB: `info symbol 0x08001B20`, `list *0x08001B20`.
- If frames are omitted (`-fomit-frame-pointer`) there is no unwind table on bare metal, so either rebuild with `-fno-omit-frame-pointer` for future dumps or accept the scan.

**Fix at the API boundary**, not by adding a `if (s)` inside `sensor_poll` alone — that just converts a crash into a silent no-op. Prefer an API that cannot express "no sensor" (return an error code, or pass an index into a fixed table), plus `assert(s)`/static analysis, since the caller is the actual defect.

---

## 3. Why HardFault and not BusFault

The mechanism is **escalation**, and it's the default state of the chip:

- At reset, `SCB->SHCSR` has `MEMFAULTENA(16) = BUSFAULTENA(17) = USGFAULTENA(18) = 0`. **All three configurable faults are disabled.** A fault whose handler is disabled is not taken — it is routed to HardFault, and `HFSR.FORCED` is set. This is why almost every "NULL pointer on a bare Cortex-M" dump shows up as HardFault with a populated CFSR.
- Other escalation paths, even with the handler enabled:
  - The fault is raised at a priority that cannot be preempted by that handler (equal/higher current priority, or target activation already pending) → HardFault.
  - The fault occurs **during exception entry/exit** — vector fetch or stacking/unstacking → HardFault with **`HFSR.VECTTBL`**; if that happens while already in HardFault, you get **Lockup**, not a fault handler.
  - Armv8-M: SecureFault escalation.
- HardFault itself is unmaskable and un-prioritised; it is the catch-all.

To get an actual BusFault handler next time:

```c
SCB->SHCSR |= SCB_SHCSR_BUSFAULTENA_Msk;   // and MEMFAULTENA/USGFAULTENA as desired
```

**Now the sanity check on your dump.** As written, `HFSR = 0x40000000` has **VECTTBL set and FORCED clear** — that is internally inconsistent with the rest of the evidence. A NULL-deref escalation should read `HFSR = 0x02000000` (FORCED) with `CFSR = 0x00008200`. VECTTBL means a bus error on the *vector* fetch or on register (un)stacking, which would set `BFSR.STKERR/UNSTKERR` and give you a `BFAR` pointing at a vector slot, not at 0x8. Two likely explanations, both worth checking before you trust the dump:

1. **Transcription/bit confusion** — 0x40000000 vs 0x02000000 is an easy mix-up in a hand-rolled dump routine.
2. **Sticky status bits.** HFSR/CFSR are **write-1-to-clear**. If your handler (or the bootloader) doesn't clear them, a much earlier, unrelated VECTTBL event — e.g. VTOR briefly pointing somewhere unreadable, or one bad stack push — stays set forever and pollutes every subsequent report. Clear HFSR/CFSR at the end of the handler, and print them *before* any code that could touch the stack/VTOR.

Everything else (BFARVALID+PRECISERR, BFAR=0x8, PC on the `cb` load, R0=0, IPSR=0) is a single coherent story. Trust that one.

---

## 4. Same bug on an STM32F4 (flash aliased at 0x00000000)

**No — the load does not fault.** That's the dangerous part.

On STM32F4, `0x00000000` is aliased by the code bus to whatever the boot configuration selects — normally **main flash at 0x08000000** (this is also how the reset vector fetch works before `VTOR` is programmed), or **system memory / the factory bootloader at 0x1FFF0000**, or (on parts/configs that support it) embedded SRAM. `VTOR` changes where the core *looks for vectors*; it does not change what the bus decodes at 0x00000000.

So, with the flash alias:

```
ldr r3, [r0, #8]   →  reads 0x08000008  =  word 2 of the vector table  =  NMI_Handler | 1
blr  r3            →  branches into NMI_Handler with R0 = s->id = 0
```

What you actually get instead of a fault:

- **No exception at all.** No HardFault, no BusFault, nothing in CFSR. The indirect call goes to whatever happens to sit in vector slot 2.
- With ST's CubeMX default, `NMI_Handler` is effectively `while (1) {}` → the symptom is a **silent hang** or a **watchdog reset** with no fault evidence anywhere. Classic un-debuggable "the board just stops".
- Or it *returns*: `NMI_Handler` runs and returns to `0x08001B22`, `sensor_poll()` "succeeds", and execution continues with a bogus result → data corruption / heisenbug that vanishes under a debugger.
- If boot pins put the alias on **system memory**, you branch into the ROM bootloader with `R0 = 0` — arbitrary, device- and bootloader-version-dependent behaviour.
- Note the write case too: `s->flags = x` with `s = NULL` would target 0x08000004. Flash is not writable while locked, so the write is silently dropped (FLASH_SR wrong-write/ protection flag) rather than faulting — again, no diagnostic.
- The one way it *would* still trap: if the fetched word were even (bit0 clear, e.g. aliasing zeroed RAM), the branch target is not Thumb-aligned → PC-alignment fault. But you don't control that; the vector table usually has bit0 set.

**Practical consequences**

- The *same* NULL-pointer bug is a loud HardFault on one part/memory map and silent misexecution on another. "It didn't crash on the STM32" is not evidence of correctness.
- You can make it loud again by turning on the **MPU**: set `VTOR = 0x08000000` first, then configure a region over `0x00000000` as no-access. Any NULL deref then raises a **MemManage** fault with `MMFSR.DERR + MMARVALID` and the true address in `MMAR`, instead of reading the vector table. (Order matters: the reset vector fetch happens before the MPU is enabled, and after that the core uses `VTOR`, so the alias is no longer on the critical path.)
- Also enable BusFault/MemManage handlers explicitly at startup so fault status is captured rather than escalated, and make your HardFault handler clear HFSR/CFSR after dumping (see §3).