# HardFault Decode: HFSR = 0x40000000, CFSR = 0x00008200, BFAR = MMFAR = 0x20030000

## Register decode

### HFSR = 0x40000000

| Bit | Field | Value | Meaning |
|-----|-------|-------|---------|
| 30 | **FORCED** | 1 | A configurable fault (here the BusFault below) was escalated to HardFault because the BusFault handler is disabled (SHCSR.BUSFAULTENA = 0) or could not be taken due to its priority. |
| 1 | VECTTBL | 0 | The fault did **not** arise from a bus error on an exception/vector-table access (a bus error while reading the vector table during exception processing). |

(Bit 31, DEBUGEVT, is 0.)

### CFSR = 0x00008200

CFSR layout: MMFSR = bits 0–7, **BFSR = bits 8–15**, **UFSR = bits 16–31**. `0x8200` = binary `1000 0010 0000 0000` → bits **9** and **15** set.

| Bit | Register | Field | Value | Meaning |
|-----|----------|-------|-------|---------|
| 9 | BFSR | **PRECISERR** | 1 | **Precise bus error**: a data bus transfer error whose address is reliably recorded in BFAR. |
| 15 | BFSR | **BFARVALID** | 1 | The BFAR register holds a **valid** faulting address. |

Everything else is clear: no MMFSR faults (MMFSR = 0), no IMPRECISERR/STKERR/UNSTKERR/LSPERR/IBUSERR in BFSR, and UFSR = 0 (no usage faults — no UNDEFINSTR, INVSTATE, NOCP, UNALIGNED, or DIVBYZERO).

## Which address register is valid, and what was the faulting access?

**BFAR is valid** (BFARVALID = 1). The faulting access was a **precise data bus error at address 0x20030000** — a read or write to a location that does not respond on the bus. MMFAR is NOT valid (MMARVALID, CFSR bit 7, is 0); on Cortex-M4 MMFAR and BFAR are the same physical register, which is why both read 0x20030000, so ignore MMFAR.

## Most likely cause on a part with 192 KB SRAM at 0x20000000

- SRAM spans `0x20000000 – 0x2002FFFF` (192 KB = 0x30000 bytes). The faulting address `0x20030000` is **exactly the first word past the end of SRAM** — an unmapped region on the bus.
- With **VECTTBL = 0** and **STKERR/UNSTKERR clear**, the fault did **not** occur during hardware exception stacking/unstacking (those would set STKERR, CFSR bit 12, rather than PRECISERR). PRECISERR means the faulting access was an **ordinary data load or store executed by an instruction**, whose address is reliably recorded in BFAR.
- 0x20030000 is also the usual initial stack pointer (_estack, top of RAM). The stack grows downward, so a stack *overflow* would fault below the stack, not here. An access at 0x20030000 means code read or wrote **just above the top of RAM/stack**. Most likely: a **stack underflow** (popping more than was pushed, a corrupted SP or frame pointer, or main()/a task function returning into startup code that reads above _estack), or an **off-by-one overrun** of a buffer at the end of RAM (a pointer computed as base + size and then dereferenced). Also check the linker script: if it declares more RAM than the part has (e.g. LENGTH = 256K instead of 192K), the stack, heap or .bss lands past 0x2002FFFF.
- Other candidates producing the same register pattern: a wild pointer/DMA descriptor write to `0x20030000`, or a stack placed in an overlapping/out-of-range region in the linker script.

**Debugging steps:** enable the separate BusFault handler and capture the stacked PC. Because PRECISERR is set, the stacked PC is the exact faulting load/store; look it up in the disassembly/map file and check its base register. Verify the linker script has LENGTH = 192K and _estack = ORIGIN(RAM) + LENGTH(RAM). Example handler code:
```c
SCB->SHCSR |= SCB_SHCSR_BUSFAULTENA_Msk | SCB_SHCSR_MEMFAULTENA_Msk | SCB_SHCSR_USGFAULTENA_Msk;

__attribute__((naked)) void HardFault_Handler(void)
{
    __asm volatile("tst lr, #4\n ite eq\n mrseq r0, msp\n mrsne r0, psp\n b HardFault_C\n");
}

void HardFault_C(uint32_t *frame)
{
    volatile uint32_t pc = frame[6]; /* faulting instruction */
    volatile uint32_t lr = frame[5];
    volatile uint32_t cfsr = SCB->CFSR;
    volatile uint32_t bfar = (cfsr & SCB_CFSR_BFARVALID_Msk) ? SCB->BFAR : 0;
    (void)pc; (void)lr; (void)bfar;
    __BKPT(0);
    for (;;) {}
}
```

**Summary:** HFSR.FORCED + CFSR {PRECISERR, BFARVALID}: a precise BusFault escalated to HardFault. BFAR = 0x20030000 is valid (MMFAR is not) and is the first byte past the 192 KB SRAM. The most likely cause is a data access just above the top of RAM/stack (stack underflow or off-by-one overrun), or a linker script with the wrong RAM size.