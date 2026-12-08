# HardFault decode: HFSR=0x40000000, CFSR=0x00008200, BFAR=MMFAR=0x20030000

## 1. Bit-by-bit decode

The CFSR (`SCB->CFSR`, 0xE000ED28) is a byte-lane-packed composite of three 8/16-bit
status registers, and this is the bit layout that matters:

| CFSR bits | Register | Field |
|---|---|---|
| 31:16 | **UFSR** | UsageFault status |
| 15:8  | **BFSR** | BusFault status |
| 7:0   | **MMFSR** | MemManage fault status |

### HFSR = 0x40000000 (`SCB->HFSR`, 0xE000ED2C)

| Bit | Field | Value | Meaning |
|---|---|---|---|
| 31 | DEBUGE | 0 | External debug request did not escalate to HardFault. |
| 30 | **FORCED** | **1** | The HardFault was **not** taken directly; it was forced because some *other* configurable fault (MemManage / BusFault / UsageFault, or an escalated NMI/lockup) was reported while that fault's exception was disabled in `SHCSR`. This is the "wrapper" bit — the real cause lives in CFSR. |
| 1 | VECTTBL | 0 | Not a vector-table read error during exception processing (so this is *not* a corrupted/missing vector table or a bad VTOR). |

**Conclusion:** HFSR tells you only "a sub-fault escalated to HardFault". Exactly one bit set,
`FORCED` (0x40000000). Note the escalation: had `SHCSR.BFENA` been set, this would have been a
plain, synchronous `BusFault_Handler` instead. Since the reset value of `SHCSR` is 0,
BusFault is off by default, so the fault lands here as a HardFault.

### CFSR = 0x00008200

Splitting it up:

- UFSR (31:16) = `0x0000` → **no** UsageFault bits (UNDEFINSTR 16, INVSTATE 17, INVPC 18,
  NOCP 19, UNALIGNED 20, DIVBYZERO 21 all clear). So this is *not* a bad instruction, not a
  bad EXC_RETURN / invalid-PC state load, and *not* an FPU access with CP10/CP11 disabled.
- MMFSR (7:0) = `0x00` → **no** MemManage bits. `MMARVALID` (bit 7) is clear, `IACCVR` (bit 0)
  and `DACCVIOL` (bit 1) are clear. So the **MPU is not the culprit**.
- BFSR (15:8) = `0x82` → bits 9 and 15 of CFSR:

| CFSR bit | Field | Value | Meaning |
|---|---|---|---|
| 15 | **BFARVALID** | **1** | `BFAR` holds the *valid, faulting* address of the failing access. |
| 13 | LSPERR | 0 | Not a lazy FP state-save fault. |
| 12 | STKERR | 0 | Not an exception **push** (stacking) fault. |
| 11 | UNSTKERR | 0 | Not an exception **unstacking** (restoring) fault — importantly, this is *not* a corrupted stack / bad MSP or PSP. |
| 10 | IMPRECISERR | 0 | Not an imprecise (write-buffered / deferred) bus error. |
| **9** | **PRECISERR** | **1** | **Precise data bus error**: the bus error was reported synchronously with the instruction that caused it, and the stacked PC on the exception frame points at that exact instruction. |
| 8 | IBUSERR | 0 | Not an instruction prefetch bus error (so this is a *data* access, not a fetch from a bad/erased region). |

`0x00000200` (PRECISERR) `| 0x00008000` (BFARVALID) `= 0x00008200`. ✔

## 2. Which address register is valid, and what the access was

- **`BFAR` (0xE000ED38) is the valid register.** `CFSR[15] = BFARVALID = 1` guarantees its
  contents, **0x20030000**, are the address that faulted.
