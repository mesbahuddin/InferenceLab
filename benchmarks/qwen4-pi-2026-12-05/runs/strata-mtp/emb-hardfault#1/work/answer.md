# HardFault register decode

Raw values:

| Register | Value |
|----------|-------|
| HFSR | `0x40000000` |
| CFSR | `0x00008200` |
| BFAR | `0x20030000` |
| MMFAR | `0x20030000` |

## 1. HFSR = 0x40000000

The only bit set is bit 30:

- **`FORCED` (bit 30)** — *this is the only bit set.* It means the current HardFault was **forced**: the actual fault originated in a *configurable* fault (a BusFault or a MemManage fault) that was escalated to a HardFault because the corresponding enable bit in the System Control Block was clear (or the fault was otherwise unconfigurable/prerequisite-queued). The real cause is in `CFSR`, not in the HardFault itself.

So: **this is not a "primary" HardFault — decode `CFSR`.**

## 2. CFSR = 0x00008200

The CFSR is split into three fields: `MMFSR = CFSR[7:0]`, `BFSR = CFSR[15:8]`, `UFSR = CFSR[31:16]`.

`0x00008200` = `0b0000 0000 0000 0000 1000 0010 0000 0000` → bits **15** and **9** are set, both inside the BusFault status field:

- `MMFSR` = `0x00` → **no MemManage fault** (note in particular **`MMARVALID` (bit 7) is clear**, so MMFAR is *not* valid).
- `BFSR` (bits 15:8) = `0x82`:
  - **Bit 9 → `BFSR[1] = PRECISERR`** — a **precise bus error**: the failing bus transaction was one the processor could identify exactly; the faulting address is therefore reliably recorded in BFAR (e.g. a normal load/store, not a speculative or buffered access).
  - **Bit 15 → `BFSR[7] = BFARVALID`** — the address in **BFAR is valid** and is the address of the failing access.
- `UFSR` = `0x0000` → no UsageFault (`UNALIGNED`, `DIVBYZERO`, etc. all clear).

Summary: **BusFault, precise error, BFAR valid** — escalated to HardFault via HFSR.FORCED.

## 3. Which address register is valid, and what the access was

- **BFAR = `0x20030000` is the valid address register** (BFARVALID = 1).
- **MMFAR must be ignored.** It reads `0x20030000` only because it latches stale/duplicated values; with `MMARVALID` clear there was no MemManage fault at all.
- The faulting access was a **precise bus access to address `0x20030000`** — i.e. the core executed a load or store that the bus fabric could not complete, and (thanks to `PRECISERR`) the instruction/PC saved on the stacked frame corresponds exactly to that access.

## 4. Most likely cause

On a part with **192 KB of SRAM at `0x20000000`**, the valid SRAM range is:

```
0x20000000 .. 0x2002FFFF   (192 KB = 0x30000 bytes)
```

`0x20030000` is **exactly the first byte past the end of SRAM**. A precise bus error at that address means firmware dereferenced a pointer one step beyond the end of RAM, where there is no memory (and likely no bus decode for that region), so the bus returned an error.

Most likely cause: **an array/pointer access that ran just past the end of SRAM** — e.g. a buffer written with `buf[192*1024]`-worth of data off the top of a RAM region, a linked structure/memcpy that overran into unmapped space, or a stack that grew past the end of the RAM region into the unpopulated area above it. Because the faulting address is the exact byte after the last RAM byte, an off-by-one overrun (or stack overflow past the top of SRAM) is the prime suspect; the saved `PC`/`LR` on the exception stack frame will name the exact instruction doing the access.

### Reproducing the decode

```c
uint32_t hfsr = 0x40000000UL;
uint32_t cfsr = 0x00008200UL;
uint32_t bfar = 0x20030000UL;

uint32_t bfsr      = (cfsr >> 8) & 0xFF;   /* 0x82                    */
uint32_t precise   = (bfsr >> 1) & 1;     /* PRECISERR  = 1           */
uint32_t bfarvalid = (bfsr >> 7) & 1;     /* BFARVALID  = 1           */
uint32_t mmarvalid = (cfsr >> 7)  & 1;    /* MMARVALID  = 0 -> MMFAR invalid */
uint32_t forced    = (hfsr >> 30) & 1;    /* FORCED     = 1           */
```

**Bottom line:** HFSR.FORCED says a configurable fault escalated; CFSR's BFSR shows a *precise bus fault with BFAR valid*; the faulting access was to `0x20030000`, the first address beyond 192 KB of SRAM — almost certainly a pointer/array or stack access one word past the end of RAM.