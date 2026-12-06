# HardFault register decode

## HFSR = 0x40000000

| Bit | Field | Meaning |
|---|---|---|
| 30 | **FORCED** | The HardFault was *forced* — i.e. escalated from a lower-priority fault (here a BusFault), not a direct fault of the core. The core could not (or would not) take the BusFault on its own: `SCR.SEVONHF`/BusFault enable routing let it promote to HardFault, or the handler for the BusFault was disabled. |

No other HFSR bits (VFVTABLE, etc.) are set.

## CFSR = 0x00008200

The CFSR splits into three status bytes:

- **MMFSR (bits 7:0) = 0x00** — no Memory Management fault (no MMU/AP violation bits set; on a Cortex-M4 with only an MPU this simply means the MPU reported nothing).
- **BFSR (bits 15:8) = 0x8200**:
  | Bit | Field | Meaning |
  |---|---|---|
  | 9 | **PRECISERR** | A **precise** data bus error: the faulting access completed detection at the bus, so BFAR holds the exact address of the failing access (it was not a buffered/imprecise write that may be reported late). |
  | 15 | **BFARVALID** | The contents of BFAR are valid — the address recorded is the real faulting access address. |
- **UFSR (bits 31:16) = 0x00** — no Usage Fault (undefined instruction, invalid state, unaligned access, division by zero, etc.).

## Which address register is valid, and the faulting access

- **BFAR = 0x20030000 is the valid register** (BFARVALID = 1).
- **MMFAR = 0x20030000 must be ignored** — MMFARVALID is not set, so MMFAR carries no information (its identical value is coincidental/unreliable).
- The fault was a **precise bus error on a data access (load or store) to address 0x20030000**: the peripheral bus (AXI/AHB) returned a decode error because no agent responds at that address. Since PRECISERR is set, this is the *current* instruction's access, not a delayed write — the PC captured in the stacked frame points at the offending load/store.

## Most likely cause

On this part, 192 KB of SRAM at 0x20000000 spans:

```c
/* SRAM region */
#define SRAM_BASE   0x20000000u
#define SRAM_SIZE   (192u * 1024u)          /* 0x30000 bytes */
#define SRAM_END    (SRAM_BASE + SRAM_SIZE) /* 0x20030000 — one past the last byte */
```

The last valid byte is `0x2002FFFF`; **0x20030000 is exactly one word past the end of SRAM**, in an unmapped region where no slave responds.

So the most likely cause is an **out-of-bounds access just past the end of a SRAM-resident object**, e.g.:

- a buffer overflow / off-by-one in an array indexed past its end,
- an overrun of a global/static buffer or heap block placed at the top of SRAM (linker layout puts some object at the end, and code writes `buf[len]` or `buf[len]`-equivalent one element too far),
- stack overflow walking downward/upward past the mapped SRAM into the hole at `0x20030000` (stack placed high in RAM and exhausted).

Because the error is precise and lands exactly on the boundary, "access one element past the last 192 KB SRAM byte" is the signature. Debug steps: inspect the stacked PC to find the offending instruction, resolve the pointer used, and check the linker map for an object ending at `0x2002FFFF`.