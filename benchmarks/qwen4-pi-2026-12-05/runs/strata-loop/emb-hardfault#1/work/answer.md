# HardFault register decode

## Raw values

| Register | Value |
|---|---|
| HFSR | `0x40000000` |
| CFSR | `0x00008200` |
| BFAR | `0x20030000` |
| MMFAR | `0x20030000` |

## HFSR = 0x40000000 — only FORCED set

The register has exactly one bit set:

- **Bit 30 — FORCED** (`0x40000000`): *set*. This HardFault is **forced**, i.e. it was escalated from another fault (here a BusFault), not generated directly by the HardFault conditions themselves. Escalation happens when a configurable fault (BusFault/MemManage) is enabled but its handler is not implemented, or when such a fault occurs in exception-return context. So the real faulting cause is recorded in the CFSR, not in the HFSR itself.
- All other HFSR bits (VECTTBL, DEBUGEVR, DIVBYZERO, UNALIGNED, NOCP) are **clear**.

## CFSR = 0x00008200 — two bits set

`0x8200 = 0x8000 | 0x0200`:

- **Bit 15 — BFARVALID** (BusFault Status Register, BFSR): *set*. The BFAR register holds the correct address of the faulting access.
- **Bit 9 — PRECISERR** (BFSR): *set*. A **precise BusFault**: the offending bus/data access to the address in BFAR **was executed and did take place** (unlike an imprecise error, the fault is reported synchronously at the exact instruction). Typical on Cortex-M4 for strongly-ordered/device or invalid-memory accesses.
- Everything else is clear: no MMFSR bits (IACCVIOL, DACCVIOL, MMARVALID = 0), no UFSR bits (UNDEFINSTR, INVSTATE, INVPC, NOCP, STKOF), no DIV_0 or UNALIGNED.

## Which address register is valid

- **BFAR = `0x20030000` is valid** (BFARVALID = 1). This is the address of the faulting access, and PRECISERR means it's exact.
- **MMFAR is *not* valid.** Its value `0x20030000` is stale/garbage — MMARVALID (CFSR bit 7) is clear, so MMFAR must be ignored. (It happens to hold the same number here only by coincidence or leftover.)
- The faulting access was therefore a **data (bus) access to `0x20030000`**, not a memory-protection (MPU) violation — no MMF bits are set.

## Most likely cause on this part

The part has **192 KB of SRAM at `0x20000000`**:

```c
/* SRAM map */
#define SRAM_BASE   0x20000000u
#define SRAM_SIZE   (192u * 1024u)   /* 0x30000 bytes */
#define SRAM_END    (SRAM_BASE + SRAM_SIZE) /* 0x20030000 — one past last byte */

/* Valid SRAM: 0x20000000 .. 0x2002FFFF inclusive */
```

`0x20030000` is exactly **one byte past the end of SRAM** — the first address *outside* the RAM region. Reading/writing there hits no peripheral and no memory, so the bus returns an error → precise BusFault → escalated to a forced HardFault (matching HFSR.FORCED).

Most likely causes (in order of probability):

1. **Buffer/index overrun at the top of RAM** — e.g. a `memcpy`/loop writing one element past the end of an array that ends at `0x2002FFFF`, or an off-by-one where `SRAM_END` is used as a copy length limit.
2. **Stack overflow** — if the stack is placed near the top of a region and its limits are misconfigured (or a heap grows up toward `0x20030000`), pushes/spills can land exactly there. Check the linker script's stack/heap bounds.
3. **Dangling/garbage pointer** just past the RAM region used for a heap or DMA buffer.

Bottom line: **the firmware performed a precise data read/write to `0x20030000`, the first address beyond the 192 KB SRAM, producing a precise BusFault that escalated to a forced HardFault.** Inspect the stack pointer and any array/DMA buffer boundaries near the end of RAM; add MPU regions or a guard word at `0x2002FFF0`–`0x2002FFFF` to catch the overrun earlier.

```c
/* Example: check a faulting pointer */
uint32_t fault_addr = BFAR; /* 0x20030000 */
if (fault_addr >= SRAM_END) {
    /* access is outside SRAM — buffer overrun / bad pointer */
}
```