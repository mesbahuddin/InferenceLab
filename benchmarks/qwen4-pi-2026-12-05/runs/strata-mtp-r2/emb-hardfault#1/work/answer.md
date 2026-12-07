# HardFault decode

## 1. Raw values

| Register | Value |
|---|---|
| HFSR | `0x40000000` |
| CFSR | `0x00008200` |
| BFAR | `0x20030000` |
| MMFAR | `0x20030000` |

CFSR is a 32-bit register made of three 8-bit sub-registers (ARMv7-M, e.g. STM32F4 / Cortex-M4):

```c
#define SCB_CFSR_MMFSR  (*(volatile uint8_t  *)0xE000ED28)  // bits  7:0   memory management
#define SCB_CFSR_BFSR   (*(volatile uint8_t  *)0xE000ED29)  // bits 15:8   bus
#define SCB_CFSR_UFSR   (*(volatile uint16_t *)0xE000ED2A)  // bits 31:16  usage

// CFSR = 0x00008200  ->  MMFSR = 0x00, BFSR = 0x82, UFSR = 0x0000
```

So only the **Bus Fault Status** sub-register has anything set (bits 8 and 15 of CFSR).
MMFSR = 0 and UFSR = 0 mean **no memory-management fault and no usage fault** occurred.

## 2. Bit-by-bit

### HFSR = 0x40000000

| Bit | Field | Set? | Meaning |
|---|---|---|---|
| 30 | `FORCED` (FORCEDDIS in older TRMs) | **YES** | The HardFault was *forced*, i.e. it is an **escalation** of another configurable fault, not a fault raised directly by the core. |
| 29:1 | VECTTBL / DEBUGEVT / others | no | Not a vector-table read error. |
| 0 | DEBUGEVT | no | External debug event was not the source. |

**FORCEDDIS = 1** means one of: MemManage, BusFault or UsageFault was signalled and the core escalated it
because either (a) that fault's enable bit in `SCB->SHCSR` (`MEMFAULTEN`, `BUSFAULTEN`, `USAGEFAULTEN`)
was clear — the reset default is all clear — or (b) it was enabled but its handler returned / it had
higher priority than the current execution state, so it could not be taken. With `BUSFAULTEN = 0`
(the usual case in a bare-metal startup image), *every* bus fault lands in `HardFault_Handler`.

### CFSR = 0x00008200

BFSR (bits 15:8) = `0x82`:

| CFSR bit | BFSR bit | Field | Set? | Meaning |
|---|---|---|---|---|
| 15 | 7 | `BFARVALID` | **YES** | The value in **BFAR is a valid, exact address** of the faulting access. |
| 14:10 | 6:2 | ISVENT / others | no | — |
| 9 | 1 | `PRECISERR` | **YES** | **Precise data bus error**: the write buffer / pipeline could attribute the error to one specific instruction and address; BFAR holds that exact address. |
| 8 | 0 | `IBUSERR` | no | No instruction-prefetch (fetch) bus error — the core was executing valid instructions; the bad access was **data**, not a code fetch. |

MMFSR (bits 7:0) = `0x00` — `IERR`, `PRECISERR`, `IMPRECISERR`, `STKERR`, `UNSTKERR`, `MLSPERR` all clear:
no MPU/PMP violation, no exception enter/exit **stacking** error.
UFSR (bits 31:16) = `0x0000` — no `UNDEFINSTR`, `INVSTATE`, `INVPC`, `NOCP`, `UNALIGNED`, `DIVBYZERO`.

Total set bits: **HFSR.FORCED (30), CFSR.BFARVALID (15), CFSR.PRECISERR (9)**. Three bits, and they tell a
single coherent story: a precise *data* bus error that was escalated to HardFault.

## 3. Which address register is valid, and what the access was

* **BFAR = `0x20030000` is the valid one**, because `BFARVALID` is set *and* the error is `PRECISERR`.
  A precise bus error is by definition attributable to one instruction, so BFAR is the exact address of
  the load/store that failed.
* **MMFAR = `0x20030000` is *not* valid.** `MMARVALID` (MMFSR bit 7) is clear, so MMFAR carries no
  information. It shows the same value only because MMFAR and BFAR are separately-latched copies and
  MMFAR was left holding a stale/never-written value (some parts, and the debug value here, simply
  echo the last address seen). Never decode MMFAR without checking `MMFSR.MMARVALID`.
* Nature of the access: a **data read or write to `0x20030000`** that the bus could not complete —
  no slave responded / DECERR on the AHB-APB bridge / the target region is not implemented.
  `IBUSERR` clear ⇒ it was not an instruction fetch; `STKERR`/`UNSTKERR` clear ⇒ it was not the
  hardware pushing/popping exception frames, i.e. a normal instruction in thread (or handler) mode
  did it.

