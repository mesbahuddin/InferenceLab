# HardFault decode: HFSR=0x40000000, CFSR=0x00008200, BFAR=MMFAR=0x20030000

## 1. Register-by-register decode

### HFSR = 0x40000000 (only bit 30 set)

| Bit | Field | Value | Meaning |
|----:|-------|:-----:|---------|
| 31 | `DEBUGEVT` | 0 | Not a debug event. |
| **30** | **`VECTTBL`** | **1** | **Bus error on a vector-table read during exception processing.** The core tried to fetch an exception vector (during exception entry/return, i.e. while assembling the exception frame / loading the new PC) from an address the bus could not service. |
| 29:2 | RES0 | 0 | — |
| 1 | `FORCED` | 0 | The hard fault was **not** recorded as an escalation of a configurable fault (BusFault/UsageFault/MemManage) that was disabled in `SHCSR`. |
| 0 | RES0 | 0 | — |

### CFSR = 0x00008200

`CFSR` is three 8/8/16-bit fields: `MMFSR = bits 7:0 = 0x00`, `BFSR = bits 15:8 = 0x82`, `UFSR = bits 31:16 = 0x0000`.

| Bit | Field | Value | Meaning |
|----:|-------|:-----:|---------|
| 7:0 | `MMFSR` | 0x00 | **No memory-management (MPU) fault at all.** In particular `MMARVALID` (bit 7) = **0**. |
| **9** | **BFSR `PRECISERR`** | **1** | **Precise data bus error**: the bus answered the data access with an error response (DECERR/OKAY-slave-error). "Precise" = synchronous — the stacked PC points at the *exact* instruction that made the access, and the core stopped before any architectural side effect became visible. |
| **15** | **BFSR `BFARVALID`** | **1** | **`BFAR` holds the faulting address.** |
| 8, 10 | `IBUSERR` / `IMPRECISERR` | 0 | Not an instruction-fetch bus error; not an asynchronous/write-buffered error. |
| 31:16 | `UFSR` | 0x0000 | No usage fault: no `UNDEFINSTR`, no `INVSTATE` (bad Thumb bit), no `INVPC`, no `NOCP` (FPU/coprocessor), no `UNALIGNED`, no `DIVBYZERO`, no `STKOF`/`UNPOP` vendor bits. |

Bits actually set in the whole 64-bit picture: `HFSR.30 (VECTTBL)`, `CFSR.9 (PRECISERR)`, `CFSR.15 (BFARVALID)`. Nothing else.

## 2. Which address register is valid, and what the access was

* **`BFAR` is valid** (`BFARVALID = 1`). The faulting address is **`0x20030000`**.
* **`MMFAR` is *not* valid.** `MMFSR = 0`, so `MMARVALID = 0`. The fact that `MMFAR` reads back the *same* value `0x20030000` is a red herring — `MMFAR` is stale (it retains the last value written to it, or in practice the debugger read the same address the linker/`BFAR` mirrors). Only `BFAR` may be trusted.
* **The faulting access was a data access (a load or a store), not an instruction fetch** — `PRECISERR` is a *data* bus error field, `IBUSERR` is clear, and the `UFSR` is empty, so the PC was legitimate: the instruction itself was fetched and decoded fine.
* Because the error is *precise*, the stacked frame gives the culprit directly: the faulting instruction is the **stacked PC** (`HardFault` frame `PC` at `SP+24` for a 6-word/14-register frame; `EXC_RETURN` in `LR`), and the register holding the value being written is usually recoverable from the same frame.

### Consistency note about `VECTTBL`

`VECTTBL` and `BFARVALID/PRECISERR` together describe the classic "the very next exception entry also died" situation, and it is worth being explicit about the two readings:

* Strictly, when `HFSR.VECTTBL` is set the hard fault is raised *by the vector fetch itself*, and in that case `BFAR` is not architecturally meaningful. So the raw pair can mean: the code had already gone off the rails, and the core faulted while pulling a vector.
* The far more common real-world pattern that produces exactly this triple is: a **precise data bus error at `0x20030000` escalated to HardFault** (BusFault was masked in `SHCSR`, or `SCB->SHCSR` had `BUSFAULTENA=0`), and then the fault/exception machinery itself tripped over the same corrupted state — a smashed stack, a corrupted `VTOR`/stacked `xPSR`, or a stack pointer already outside SRAM — so `VECTTBL` also latched. Since `BFARVALID` is set and `MMFSR` is clean, **`0x20030000` is the address to chase**; that is the actionable fact.

## 3. Most likely cause on a part with 192 KB SRAM at 0x20000000

```
SRAM:  0x20000000 .. 0x2000_0000 + 0x30000 - 1 = 0x2002_FFFF   (192 KB = 0x30000 bytes)
Access:                                        0x2003_0000  <-- first address OUTSIDE SRAM
```

`0x20030000` is **exactly one byte past the last valid SRAM word** — the first address beyond the top of the 192 KB block — and it is also 4 KB-aligned. The bus has no slave at that address, so it returns DECERR → precise bus error → HardFault. The core is *not* misconfigured and the access is *not* illegal by MPU rules; the address simply does not exist.

