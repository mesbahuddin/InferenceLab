# HardFault Register Decode

## Fault registers

| Register | Value | Set bits |
|----------|-------|----------|
| HFSR | `0x40000000` | bit 30 `FORCED` |
| CFSR | `0x00008200` | bit 9 `CIBUS`, bit 15 *(reserved)* |
| BFAR | `0x20030000` | — |
| MMFAR | `0x20030000` | — |

## Bit-by-bit meaning

**HFSR = 0x40000000 → bit 30 `FORCED`**

`FORCED` means a fault that was *enabled* (BusFault, MemManage, or UsageFault enabled via `SCB->SHCSR`, with no handler or a handler that returns) escalated into the HardFault handler. So the HardFault here is not the original fault — the *original* fault was one of the configurable faults, and the fault registers below tell us which. No `VECTTBL` (bit 0), so this is not a vector-table-fetch fault.

**CFSR = 0x00008200**

Splitting CFSR into its three status bytes:

- `MMFSR` (bits 7:0) = `0x00` — **no MemManage fault**. `IGIS`, `IBUS`, `SETALL` are all clear, and `MMARF` (MMFAR valid) is not set, so **MMFAR is not valid** and the memory-protection unit did nothing.
- `BFSR` (bits 15:8) = `0x82`:
  - **bit 9 `CIBUS` — imprecise bus error.** A bus error occurred on a data access, but it was detected *imprecisely* (late): the offending access had already retired from the pipeline (typically a posted/buffered **write**), so the processor only noticed the error when the write buffer drained. Consequences:
    - `CBFARV` (bit 11) is **clear** → architecturally **BFAR is not guaranteed valid**.
    - The exception stack frame's PC may also be inaccurate (the PC stored may be the instruction *after* the faulting one).
  - **bit 15 — reserved** in the ARMv7-M architecture (reads as 0 on compliant parts). It has no defined meaning; treating it as meaningful would be a decode error. The informative bit is `CIBUS`.
  - Note `CBUS` (bit 8, *precise* bus error) is clear — consistent with `CIBUS`: this was the imprecise flavour of the bus fault.
- `UFSR` (bits 23:16) = `0x00` — **no UsageFault**: no `UNALIGNED`, `DIVBYZERO`, `NOCP`, `INVSTATE`, `INVPC`, `STKOF`, etc.

Putting it together: **an enabled BusFault (imprecise data-bus error, `CIBUS`) escalated to HardFault via `FORCED`** — which is exactly why HFSR shows `FORCED`.

## Which address register is valid?

Strictly per the architecture: **neither**.

- BFAR: valid only when `CBFARV=1`; here `CIBUS=1` (imprecise) and `CBFARV=0`, so BFAR is not architecturally reliable.
- MMFAR: no MemManage fault occurred at all (`MMFSR=0x00`), so MMFAR is meaningless.

The fact that BFAR and MMFAR read the *same* value (`0x20030000`) is a red flag — with no MemManage fault, MMFAR is stale/unrelated, and the equality is a coincidence of the bus fault path, not evidence that two units disagreed.

The faulting access was therefore a **data access** (not an instruction fetch — `IGIS`/`IBUS` in MMFSR are clear) to an address that hit a bus decode error, very likely a **store** (imprecise errors on Cortex-M4 are almost always buffered writes).

## Most likely cause

Compute the SRAM extent:

```c
/* 192 KB SRAM starting at 0x20000000 */
#define SRAM_BASE 0x20000000u
#define SRAM_SIZE (192u * 1024u)            /* = 0x00030000 */
/* SRAM spans 0x20000000 .. 0x2002FFFF  */
/* 0x20030000 = SRAM_BASE + SRAM_SIZE  -> first byte PAST the end of RAM */
```

`0x20030000` is **exactly one byte past the top of the 192 KB SRAM**. An access there hits unmapped bus space (no slave responds), producing a bus decode error, which escalated to HardFault.

The most likely cause is an **off-by-one buffer overrun at the very top of SRAM**:

- a `0x30000`-sized buffer written at index `0x30000` (or a loop running to `len == size` instead of `< size`), or
- a pointer/memcpy that walked one element past the end of a buffer the linker placed at the top of RAM, or
- a stack/heap collision or linker-script misplacement putting an object's first byte at `0x20030000`.

The imprecise mode (`CIBUS`, not `CBUS`) fits this perfectly: the overrun was a **write** that entered the write buffer and retired before the bus error was reported, so the fault surfaced late — you cannot fully trust BFAR or the stacked PC to name the offending instruction, but the address value (0x20030000) is still a strong pointer to the overrun.

## Suggested way to confirm

Enable the BusFault handler and inspect the faulting region, or use a DWT/watchpoint on `0x20030000` (or on the last valid word `0x2002FFFC`) to catch the exact writer:

```c
void BusFault_Handler(void) {
    uint32_t cfsr = SCB->CFSR;      /* expect CIBUS set here, not in HardFault */
    uint32_t bfar = SCB->BFAR;      /* may be stale on imprecise faults */
    (void)cfsr; (void)bfar;
    while (1) { }                   /* let the debugger inspect, or set a watchpoint */
}
```

**Summary:** HFSR.FORCED = enabled BusFault escalated to HardFault; CFSR.CIBUS = imprecise data-bus error (bit 15 is reserved); no MemManage or Usage fault, so MMFAR is invalid and BFAR is not architecturally valid either. The fault was a data write reaching `0x20030000` — the first byte past the 192 KB SRAM — most likely an off-by-one buffer overrun past the end of RAM.