## 4. Most likely cause on a part with 192 KB SRAM at 0x20000000

192 KB = `0x30000` bytes, so SRAM occupies:

```c
// RAM: 0x20000000 .. 0x2002FFFF   (0x30000 bytes)
0x20030000 == 0x20000000 + 192*1024   // one byte past the last RAM byte
```

`0x20030000` is **exactly the first address above the top of SRAM** — a classic off-by-one / run-past-the-end
access. The core tried to read or write memory that does not exist on this device, the bus returned an
error, and because `BUSFAULTEN` was clear the BusFault was forced up into `HardFault_Handler`.

Ranked most-likely culprits:

1. **Buffer/array overrun by one element** (or a pointer/length computed one past the end):
   `buf[n]` with `n == size`, a `while (p <= end)` instead of `p < end`, a `memcpy`/`memset` one word
   too long, or an off-by-one in an index that walks a RAM-resident buffer past its end.
   Because the overrun lands on the *first* word beyond RAM, the compiler-aligned end of a large
   buffer sitting at the top of `.bss`/heap is the usual suspect.
2. **Stack or heap overflow running into unmapped space** — a heap that grew to the RAM limit, or a
   large local/`alloca`/recursive call, walking to the boundary. (Note: a stack *overflow* would
   normally show `STKERR`/`UNSTKERR` if the failing access were the exception frame itself; here those
   are clear, so the bad access came from ordinary code.)
3. **Pointer to a region that is not memory**: an uninitialised/dangling pointer, a corrupted function
   pointer used as a data pointer, or a struct member offset that pushed the access past the mapped
   RAM window — all landing at the RAM/none boundary.
4. **Access to an unimplemented / clock-gated region** (peripheral clock disabled, or a reserved hole).
   Less likely here, because the faulting address is precisely the RAM boundary rather than a
   peripheral base address; but if the linker/scatter file placed a section above `0x20030000`,
   that section's very first access would fault identically.

Ruled out by the register values: MPU violation (MMFSR = 0, no `MMARVALID`), unaligned access,
division by zero, undefined instruction, bad EXC_RETURN / invalid state (UFSR = 0), instruction-fetch
bus error (`IBUSERR` = 0), and vector-table read fault (HFSR.VECTTBL = 0).

## 5. How to confirm it in the firmware

```c
void HardFault_Handler(void)
{
    volatile uint32_t *sp;
    __asm volatile ("mov %0, sp" : "=r"(sp));   /* adjust for the correct stacked frame */

    uint32_t cfsr = SCB->CFSR;
    uint32_t mmfsr =  cfsr        & 0xFFu;
    uint32_t bfsr  = (cfsr >>  8) & 0xFFu;
    uint32_t ufsr  = (cfsr >> 16) & 0xFFFFu;

    if (bfsr & (1u << 1)) {                    /* PRECISERR */
        uint32_t bfar = SCB->BFAR;             /* valid because BFARVALID is set */
        /* bfar = 0x20030000 -> first address past 192 KB of RAM at 0x20000000 */
        (void)bfar;
    }
    (void)mmfsr; (void)ufsr;
    for (;;) { }
}
```

Practical next steps:

* Map the faulting instruction: with `PRECISERR` + `BFARVALID` the stacked PC is the *exact* faulting
  instruction (on a precise bus error the pipeline was not speculatively skewed), so read
  `stacked[6]` (xPSR) → the corresponding instruction and disassemble around `stacked[5]`.
* Check the linker map / `__end__`, `_estack`, and heap limit against `0x20030000`; any symbol or
  `0x2003xxxx` address in the map is the smoking gun.
* Enable `SCB->SHCSR |= SCB_SHCSR_BUSFAULTENA_Msk;` and provide a `BusFault_Handler` so future errors
  are reported as bus faults with context rather than a bare HardFault.
* Build with `-fstack-protector-strong`, and run the suspect buffer copies with an ASAN/valgrind-style
  or MPU-guarded canary check.

**One-line answer:** `HFSR.FORCEDDIS` + `CFSR.BFARVALID` + `CFSR.PRECISERR` = a precise **data** bus
error at the valid address **`0x20030000`** (MMFAR is meaningless here), escalated to HardFault because
BusFault was not enabled — and since SRAM is 192 KB (`0x20000000`–`0x2002FFFF`), `0x20030000` is the
first byte past the end of RAM, i.e. an off-by-one buffer/stack overrun (or access to an unmapped
region) just past the top of SRAM.