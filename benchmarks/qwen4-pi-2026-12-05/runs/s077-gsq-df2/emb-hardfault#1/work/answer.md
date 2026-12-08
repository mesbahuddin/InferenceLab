# HardFault Register Decode

## 1. Register decode

### HFSR = 0x40000000

| Bit | Field | Set? | Meaning |
|----:|-------|------|---------|
| 31 | `FORCED` | No | Fault was *not* forced/escalated from another fault during exception handling |
| 30 | `VECTBL` | **Yes** (0x40000000) | "Vector table fetch" — the fault occurred **before the vector-table read of exception entry completed** and was escalated to HardFault. This happens when the fault strikes during exception entry itself (e.g. stacking the exception frame to a bad stack) rather than in normal instruction flow |
| 29 | `DEBUGEVT` | No | Not a debug event |

Because `FORCED` is **not** set, the CFSR and fault-address registers still hold the *original* fault's information — nothing has been overwritten by a later fault.

### CFSR = 0x00008200

0x8200 = 0x8000 + 0x0200 → **bits 15 and 9**, both inside the BusFault Status Register (bits 15:8):

| Bit | Field | Set? | Meaning |
|----:|-------|------|---------|
| 15 | `BFARVALID` | **Yes** | The faulting address is valid and is stored in `BFAR` |
| 14–10 | (`ISY`, `STKIL`, `MULTI`, `AXT`, …) | No | Imprecise/other bus-fault conditions not present |
| 9 | `PRECISERR` | **Yes** | **Precise bus error** — a data access to a specific address caused the fault; that address (in `BFAR`) is the one the processor actually tried to access |
| 8 | `IBUSERR` | No | Not an instruction-prefetch bus error |

Nothing else is set:

- **MemManage** (bits 7:0): `MMFARVALID` (bit 7) and `MMIIV/other` bits are clear → **this is not an MPU violation**.
- **UsageFault** (bits 23:16 + 24): `UNALIGNED`, `DIVBYZERO`, `STKOF`, `NOCP`, `INVSTATE`, `UNCHECKED`, etc. are all clear.

## 2. Which address register is valid, and the faulting access

- **`BFAR` is valid** (`CFSR.BFARVALID` = 1): **BFAR = 0x20030000**.
- **`MMFAR` is *not* valid** — `MMFARVALID` is clear, so its contents are meaningless (its value merely matches BFAR coincidentally; do not use it).

The fault is a **precise data-bus error**: the core issued a **read or write to address 0x20030000**, the bus/interconnect returned an error decode (no slave responds there), and — because the fault happened during exception entry, before the vector fetch completed (`HFSR.VECTBL`) — it was escalated into `HardFault_Handler` instead of `BusFault_Handler`.

## 3. Most likely cause

The part has **192 KB of SRAM at 0x20000000**, i.e. it occupies

```
0x20000000 .. 0x2002FFFF   (192 KB = 0x30000 bytes)
```

**0x20030000 is exactly one word past the top of SRAM** — an unmapped address. A precise bus error there is the classic signature of an access that has just run off the end of the RAM:

- **Stack overflow / corrupted stack pointer**: the stack grew (or was reset to) a pointer at/above `0x20030000`. With `HFSR.VECTBL` set, the most consistent story is that the fault occurred **during exception entry** — pushing the exception frame (or fetching a vector) hit the unmapped region, so the processor escalated directly to HardFault.
- **Heap/buffer overrun**: an array or `malloc`'d buffer walked one word past the end of RAM (e.g. `buf[N]` off-by-one, a linker script placing a section past `0x2002FFFF`).
- **A pointer explicitly set to 0x20030000** (bad cast, wrong base address, pointer arithmetic gone wrong) and dereferenced.

Bottom line: **a precise bus fault on a data access to 0x20030000, the first address beyond the 192 KB SRAM — most likely a stack or buffer that overflowed the end of RAM, faulting during exception entry (hence VECTBL and escalation to HardFault).** Check the linker's RAM region end, map the stack high-water mark, and inspect any pointer near `0x20030000`.

## Reference decode snippet

```c
// Fault register layout used above (ARMv7-M, e.g. Cortex-M4)
#define HFSR_FORCED     0x80000000u  // bit 31
#define HFSR_VECTBL     0x40000000u  // bit 30  <-- set in HFSR
#define CFSR_MMARVALID  0x00000080u  // bit 7   (MemManage)
#define CFSR_MMFSR      0x000000FFu  // bits 7:0
#define CFSR_IBUSERR    0x00000100u  // bit 8   (BusFault)
#define CFSR_PRECISERR  0x00000200u  // bit 9   <-- set in CFSR
#define CFSR_BFARVALID  0x00008000u  // bit 15  <-- set in CFSR

// For this fault:
//   HFSR = 0x40000000 -> VECTBL only
//   CFSR = 0x00008200 -> BFARVALID | PRECISERR only
//   BFAR = 0x20030000 valid; MMFAR invalid (MMFARVALID = 0)
//   SRAM: 0x20000000..0x2002FFFF (192 KB) -> 0x20030000 is unmapped
```

*(All UsageFault and MemManage bits in the CFSR are clear, so their positions don't matter for this decode.)*
