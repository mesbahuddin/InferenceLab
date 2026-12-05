# HardFault Register Decode

## HFSR = 0x40000000

| Bit | Name | Meaning |
|-----|------|---------|
| 30 | **FORCED** | The HardFault was escalated (promoted) from a prior configurable fault — the MemManage or BusFault was not enabled, so the fault "bubbled up" to HardFault. |

No other bits set (no VECTTBL, no DEBUGEVT).

## CFSR = 0x00008200

Split into the three 8-bit status registers:

### BFAR Valid region (bits 16–23) — value `0x82`

| Bit | Register | Name | Meaning |
|-----|----------|------|---------|
| 15 | BFAR valid? No — that's bit 15 in some docs | — | — |

Let me be precise. CFSR bit layout:

- **MMFSR** (bits 7:0) = `0x00` — no MemManage fault
- **BFSR** (bits 15:8) = `0x82`
- **UFSR** (bits 31:16) = `0x0000`

#### BFSR = 0x82 → bits 1 and 7 set:

| Bit | Name | Meaning |
|-----|------|---------|
| 1 | **VECTACC** (Vector Table Read Error) — wait, let me recheck. |

Actually, BFSR bit assignments:

| Bit | Name | Meaning |
|-----|------|---------|
| 0 | IBITERR | Instruction bus error |
| 1 | PRECISERR | Precise data bus error |
| 3 | IMPRECISERR | Imprecise data bus error |
| 4 | UNSTKERR | Unstacking error |
| 5 | STKERR | Stacking error |
| 7 | BFARVALID | BFAR holds the valid faulting address |

**BFSR = 0x82 = bit 7 + bit 1:**

| Bit | Name | Meaning |
|-----|------|---------|
| 1 | **PRECISERR** | A **precise** data bus error occurred — the processor can pinpoint the exact instruction that caused the fault. |
| 7 | **BFARVALID** | The BFAR register contains the valid faulting address. |

## BFAR = 0x20030000 — **Valid** (confirmed by BFARVALID)

This is the address that caused the bus fault.

## MMFAR = 0x20030000

Not meaningful here — BFARVALID is set, not MMFARVALID (bit 16 of CFSR would be set for that, and UFSR/MMFSR are clean). The MMFAR register simply retains a stale/coincident value.

---

## Summary of the Fault

- **Faulting access:** A **precise data access** (load or store) to address **0x20030000**.
- **Fault type:** **BusFault** (escalated to HardFault because BusFault wasn't enabled).

## Most Likely Cause

The device has **192 KB of SRAM** starting at `0x20000000`, so valid SRAM spans:

```
0x20000000 – 0x2002FFFF   (192 KB = 0x30000 bytes)
```

The faulting address **0x20030000** is **exactly the first byte past the end of SRAM** (0x20000000 + 0x30000 = 0x20030000).

**Most likely cause: a buffer overflow or out-of-bounds array access** — the code walked off the end of a buffer allocated at the top of SRAM (or a pointer was incremented past the last valid address). Because the bus error is **precise**, the CPU caught the fault at the exact instruction performing the access, making it straightforward to locate in the debugger.