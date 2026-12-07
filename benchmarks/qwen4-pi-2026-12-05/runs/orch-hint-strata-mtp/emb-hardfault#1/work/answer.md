# Cortex-M4 HardFault decode

**Register values**

- `HFSR = 0x40000000`
- `CFSR = 0x00008200`
- `BFAR = 0x20030000`
- `MMFAR = 0x20030000`

Arithmetic check: `0x40000000 = 2^30` (only bit 30).
`0x00008200 = 0x8000 + 0x0200 = 2^15 + 2^9` (only bits 15 and 9).
`0x20030000 - 0x20000000 = 0x30000 = 196608 = 192 KB`.

## 1. Bit-by-bit decode

### HFSR (Hardware Fault Status Register, 0xE000ED2C) = 0x40000000

| Bit | Official name | Meaning |
|----|----------------|---------|
| 30 | **FORCEDERR** (`0x40000000 = 1<<30`) | `FORCEDERR`: the HardFault was **forced**, i.e. escalated from a *configurable* fault (a BusFault, MemManage fault, or UsageFault that was enabled but whose handler was unavailable/locked out, or occurred during fault handling). The real cause is recorded in CFSR. Without this bit, the HardFault would have been raised directly. |

Note: `VECTTBL` is bit 1 of HFSR (set when a fault occurred while vector-table fetching) and is **not** set here; only `FORCEDERR` (bit 30) is set.

### CFSR (Configurable Fault Status Register, 0xE000ED28) = 0x00008200

CFSR is a 32-bit register split into three 8-bit sub-registers:

- **MMFSR** (bits 7:0, MemManage) = `0x00` → no memory-management fault.
- **BFSR** (bits 15:8, BusFault) = `0x82` → two BusFault status bits set.
- **UFSR** (bits 31:16, UsageFault) = `0x00` → no usage fault.

Set bits, all in **BFSR**:

| CFSR bit | BFSR name | Official name | Meaning |
|----------|-----------|---------------|---------|
| 9 | PRECISERR | **Precise data bus error** | A bus error occurred on a data access whose address is known *exactly*: the faulting address is stored in BFAR, and the stacked PC points to the instruction that performed the access (no ambiguity — Cortex-M4 write-buffering did not turn it imprecise). |
| 15 | BFARVALID | **BFAR address valid flag** | The value in BFAR is the address of the faulting access and may be trusted. |

Everything else (MMFSR = 0x00, UFSR = 0x00, other BFSR bits such as IBUSERR, IMPREERR, STKERR, UNSTKERR, etc.) is clear.

## 2. Which address register is valid?

- **BFAR is valid**: CFSR bit 15 (`BFARVALID`) is set, so `BFAR = 0x20030000` is the faulting address.
- **MMFAR is *not* valid**: the MemManage address-valid flag (`MMARVALID`, MMFSR bit 7) is clear — in fact all of MMFSR is 0.
- Why both read the same value: on Cortex-M4, **MMFAR and BFAR are physically the same register** (they share the same storage — see the Cortex-M4 TRM), so they always read back the same value. The valid bits decide which interpretation applies: `MMARVALID` (MMFSR bit 7) vs `BFARVALID` (BFSR bit 7, i.e. CFSR bit 15). Here `BFARVALID = 1` and `MMARVALID = 0`, so the value `0x20030000` must be read as the **BusFault address**, not a MemManage fault address.

## 3. The faulting access

- **Kind**: a **precise data bus error** (BFSR `PRECISERR` + `BFARVALID`). It escalated to a HardFault (`HFSR.FORCEDERR`) because the BusFault could not be taken as a BusFault: most commonly because BusFault is **not enabled** in `SCB->SHCSR` (`BUSFAULTENA = 0`, which is the reset default), or its priority was not high enough / the fault occurred in a handler at the same or higher priority. It was a **data** access (not an instruction prefetch, which would set `IBUSERR`), and **precise**, so the stacked PC (from the exception frame) points at the exact faulting instruction and BFAR holds its address. The access size is unknown from the fault registers — only the address is reported.
- **Address**: `0x20030000`.
- **SRAM geometry**: 192 KB SRAM based at `0x20000000`.

  ```
  SRAM start : 0x20000000
  Size       : 192 KB = 192 * 1024 = 0x30000 bytes
  SRAM end   : 0x20000000 + 0x30000 = 0x20030000  (one-past-the-end)
  Last valid byte: 0x2002FFFF
  ```

- **Position**: the faulting address `0x20030000` is **exactly the first address beyond the end of SRAM** — the access is just past the top of RAM (access size unknown; BFAR reports only the address). There is (presumably) no peripheral or memory mapped there, so the bus returns an error.

## 4. Most likely cause

A **buffer overflow / out-of-bounds array write (or read) that runs off the end of the 192 KB SRAM**, e.g.:

