# HardFault decode: HFSR = 0x40000000, CFSR = 0x00008200, BFAR = MMFAR = 0x20030000

## 1. HFSR = 0x40000000 — one bit set

0x40000000 = 1 << **bit 30**, so exactly one bit is set. The ARMv7-M HFSR layout is:

| Bit | Name | Set? | Meaning |
|-----|------|------|---------|
| 31 | DEBUGEVT | 0 | Debug fault suppression not active (no debug event masked the fault). |
| **30** | **FORCED** | **1** | **A configurable fault (MemManage, BusFault, or UsageFault) was escalated to a HardFault.** Here the underlying fault was a **BusFault** (confirmed by the BFSR in §2) that became a HardFault because BusFault handling was disabled (SCB->SHCSR.BUSFAULTENA, bit 17, clear) or the BusFault handler could not run. |
| 1 | VECTTBL | 0 | Not set — the fault did **not** occur during vector-table reads / exception processing. This was an ordinary data-access fault, not an exception-entry/return event. |

Interpretation: the core attempted a memory access that failed with a precise BusFault, and because BusFault was not enabled (or its handler couldn't execute), the fault was promoted to a HardFault — the HFSR.**FORCED** = 1 signature. CFSR still holds the original fault status, which we decode next.

## 2. CFSR = 0x00008200 — split into the three sub-registers

CFSR is 32 bits: bits 7:0 = MMFSR, bits 15:8 = BFSR, bits 31:16 = UFSR.

```
CFSR = 0x0000 8200
        |    |   |
        |    |   +-- MMFSR = 0x00   (bits 7:0)   -> all clear
        |    +------ BFSR  = 0x82   (bits 15:8)  -> bits 1 and 7 set
        +--------- UFSR  = 0x0000   (bits 31:16) -> all clear
```

### MMFSR (MemManage fault status) = 0x00 — **all bits zero**
Bits IACCVIOL (0), DACCVIOL (1), MUNSTKERR (3), MSTKERR (4), MLSPERR (5), MMARVALID (7) are all clear. **No MemManage fault occurred.**

### BFSR (Bus fault status) = 0x82 — bits 1 and 7 set
0x82 = 1000 0010b → BFSR bit 1 and BFSR bit 7, i.e. **CFSR bit 9 and CFSR bit 15**:

| CFSR bit | BFSR bit | Name | Meaning |
|----------|----------|------|---------|
| **9** | 1 | **PRECISERR** | A **precise** bus error: the core knows *exactly* which instruction/access caused the fault, and BFAR holds the faulting address. A normal data load/store instruction performed the offending access. |
| 15 | 7 | **BFARVALID** | The contents of **BFAR are valid** — the faulting address in BFAR can be trusted. |
| 8 | 0 | IMPRECISERR | 0 — not an imprecise error (if it were set, the address would have been unreliable). |

*(All other BFSR bits are clear here — notably **STKERR (bit 4) is clear**, which rules out a failure during hardware exception stacking/unstacking; a stacking error would have set STKERR, not PRECISERR.)*

### UFSR (Usage fault status) = 0x0000 — **all bits zero**
Bits UNDEFINSTR (16), INVSTATE (17), INVPC (18), NOCP (19), INVPCONST/UNALIGNED (24), DIVBYZERO (25) are all clear. **No usage fault occurred.**

So the single, clean fault signature is: **a precise data bus error (PRECISERR) at the address in BFAR, with BFARVALID set.**

## 3. Which address register is valid?

- **BFAR = 0x20030000 is the valid register**, because **BFARVALID (CFSR bit 15) = 1** and the fault was a bus fault. BFAR latches the address of the bus fault.
- **MMFAR shows the same value but is invalid.** BFAR and MMFAR in Cortex-M4 physically share/alias the same 32-bit register: only one of them is meaningful at a time, selected by MMFARVALID (MemManage) or BFARVALID (BusFault). Here MMFSR = 0x00, so **MMFARVALID = 0** and the MMFAR "reading" is just the same latched value seen through the other name — it must be ignored.
- **The faulting access:** a **precise** bus error (PRECISERR = 1) at address **0x20030000** — a regular data load or store instruction accessed exactly that byte, and the stacked PC points at that exact instruction. Since HFSR.VECTTBL = 0 and STKERR = 0, this was **not** an exception-entry/stacking event; it is simply a normal instruction whose address computed to 0x20030000.

### Relationship to the SRAM range
The part has 192 KB of SRAM at 0x20000000:

```
192 KB = 192 × 1024 = 196 608 bytes = 0x30000
SRAM range: 0x20000000 .. 0x20000000 + 0x30000 - 1 = 0x2002FFFF
```

The faulting address **0x20030000 is exactly one byte past the end of SRAM** — it is the first address *outside* the RAM region (unmapped on this part), so any read or write there raises a bus error.

## 4. Most likely cause, confirmation, and fix

**Important:** a Cortex-M stack grows **DOWN**, so a classic stack overflow runs *below* the stack bottom (toward 0x20000000), never *above* 0x2002FFFF. An access at **0x20030000 — exactly one byte past the last SRAM byte — is not a stack overflow.** The likely culprits are:

1. **Buffer/array overrun or off-by-one** — e.g. `buf[size]` instead of `buf[size - 1]`, or a loop writing `n + 1` elements — where a buffer is placed near the top of RAM (0x2002FFFF) and one element runs off the end into unmapped space.
2. **A pointer computed from the end-of-RAM / initial-SP symbol** — `_estack` (a.k.a. `&__StackTop`) *equals* 0x20030000 on this part; dereferencing it (e.g. `*_estack`, `*(uint32_t*)_estack` to "read the top of the stack", or passing it where a value is expected instead of an address) produces exactly this fault.
3. **A linker script declaring more RAM than the part has** — e.g. `LENGTH = 256K` instead of `192K` (or a data placement above the real RAM end), so the linker happily places variables the core cannot access.

### How to confirm — use the stacked PC
On exception entry the core stacked a frame whose PC/LR/SP identify the faulting instruction and its context. Because PRECISERR = 1, the **stacked PC points at the exact instruction that accessed 0x20030000**. In the handler:

```c
#include <stdint.h>

/* Naked trampoline: pick MSP or PSP from EXC_RETURN bit 2 and pass it in r0. */
__attribute__((naked)) void HardFault_Handler(void)
{
    __asm volatile (
        "tst   lr, #4            \n"
        "ite   eq                \n"
        "mrseq r0, msp           \n"
        "mrsne r0, psp           \n"
        "b     HardFault_Report  \n"
    );
}

void HardFault_Report(uint32_t *frame)
{
    volatile uint32_t r0   = frame[0];
    volatile uint32_t r12  = frame[4];
    volatile uint32_t lr   = frame[5];   /* caller context            */
    volatile uint32_t pc   = frame[6];   /* exact faulting instruction */
    volatile uint32_t xpsr = frame[7];
    volatile uint32_t cfsr = *(volatile uint32_t *)0xE000ED28u;  /* expect 0x00008200 */
    volatile uint32_t hfsr = *(volatile uint32_t *)0xE000ED2Cu;  /* expect 0x40000000 */
    volatile uint32_t bfar = *(volatile uint32_t *)0xE000ED38u;  /* expect 0x20030000 */
    (void)r0; (void)r12; (void)lr; (void)pc; (void)xpsr;
    (void)cfsr; (void)hfsr; (void)bfar;
    __asm volatile ("bkpt #0");          /* inspect pc against the .map / disassembly */
    for (;;) { }
}
```

Check that `pc` (or the caller chain via stacked LR) belongs to the code that formed the bad address, then cross-reference `pc` with the disassembly and the linker map file to find the offending variable/symbol. (Alternatively, fill the top of RAM with a pattern, or set a debugger watchpoint on 0x2002FFF0–0x20030000.)

### How to fix
Match the fix to the confirmed cause:

- **Bounds checking:** audit the code at `stacked_pc` for buffer overruns and off-by-one indexing on arrays placed near the end of RAM; fix the index/length, or move/reserve the buffer so it lies fully within SRAM.
- **Correct linker configuration:** make sure the RAM region exactly matches the part — for 192 KB at 0x20000000 the linker script must use `LENGTH = 192K` (0x30000), i.e. valid RAM ends at 0x2002FFFF, and nothing (stack, heap, or data) may be placed at or above it. If the script overstates RAM, correct it.
- **Don't dereference end-of-RAM symbols:** `_estack` / `&__StackTop` is a stack *top boundary value* (0x20030000 here), not a readable word; use it only as the initial SP value, never as a pointer target.
- **Optional hardening:** configure the MPU to define a small guard region at the top of RAM (or make 0x20030000 access fault earlier and more legibly), and enable BusFault (rather than letting it silently escalate) so future overruns report immediately.

## Summary

| Item | Result |
|------|--------|
| HFSR | FORCED (bit 30): a BusFault was escalated to HardFault (BusFault disabled or its handler couldn't run); VECTTBL = 0, DEBUGEVT = 0 |
| CFSR | MMFSR = 0x00 (none), UFSR = 0x0000 (none), BFSR = 0x82 → PRECISERR (bit 9) + BFARVALID (bit 15) |
| Valid address | BFAR = 0x20030000 (BFARVALID = 1); MMFAR aliases the same register but MMFARVALID = 0, so ignore it |
| Faulting access | Precise data load/store to 0x20030000 — the first byte past the 192 KB SRAM (end = 0x2002FFFF); stacked PC points at the exact instruction |
| Likely cause | Buffer/array overrun or off-by-one near the top of RAM, a pointer derived from/dereferencing `_estack` (= 0x20030000), or a linker script overstating RAM — **not** a stack overflow (stacks grow down) |
| Confirm / fix | Inspect the stacked PC against the disassembly and map file; bounds-check the offending access, set linker `LENGTH = 192K` (RAM ends 0x2002FFFF), never dereference `_estack`; optional MPU guard region |