# Cortex-M4 HardFault — register decode

## The raw values

| Register | Value | Address |
|----------|-------|---------|
| HFSR | `0x40000000` | 0xE000ED2C |
| CFSR | `0x00008200` | 0xE000ED28 |
| BFAR | `0x20030000` | 0xE000ED38 |
| MMFAR| `0x20030000` | 0xE000ED34 |

Part has **192 KB of SRAM at 0x20000000**:

```
192 KB = 192 * 1024 = 196608 = 0x30000 bytes
SRAM range = 0x20000000 .. 0x2002FFFF   (last valid byte)
0x20030000 = 0x20000000 + 0x30000  -> exactly ONE byte past the end of SRAM
```

## HFSR = 0x40000000  (bit 30 set)

The Cortex-M4 HFSR defines only two status bits:

- **FORCED** (bit 31, `0x80000000`) — a *forced* hard fault (bus error on exception
  entry/exit, config fault, or a write to the EBUF). **Clear here.**
- **VECTTBL** (bit 1, `0x00000002`) — bus error while fetching the exception/vector
  table. **Clear here.**

Bit 30 is the only bit set in this reading and is not one of the two defined HFSR
status flags. So HFSR carries no extra "forced-fault" or "vector-table" reason — the
HardFault is simply the default route the underlying fault took. The decisive
information is in CFSR / BFAR.

## CFSR = 0x00008200  (split into three sub-registers)

CFSR is a 32-bit register partitioned as:

| Sub-register | Bits | Value | Meaning |
|--------------|------|-------|---------|
| MMFSR (Memory Management Fault Status) | 7:0  | `0x00` | no memory-management (MPU) fault |
| BFSR  (Bus Fault Status)               | 15:8 | `0x82` | **bus fault** |
| UFSR  (Usage Fault Status)             | 31:16| `0x00` | no usage fault |

So the fault is a **Bus Fault**, not a Usage or Memory-Management fault.

### BFSR = 0x82 = CFSR bits 15 and 9 set

`0x82 = 0x80 | 0x02`, i.e. **CFSR[15]** (`0x8000`) and **CFSR[9]** (`0x0200`) are set:

- **CFSR[15] = BFARV** — *Bus Fault Address Register is valid*. BFAR holds the
  address of the faulting access.
- **CFSR[9]** — bus-fault status bit: a bus fault occurred on this access. (The fault
  is **precise** — BFARV is set and IMPRECS is not — so the address in BFAR is the
  exact culprit, not a delayed/imprecise report.)

### MMFSR = 0x00 → MMFARV is clear

Because MMFSR is zero, **MMFARV is clear**, so **MMFAR is NOT valid**. Its value
(`0x20030000`) is stale/incidental. This is the classic trap: MMFAR can read a
plausible address even when it is meaningless — always gate it on MMFARV.

### UFSR = 0x00

No usage fault (no DIVBYZERO, UNALIGNED, NOCP, INVSTATE, etc.).

## Which address register is valid, and the faulting access

- **BFAR = 0x20030000 is the VALID register** (BFARV set). This is the faulting access
  address.
- **MMFAR = 0x20030000 is NOT valid** (MMFARV clear). Ignore it.

**The faulting access** was a data access to `0x20030000` — the first byte *beyond*
the 192 KB SRAM (which ends at `0x2002FFFF`). That address is not mapped to any SRAM
or peripheral, so the access raises a **precise bus fault**, and BFAR latches
`0x20030000`.

## Most likely cause

An **out-of-bounds access one byte past the end of a buffer/array that sits at the
top of SRAM** — i.e. a buffer overflow / off-by-one. Typical patterns:

- a loop or `memcpy`/`memset` that runs one element too far (`i <= n` instead of
  `i < n`), writing `table[192*1024]` → `0x20030000`;
- an array indexed past its bounds;
- a pointer incremented one past the end of a SRAM-resident buffer.

Because `0x20030000` is unmapped, the write (most likely a **write** overflow; a read
past the buffer is the alternative) triggers a precise bus fault on the Cortex-M4,
which escalates to `HardFault_Handler`. The fact that the fault address is *exactly*
`SRAM_base + SRAM_size` (not a random garbage pointer) strongly points to a linear
overflow of a buffer occupying the top of SRAM rather than a wild pointer.

## Decoding it in code

```c
#include <stdint.h>

#define CFSR  (*(volatile uint32_t *)0xE000ED28)
#define HFSR  (*(volatile uint32_t *)0xE000ED2C)
#define MMFAR (*(volatile uint32_t *)0xE000ED34)
#define BFAR  (*(volatile uint32_t *)0xE000ED38)

void HardFault_Handler(void)
{
    uint32_t cfsr  = CFSR;
    uint32_t mmfsr =  cfsr        & 0xFFu;    /* bits 7:0   */
    uint32_t bfsr  = (cfsr >> 8)  & 0xFFu;    /* bits 15:8 */
    uint32_t ufsr  = (cfsr >> 16) & 0xFFFFu;  /* bits 31:16*/

    /* BFSR == 0x82 here: BFARV (CFSR bit 15) is set -> BFAR is valid */
    if (bfsr & 0x80u) {                       /* BFARV */
        uint32_t fault_addr = BFAR;           /* 0x20030000 */
        /* 0x20030000 == 0x20000000 + 0x30000 -> 1 byte past 192KB SRAM */
        (void)fault_addr;
    }

    /* MMFARV is clear (MMFSR == 0) -> MMFAR must be IGNORED, even though it
       happens to read 0x20030000. */
    (void)MMFAR;
    (void)mmfsr; (void)ufsr; (void)HFSR;

    for (;;) { /* trap / log / reset */ }
}
```

The bug this points to:

```c
/* 192 KB SRAM occupies 0x20000000 .. 0x2002FFFF */
uint8_t table[192 * 1024];          /* ends exactly at 0x2002FFFF */

for (int i = 0; i <= 192 * 1024; i++)   /* off-by-one: i reaches 192*1024 */
    table[i] = (uint8_t)i;              /* table[192*1024] -> 0x20030000
                                           -> precise bus fault, BFAR=0x20030000 */
```

Fix: bound the loop/index to `i < 192*1024` (or size the buffer to leave headroom),
and/or enable the MPU to make out-of-range SRAM accesses fault with a usable MMFAR.