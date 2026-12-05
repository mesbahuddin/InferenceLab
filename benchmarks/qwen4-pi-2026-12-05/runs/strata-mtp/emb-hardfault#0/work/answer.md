# HardFault register decode

## Raw values

| Register | Value | Set bit(s) |
|----------|-------|------------|
| HFSR | `0x40000000` | bit 30 — **VECTTBL** |
| CFSR | `0x00008200` | bit 15 — **BFARVALID**, bit 9 — **INVSTATE** (UFSR[1]) |
| BFAR | `0x20030000` | valid (because BFARVALID = 1) |
| MMFAR | `0x20030000` | **not** valid (MMFSR.MMARVALID = 0); its content is stale/residual |

## Bit-by-bit decode

### HFSR = 0x40000000 (bit 30 set)

- **HFSR.30 VECTTBL** — "Vector table read error on exception stacking." A bus error occurred on an instruction/vector-table read performed by the processor during exception entry (fetching the exception vector / stacking). Per the ARMv7-M ARM, VECTTBL does **not** update MMFAR/BFAR, and it forces escalation to HardFault regardless of the `SHCSR`/`SCB->SHPR` enable state of the underlying fault.
- **HFSR.1 FORCED** = 0 — the fault did *not* arrive via forced-escalation of a disabled configurable fault.

### CFSR = 0x00008200

The CFSR is a composite register:

```c
// CFSR layout (ARMv7-M, e.g. Cortex-M4 / STM32F4)
// CFSR [ 7: 0] = MMFSR  (mem manage fault status)
// CFSR [15: 8] = UFSR   (usage fault status)  + BFARVALID at bit 15
// CFSR [23:16] = BFSR   (bus fault status)    + HFSR mirror at [31:16]

0x00008200 = 0x00008000 | 0x00000200
           = CFSR[15]   | CFSR[9]
```

- **CFSR.15 BFARVALID** — the **BFAR** register holds the valid address of the faulting bus/precise fault.
- **CFSR.9 INVSTATE** (UFSR.INVSTATE) — a usage fault: the processor attempted an instruction that would cause the EPSR **T bit** to take an invalid (0) value — e.g. a `BX`/`BLX`/branch or an `EXC_RETURN` to a non-Thumb address, or loading a function pointer with the low bit clear (thumb bit lost).
- Nothing else is set: MMFSR is entirely 0 (`IACCVIOL=0`, `DACCVIOL=0`, `MMARVALID=0`, no stack faults), UFSR has no `UNDEFINSTR`/`INVPC`/`NOCP`/`UNALIGNED`/`DIVBYZERO`, and BFSR has no `IMPRECISERR`/`PRECISERR`.

## Which address register is valid?

**BFAR is valid** (`BFARVALID = 1`), and it contains **`0x20030000`**.

**MMFAR must be ignored.** Even though it reads back the same value, the MemManage status byte of the CFSR is 0, so `MMFSR.MMARVALID` is clear — MMFAR holds stale/residual data and is meaningless.

**The faulting access:** the reported faulting address is the *data* access to **`0x20030000`**, recorded in BFAR. (BFARVALID alone does not encode direction; on a Cortex-M4 the fault was a data access to that address. The accompanying `VECTTBL` shows the situation escalated into HardFault during exception entry — e.g., the fault could not be cleanly taken, or the exception machinery itself ran into the bad region.)

## Most likely cause

This is a part with **192 KB of SRAM starting at `0x20000000`**, so the SRAM map is:

```
SRAM: 0x20000000 .. 0x2002FFFF   (192 KB = 0x30000 bytes)
                 ^0x20030000 = FIRST ADDRESS PAST THE END of SRAM
```

`0x20030000` is **exactly one byte past the top of SRAM**. The faulting access at BFAR is therefore an **out-of-bounds access just beyond the end of the SRAM bank** — the classic signature of:

- an **off-by-one buffer overflow** (e.g., writing `buf[192*1024]` on a buffer sized exactly to the remaining SRAM, or a loop/copy that runs one element too far), or
- a pointer/index running past the end of the last RAM region (e.g., a heap/stack pointer marching off the end of SRAM3 into a non-existent/unguarded address range, hitting a bus error rather than wrapping).

Because the access lands outside any implemented memory, the bus returns an error; the fault escalates to HardFault (visible in HFSR), while BFAR preserves the offending address thanks to BFARVALID.

**Secondary clue — `INVSTATE`:** the `INVSTATE` bit suggests the corrupt state/overflow may also (or as a result) have clobbered a function pointer or return address with a value whose Thumb bit is clear (bit0 = 0). A very common combined story on these parts: a buffer overflow in RAM corrupts a function pointer/stack entry, the corrupted `BX`/`EXC_RETURN` (INVSTATE) and the out-of-range pointer (BFAR = 0x20030000) both fire, and the core ends up in `HardFault_Handler`.

### Suggested debug steps

```c
// In the HardFault handler, capture the stacked frame:
uint32_t cfsr = SCB->CFSR;      // 0x00008200
uint32_t bfar = SCB->BFAR;      // 0x20030000
uint32_t hfsr = SCB->HFSR;      // 0x40000000
// Walk the stack (or the __stack pointer region) for the return address,
// then check for a RAM buffer/index whose end lands exactly at 0x20030000.
```

**Bottom line:** BFAR is the valid address register (BFARVALID=1) and reports a data access to `0x20030000` — the first address beyond the 192 KB SRAM at `0x20000000`. Most likely cause: an off-by-one out-of-bounds read/write past the end of SRAM, with the `INVSTATE` bit hinting that corrupted state (e.g., a clobbered Thumb-bit function pointer) accompanied the memory error.