- **`MMFAR` (0xE000ED34) is NOT valid.** `MMFAR` is only meaningful when
  `CFSR[7] = MMARVALID` is set, and it is clear here (MMFSR = 0x00). Its value
  0x20030000 is either a stale leftover from a previous fault or an uninitialised/reset
  read value — it must be ignored. (Trap to avoid here: two registers read the same number,
  which makes it look like an MPU hit. It isn't; the MPU bits are all zero.)
- **Nature of the access:** a *data* access (not an instruction fetch — IBUSERR=0), and
  **precise** (synchronous, PC-exact — PRECISERR=1, IMPRECISERR=0). Because the write buffer
  can defer store errors, a *precise* bus error on a Cortex-M4 is almost always a **load/read**
  (or a barrier/`DSB`/`LDR`-dependent operand). A read of 0x20030000 is the best inference;
  the stacked PC is the ground truth for the faulting instruction.

## 3. Most likely cause

192 KB of SRAM at 0x20000000 occupies **0x20000000 – 0x2002FFFF** (192 KB = 0x30000 bytes).
**0x20030000 is exactly the first byte past the end of SRAM.** There is no
peripheral mapped above it on such a part, so the access hits an unmapped region and the bus
fabric returns a decode/error response → precise bus error. With the MPU disabled that error
cannot be reported as a MemManage fault, so it escalates through HFSR.FORCED into HardFault.

So: **an out-of-range pointer/index that ran just off the top of RAM** — a classic
buffer-overrun / off-by-one, one element past the end. Typical concrete forms:

- `uint8_t buf[192*1024]; ... buf[0x30000]` or a loop `for (i = 0; i <= LEN; i++)` — a
  single-element overrun landing exactly on the first unmapped word.
- A `memcpy`/`memset`/`strlen`/DMA descriptor that copies one word too many from a RAM
  buffer that is sized to fill SRAM.
- Pointer arithmetic / a linked list or ring-buffer tail index that wraps past the array end
  instead of being masked, e.g. `p = base + n` where `n` was computed from a length field that
  is off by one, or a corrupted length so `base + n` leaves the mapped range.
- The stack or heap growing into unmapped space: a deep recursion / oversized local array
  pushing the stack past 0x2002FFFF, or a `malloc`/`__heap` region placed by the linker
  script so its last object ends at 0x20030000 and is then touched.
- Linker/script drift: a section (or a `.bss` array) declared larger than the remaining RAM,
  so the last accessed element is outside the device.

Less likely but worth ruling out: a stale/dangling pointer to a buffer that was legitimately
freed or moved, or a peripheral/register-map alias (e.g. a `#define` for a register block at
the wrong base) — but those wouldn't land exactly on the SRAM boundary as cleanly as an
overrun does.

## 4. How to confirm, and the code to do it

### 4.1 Extract the real cause in the handler (portable, CMSIS)

```c
#include "stm32f4xx.h"   /* or any CMSIS core_cm4.h */

void HardFault_Handler(void)
{
    volatile uint32_t cfsr = SCB->CFSR;

    /* Composite CFSR lives in three lanes: UFSR[31:16] | BFSR[15:8] | MMFSR[7:0] */
    uint32_t bfsr    = (cfsr >> 8)  & 0xFFu;   /* BusFault status   */
    uint32_t mmfsr   =  cfsr        & 0xFFu;   /* MemManage status  */
    uint32_t ufsr    = (cfsr >> 16) & 0xFFFFu; /* UsageFault status */
    uint32_t hfsr    = SCB->HFSR;
    uint32_t bfar    = SCB->BFAR;              /* only if BFARVALID */
    uint32_t mmfar   = SCB->MMFAR;             /* only if MMARVALID */

    if (cfsr & (1u << 15)) {                    /* BFARVALID */
        /* precise? */
        if (bfsr & (1u << 1))                   /* PRECISERR == CFSR bit 9 */
            __asm volatile ("");                /* stacked PC == faulting instr */
    }
    (void)mmfar;                                /* MMARVALID clear -> ignore MMFAR */

    for (;;) { __asm volatile ("bkpt #0"); }    /* break here, inspect the frame */
}
```

Field macros if you prefer named constants:

```c
#define CFSR_MMARVALID   (1u << 7)
#define CFSR_BFARVALID   (1u << 15)
#define CFSR_PRECISERR   (1u << 9)
#define CFSR_IMPRECISERR (1u << 10)
#define CFSR_UNSTKERR    (1u << 11)
#define CFSR_STKERR      (1u << 12)
#define CFSR_IBUSERR     (1u << 8)
#define CFSR_UNALIGNED   (1u << 20)
#define HFSR_FORCED      (1u << 30)
#define HFSR_VECTTBL     (1u << 1)
```

### 4.2 Find the faulting instruction

The hardware already left the answer on the stack. Because this is a HardFault escalated from
BusFault, `EXC_RETURN` in the stacked `xPSR`/`LR` frame tells you which stack and which mode;
the stacked `PC` is the **exact** instruction (that is what PRECISERR promises):

```c
typedef struct {
    uint32_t r0, r1, r2, r3, r12, lr, pc, xpsr;
} fault_frame_t;              /* 8 words, pushed by hardware */

/* In the handler, pick the right SP first: */
__attribute__((naked)) void HardFault_Handler(void)
{
    __asm volatile (
        "tst   lr, #4          \n"
        "ite   eq              \n"
        "mrseq r0, msp         \n"
        "mrsne r0, psp         \n"
        "b     hard_fault_c    \n");
}

void hard_fault_c(fault_frame_t *f)
{
    (void)f;
    for (;;) { __asm volatile ("bkpt #0"); }
    /* Look up f->pc in the .map / `arm-none-eabi-addr2line -e firmware.elf 0x<pc>`
       and inspect the registers for the offending base + index. */
}
```

`addr2line` on the stacked PC, plus the base/index registers, normally identifies the overrun
in one step.

### 4.3 Fail early instead of faulting late

Enable the configurable faults so you get a *BusFault* with a precise PC rather than a generic
HardFault, and put a guard MPU region right above RAM so the boundary violation is caught
as an MPU fault at the instruction that did it:

```c
/* 1) Get precise, diagnosable exceptions instead of a blanket HardFault */
SHCSR |=  (SCB_SHCSR_BUSFAULTENA_Msk
         | SCB_SHCSR_MEMFAULTENA_Msk
         | SCB_SHCSR_USGFAULTENA_Msk);
SCB->SHCSR = ...;   /* keep CFSR clear so the next fault is unambiguous */

/* 2) Trap the last word of SRAM and above (needs MPU support, e.g. Cortex-M4 with MPU) */
static const uint32_t guard_attrs = MPU_RASR_XN_Msk | MPU_RASR_TEX(0)
                                 | MPU_RASR_AP(0)   /* no access */
                                 | MPU_RASR_SIZE(4) /* 32 bytes, tune up */
                                 | MPU_RASR_ENABLE_Msk;
MPU->RNR  = 0;
MPU->RBAR = 0x2002FFC0u;                 /* last 64 B of SRAM as a canary */
MPU->RASR = guard_attrs;

/* 3) Bounds-check anything that can be nudged off the end */
#define SRAM_BASE  0x20000000u
#define SRAM_SIZE  (192u * 1024u)        /* 0x30000 */
#define SRAM_END   (SRAM_BASE + SRAM_SIZE)   /* 0x20030000 == first bad byte */

static inline int sram_ok(const void *p, size_t n)
{
    uintptr_t a = (uintptr_t)p;
    return (a >= SRAM_BASE) && (a + n <= SRAM_END) && ((a + n) >= a); /* wrap check */
}
```

Also worth doing: fill RAM with a known pattern at boot (`0xDEADBEEF`) and watch for it being
clobbered at the top of SRAM, set `-Wall -Wextra` clean with `-Warray-bounds`, enable
`__stack protector` / `-fstack-protector-strong` if the deep-stack theory is in play, and
sanity-check the linker script's RAM end against the real 192 KB.

## Summary

| Register | Set bits | Meaning |
|---|---|---|
| HFSR = 0x40000000 | **FORCED** | HardFault forced by an escalated configurable fault; not VECTTBL, not DEBUGE. |
| CFSR = 0x00008200 | **BFARVALID (15)**, **PRECISERR (9)** | Precise data bus error; `BFAR` valid. No MPU fault, no UsageFault, not stacking/unstacking, not an instruction-prefetch error. |
| BFAR = 0x20030000 | — | **Valid** faulting address: the first word past 192 KB of SRAM (SRAM = 0x20000000–0x2002FFFF). |
| MMFAR = 0x20030000 | — | **Invalid/ignore** — `MMARVALID` is clear. |

**Cause:** a synchronous data **read** from 0x20030000, i.e. one word past the end of a
192 KB SRAM block — an out-of-bounds pointer/index (buffer overrun or off-by-one, oversized
`memcpy`, or stack/heap running past the top of RAM) on a part where nothing is mapped above
0x2002FFFF.