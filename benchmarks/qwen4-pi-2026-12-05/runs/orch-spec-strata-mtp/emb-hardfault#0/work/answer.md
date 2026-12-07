# HardFault decode: HFSR = 0x40000000, CFSR = 0x00008200

## 1. HFSR = 0x40000000

Only **bit 30** is set: **FORCED** (ARMv7-M HFSR name).

- **HFSR bit 30 = FORCED**: the HardFault was *forced*, i.e. it is not a fault that occurred directly in HardFault context but an **escalated** fault. Per ARMv7-M, escalation to HardFault happens when one of the configurable faults (MemManage, BusFault, or UsageFault) is **disabled** in `SHCSR` (`MEMFAULTENA`/`BUSFAULTENA`/`USGFAULTENA` = 0, so there is no handler to take), or when the configured fault **cannot be taken due to priority** — e.g. its activation priority is not higher than the current execution priority (governed by `PRIMASK`, `FAULTMASK`, or `BASEPRI`), or it occurred inside a handler whose priority is equal to or higher than the fault's. In either case the fault escalates to HardFault. Which configurable fault escalated is identified by the CFSR below.

All other HFSR bits (VECATT 29, DEBUGEVT 28, etc.) are clear.

## 2. CFSR = 0x00008200

The CFSR is three sub-registers:

| Sub-register | Bit range | Value here |
|---|---|---|
| **MMFSR** (MemManage) | bits [7:0]   | `0x00` — **all zero** |
| **BFSR** (BusFault)   | bits [15:8] | `0x82` |
| **UFSR** (UsageFault) | bits [31:16] | `0x00` — **all zero** |

**MMFSR = 0x00 and UFSR = 0x00 are entirely zero**: no MemManage fault (no MMARVALID/MMFARVALID issue, no permission violation) and no UsageFault (no undefined instruction, invalid state, etc.).

**BFSR = 0x82 = `1000 0010b`** → two bits set:

- **BFSR bit 7 = BFARVALID** (CFSR bit 15): the address of the faulting bus access was captured and stored in **BFAR**, and BFAR is valid.
- **BFSR bit 1 = PRECISERR** (CFSR bit 9): a **precise bus error** — a bus error occurred **on a load or store** (data access), and the processor has recorded the exact faulting address.

(BFSR bit 0 IMPRECISERR is clear, as are the other BFSR bits: VECTTBL/UNSTK, DISERR0/1, BFEVENT.)

So the CFSR says: a **precise data bus fault**, address recorded in BFAR.

## 3. Which address register is valid?

**BFAR = 0x20030000 is the valid address**, because the **BFARVALID** flag (BFSR bit 7 / CFSR bit 15) is set. BFARVALID is the only flag that guarantees the contents of BFAR correspond to the faulting access.

**MMFAR must be ignored.** Its validity flag, **MMFARVALID** (MMFSR bit 7 / CFSR bit 7), is **clear** (the whole MMFSR is 0x00), so MMFAR holds no meaningful information. On Cortex-M4 (and ARMv7-M generally), **MMFAR and BFAR are the same physical register** — the architecture permits the two address registers to be banked or shared, and the Cortex-M4 implementation shares one address register for both. That is simply why reading MMFAR returns 0x20030000 as well; it does **not** indicate a MemManage fault.

## 4. The faulting access

- **Address**: **0x20030000** (from BFAR, valid via BFARVALID).
- **Type**: a **precise error** (BFSR.PRECISERR = 1), i.e. an attempted **load or store to data** (not an instruction fetch — that would be a different fault signature).
- **Precise ⇒ stacked PC is exact**: because the error is precise, the **stacked PC in the exception frame points to the exact instruction** that performed the offending load/store — no instruction-skew. (For an imprecise error, IMPRECISERR, the stacked PC would *not* reliably identify the instruction.) Execution will resume or be debugged from that instruction directly.

## 5. 0x20030000 vs. the memory map — likely cause

The part has **192 KB of SRAM at 0x20000000**:

- 192 KB = 192 × 1024 = **0x30000** bytes.
- SRAM range: **0x20000000 … 0x20030000 (exclusive)**; last valid byte = **0x2002FFFF**.

**0x20030000 is exactly the first address past the end of SRAM.** A precise bus fault there means the core tried to read/write at or beyond the top of RAM — a classic **memory-overrun off the end of SRAM**. Note that the fault registers do **not** record the access size: BFAR gives the address only, so you cannot tell from these registers whether the access was byte, halfword, or word sized (or which direction relative to the boundary).

### Plausible concrete scenarios and how to confirm

