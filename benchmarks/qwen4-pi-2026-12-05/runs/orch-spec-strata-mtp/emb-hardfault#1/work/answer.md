# Cortex-M4 HardFault Decode: HFSR = 0x40000000, CFSR = 0x00008200, BFAR = MMFAR = 0x20030000

## 1. HFSR = 0x40000000

0x40000000 = 2^30, so exactly **one bit is set**:

| Bit | Name | Meaning |
|----|------|---------|
| 30 | **FORCED** | **Forced hard fault**: a configurable fault (MemManage, BusFault, or UsageFault) was **escalated to HardFault**. This is the bit that is set here — see the interpretation below. |

All other HFSR bits are 0:

- Bit 31 **DEBUGE** = 0 — this is not a debug event.
- Bit 1 **VECTTBL** = 0 — there was **no** bus error on a vector-table read during exception processing, so exception entry (vector fetch, register stacking) completed cleanly. The fault happened in normal program execution, not in exception entry.

**Interpretation.** CFSR carries a *BusFault* status (PRECISERR + BFARVALID, see §2). HFSR.FORCED = 1 means that BusFault was not taken as its own exception but was **escalated to HardFault**. That escalation happens when the corresponding fault handler is **disabled** — `SCB->SHCSR.BUSFAULTENA = 0`, which is the reset/default state, since MemManage, BusFault and UsageFault are all disabled by default — **or when its enable bit is set but its priority is insufficient** (its priority number is not aggressive enough to take the exception, so the core reroutes the fault to HardFault, which always has effectively the highest priority). In short: this is a genuine precise BusFault whose dedicated handler was disabled (or too low-priority to be taken), landing here as a HardFault.

## 2. CFSR = 0x00008200

CFSR layout: MMFSR = bits [7:0], BFSR = bits [15:8], UFSR = bits [31:16].

Splitting 0x00008200:

- **MMFSR = 0x00** — **zero**: no MemManage faults (no IACCVIOL/DACCVIOL, no stacking errors, and **MMARVALID (MMFSR bit 7, CFSR bit 7) = 0**, so MMFAR is *not* valid).
- **BFSR = 0x82** — two bits set (BFSR is only 8 bits wide, CFSR[15:8]):
  | CFSR bit | BFSR bit | Name | Meaning |
  |----------|----------|------|---------|
  | 9  | 1 | **PRECISERR** | **Precise** data bus error: the bus error was reported synchronously on a data access, so the stacked PC points exactly at the faulting instruction. |
  | 15 | 7 | **BFARVALID** | The contents of BFAR are valid: BFAR holds the faulting data address. |
  All other BFSR bits are 0: **IBUSERR** (BFSR bit 0 = CFSR bit 8), **IMPRECISERR** (bit 2 / CFSR 10), **UNSTKERR** (bit 3 / CFSR 11), **STKERR** (bit 4 / CFSR 12), **UNLSTKERR** (bit 5 / CFSR 13), **LSPERR** (bit 6 / CFSR 14). In particular **STKERR = 0**: exception register stacking did **not** fault.
- **UFSR = 0x0000** — **zero**: no UsageFault (no UNDEFINSTR, INVSTATE, INVPC, NOCP, UNALIGNED, DIV_0_TRP, etc.).

So CFSR = 0x00008200 = BFARVALID | PRECISERR only.

## 3. Which address register is valid?

**BFAR is valid** — CFSR bit 15 (BFARVALID) = 1. **MMFAR is not valid** (MMFSR bit 7 MMARVALID = 0), yet it reads the same value 0x20030000 because on Cortex-M4 **MMFAR and BFAR are hardware aliases of the same physical register**: whenever any fault writes an address it goes into that one register, and the MMARVALID/BFARVALID flags tell you which fault status it belongs to. Here the write came from the bus-fault unit, so it is meaningful only as a BFAR.

## 4. The faulting access

- **Address:** 0x20030000, a **data** access (PRECISERR, not IBUSERR).
- **Precise** ⇒ the stacked PC (in the exception frame) is the address of the exact load/store instruction that attempted the access; no PC fudging as with IMPRECISERR.
- **Relation to SRAM:** 192 KB = 192 × 1024 = **0x30000** bytes. SRAM spans 0x20000000 … 0x20000000 + 0x30000 − 1 = **0x2002FFFF**. The faulting address **0x20030000 is exactly the first byte past the end of SRAM** — an out-of-bounds access just beyond the RAM region, which the bus fabric rejects.

## 5. Likely cause and confirmation

Note what the registers rule **out** first:

- **Not a stack overflow.** The Cortex-M stack is **full-descending** and normally starts at the *top* of RAM — the vector table's first word is the initial SP 0x20030000 (`_estack`), which legitimately points one-past-the-end as the initial stack top. An ordinary stack overflow grows **downward** toward 0x20000000, so it can never reach 0x20030000.
- **Not exception stacking.** BFSR.STKERR = 0 (and UNSTKERR = 0): the hardware stacked the exception frame without a bus error, consistent with HFSR.VECTTBL = 0.
- **Not a stack-region placement problem in the usual sense** — only an *upward* access past the RAM end can hit exactly 0x20030000.

So the fault is something **incrementing upward past the end of the 192 KB SRAM**. Re-ranked likely causes:

