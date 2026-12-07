# HardFault decode

## Register decoding

### HFSR = 0x40000000

| Bit | Field | Meaning |
|-----|-------|---------|
| 30 | `FORCEDDIS` (forced hard fault, forced to 1) | The HardFault was **not generated directly** by a HardFault condition. Instead, a configurable fault (BusFault here) was escalated to a HardFault because it was enabled **and** could not be handled on its own — typically because BusFault was not enabled in `SHCSR`, or the BusFault handler returned. |

No other HFSR bits (`VECTTBL` bit 1, `DEBUGEVT` bit 31, `UNDEFINSTR` bit 0, `INVSTATE` bit 25, `INVPC` bit 26, `NOCP` bit 28) are set.

### CFSR = 0x00008200

The CFSR is split into three status bytes: MMFSR (bits 7:0), BFSR (bits 15:8), UFSR (bits 31:16).
`0x00008200` → MMFSR = 0x00, BFSR = 0x82, UFSR = 0x0000.

Set bits:

| Bit | Register.Field | Meaning |
|-----|----------------|---------|
| 9  | BFSR → `BFARVALID` (0x0200) | The contents of the **BFAR register are valid**: it holds the exact address of the bus fault. |
| 15 | BFSR → `PRECISERR` (0x8000) | **Precise bus fault**: the fault was detected synchronously by the bus (e.g. Cortex-M4 with an AXI/AHB-APB bridge, `SCB_CFSR_BFSR_PRECISERR=1`), so the stacked PC in the exception frame points **exactly at the faulting instruction**, and BFAR holds the faulting data address. |

Not set in BFSR: `IBUSERR` (16), `IMPISERR` (8), `UNSTKERR` (9 in BFSR context = 0x0200? — that is BFARVALID; `UNSTKERR` is 0x0100) — none of the imprecise/stacked variants (`IMPISERR`, `UNSTKERR`, `STKERR`, `LSPERR`) are set. MMFSR and UFSR are entirely 0, so this is **not** an MMU/memory-attribute fault and **not** a usage fault (no unaligned access, no divide-by-zero, no illegal instruction/UNALIGNED).

Note: MMFAR = 0x20030000 equals BFAR only coincidentally — the MMFSR is 0 and on most Cortex-M4 parts MMFAR is not even implemented (reads as 0 or a stale/undefined value). The valid address register here is **BFAR**.

## Which address register is valid, and the faulting access

- **BFAR is valid** (BFARVALID = 1) and holds **0x20030000**.
- The fault was **precise** (PRECISERR = 1), so the exception stack frame's stacked PC points at the exact instruction that performed the access to 0x20030000. It could have been a load or a store — PRECISERR alone doesn't say; you disassemble the instruction at the stacked PC (e.g. an `LDR`/`STR` with address 0x20030000) to tell which.

## Most likely cause

On a part with **192 KB of SRAM starting at 0x20000000**, the valid SRAM range is:

```
0x20000000 – 0x2002FFFF   (192 KB = 0x30000 bytes)
```

The faulting address **0x20030000 is exactly one byte past the end of SRAM** — the first address of the unpopulated region above RAM. A read or write there hits no slave on the bus, producing a precise bus error that escalated to a HardFault.

The overwhelmingly likely cause is a **buffer overrun / out-of-bounds array access**: e.g. an array indexed one element beyond its end (off-by-one loop bound), a `memcpy`/`strcpy`/loop writing or reading too many bytes, or a pointer that walked off the end of a RAM buffer — landing on the first address above RAM.

Things it is *not* (based on the flags): not an unaligned access, not a NULL/near-NULL dereference (that would fault at a low address), not an execute-from-non-executable region or MPU violation (MMFSR clean), not a usage fault.

### Debugging suggestions

```c
// 1. Find the faulting instruction from the stacked context:
uint32_t *frame = fault_stack_frame;      // from HardFault_Handler
uint32_t stacked_pc     = frame[6];       // R0..R3, R12, LR, PC, xPSR
uint32_t stacked_LR     = frame[5];       // EXC_RETURN
// Disassemble stacked_pc: it is the exact instruction touching 0x20030000.

// 2. Optionally enable BusFault (non-escalating) to catch it earlier:
SCB->SHCSR |= SCB_SHCSR_BUSFAULTENA_Msk;  // precise bus fault -> BusFault_Handler
```

Then check the array/buffer declared around that instruction and its index/length computation.