1. **Access at the initial stack-top value** — note the initial MSP (vector-table word 0, the `_estack`/`__initial_sp` symbol in the linker script) is usually placed at exactly **0x20030000**, the end of SRAM. The Cortex-M stack is **full-descending**: the first push writes 0x2002FFFC–0x2002FFFF, and overflow walks to *lower* addresses — but the boundary is hit from the *other* side when SP is at the initial top value. If `SP` already equals 0x20030000 (empty stack), then a **POP** or an **SP-relative load** (`LDR Rx, [SP, #n]`, `LDM`, etc.) accesses 0x20030000 itself. The main stack-related ways to reach this address are therefore **stack underflow** — more pops than pushes (e.g. mismatched push/pop in hand-written assembly, or a corrupted return path that unwinds/pops the wrong number of registers) — or a function reading **stack-passed arguments / the caller frame above the initial SP**. Less commonly: a routine that loads SP from a saved/corrupted value and accesses through it, code that dereferences the vector table's initial-SP word as a pointer, or a stack-usage/paint routine that computes `stack_top + n` and writes there. *Confirm*: check the stacked SP in the exception frame — underflow shows an SP at or very near 0x20030000 (at/above the initial SP for underflow); disassemble the stacked PC and check whether the faulting instruction is a `POP`/`LDM` or an `LDR ..., [SP, #n]` reading above the stack top; also check whether its address instead comes from a register holding `_estack`/0x20030000; check the map file for the initial-SP/`_estack` value; set a DWT watchpoint on 0x20030000 to catch the writer.
2. **Buffer/heap overrun upward** — a `malloc`/array write past the end of a buffer located near the top of RAM (or a `.bss`/heap region sized larger than physical RAM). *Confirm*: inspect the map file for what section occupies addresses near 0x20030000; find the faulting instruction in the stacked PC and check the buffer/pointer involved; enable heap/`printf` overflow checking or use a bounds-checked allocator; watch with DWT data-address comparator on 0x2002FFFC–0x20030000.
3. **Linker-script / memory-layout mismatch** — the linker script declares more RAM than exists (e.g. 256 KB region on a 192 KB part), so initialized data or a section is placed above 0x2002FFFF; startup copy or access to those symbols faults. *Confirm*: compare the linker script's RAM LENGTH against the device datasheet; check the map file for any section whose address+size crosses 0x20030000; verify startup data-copy destination ranges.

### Reading the registers and stacked PC in a HardFault handler

```c
#include <stdint.h>

typedef struct {                       /* exception frame pushed by the core */
    uint32_t r0, r1, r2, r3, r12, lr, pc, xpsr;
} stack_frame_t;

void hard_fault(uint32_t *frame, uint32_t exc_return)
{
    volatile uint32_t *scb_cfsr = (uint32_t *)0xE000ED28;
    volatile uint32_t *scb_hfsr = (uint32_t *)0xE000ED2C;
    volatile uint32_t *scb_bfar = (uint32_t *)0xE000ED38;
    volatile uint32_t *scb_mmfar= (uint32_t *)0xE000ED34;

    uint32_t cfsr = *scb_cfsr;
    uint32_t hfsr = *scb_hfsr;
    uint32_t bfar = *scb_bfar;
    uint32_t mmfar= *scb_mmfar;       /* same register as BFAR on M4 */

    (void)mmfar;
    uint32_t bfsr = (cfsr >> 8) & 0xFF;
    uint32_t precise  = (bfsr >> 1) & 1;   /* BFSR.PRECISERR  */
    uint32_t bfar_ok  = (bfsr >> 7) & 1;   /* BFSR.BFARVALID  */

    uint32_t fault_pc = frame[6];         /* stacked PC (exact if precise) */
    /* frame (the pointer above) is the SP *after* stacking; the SP at the
       time of the fault is frame + 0x20 (+4 if xPSR bit 9 = 1, alignment
       padding; + 0x68 total for an extended FP frame, EXC_RETURN bit 4 = 0) */

    (void)precise; (void)bfar_ok; (void)fault_pc;
    for (;;) { }   /* debugger here: inspect hfsr, cfsr, bfar, fault_pc */
}

/* Handler entry: `naked` is essential — without it GCC may emit a prologue that
   pushes registers and adjusts SP/LR before the `tst lr, #4`, corrupting the
   EXC_RETURN value in LR and the stack-pointer selection. */
__attribute__((naked)) void HardFault_Handler(void)
{
    __asm volatile
    (
        "tst   lr, #4                 \n"   /* EXC_RETURN bit 2: 0 = MSP, 1 = PSP */
        "ite   eq                     \n"
        "mrseq r0, msp                \n"   /* frame address */
        "mrsne r0, psp                \n"
        "mov   r1, lr                 \n"   /* EXC_RETURN itself */
        "b     hard_fault             \n"
    );
}
```

Note on the frame: for a **precise** bus fault, `frame[6]` (the stacked PC) is the exact faulting load/store instruction; `frame[5]` is the stacked LR. The frame pointer passed to the handler is the SP ***after*** stacking, not the SP at the time of the fault: the faulting SP is the frame address **+ 0x20** (the eight-word basic frame), **+ 4** if xPSR bit 9 indicates the alignment padding word was pushed, and **+ 0x68 total (0x20 + 0x48)** for an extended floating-point frame (EXC_RETURN bit 4 = 0).

## Summary

- **HFSR.FORCED (bit 30)**: a configurable fault (MemManage/BusFault/UsageFault) escalated to HardFault — because it is **disabled** in `SHCSR`, or cannot be taken due to priority (PRIMASK/FAULTMASK/BASEPRI or an equal/higher-priority active handler).
- **CFSR.BFSR = 0x82**: **PRECISERR** (bit 1 → CFSR 9) + **BFARVALID** (bit 7 → CFSR 15); MMFSR and UFSR are all zero.
- **BFAR = 0x20030000** is the valid faulting data address; MMFAR merely mirrors it (shared register) and is invalid.
- A **precise load/store** to **0x20030000** — the first address **past** the 192 KB SRAM ending at 0x2002FFFF (access size is not recorded in the fault registers) ⇒ an overrun (buffer/heap, initial-stack-top access, or linker-script mismatch) just beyond the top of RAM; the stacked PC pinpoints the exact instruction.