# HardFault register decode

## Raw values

| Register | Value | Meaning |
|----------|-------|---------|
| HFSR | `0x40000000` | Halting Fault Status Register |
| CFSR | `0x00008200` | Configurable Fault Status Register |
| BFAR | `0x20030000` | Bus Fault Address Register |
| MMFAR | `0x20030000` | Memory Management Fault Address Register |

## Status bits that are set

### HFSR = `0x40000000` (only bit 30)

- **Bit 30 — `VECTTBL` (Vector Table fetch / bus error on vector-table read):** set.
  The processor hit a bus error while reading the exception vector table (during exception
  entry/exit). This is what escalated the event into the HardFault handler.
- **Bit 31 — `FORCED`: NOT set.** So this HardFault was *not* produced by escalating an
  enabled BusFault/MemManage/UsageFault; it is a direct fault taken on the vector-table fetch.

### CFSR = `0x00008200` (bits 9 and 15)

The CFSR is split into three sub-registers: `MMFSR` = bits[7:0], `BFSR` = bits[15:8],
`UFSR` = bits[31:16].

- **Bit 15 — `BFARVALID` (in `BFSR`):** set. The Bus Fault Address Register holds a *valid*
  faulting address.
- **Bit 9 — `PRECISERR` (in `BFSR`):** set. A **precise data bus error** — the offending data
  access is recoverable, so the stacked PC identifies the exact instruction that faulted.
- **Bit 8 — `IBUSERR`: NOT set**, so this was *not* an instruction-prefetch bus fault; it is a
  data access.
- **`MMFSR` = `0x00`** — no memory-management faults. In particular **`MMARVALID` (bit 6) is
  clear**, so `MMFAR` is *not* valid.
- **`UFSR` = `0x0000`** — no usage faults (no UNALIGNED, DIVBYZERO, etc.).

## Which address register is valid, and the faulting access

- **`BFAR` is the valid address register** (`BFARVALID` = 1). The faulting address is
  **`0x20030000`**.
- **`MMFAR` is NOT valid.** `MMARVALID` is clear, so even though `MMFAR` happens to hold
  `0x20030000`, it is stale/coincidental and must be ignored. (This is the classic trap: two
  address registers showing the same value, but only one is backed by its VALID bit.)
- **The faulting access** is a **precise data access (load or store) to address `0x20030000`**.
  Because `PRECISERR` is set (and `IBUSERR` is clear), it is a *data* bus fault, not an
  instruction fetch, and not an MPU/memory-management violation. The registers alone do not
  distinguish read from write — it is a load or store to that data address.

## Most likely cause on a part with 192 KB of SRAM at `0x20000000`

The SRAM geometry:

- Base = `0x20000000`
- Size = 192 KB = `192 * 1024` = `0x30000` bytes
- Valid range = `0x20000000` … `0x2002FFFF` (last valid byte)
- **`0x20030000` = `0x20000000 + 0x30000` = exactly 192 KB past the base = the first byte
  immediately past the top of SRAM.**

So the faulting address `0x20030000` is **un-backed memory** — one byte beyond the end of the
192 KB SRAM. The most likely cause is an **out-of-bounds data access (buffer/array overrun,
off-by-one)**: code indexed or pointer-walked one element past the end of a buffer that sits at
the very top of SRAM, landing on `0x20030000` where there is no memory. The bus returns an
error → precise data bus fault (`PRECISERR` + `BFARVALID`) → surfaced as a HardFault (with
`VECTTBL` set because it was encountered while taking/handling the exception).

```c
/* SRAM geometry for this part */
#define SRAM_BASE  0x20000000u
#define SRAM_SIZE  (192u * 1024u)            /* 0x30000 bytes */
#define SRAM_TOP   (SRAM_BASE + SRAM_SIZE)   /* 0x20030000 = first byte PAST SRAM */

/* BFAR == 0x20030000 == SRAM_TOP  ->  one byte past the end of SRAM.
   Typical off-by-one / buffer-overrun pattern: */
uint8_t buf[N];          /* buffer ends exactly at SRAM_TOP */
buf[N] = 0;              /* writes to 0x20030000 -> precise bus fault (no memory there) */
```

### Summary

- **Set bits:** `HFSR.VECTTBL` (bit 30); `CFSR.BFARVALID` (bit 15); `CFSR.PRECISERR` (bit 9).
  `FORCED`, `IBUSERR`, `MMARVALID`, all `MMFSR`, all `UFSR` are clear.
- **Valid address register:** `BFAR` = `0x20030000`. `MMFAR` is invalid (`MMARVALID` clear).
- **Faulting access:** a precise **data** bus fault (load/store) to `0x20030000`.
- **Likely cause:** an out-of-bounds access landing exactly one byte past the top of the
  192 KB SRAM (`0x20030000` = `0x20000000 + 0x30000`), i.e. a buffer/array overrun into
  un-backed memory.