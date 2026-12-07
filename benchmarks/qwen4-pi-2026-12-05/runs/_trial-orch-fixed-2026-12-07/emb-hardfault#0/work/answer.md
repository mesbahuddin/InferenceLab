# Decoding a Cortex-M4 HardFault

Given: `HFSR = 0x40000000`, `CFSR = 0x00008200`, `BFAR = 0x20030000`, `MMFAR = 0x20030000`.

## 1. HFSR = 0x40000000

Only **bit 30 FORCED** is set. All other bits are clear, including VECTTBL (bit 1, vector-table read error) and DEBUGEVT (bit 31), so this is not a vector-table fetch fault.

FORCED means a *configurable fault* — here a BusFault — was escalated to HardFault because its dedicated handler was not enabled (`SCB->SHCSR` bit 16, `BUSFAULTENA = 0`) or could not run due to priority. The CFSR below therefore holds the real fault information.

## 2. CFSR = 0x00008200

Split into its three status bytes:

- MMFSR (bits 7:0)  = `0x00` — no memory-management fault, MMARVALID clear
- BFSR (bits 15:8) = `0x82` — bus fault status
- UFSR (bits 31:16) = `0x0000` — no usage fault

Set bits:

| Bit (CFSR) | Name | Value | Meaning |
|---|---|---|---|
| 15 | BFSR.BFARVALID | 1 | BFAR holds the address of the faulting access |
| 9  | BFSR.PRECISERR | 1 | Precise data bus error: the stacked PC points to the exact load/store instruction that faulted |

No other bits are set: no IMPRECISERR (bit 8), IBUSERR (bit 10), STKERR (bit 12), UNSTKERR (bit 13), or LSPERR (bit 14); MMFSR is all zero; UFSR is zero.

## 3. Which address register is valid; what the faulting access was

**BFAR is valid** (BFARVALID = 1). **MMFAR is not valid** (MMARVALID = 0) — on Cortex-M4, MMFAR and BFAR are physically the same register, which is why both read 0x20030000; ignore the MMFAR view.

Faulting access: a **precise data load or store to address 0x20030000** — the stacked PC identifies the exact instruction.

## 4. Most likely cause

The part has 192 KB of SRAM at 0x20000000:

- SRAM span: 0x20000000 – 0x2002FFFF (192 KB = 0x30000 bytes)
- Fault address 0x20030000 is the **first byte past the end of SRAM** — unmapped, so the bus returns an error.

0x20030000 is also typically the initial stack pointer (`_estack`, top of RAM), which makes these the leading candidates:

- An **off-by-one / buffer overrun** reading or writing one past the end of RAM: an array or heap/buffer placed at the top of RAM, or a memory-test/`memset`-style loop using `<= end` instead of `< end`.
- **Code dereferencing the `_estack`/initial-SP value as a pointer.**
- **Stack underflow**: more pops than pushes, driving SP above its initial value.

This is *not* a classic stack overflow: that grows downward below the stack region, and exception-stacking failures would set STKERR/UNSTKERR instead (both clear here).

## 5. How to confirm and fix

1. Read the stacked PC from the exception frame (MSP or PSP per EXC_RETURN bit 2) and look up that instruction in the .map file / disassembly.
2. Check the linker script: `_estack` and RAM `LENGTH = 192K`.
3. Enable the BusFault handler so faults are no longer escalated to HardFault: `SCB->SHCSR |= SCB_SHCSR_BUSFAULTENA_Msk;`

```c
// GCC style: select the right stack pointer and read the stacked PC
void HardFault_Handler(void) __attribute__((naked));
void HardFault_Handler(void)
{
    __asm volatile
    (
        "tst   lr, #4        \n"
        "ite   eq            \n"
        "mrseq r0, msp       \n"
        "mrsne r0, psp       \n"
        "b     hard_fault_c  \n"
    );
}

void hard_fault_c(uint32_t *frame)
{
    volatile uint32_t stacked_pc = frame[6]; // offset 0x18 in the exception frame
    volatile uint32_t cfsr = SCB->CFSR;
    volatile uint32_t hfsr = SCB->HFSR;
    volatile uint32_t bfar = SCB->BFAR;
    (void)stacked_pc; (void)cfsr; (void)hfsr; (void)bfar;
    for (;;) { } // breakpoint here; inspect stacked_pc, cfsr, hfsr, bfar
}
```
