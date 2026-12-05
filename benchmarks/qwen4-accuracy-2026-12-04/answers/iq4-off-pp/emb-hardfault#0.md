# HardFault Register Decode

## HFSR = 0x40000000 → Bit 30: FORCEDHARD

This means the fault was **escalated to a HardFault** because an enabled fault exception (MemManage, BusFault, or UsageFault) was either:
- Not enabled in the SHCSR register, or
- Occurred while already handling another fault (double fault), or
- Was a BusFault on a precise bus error with no handler configured.

The core could not take the "intended" exception, so it escalated to HardFault.

---

## CFSR = 0x00008200

This splits into two sub-registers:

### BFSR (Bits 15:8) — Bus Fault Status Register
| Bit | Name | Value | Meaning |
|-----|------|-------|---------|
| 8 | **IBUSERR** | 1 | An **instruction prefetch** bus error occurred. The CPU tried to fetch an instruction from the address in BFAR and the bus returned an error. |

### MMFSR (Bits 7:0) — MemManage Fault Status Register
All bits are zero — no MemManage fault flags set.

---

## Address Registers

| Register | Value | Valid? | Reason |
|----------|-------|--------|--------|
| **BFAR** | `0x20030000` | **Yes** | The BFARVALID bit (bit 15 of CFSR, which is bit 7 of the BFSR byte) — let me re-check. Actually CFSR = 0x00008200: bit 15 = 1 → **BFARVALID = 1**. So BFAR is valid and holds `0x20030000`. |
| MMFAR | `0x20030000` | No (MMFSR all zeros) | Stale/coincidental. |

Wait — let me re-examine the bit layout carefully.

### Precise Bit Breakdown of CFSR = 0x00008200

```
Bit 15: BFARVALID  = 1  ← BFAR holds the faulting address
Bit  9: PRECISERR  = 1  ← Bus fault occurred on a precise (write-buffer flushed) access
Bit  8: IBUSERR    = 1  ← Instruction prefetch bus error
```

**Correction:** Bit 9 is set, meaning this was a **precise bus fault on an instruction fetch**. The BFAR (`0x20030000`) is the address of the instruction that could not be fetched.

---

## Summary of All Set Bits

| Register | Bit | Name | Meaning |
|----------|-----|------|---------|
| HFSR | 30 | FORCEDHARD | Fault escalated to HardFault (underlying fault handler disabled or double-fault) |
| CFSR | 15 | BFARVALID | BFAR contains the valid faulting address |
| CFSR | 9 | PRECISERR | The bus error is precise — BFAR is exact, not imprecise/async |
| CFSR | 8 | IBUSERR | Instruction prefetch (fetch) caused the bus error |

**BFAR = `0x20030000`** — this is the address the CPU tried to **execute instructions from**.

---

## Most Likely Cause

On a Cortex-M4 part with **192 KB of SRAM** starting at `0x20000000`, valid SRAM spans:

```
0x20000000 – 0x2002FFFF   (192 KB)
```

The address `0x20030000` is **beyond the end of SRAM** by exactly 0 bytes — it's the first word past the 192 KB boundary. There is no peripheral or memory mapped there, so the bus returns an error on access.

**The CPU branched (or jumped) to address `0x20030000` and tried to fetch instructions from non-existent memory.** This is a classic symptom of:

1. **Stack overflow / corrupted stack frame** — A function's saved return address or a function pointer was overwritten (e.g., by a buffer overrun on the stack), causing a `return` or indirect call to jump to an address just past SRAM.
2. **Corrupted function pointer or vtable** — A callback pointer was clobbered with garbage that happens to point to `0x20030000`.
3. **Out-of-bounds array write near the top of SRAM** — A large buffer placed near `0x20030000` in the linker script overran, corrupting adjacent control data (return address, pointer) that then redirected execution off the end of RAM.

### Most Probable Root Cause

> **A stack overflow or out-of-bounds write corrupted a return address or function pointer, redirecting the PC to `0x20030000` — the first address past the 192 KB SRAM boundary — where no instruction fetch can succeed.**

### Debugging Steps

- Check the **stack pointer** value in the fault frame (pushed onto the stack before HardFault) — if it's near `0x20030000`, a stack overflow is confirmed.
- Inspect the linker map for where `.data`/`.bss`/heap end and whether anything was placed at or above `0x20030000`.
- Enable a **MPU region** covering all of SRAM with full access to catch illegal accesses before they become HardFaults, or use the stack limit register (PSPLIM) to trap stack overflows early.