# HardFault Register Decode

## Given

| Register | Value |
|---|---|
| HFSR  | `0x40000000` |
| CFSR  | `0x00008200` |
| BFAR  | `0x20030000` |
| MMFAR | `0x20030000` |

## HFSR = 0x40000000 — only bit 31 set

- **FORCED (bit 31)**: The HardFault was *forced* — a configurable fault (a bus fault here) was escalated to a HardFault because bus faults are enabled and a MemManage or Usage fault handler was not enabled/configured to take it, or the fault occurred while handling another exception. The HardFault is a symptom; the real cause is in CFSR.

## CFSR = 0x00008200 — bits 9 and 15 set

The CFSR splits into MMFSR (bits 0–7), BFSR (bits 8–15), UFSR (bits 16–31).

- **Bit 9 → BFSR bit 1: `PRECISERR`** (Precise data bus error). A **data bus error was reported precisely**, meaning the bus (bus fabric / memory controller / bus matrix) returned an error response for a specific data access, and the processor could attribute it exactly to the instruction whose access caused it (no write buffer / outstanding-access imprecision).
- **Bit 15 → BFSR bit 7: `BFARVALID`**. The contents of the **BFAR register are valid** and hold the faulting data address.

Nothing is set in MMFSR (no MemManage violation — this is *not* an MPU rejection) and nothing is set in UFSR (no usage fault such as unaligned access, DIV-by-zero, or invalid load/exclusive).

## Which address register is valid, and the faulting access

- **BFAR = `0x20030000` is the valid address** — `BFARVALID = 1` says so.
- **MMFAR is *not* valid.** `MMARVALID` (MMFSR bit 7) is clear, so the value sitting in MMFAR must be ignored (its contents are meaningless/leftover, even though they happen to coincide here).
- The faulting access was a **precise data access (read or write) to `0x20030000`** that received a bus error response.

## Most likely cause

The part has **192 KB of SRAM at `0x20000000`**, so the valid SRAM range is:

```
0x20000000 .. 0x2002FFFF   (0x20000000 + 0x30000 - 1)
```

`0x20030000` is **exactly one word past the end of SRAM** (0x20000000 + 192 KB). The first address outside the RAM region has no memory and no peripheral mapped there, so the bus returns an error → precise bus fault → forced HardFault.

This is the classic signature of an **array/buffer overrun at the end of a buffer**: an index or pointer walks off the top of a RAM buffer whose last valid byte is `0x2002FFFF`, and the very next access hits unmapped space. Typical culprits:

- writing past the end of an array (`buf[n]` where `buf` ends at the top of RAM),
- a `malloc`/heap allocation running into the top-of-RAM region,
- a stack overflow growing into (or past) the end of the SRAM region,
- an off-by-one in a memcpy/loop bound.

**Recommended fix**: inspect the load/store at the faulting PC (the PRECISERR flag means the stacked PC in the exception frame points at the exact offending instruction), find the buffer indexed by that access, and fix the bound/index. Enabling the MPU to trap accesses above the RAM end as an imprecise-to-precise debug aid is also a common technique.

## C helper for decoding these registers

```c
#include <stdint.h>

typedef struct {
    uint32_t hfsr, cfsr, bfar, mmfar;
} fault_regs_t;

void decode_fault(const fault_regs_t *f) {
    // HFSR
    if (f->hfsr & (1u << 30)) { /* VECTTBL: fault on vector table read */ }
    if (f->hfsr & (1u << 31)) { /* FORCED: escalated to HardFault */ }

    // CFSR: MMFSR (bits 0-7), BFSR (bits 8-15), UFSR (bits 16-31)
    uint32_t bfsr = (f->cfsr >> 8) & 0xFF;
    uint32_t mmfsr = f->cfsr & 0xFF;
    uint32_t ufsr = (f->cfsr >> 16) & 0xFFFF;

    if (bfsr & (1u << 1)) {
        // PRECISERR: precise data bus error, BFAR holds the address
    }
    if (bfsr & (1u << 7)) {
        // BFARVALID: BFAR = 0x20030000 is the faulting data address
    }
    (void)mmfsr; (void)ufsr; // both zero in this case -> MMFAR invalid
}
```