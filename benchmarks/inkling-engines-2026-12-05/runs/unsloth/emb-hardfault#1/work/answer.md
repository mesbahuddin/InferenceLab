# Cortex-M4 HardFault register decode

Given registers:

- `HFSR  = 0x40000000`
- `CFSR  = 0x00008200`
- `BFAR  = 0x20030000`
- `MMFAR = 0x20030000`

192 KB of SRAM at `0x20000000` → range `0x20000000`–`0x2002FFFF` (one-past-end = `0x20030000`).

## 1. HFSR = 0x40000000

Bit-level decode: bit **30** is the only bit set (`0x40000000 = 2^30`).

The architecturally defined HFSR bits on Cortex-M4 (ARMv7-M) are:

| Bit | CMSIS | Meaning | Set? |
|-----|-------|---------|------|
| 31 | `HFSR_FORCE_M`   | Forced HardFault (a forced hard fault occurred, e.g. from a forced event) | **No** |
| 1  | `HFSR_VECTTBL_M` | Invalid vector table address | **No** |
| 0  | `HFSR_DEBUGEVT_M` | Debug event caused the HardFault | **No** |

**None of the documented HFSR status bits is set.** Bit 30 is *reserved* in the ARMv7-M HFSR (bits 30–2 are reserved). So, taken literally, the value is inconsistent with a normally-read register — most likely a misreported/typo'd value or a misread. In particular, the fault is **not** an invalid vector table (VECTTBL is clear) nor a debug event (DEBUGEVT is clear). If the intended register value was `0x80000000` (bit 31 / `FORCE`), that would mean a forced HardFault — but as written, bit 30 set is not a documented HFSR state. It is a red flag worth re-checking (re-read the register, or verify the debugger read) before acting on the HFSR alone.

## 2. CFSR = 0x00008200

Bit-level decode: bits **15** (`0x8000`) and **9** (`0x0200`) are set.

| Bit | CMSIS | Meaning | Set? |
|-----|-------|---------|------|
| 31 | `CFSR_UNSTKERR_M`   | Unstacking error | No |
| 30 | `CFSR_INVSTATE_M`   | Invalid state | No |
| 29 | `CFSR_IBBPTR_M`     | Invalid buffer pointer | No |
| 28 | `CFSR_PRECISERR_M`  | Precise MemManage fault | No |
| 27 | `CFSR_IMPRECISERR_M`| Imprecise bus fault | No |
| 15 | — (reserved)       | reserved | **Yes** |
| 9  | `CFSR_STKOF_M`     | **Stack overflow** | **Yes** |
| 8  | `CFSR_UFSR_M`      | Usage fault (see UFSR bits 0–7) | No |

- **Bit 9 — STKOF (`CFSR_STKOF_M`): Stack overflow.** The stack ran out of space / SP went past the valid stack region. This is the one documented, actionable status bit set here.
- **Bit 15 — reserved.** Not a defined CFSR bit in ARMv7-M (only bits 31/30/29/28/27/9/8 are defined). Like HFSR bit 30, this is unexpected.

No precise/imprecise memory-fault bits are set, and no usage-fault indication (bit 8) is set — so this is **not** a MemManage or bus fault as reported by CFSR.

## 3. Which address register is valid?

Per ARMv7-M architecture:

- `MMFAR` is architecturally valid **only** when `PRECISERR` (CFSR bit 28) is set — i.e. a precise MemManage fault.
- `BFAR` is architecturally valid **only** when `IMPRECISERR` (CFSR bit 27) is set — i.e. an imprecise bus fault.

Neither bit is set in this CFSR, so **strictly, neither `MMFAR` nor `BFAR` is architecturally valid** — both merely read `0x20030000` (the same value, which can happen because the registers may hold stale/identical data even when their validity bit is clear).

The value they both report is still the natural lead to investigate: `0x20030000` = **one-past-the-end of the SRAM block** (`0x20000000 + 0x30000 = 0x20030000`). The faulting access was a memory read/write to that address — one byte past the top of SRAM, in the unmapped/outside region.

## 4. Most likely cause

**Stack overflow.** Consistent with:

- `CFSR.STKOF` set (bit 9) — the only documented fault bit;
- the fault address `0x20030000` being exactly one past the end of the 192 KB SRAM block.

On a 192 KB SRAM part, this points to the stack running off the end of SRAM (e.g. stack origin/length misconfigured in the linker script, an over-small `Stack_Size`, deep recursion/large locals, or a stack pointed at the wrong region), so the stack push/pop landed at `0x20030000` — outside the only writable memory.

Actions to take before trusting the addresses:
1. Re-read `HFSR`/`CFSR` — both contain an unexpected reserved bit set (HFSR bit 30, CFSR bit 15), and neither documented HFSR bit is set; verify the values and the debugger/register read path.
2. Verify `_estack` / `_sstack` / `Stack_Size` in the linker script and that the stack origin sits inside the SRAM (`0x20000000`–`0x2002FFFF`), and that it is sized for the worst-case call chain.
3. Look at the call stack / return address at HardFault time and hunt for recursive or unbounded calls, large by-value arrays, or miscompiled stack usage.

## Summary

| Register | Value | Decode |
|----------|-------|--------|
| HFSR | `0x40000000` | Bit 30 — reserved; no documented HFSR bit set (not a vector-table/debug/forced fault). Unexpected, re-check. |
| CFSR | `0x00008200` | Bit 9 = `STKOF` (stack overflow) — the actionable fault. Bit 15 = reserved, unexpected. |
| BFAR | `0x20030000` | Only architecturally valid if `IMPRECISERR` (bit 27) were set; not valid here. |
| MMFAR | `0x20030000` | Only architecturally valid if `PRECISERR` (bit 28) were set; not valid here. |

**Faulting access:** a load/store at `0x20030000`, the first address beyond the 192 KB SRAM block. **Most likely cause:** stack overflow (stack exhausted / running past the end of SRAM). Note the combined register values are inconsistent with clean hardware state (reserved bits set, no documented HFSR bit set, no precise/imprecise CFSR bits), so the registers should be re-verified and the linker stack configuration checked before the fault address is fully trusted.
