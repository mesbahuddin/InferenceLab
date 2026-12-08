# HardFault register decode

## Register values

| Register | Value |
|----------|-------|
| HFSR | `0x40000000` |
| CFSR | `0x00008200` |
| BFAR | `0x20030000` |
| MMFAR | `0x20030000` |

## HFSR = 0x40000000 — only one bit set

- **Bit 30 — `FORCED`** (HFSR[FORCED]): A configurable fault (BusFault, MemManage fault, or UsageFault) was *not* enabled in the System Control Block (`SHCSR`), so it escalated ("forced") into a HardFault. No other HFSR bits (`VECTTBL`, `DEBUGEVT`, `DISAMD`) are set.

  Takeaway: at least one of `BUSFAULTENA`, `MEMFAULTENA`, `USGFAULTENA` in `SCB->SHCSR` was clear, and the underlying fault is described by CFSR, not HFSR.

## CFSR = 0x00008200 — two bits set

CFSR is a read-only status register split into three 8-bit fields: MMFSR (bits 0–7), BFSR (bits 8–15), UFSR (bits 16–31).

`0x00008200 = 0x8000 | 0x0200`, both inside the BFSR field:

- **Bit 15 — `BFARVALID`** (BFSR[15]): the BFAR register holds the valid address of the faulting bus access.
- **Bit 9 — `PRECISERR`** (BFSR[9]): a **precise data bus error** — the bus error was detected synchronously with the exact instruction that performed the access (as opposed to `IMPRECISERR`, which is write-buffered and asynchronous). Nothing in the MMFSR or UFSR fields is set (`DACCVIOL`, `IACCVIOL`, `MMARVALID`, `UNSTKERR`, `STKERR`, `DIVBYZERO`, `UNALIGNED`, etc. are all clear).

## Which address register is valid, and what was the access

- **BFAR = `0x20030000` is the valid faulting address**, because `BFARVALID = 1`.
- **MMFAR is *not* valid.** It merely shows the same value, but its validity flag `MMARVALID` (CFSR bit 7) is clear, so MMFAR must be ignored. (On many parts MMFAR and BFAR read the same register or hold stale data.)
- Because `PRECISERR` is set, the fault is synchronous: the very next instruction after handling the fault performed a **bus access to address `0x20030000`** — typically a data **store or load** (precise bus errors are data accesses; the CFSR shows no instruction-prefetch error `IBUSERR`).
- On entry to the HardFault, the stacked PC (from the exception frame) is the faulting instruction itself, since the error was precise — you can look up that PC in the map file to find the exact line of code.

## Most likely cause on a part with 192 KB SRAM at 0x20000000

Valid SRAM spans `0x20000000`–`0x2002FFFF` (192 KB). The faulting address

```
BFAR = 0x20030000  →  0x30000 = 196608 bytes = 192 KB
```

is **exactly the first byte past the end of SRAM**. Nothing is mapped there, so the bus/interconnect raises a precise error on the access.

The most likely cause is therefore an **out-of-bounds memory access just past the end of a SRAM-resident buffer** — e.g.:

- an array/pointer walked one element too far (`buf[len]` on an off-by-one loop, an un-terminated string read, an unbounded `memcpy`/`strcpy`), or
- a pointer arithmetic / index bug that pushed a read/write slightly beyond a buffer or the stack, or
- a stack that overflowed into (or past) the top of SRAM if a large local/frame is placed near the end of RAM.

Since the address lands only 32 bytes past the SRAM boundary (and SRAM regions on such parts are usually padded/aligned), a heap or static buffer placed at the very top of RAM overflowing by a few elements is a very plausible specific scenario.

### How to confirm / fix

1. Take the stacked PC from the HardFault frame and map it to source (map file / `arm-none-eabi-addr2line`).
2. Check the linker map for which buffer or region sits at the top of RAM ending at `0x2002FFFF`.
3. Re-run with a bus fault enabled and bounded so you get the precise CFSR/BFAR report earlier in the pipeline, e.g.:

```c
SCB->SHCSR |= SCB_SHCSR_BUSFAULTENA_Msk   /* report precise bus errors as BusFault */
            | SCB_SHCSR_MEMFAULTENA_Msk
            | SCB_SHCSR_USGFAULTENA_Msk;
SCB->SHCSR &= ~SCB_SHCSR_MEMFAULTACT_Msk; /* keep MemManage off if desired */
```

then fix the off-by-one / bounds in the offending code (or move the buffer so overflow is caught by an MPU region / guard rather than silently corrupting memory).