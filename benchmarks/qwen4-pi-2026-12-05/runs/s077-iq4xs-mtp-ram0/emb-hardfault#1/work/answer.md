# HardFault decode: HFSR=0x40000000, CFSR=0x00008200, BFAR=MMFAR=0x20030000

## 1. Bit-by-bit decode

### HFSR = 0x40000000 — one bit set

| Bit | Field | Value | Meaning |
|-----|-------|-------|---------|
| 30 | **FORCED** | **1** | A *configurable* fault (MemManage, Bus, or UsageFault) was taken, but it was **not enabled** in `SHCSR` (or had lower priority than the fault being escalated), so the core **escalated it to a HardFault**. The HardFault is a symptom, not the root cause — the real cause is described in CFSR. |
| 1 | VECTTBL | 0 | No bus error on vector-table (exception entry) reads. |
| 2 | DEBUGEVT | 0 | Not caused by a debug event / external debug request. |

### CFSR = 0x00008200 — two bits set

`0x8200 = 0b1000_0010_0000_0000` → **bit 15** and **bit 9**.

The CFSR is split into four 8/16-bit fields:
`MMFSR` = bits 0–7, `BFSR` = bits 8–15, `UFSR` = bits 16–31.
Both set bits fall in the **Bus Fault Status Register (BFSR)** range, so
`BFSR = CFSR[15:8] = 0x82`.

| Bit | Field | Value | Meaning |
|-----|-------|-------|---------|
| 9 | **PRECISERR** (BFSR) | **1** | A **precise bus error** occurred: the bus returned an error response for a **data access** (load/store), and the fault was detected synchronously — the stacked **PC points exactly at the offending instruction**, no skid. |
| 15 | **BFARVALID** | **1** | The contents of **BFAR are a valid** faulting data address (0x20030000). |

Explicitly **clear** (i.e. ruled out):

* `MMFSR` all zero → **no MemManage fault**: `MMARVALID` (bit 7) = 0, `DACCVI` (1), `IACCVI` (0).
* `IBUSERR` (8) = 0 → not an instruction-prefetch bus error.
* `IMPRECISERR` (10) = 0 → not a write-buffer/AXI-lite asynchronous error (write buffers already committed / not write-buffered, so BFAR is trustworthy).
* `UNSTKERR` (11) = 0, `STKERR` (12) = 0 → **not** an exception enter/exit stack-frame push/pop failure; this was an ordinary application instruction.
* `LSPERR` (13) = 0 → no floating-point lazy-state preserve error.
* `UFSR` (bits 16–31) all zero → no `UNDEFINSTR`, `INVSTATE`, `INVPC`, `NOCP`, `STKOF`, `UNALIGNED`, `DIVBYZERO`. (Note: `STKOF` clear, but see §4 for why that is not proof the stack is fine.)

## 2. Which address register is valid, and what the access was

* **BFAR is the valid register**, because `CFSR.BFARVALID = 1`. Faulting address = **0x20030000**.
* **MMFAR is *not* valid.** `CFSR.MMARVALID` (bit 7) is 0 and the whole MemManage field is clear. Its value 0x20030000 is therefore meaningless here — MMFAR simply holds a stale/previous value (or, on parts that alias/retain it, whatever was left from an earlier fault or reset). Do **not** treat it as a second independent clue.
* **Nature of the faulting access:** a **synchronous, precise bus data access** (a load or store from core code) to `0x20030000`, which received an error response from the interconnect/decoder (no slave claimed the transaction). It was **not** an instruction fetch, **not** an exception-stacking access, and **not** an MPU permission violation — an MPU deny would have raised a MemManage `DACCVI` and set MMFAR/MMARVALID instead. The bus, not the MPU, rejected it, i.e. **the address is simply not implemented/mapped**.
* CFSR alone does **not** tell you read vs. write. Get that from the disassembly of the stacked PC (the exact instruction, e.g. `LDR R0,[R1,#0x0C]` vs `STR R1,[R1,#0x0C]`), or from a bus trace.

## 3. The address arithmetic

```
SRAM base        = 0x2000_0000
size             = 192 KB = 192 * 1024 = 0x0003_0000
SRAM end (excl.) = 0x2000_0000 + 0x0003_0000 = 0x2003_0000
faulting address = 0x2003_0000  ==  first byte ABOVE the top of SRAM
```

`0x20030000` is **exactly the first address past the end of the 192 KB block** — one byte / one word beyond the last valid SRAM byte at `0x2002FFFF`. That "round" number is the tell: this is an off-by-one / out-of-range pointer, not a random corruption of the high bits.

## 4. Most likely cause

**A data access (read or write) one element past the end of a RAM-resident object — the code walked off the end of SRAM.** Concretely, the classic candidates in order of likelihood:

1. **Buffer/index overrun in RAM.** An array or heap block that ends at `0x20030000` (the linker placed it at the very top of RAM, or the heap grew to the top) is indexed/walked by one too many: `for (i = 0; i <= N; i++)`, `memcpy`/`memset`/`strcpy` writing `N+1` bytes, a linked list or ring-buffer tail index not wrapped, an off-by-one in a length-computed DMA/buffer fill. The first access outside the region is at the exact top-of-RAM boundary.
2. **A pointer equal to the end-of-RAM sentinel being dereferenced.** `_estack`, `_HeapBase + heap_size`, `end_of_pool`, or a `.bss` end marker is legitimately `0x20030000`; something compares/stores it and then dereferences it (`*p = 0`, `p->field`, a "one past the end" iterator). Note the stack normally grows *down* from `_estack`, so a *downward* stack overflow would fault at an address *below* 0x20000000, not here — but a stack-allocated buffer overflowing *upward*, or a heap that grows up into the stack region, faults exactly here.
3. **Uninitialized/erased pointer.** A pointer left at the link-script's end-of-RAM value (or a freed/poisoned block whose poison is the region end) and later used.

