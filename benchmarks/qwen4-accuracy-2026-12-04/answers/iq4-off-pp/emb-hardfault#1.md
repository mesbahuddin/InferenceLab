# HardFault Register Decode

## Step 1 — HFSR (0x40000000)

| Bit | Name | Set? | Meaning |
|-----|------|------|---------|
| 30 | **FORCED** | ✅ **1** | The fault was escalated to HardFault because a configurable fault (MemManage, Bus, or Usage) had its handler disabled (SHCSR bit = 0). The original fault type must be read from CFSR. |

No other HFSR bits are set (no VECTTBL at bit 1, no DEBUGEVT at bit 31).

---

## Step 2 — CFSR (0x00008200) → decomposed into sub-registers

The CFSR is three stacked 8-bit fields:

```
Bits [31:25]  BFARVALID region   → 0
Bits [23:16]  BFSR (Bus Fault)   → 0x00
Bits [15: 8]  MMFSR              → 0x82
Bits [ 7: 0]  UFSR               → 0x00
```

### MMFSR = 0x82 — two bits set

| Bit | Name | Set? | Meaning |
|-----|------|------|---------|
| 7 | **MMIARVALID** | ✅ **1** | The MMFAR register holds the valid faulting address. |
| 1 | **MSTKE** | ✅ **1** | Unstacking error — the processor tried to **pop exception state from an illegal/unmapped stack location** during exception entry or exit (e.g., restoring registers from a bad SP). |

### UFSR = 0x00 — no usage faults
No UNALIGNED, DIVBYZERO, NOCP, INVPC, INVSTATE, or UNDEFINSTR.

### BFSR = 0x00 — no bus faults
No IBUSERR, PRECISERR, IMPRECISERR, or STKERR.

---

## Step 3 — Address Registers

| Register | Value | Valid? | Notes |
|----------|-------|--------|-------|
| **MMFAR** | `0x20030000` | ✅ **Yes** (MMIARVALID = 1) | The address that caused the MemManage fault. |
| BFAR | — | ❌ No (BFARVALID = 0) | Not applicable; no bus fault occurred. |

### Nature of the faulting access

The **MSTKE** bit means the processor was performing a **stack pop** (restoring R0–R3, R12, LR, PC, xPSR — or part of lazy FP state) from an address that the MPU rejected. The stack pointer (or an intermediate unstacking pointer) had reached **`0x20030000`**, which lies outside the permitted SRAM region.

---

## Step 4 — Most Likely Root Cause

```
SRAM base:   0x20000000
SRAM size:   192 KB = 0x30000 bytes
SRAM end:    0x20030000   ← exclusive upper bound
Faulting addr: 0x20030000  ← first byte PAST the end
```

**The stack has overflowed past the top of SRAM.**

During exception entry (or during lazy FP stacking/unstacking), the hardware pushed or attempted to pop the exception frame starting at a stack pointer that had already grown so large it reached exactly `0x20030000` — the first address beyond the 192 KB region. The MPU's SRAM region (configured for `0x20000000–0x2002FFFF`) correctly flagged this as a permission violation, but since MemManage wasn't enabled at the handler level, it escalated to HardFault with HFSR.FORCED set.

### Common concrete causes

| Cause | Detail |
|-------|--------|
| **Stack overflow in normal code** | Deep recursion, large stack-allocated buffers, or excessive local variables drove SP down past `0x20030000`. |
| **MSP/PSP misconfiguration** | The linker script placed the initial SP at the wrong value, or RTOS tasks have undersized stacks. |
| **Stack corruption** | A wild write clobbered the saved SP in a prior exception frame, so unstacking used a bogus pointer. |

### Recommended fixes

1. **Enable MemManage first** (set `SHCSR.USGFAULTENA` and configure an MPU region) so you get a precise, early fault instead of escalation.
2. **Add a stack guard / watermark check** — fill the bottom of the stack with a known pattern or use a tool like FreeRTOS's `uxTaskGetStackHighWaterMark()`.
3. **Verify the linker script**: ensure `_estack` (or equivalent) equals `0x20030000` and that no other section overlaps it.
4. **Audit call depth and local allocations** — especially in ISRs, which use MSP and may share a small default stack.