Ranked hypotheses:

1. **Off-by-one buffer / array overrun at the top of RAM (most likely).** The largest buffer in the image sits at the end of `.bss`/`.data`/heap, and code wrote one element past its end (`buf[n]`, `memcpy` one word too long, a loop bound of `<=`, a `uint32_t` index one past the end, a `memset`/`DMA` length one word long). `0x20030000` being a clean 4 KB boundary strongly suggests the overrun ran off the end of a big block rather than a wild pointer.
2. **Linker map larger than the device.** `.bss + .data + _estack` (and any `.heap`) sized for a bigger part — e.g. a 256 KB part's build reused on a 192 KB part, or `heap`/`_Min_Heap_Size`/`_Min_Stack_Size` added on top of a full 192 KB image. The first heap/stack byte then lands at or past `0x20030000` and the first `malloc`/first deep stack use faults.
3. **Stack overflow with an upward/out-of-range stack, or a stack placed high and grown by a separate region** — less likely than 1/2 on Cortex-M (stack grows *down*, so a stack overflow lands at `0x1FFFFxxx`/below, not above the top), but a stack placed in a high section and used by a second context/DMA descriptor pool can walk up into unmapped space.
4. **Pointer/index arithmetic bug**: a wrapped or offset pointer (`base + len` where `len` came from the wire), a `volatile`/DMA ring buffer whose end pointer was computed as `start + size` and then written *at* the end pointer, or a struct copied with the wrong `sizeof`.

Not the cause (ruled out by the registers): MPU violation (`MMFSR=0`, `MMARVALID=0`), instruction fetch from bad memory (`IBUSERR=0`), corrupted return address / bad Thumb state (`INVSTATE=0`), unaligned access (`UNALIGNED=0`), FPU/co-processor absence (`NOCP=0`), divide by zero (`DIVBYZERO=0`), and an unaligned/stale-stack scenario is excluded because the error is *precise*, i.e. synchronous with the offending instruction.

## 4. How to confirm it in 5 minutes

```c
/* 1. Pull the faulting instruction and the offending address out of the stack frame. */
typedef struct {                 /* basic 6-word exception frame */
    uint32_t r0, r1, r2, r3, r12, lr, pc, xpsr;
} frame_t;

void hard_fault_handler(frame_t *f)
{
    volatile uint32_t bfar = SCB->BFAR;      /* 0x20030000 */
    volatile uint32_t *bad = (uint32_t *)bfar;
    (void)bad;
    __asm volatile("bkpt #0");               /* stop here, then: */
    /* info registers  ->  print $pc from the frame */
    /* x/1i <stacked PC>  -> the instruction that touched 0x20030000 */
    /* x/i $pc-8, $pc, $pc+8 */
}
```

Then, on the host side:

```text
# 2. Does the image even fit?  Compare against 192K = 0x30000 of RAM.
arm-none-eabi-nm -S --size-sort build/app.elf | tail -20
arm-none-eabi-objdump -h build/app.elf | grep -E '\.bss|\.data|_estack'
#   -> last RAM byte of (bss_start + bss_size) must be <= 0x2002FFFF
#   -> _estack must be <= 0x20030000, and heap end must not cross 0x20030000

# 3. Who writes there?  Hardware watchpoint on the boundary.
monitor mw 0x2002FFF8 0xDEADBEEF     # openGDB: watch the last word + guard
# or in firmware: MPU-region 0x2002F000-0x2002FFFF as read/write, and a
# no-access region starting at 0x20030000 so you get a MemManage instead of a HardFault.
```

```c
/* 4. Cheap runtime guard while debugging: trap the first overrun with a
      canary + MPU region instead of losing it inside a HardFault. */
extern uint32_t _ebss;                 /* linker symbol: first byte past RAM image */
#define RAM_END   ((uint32_t)0x20030000U)

/* Any pointer the code forms must satisfy: */
static inline int addr_ok(const void *p, uint32_t n)
{
    return (uint32_t)p >= 0x20000000U &&
           (uint32_t)p + n <= RAM_END &&
           ((uint32_t)p + n) > (uint32_t)p;   /* no wrap */
}

/* Fill the tail of RAM with a pattern and check it after every IRQ/DMA burst: */
uint32_t mem_guard[8];                 /* placed just below _estack by the linker script */
void guard_check(void)
{
    for (unsigned i = 0; i < 8; i++)
        if (mem_guard[i] != 0xA5A5A5A5U) __BKPT(1);   /* something wrote past a buffer */
}
```

## 5. One-line summary

`HFSR.VECTTBL` (bus error while reading the vector table) plus `CFSR.PRECISERR | CFSR.BFARVALID`, with `MMFSR = 0` so `MMFAR` is stale, means a **synchronous data access to `0x20030000` took a bus error response**; on a 192 KB SRAM at `0x20000000` that address is exactly the first word past the end of RAM, so the firmware wrote (or read) one element beyond the last buffer at the top of memory — an off-by-one array overrun, or an image/heap/stack sized larger than the 192 KB the part actually has.