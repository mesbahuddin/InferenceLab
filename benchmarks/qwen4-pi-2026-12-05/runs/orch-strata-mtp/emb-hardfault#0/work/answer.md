# Cortex-M4 HardFault decode: HFSR = 0x40000000, CFSR = 0x00008200, BFAR = MMFAR = 0x20030000

## HFSR = 0x40000000

Only **bit 30, FORCED**, is set. Meaning: a configurable fault (here a BusFault) was escalated to a HardFault because the BusFault handler is not enabled (`SHCSR.BUSFAULTENA = 0`) or could not run due to priority.

- `VECTTBL` (bit 1) = 0, so this is **not** a vector-table read fault.
- `DEBUGEVT` (bit 31) = 0, so no debug event is involved.

## CFSR = 0x00008200

Split the register into its three status fields:

| Field | Bits | Value |
|---|---|---|
| MMFSR (MemManage) | 7:0 | 0x00 |
| BFSR (BusFault) | 15:8 | 0x82 |
| UFSR (UsageFault) | 31:16 | 0x0000 |

Bits set in BFSR:

- **BFSR bit 1 (CFSR bit 9) `PRECISERR`**: precise data bus error — the stacked PC points at the *exact* instruction that made the faulting load/store (unlike IMPRECISERR, where the write buffer makes the stacked PC point somewhere later).
- **BFSR bit 7 (CFSR bit 15) `BFARVALID`**: BFAR holds the valid faulting data address.

No other bits are set:

- No `IBUSERR`, `IMPRECISERR`, `UNSTKERR`, `STKERR`, or `LSPERR` in BFSR.
- No MemManage bits at all (`MMARVALID = 0`), so MMFAR is meaningless here.
- No UsageFault bits.

## Which address register is valid

- **BFAR is valid** (`BFARVALID = 1`): the faulting data access was to address **0x20030000**.
- **MMFAR is NOT valid** (`MMARVALID = 0`). On Cortex-M4, MMFAR and BFAR are the *same physical register* (alias `SCB->MMFAR` == `SCB->BFAR`), which is exactly why they read the same value — ignore MMFAR; only BFAR carries meaning.

## Faulting access / most likely cause

- 192 KB = 0x30000 bytes, so SRAM spans **0x20000000 – 0x2002FFFF**. The faulting address **0x20030000** is the first byte *just past the end of SRAM*; nothing answers there, so the bus returns an error → precise BusFault → escalated to HardFault (FORCED).
- **Most likely cause**: a read/write one past the end of RAM — typically a stack, heap, or buffer placed at the top of RAM that overruns its end:
  - an array index off-by-one, or
  - a pointer computed as `_estack` / end-of-RAM and dereferenced directly (`*(uint32_t*)_estack = x`) rather than pre-decremented (`*(--_estack_u32) = x`), or
  - a linker script / startup code that declares RAM larger than 192 KB, so data/heap/stack ends up landing past 0x2002FFFF.
- Note that a **stack overflow on a full-descending stack grows downward**, so it would *not* reach 0x20030000; an *upward-going* access past the top of RAM is the culprit. Also, an initial SP value of 0x20030000 by itself is fine, because pushes pre-decrement before storing.
- **How to find it**: read the stacked PC from the exception frame (MSP or PSP depending on EXC_RETURN bit 2; PC is at frame offset 0x18, i.e. `frame[6]`) and look it up in the map file / disassembly; also check that the linker script has RAM `LENGTH = 192K`.

### Snippet: capture the stacked frame and fault registers in HardFault

```c
void HardFault_Handler(void) __attribute__((naked));
void HardFault_Handler(void) {
    __asm volatile(
        "tst lr, #4      \n"
        "ite eq          \n"
        "mrseq r0, msp   \n"
        "mrsne r0, psp   \n"
        "b hardfault_c   \n");
}
void hardfault_c(uint32_t *frame) {
    volatile uint32_t pc   = frame[6];          /* faulting instruction */
    volatile uint32_t cfsr = SCB->CFSR;
    volatile uint32_t hfsr = SCB->HFSR;
    volatile uint32_t bfar = SCB->BFAR;          /* valid only if CFSR & (1u<<15) */
    (void)pc; (void)cfsr; (void)hfsr; (void)bfar;
    __BKPT(0);
    for (;;) {}
}
```

Enabling the BusFault handler (`SCB->SHCSR |= SCB_SHCSR_BUSFAULTENA_Msk;`) would make this trap in `BusFault_Handler` instead of escalating to HardFault (HFSR.FORCED would then stay 0).