- An array indexed past its last element with the final index landing exactly on `0x20030000` (e.g. `buf[192*1024]`, `memcpy`/loop writing one element too many, off-by-one in a DMA descriptor or buffer length).
- A pointer/`memset`/`memcpy` whose length is computed wrongly and writes exactly to the boundary.
- **Stack underflow at the top of RAM**: the initial SP (`_estack`) is typically `0x20030000` for this part, so an access exactly at `0x20030000` is a classic sign of a stack **underflow** / reading above the top of stack — e.g. popping more items than were pushed, bad frame or SP manipulation, a corrupted or wrongly-initialised task/thread stack pointer set equal to the end of RAM, or code dereferencing `&_estack` directly.
- A heap/linker-script mismatch: the linker placed a section ending exactly at `0x20030000` and code writes one word past it (heap overflow if `heap_end` = SRAM end), or a **linker-script mismatch** where the linker script / startup code assumes a bigger RAM variant (e.g. a 256 KB part) and initialises SP/heap accordingly.

The "exactly at the boundary" address strongly suggests an off-by-one or a size/length that equals the full SRAM size.

**Most likely ranking**:

1. Off-by-one / length bug on a buffer placed at the very top of SRAM (writes or reads exactly one access past `0x2002FFFF`).
2. Stack underflow at `_estack = 0x20030000` (bad pop, bad SP manipulation, or a task stack pointer wrongly initialised to the end of RAM).
3. Linker-script/startup mismatch (code or startup built for a larger RAM variant, so sections/SP/heap are laid out past the real 192 KB top).

## 5. Debugging steps

1. **Extract the exception frame.** On Cortex-M4 the hardware stacks `{R0–R3, R12, LR, PC, xPSR}` (8 words; plus 8 more with FPU stacking). The frame pointer is **not** in a fixed register: it is obtained from **MSP or PSP, selected by EXC_RETURN bit 2 in the stacked LR** (bit 2 = 0 → frame on MSP, 1 → frame on PSP). Because the error is **precise**, the stacked **PC is the faulting instruction** — no need to subtract anything (imprecise errors would require searching for the culprit anyway).

   ```c
   typedef struct {
       uint32_t r0, r1, r2, r3, r12, lr, pc, xpsr;
   } irq_frame_t;

   void fault_report(irq_frame_t *f);

   __attribute__((naked))
   void HardFault_Handler(void)
   {
       __asm volatile(
           "tst    lr, #4      \n"  /* EXC_RETURN bit 2: 0 = MSP, 1 = PSP */
           "ite    eq          \n"
           "mrseq  r0, msp     \n"
           "mrsne  r0, psp     \n"
           "b      fault_report\n"  /* tail-call: r0 = frame ptr = first arg */
       );
   }

   void fault_report(irq_frame_t *f)
   {
       volatile uint32_t pc   = f->pc;    /* exact faulting instruction */
       volatile uint32_t lr   = f->lr;
       volatile uint32_t cfsr = *(volatile uint32_t *)0xE000ED28;
       volatile uint32_t hfsr = *(volatile uint32_t *)0xE000ED2C;
       volatile uint32_t bfar = *(volatile uint32_t *)0xE000ED38;
       (void)lr; (void)cfsr; (void)hfsr; (void)bfar;
       __asm volatile("bkpt #0");        /* now disassemble around `pc` in the debugger */
       for (;;) { }
   }
   ```

2. **Disassemble around the stacked PC** (e.g. `arm-none-eabi-objdump -d`, or the debugger "Disassemble" window at `pc-16..pc+16`). Identify which load/store instruction touched `0x20030000` and which register/base address it used.

3. **Map the address back to a symbol.** Use `f->pc` and the base register (the register in the faulting instruction holds `0x20030000` or a nearby base) and check the map file:

   ```
   arm-none-eabi-nm -n firmware.elf | grep -B2 -A2 2002
   ```

   Find which buffer/section ends at or near `0x20030000` — the writer of that buffer is almost certainly the culprit.

4. **Check the linker script / map file**: confirm `RAM` length (`LENGTH = 192K`, `ORIGIN = 0x20000000`) and see which sections abut the top; if a heap is placed there, verify heap high-water marks.

5. **Reproduce with guards**: enable the **MPU** (region with `PRIV`/no-access at the last word, or Data Watchpoint & Trace watchpoint at `0x20030000`) or add an assert/canary after the suspect buffer so the fault trips earlier with better context.

6. **Enable and use BusFault separately** (`SCB->SHCSR |= SCB_SHCSR_BUSFAULTENA_Msk` plus `SCB_CFSR` clears) so future overruns land in `BusFault_Handler` with `PRECISERR` semantics instead of being escalated, giving cleaner diagnosis.

**Summary**: `HFSR.FORCEDERR` + `BFSR.PRECISERR` + `BFARVALID`, with `BFAR = 0x20030000` = the first address beyond the 192 KB SRAM (end = `0x2002FFFF`), is a precise out-of-bounds data access at the first address past the end of RAM (access size unknown) — most likely a buffer overrun or length off-by-one on a buffer placed at the top of SRAM. The stacked PC from the exception frame points directly at the offending instruction.