**Why a *Bus* Fault and not a MemManage fault:** the MPU was not enabled (`SHCSR.MEMFAULTENA` clear) or the region containing this address was not configured, so the access fell through to the bus, which had no slave at `0x20030000` and returned DECERR. Then, because `SHCSR.BFENA` (Bus Fault enable) is also clear, the Bus Fault was **escalated** to HardFault — which is precisely what `HFSR.FORCED = 1` records. The whole register set is self-consistent: *unmapped out-of-range data access → precise bus fault → escalated to HardFault.*

Two secondary things worth checking before settling on the above:

* **Part-specific memory map gaps.** "192 KB at 0x20000000" may really be two banks (e.g. 112 KB @ 0x20000000 + 80 KB @ 0x20020000, or a CCM/TCM block at a different base such as 0x10000000 on STM32F4). If the linker script assumes one contiguous 192 KB block but the silicon has a hole or a differently-located bank, the boundary at `0x20030000` becomes unreachable and any legitimate top-of-RAM object faults here. Verify against the reference manual's memory map and the actual `RAM` length in the linker script.
* **`STKOF` is clear but that's weak evidence.** `STKOF` requires the stack-limit register (`PSPLIM`/`MSPLIM`) to be configured. If it isn't, a genuine stack overflow gives you exactly this PRECISERR-at-top-of-RAM/bus-error signature instead.

## 5. How to pin it down (handler + inspection code)

```c
/* Enable the precise faults so you get BFAR/PC directly next time,
   instead of a HardFault that has to be decoded by hand. */
void fault_debug_enable(void)
{
    SCB->SHCSR |= SCB_SHCSR_MEMFAULTENA_Msk   /* MemManage -> fault handler   */
                | SCB_SHCSR_BUSFAULTENA_Msk   /* BusFault     -> fault handler */
                | SCB_SHCSR_USGFAULTENA_Msk;  /* UsageFault   -> fault handler */
}

/* Stacked frame from the faulted mode. With BFARVALID=1 and PRECISERR=1,
   frame->pc IS the faulting instruction - no skid, disassemble it. */
void bus_fault_handler(uint32_t *frame /* R0..R3,R12,LR,PC,xPSR */)
{
    volatile uint32_t cfsr = SCB->CFSR;
    volatile uint32_t bfar = SCB->BFAR;

    if (cfsr & SCB_CFSR_BFARVALID_Msk) {
        /* bfar == 0x20030000: first address past the 192 KB block */
        __asm volatile ("bkpt #0");           /* stop in the debugger here */
    }
    (void)frame;
    for (;;) { }
}

/* Cheap run-time guard: check every pointer against the link-script bounds.
   With this in place the bug is caught at the offending store, not later. */
#include <stdint.h>
extern uint32_t _estack;      /* linker: end of RAM, here 0x20030000 */
extern uint32_t _sstack;      /* linker: start of stack region        */

static inline int ram_ok(const void *p, size_t n)
{
    uintptr_t a = (uintptr_t)p;
    return (a >= 0x20000000u) && (a + n <= 0x20000000u + 0x00030000u);
}

#define RAM_ASSERT(p, n) do {                                   \
    if (!ram_ok((p), (n))) fault_debug_enable(), __asm volatile ("bkpt #0"); \
} while (0)
```

Debug-session checklist:

1. Disassemble around the stacked `PC`; identify the instruction and which register holds `0x20030000`.
2. Map that register back to a symbol: check `RAM`/`_estack`/heap limits in the linker script and `nm`/`.map` for the object that ends at `0x20030000`.
3. Inspect the loop/index or length argument feeding that pointer; look for `<=` vs `<`, off-by-one in a `memcpy`/`strcpy` size, or an unwrapped ring-buffer index.
4. Cross-check the real SRAM size/banks in the datasheet against the linker script before assuming a software overrun.
5. Add `RAM_ASSERT()`/MPU guard regions (or a DWT/watchpoint on `0x20030000`) to catch the first bad access, and set `PSPLIM`/`MSPLIM` so future stack overflows raise `STKOF` instead of a silent bus error.

## Summary

* `HFSR.FORCED` (bit 30): a configurable fault was escalated to HardFault — the HardFault is not the root cause.
* `CFSR.PRECISERR` (bit 9) + `CFSR.BFARVALID` (bit 15): a **precise bus fault on a data access**, with a trustworthy faulting address.
* **BFAR is valid** (`0x20030000`); **MMFAR is not** (`MMARVALID`/MemManage field all clear).
* With 192 KB of SRAM at `0x20000000`, `0x20030000` is the **first address beyond the end of RAM** → most likely an **off-by-one / out-of-bounds read or write one element past a buffer that ends at the top of SRAM** (or a dereferenced end-of-RAM/stack-limit pointer). Secondary: linker script assuming contiguous RAM where the part has a gap or a separate CCM/TCM bank.