1. **Buffer/array overrun at the top of RAM** — an object placed at the end of `.bss`/`.data` (or the heap's top neighbor) indexed one-past-the-end; loop bound off by one, DMA/UART receive buffer overflow.
2. **Heap growth past the end of RAM** — `malloc`/`new` consuming the heap region up to 0x20030000, or heap/stack pointer collision from above.
3. **Pointer arithmetic / copy past an object end** — `memcpy`, `memset` or a pointer walk running off the last byte of a buffer and landing on 0x20030000.
4. **Linker script RAM length larger than the physical 192 KB** — image built for a bigger part (e.g. 256 KB), so the linker considers 0x20030000 valid RAM while the silicon does not.
5. **Using an initial-SP value as a data pointer** — e.g. code reads the first word of the vector table (which *is* 0x20030000, the initial SP) or takes the `_estack` symbol value and dereferences it as if it were a valid location; anything that treats "top-of-stack value" as "address to read/write" faults on exactly 0x20030000.

How to confirm:

- **Stacked exception frame** (via the handler's argument): read the stacked **PC** — since PRECISERR is precise, it is the faulting instruction; disassemble it to see the access and which register holds 0x20030000. Then check the register/index expression against the map file to find the buffer being overrun.
- **Stacked SP**: stack overflow would show up as an SP near the *bottom* of RAM (0x20000000) or an obviously corrupted/spent value — **not** as ≈ 0x20030000, which is the legitimate initial/top value. Compare the recovered pre-exception SP against the stack region boundaries in the map file.
- **Map file / linker script**: check the RAM region length (`ram` LENGTH in the .ld vs 0x30000) and find the symbol/section nearest 0x2002FFFF–0x20030000 (`nm`/`.map` sorted by address) to identify the overflowing object.
- Optionally set a **DWT comparator** on the last valid word of SRAM (0x2002FFFF) to catch the writer earlier.

```c
#include <stdint.h>
#include "device_header.h"      /* CMSIS device header: provides the SCB struct */

void hard_fault_c(uint32_t *frame, uint32_t exc_return);

/* Handler must be naked so no prologue/epilogue touches the stack first. */
__attribute__((naked)) void HardFault_Handler(void)
{
    __asm volatile (
        "tst   lr, #4        \n"  /* EXC_RETURN bit 2: 0 => frame stacked on MSP   */
        "ite   eq            \n"
        "mrseq r0, msp       \n"  /* MRS (conditionally encoded): frame pointer    */
        "mrsne r0, psp       \n"
        "mov   r1, lr        \n"  /* EXC_RETURN lives only in LR at handler entry */
        "b     hard_fault_c  \n"  /* pass it on to the C helper as arg 2          */
    );
}

void hard_fault_c(uint32_t *frame, uint32_t exc_return)
{
    /* Exception frame: R0-R3, R12, LR, PC, xPSR at indices 0..7. These
     * offsets are the same for the basic frame (0x20) and the extended
     * FP frame (0x68) — the FP context is stacked above the basic frame,
     * so frame[6]/frame[7] are valid for both frame types. */
    volatile uint32_t pc   = frame[6];   /* stacked PC: faulting instruction (PRECISERR) */
    volatile uint32_t lr   = frame[5];   /* stacked LR of the interrupted code — NOT EXC_RETURN */
    volatile uint32_t r0   = frame[0];
    volatile uint32_t xpsr = frame[7];

    volatile uint32_t cfsr = SCB->CFSR; /* 0x00008200: BFARVALID | PRECISERR          */
    volatile uint32_t bfar = SCB->BFAR; /* 0x20030000: faulting data address          */
    volatile uint32_t hfsr = SCB->HFSR; /* 0x40000000: FORCED (bit 30)                */

    /* SP before the exception: the frame was stacked downward from the
     * pre-exception SP, so
     *     sp_before = (uint32_t)frame + frame_size
     * frame_size is 0x20 for a basic frame or 0x68 for an extended
     * floating-point frame (EXC_RETURN bit 4 = 0 selects the extended
     * frame; in the extended frame the FP context sits above the basic
     * frame, while R0-R3/R12/LR/PC/xPSR stay at offsets 0x00-0x1C from
     * the frame pointer). Adjustment: if stacked xPSR bit 9 (SPREALIGN)
     * is set, the pre-exception SP was not 8-byte aligned and exception
     * entry inserted 4 bytes of padding between it and the frame, so add
     * 4 (with the default CCR.STKALIGN = 1): */
    uint32_t frame_size = (exc_return & (1u << 4)) ? 0x20u : 0x68u;
    uint32_t sp_before  = (uint32_t)frame + frame_size
                        + ((xpsr & (1u << 9)) ? 4u : 0u);

    /* Inspect pc/r0..r3 in the debugger; check sp_before against the
     * map file's stack/heap region boundaries. */
    (void)sp_before;
    __BKPT(0);
    while (1) { }
}
```

**Summary:** precise data bus error (BFSR PRECISERR, CFSR bit 9) at 0x20030000 — the first address beyond the 192 KB SRAM ending at 0x2002FFFF — with BFAR valid (CFSR bit 15) and MMFAR merely an alias; the BusFault was escalated to HardFault via **HFSR.FORCED (bit 30)** because the BusFault handler is disabled (`SHCSR.BUSFAULTENA = 0`) or has insufficient priority. Classic one-past-the-end overrun *upward* past the top of RAM — not a stack overflow (the full-descending stack grows away from 0x20030000, and STKERR = 0 confirms stacking was fine).