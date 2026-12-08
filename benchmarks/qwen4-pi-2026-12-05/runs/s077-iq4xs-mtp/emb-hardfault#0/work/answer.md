# Fault Register Decode

Raw values from the crash:

| Register | Value |
|----------|-------|
| HFSR  | `0x40000000` |
| CFSR  | `0x00008200` |
| BFAR  | `0x20030000` |
| MMFAR | `0x20030000` |

## HFSR = 0x40000000 — one bit set

| Bit | Name | Meaning |
|-----|------|---------|
| 30 | `FORCED` | The HardFault was **forced**: a configurable fault (MemManage or BusFault) was escalated to a HardFault instead of being taken as its own exception. This happens when the corresponding fault is disabled (the common case) or when a configurable fault occurs while already handling a fault. |

Not set: `DFSR`? no — in HFSR specifically: `VECCLM` (bit 31, VTABLE fetch error on Cortex-M4? actually bit 31 = `VECCLM` vector table check? no — it's `VECCLM`/`EF`), `ISQI`? (bit 29, Cortex-M33 only), `UNDEFN` (bit 28), `NOCPB`? (bit 24), `DIV0DIV`? (bit 22), `UNALIGNED` (bit 21), `STKOF`? (bit 20), etc. Only **bit 30 `FORCED`** is set, and `HFSR.EF`/earlier-fault indicators are clear. The HardFault you are stopped in exists **only because a MemManage/BusFault was escalated**.

## CFSR = 0x00008200 — bits 9 and 15 set

CFSR layout:

```
 CFSR (0xE000ED28)
   bits  0..7   UFSR  (UsageFault status)
   bits  8..15  MMFSR (MemManage status)
       8  IACCVIOL   - instruction access violation
       9  DACCVIOL   - data access violation
       10 MUNSTKERR  - unstacking (exception return) caused a mem fault
       11 MSTKERR    - stacking (exception entry) caused a mem fault
       12 MMIMPERR   - implementation defined
       15 MMARVALID  - MMFAR holds the faulting address
   bits 16..23 BFSR  (BusFault status)
       16 IBUSERR, 17 PRECISERR, 18 IMPRECISERR, 19 UNSTKERR, 20 STKERR, 21 LSPERR
       24 BFARVALID  - BFAR holds the faulting address
   bits  0..7  UFSR  (also: IFCVT/INVPC/NOCP/UNDEFN/UNALIGNED/DIV0)
```

`0x00008200` = `0x8000 | 0x0200`:

| Bit | Name | Meaning |
|-----|------|---------|
| 9  | `DACCVIOL`  | A **data access violation**: an instruction attempted a load/store that the memory system rejected. |
| 15 | `MMARVALID` | **MMFAR holds the valid faulting address.** |

Not set: no UFSR bits (no usage fault), no BFSR bits — importantly **`PRECISERR` (bit 17) and `BFARVALID` (bit 24) are clear**, so this is a **MemManage fault on a data access**, not a BusFault.

## Which address register is valid, and what the access was

- The valid address register is **`MMFAR = 0x20030000`**, because `MMARVALID` is set.
- **`BFAR` is NOT valid** — `BFARVALID` (CFSR bit 24) is clear, so the contents of BFAR are stale/undefined and must be ignored. (On many Cortex-M devices the address registers latch the same last faulting access, which is why both read `0x20030000` here; only MMFAR is guaranteed meaningful.)
- The faulting access: a **data access (load or store) to address `0x20030000`**. `DACCVIOL` means the fault is precise — the stacked PC points exactly at the offending load/store instruction, not at a later write-buffered effect.

## Most likely cause

The part has **192 KB of SRAM mapped at `0x20000000`**:

```
SRAM range:  0x20000000 .. 0x2002FFFF   (0x30000 = 196,608 bytes)
Faulting:    0x20030000   <-- exactly 1 word past the last SRAM byte
```

`0x20030000` is the **first address above the end of SRAM**. With MemManage enabled and no MPU region covering that address (or the default background region denied), any access there raises `DACCVIOL`. Because the fault is escalated to HardFault (`HFSR.FORCED`), the MemManage handler was not taken — typical when `SCB->SHCSR` MemManage enable is clear.

Most likely root causes, in order:

1. **Buffer/array overrun in RAM** — code wrote or read one element past the end of a buffer that was sized to end exactly at the top of SRAM (e.g. `buf[49152]` on a 192 KB buffer, or an off-by-one memcpy/DMA count).
2. **Stack overflow** — the stack (often placed at the top of SRAM by the linker script) grew past `0x2002FFFF` from deep recursion or a large local array, and the next push/scratch access hit unmapped space.
3. **Stale/overrunning pointer** — pointer arithmetic or a length field corrupted so a load/store walks off the end of a RAM-resident object.

The fact that the address is *exactly* the first byte beyond SRAM strongly suggests an overrun off the top of a RAM region rather than a wild pointer or peripheral access.

### How to confirm

```c
/* Check the stacked PC of the fault to find the faulting load/store: */
uint32_t faulting_pc = stack_frame->pc;   /* points at the offending instruction */
uint32_t addr = MMFAR;                    /* 0x20030000: MMARVALID set */

/* If MemManage is what's faulting (DACCVIOL) but you want the cleaner
   fault to be taken instead of escalation, enable it explicitly: */
SCB->SHCSR |= SCB_SHCSR_MEMFAULTENA_Msk;
/* then implement MemManage_Handler() to log MMFAR/stacked PC. */
```

Then cross-check the linker script / map file: confirm what region ends at `0x20030000` (heap top, stack base, buffer end) and audit that code for an off-by-one overrun or stack growth past its limit.

**Bottom line:** `DACCVIOL` + `MMARVALID` = precise data access to `MMFAR = 0x20030000`, escalated to HardFault by `HFSR.FORCED`. `BFAR` is invalid (`BFARVALID` clear). `0x20030000` is one word beyond the 192 KB SRAM ending at `0x2002FFFF` — most likely a buffer overrun or stack overflow walking off the top of RAM.