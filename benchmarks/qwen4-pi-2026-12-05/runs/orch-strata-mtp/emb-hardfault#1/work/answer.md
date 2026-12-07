# Cortex-M4 HardFault Decode: HFSR=0x40000000, CFSR=0x00008200, BFAR=MMFAR=0x20030000

## HFSR = 0x40000000

Bit 30 (FORCED) is the only bit set. This means the fault you are seeing in
`HardFault_Handler` is not a HardFault in its own right: a configurable fault
(BusFault, MemManage fault, or UsageFault) was **escalated** to HardFault,
either because that fault's handler was not enabled in `SCB->SHCSR`, or because
it could not run due to its priority. VECTTBL (bit 1) and DEBUGEVT (bit 31)
are both clear, so the vector-table-read error and debug-event flags are not
involved. Since HFSR only tells you "escalated," you must decode CFSR to find
the real fault.

## CFSR = 0x00008200

Split the register into its three status bytes:

- MMFSR (bits 7:0)   = `0x00`
- BFSR (bits 15:8)   = `0x82`
- UFSR (bits 31:16)  = `0x0000`

The interesting byte is BFSR = 0x82, which sets two bits:

- **Bit 9 PRECISERR** (in BFSR): a *precise* data bus error. A data
  load/store instruction received a bus error response, and the exception
  stacking mechanism guarantees the stacked PC points **exactly** at the
  faulting instruction (no skew, unlike an imprecise bus error).
- **Bit 15 BFARVALID**: the BFAR register holds the valid faulting data
  address.

Nothing else is set: no MemManage fault bits are set (MMARVALID, bit 7, is
clear), no UsageFault bits are set, and within BFSR the IBUSERR, IMPRECISERR,
UNSTKERR, STKERR, and LSPERR bits are all clear. So this is unambiguously a
precise data-access bus error with a valid faulting address in BFAR.

## Which address register is valid

- **BFAR = 0x20030000 is valid**, because BFARVALID = 1.
- **MMFAR is NOT valid** (MMARVALID = 0). On Cortex-M4, MMFAR and BFAR share
  the *same physical register*, which is exactly why both read 0x20030000 —
  ignore the MMFAR value entirely.

**The faulting access:** a precise data **read or write to address
0x20030000**.

## Cause

The part has 192 KB of SRAM. 192 KB = 0x30000 bytes, so SRAM spans
**0x20000000 – 0x2002FFFF**. The faulting address **0x20030000 is the very
first byte past the end of SRAM** — an unmapped address — so the bus returns an
error response, producing the precise bus fault.

Most likely cause: an **out-of-bounds access just past the end of RAM**, for
example:

- a buffer/array overrun, or a pointer walking off the end of a region placed
  at the top of RAM;
- code that dereferences the end-of-RAM / initial-stack symbol
  (`_estack` = 0x20030000) *as a pointer* instead of using it as the initial
  stack value;
- an off-by-one error (using `<=` instead of `<`) in a loop that fills or
  clears RAM or the stack, so it touches the byte one past the end;
- a stack *underflow*: popping or reading above the initial stack pointer
  (e.g. mismatched push/pop in assembly, or a corrupted frame pointer
  accessing arguments above `_estack`), since the stack starts at 0x20030000
  and the first word above it is unmapped;

Also verify that the linker script's RAM `LENGTH` really matches 192K
(0x30000) and that no section was linked past the end.

Note: a normal stack *overflow* grows downward toward 0x20000000 and would
**not** hit 0x20030000; this fault is an access above the top of RAM.

## How to find the faulting instruction

Because the error is *precise*, the stacked PC is the exact faulting
instruction. Capture the exception stack frame and look the PC up:

```c
#include <stdint.h>
#include "stm32f4xx.h"   /* or your device's CMSIS header: provides SCB, __BKPT */

/* Cortex-M4 HardFault handler: capture the stacked frame, then halt. */
__attribute__((naked)) void HardFault_Handler(void)
{
    __asm volatile(
        "tst   lr, #4          \n" /* EXC_RETURN bit 2: 0 = MSP, 1 = PSP */
        "ite   eq              \n"
        "mrseq r0, msp         \n"
        "mrsne r0, psp         \n"
        "b     hard_fault_c    \n" /* tail-call C helper with frame ptr */
    );
}

__attribute__((used)) void hard_fault_c(uint32_t *sp)
{
    volatile uint32_t r0  = sp[0];
    volatile uint32_t r1  = sp[1];
    volatile uint32_t r2  = sp[2];
    volatile uint32_t r3  = sp[3];
    volatile uint32_t r12 = sp[4];
    volatile uint32_t lr  = sp[5];
    volatile uint32_t pc  = sp[6];   /* exact faulting instruction */
    volatile uint32_t xpsr = sp[7];

    volatile uint32_t cfsr = SCB->CFSR;
    volatile uint32_t hfsr = SCB->HFSR;
    volatile uint32_t bfar = SCB->BFAR;


    (void)r0; (void)r1; (void)r2; (void)r3; (void)r12; (void)lr; (void)pc; (void)xpsr; (void)cfsr; (void)hfsr; (void)bfar;

    __BKPT(0);      /* debugger breaks here; inspect pc/bfar */
    while (1) { }   /* or reset: NVIC_SystemReset(); */
}
```

Then resolve the stacked PC against the build artifacts to pinpoint the exact
load/store:

```
arm-none-eabi-addr2line -e firmware.elf <stacked_pc>
```

(or find the address in the `.map` file / disassembly). The stacked PC is a
plain instruction address (bit 0 is not set), so it can be passed to addr2line
as-is.

**Prevention tip:** enable the BusFault handler so this fault is reported
directly (with a precise PC and BFAR) instead of being escalated to a FORCED
HardFault:

```c
SCB->SHCSR |= SCB_SHCSR_BUSFAULTENA_Msk;
```

with a real `BusFault_Handler` implemented alongside the HardFault one.