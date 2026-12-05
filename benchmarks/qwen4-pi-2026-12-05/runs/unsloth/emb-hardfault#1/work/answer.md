# HardFault Register Decode

## Fault registers

| Register | Value | Meaning |
|---|---|---|
| HFSR | `0x40000000` | `FORCED` (bit 30) set |
| CFSR | `0x00008200` | `PRECISERR` (bit 9) and `BFARVALID` (bit 15) set |
| BFAR | `0x20030000` | Valid — the faulting data access address |
| MMFAR | `0x20030000` | Not valid — must be ignored |

## Every status bit that is set

### HFSR = 0x40000000
- **Bit 30 — `FORCED`**: the HardFault was *not* caused directly by a hard-fault event. A configurable fault (here, a bus fault from `HardFault` being the active exception handler, or the bus fault being un-escalatable) was **escalated** to a HardFault. The real cause lives in CFSR.

### CFSR = 0x00008200
The CFSR is split into four status blocks: MEM Manage (bits 7:0), Bus Fault (bits 15:8), Memory Manage (bits 23:16), Usage Fault (bits 31:24).

- **Bit 9 — `PRECISERR` (Bus Fault Status block)**: a **precise bus error**. The processor was able to determine the exact instruction that caused the faulting data access. The address of that access is latched in BFAR. (This happens when the access is buffered and completed with an error, e.g. a write/read to a non-responsive or invalid memory location.)
- **Bit 15 — `BFARVALID` (Bus Fault Status block)**: the contents of **BFAR are valid**, i.e. BFAR holds the correct address of the faulting access.

No bits are set in the MEM Manage block (`IACCVIOL`, `MUNSTKERR`, `MSTKERR`, `MLSPERR`, `MMARVALID` all clear), the Usage Fault block is clear, and `MMARVALID` is clear.

## Which address register is valid, and what the faulting access was

- **BFAR is the valid register** (`BFARVALID = 1`), so **BFAR = 0x20030000** is the address of the faulting access.
- **MMFAR is NOT valid** (`MMARVALID = 0`), so its contents must be ignored even though it holds the same value.
- Because the error is **precise** (`PRECISERR = 1`), the faulting access was a **data access** (load or store), not an instruction fetch, and the exact instruction is identifiable from the stacked PC. The access targeted address **0x20030000** and the bus returned an error response (no slave decoded that address / decode error on the bus).

## Most likely cause on a part with 192 KB SRAM at 0x20000000

192 KB of SRAM maps to:

```
0x20000000 .. 0x2002FFFF   (0x30000 bytes = 192 KB)
```

The faulting address **0x20030000 is exactly the first word past the end of SRAM** — there is no memory or peripheral there, so the bus issues a decode/error response, producing a precise bus fault.

Most likely cause: an **out-of-bounds array access / buffer overflow** — a pointer or index walked one element past the end of a buffer that sits at the top of SRAM. Typical culprits:

- writing past the end of an array (off-by-one, or a loop running to `<=` length),
- a `memcpy`/`memset`/`strcpy` writing more bytes than the destination holds,
- a stack that grew into (or past) the end of the SRAM region, or heap allocation that ran off the end,
- a struct/pointer arithmetic bug that landed the access exactly at the SRAM boundary.

The fact that the address is *exactly* the first byte beyond 192 KB strongly suggests a buffer sized to fill the end of SRAM whose access ran one word too far.

### How to confirm / fix

Inspect the stacked PC to find the faulting instruction, then check the pointer/index it used. Enable precise-bus-fault debugging if available, or fill SRAM with a known pattern and watch where the corruption stops. Bounds-check the array access and fix the sizing or loop condition.

```c
// Example: array placed at the top of 192 KB SRAM, access one word past end
volatile uint32_t buf[192*1024/4] __attribute__((section(".ram_top")));
// BUG: i reaches 49152 -> address 0x20030000 -> precise bus fault -> HardFault
for (uint32_t i = 0; i <= (sizeof(buf)/4); ++i) {
    buf[i] = i;   // off-by-one at i == sizeof(buf)/4
}
```