# HardFault Register Decode

## HFSR = 0x40000000

| Bit | Field | Value | Meaning |
|-----|-------|-------|---------|
| 30 | **FORCED** | 1 | The HardFault was escalated (forced) by the bus, not directly requested by the core. A lower-priority fault (BusFault or MemManage) was enabled and occurred, but because it was either unenabled or occurred during exception processing, it was promoted to a HardFault. |

No other bits (VECTTBL bit 1, DEBUGEVT bit 3, etc.) are set.

## CFSR = 0x00008200

This is the Configurable Fault Status Register, which is a composite of three sub-registers:

### MMFSR (bits 7:0) = 0x00 — No MemManage faults

### BFSR (bits 15:8) = 0x82

| Bit | Field | Value | Meaning |
|-----|-------|-------|---------|
| 9 | **PRECISERR** | 1 | A precise bus error occurred — the bus transaction that caused the fault is precisely identified, and the BFAR holds the exact faulting address. |
| 15 | **BFARVALID** | 1 | The BFAR register contains a valid faulting address. |

### UFSR (bits 31:16) = 0x00 — No UsageFaults

## Address Register

**BFAR = 0x20030000** is the valid register (confirmed by BFARVALID = 1).

MMFAR is also 0x20030000 but is **not valid** — no MemManage fault is active (MMFSR is all zeros), so MMFAR is a stale/copied value and should be ignored.

## What was the faulting access?

The combination of **PRECISERR + BFARVALID** tells us:

- A **precise bus error** occurred on an access to address **0x20030000**.
- "Precise" means the processor stalled the pipeline at the exact instruction that triggered the bus transaction, so BFAR points to the offending address, not a later one.

## Most Likely Cause

On a Cortex-M4 part with **192 KB of SRAM** starting at **0x20000000**:

- Valid SRAM range: **0x20000000 – 0x2002FFFF** (192 KB = 0x30000 bytes)
- The faulting address **0x20030000** is exactly **one byte past the end of SRAM** — it falls in the unmapped region above the RAM.

**The firmware dereferenced a pointer (or array index) that is out of bounds of SRAM.** The most likely scenario is:

> A buffer or array that sits at the very top of RAM was **accessed one element past its end** (an off-by-one overrun), or a pointer was incremented/wild-assigned to land at the first address beyond the physical RAM boundary. The bus fabric has no slave at 0x20030000, so the access triggers a precise bus error (PRECISERR), which gets escalated to a HardFault because BusFault was not separately enabled (FORCED = 1).

**Debugging tip:** Look at the stack frame pushed on the exception entry (or inspect the PC/LR on the stacked frame) to find the exact instruction and the pointer/index that produced address 0x20030000. A common culprit is an array declared as `uint8_t buf[192*1024]` (or a linker-placed buffer filling to the top of RAM) with a loop or `memcpy` that runs one byte too far.