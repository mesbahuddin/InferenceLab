# Cortex-M4 HardFault Analysis

**Captured state:** HFSR = `0x40000000`, CFSR = `0x00008200`, BFAR = `0x00000008`,
R0 = `0x00000000`, PC = `0x08001A3C` (`ldr r3, [r0, #8]`), LR = `0x08001B21`, xPSR = `0x21000000`.

---

## 1. Decode every set bit in HFSR and CFSR

### HFSR = 0x40000000 = bit 30 only

HFSR has exactly three defined bits: bit 1 (**VECTTBL**), bit 30 (**FORCED**), and bit 31 (**DEBUGEVT**). Bits 29:2 and 0 are reserved/zero. (CMSIS masks: `SCB_HFSR_VECTTBL_Msk`, `SCB_HFSR_FORCED_Msk`, `SCB_HFSR_DEBUGEVT_Msk`.)

| Bit | Name | Meaning here |
|----|------|--------------|
| 30 | **FORCED** | A configurable fault (MemManage/BusFault/UsageFault) was escalated into HardFault because it could not be taken (disabled or priority). |

So the capture is **not anomalous — it is exactly what an escalated configurable fault looks like**: bit 30 tells us the fault we are in was escalated, and it points to **CFSR for the real cause** — here the precise data bus error (PRECISERR + BFARVALID, BFAR = 0x00000008). The escalation happens because the BusFault exception is not enabled (see Q3).

The clear bits matter too:

- **Bit 1 (VECTTBL) clear** — rules out a bus error on a vector-table read during exception entry/processing as the cause; the fault is not a failed vector fetch.
- **Bit 31 (DEBUGEVT) clear** — rules out a debug event having escalated to HardFault (e.g. a BKPT instruction executed while halting debug is disabled); this fault has nothing to do with the debug hardware.

### CFSR = 0x00008200 = bits 9 and 15 only

`0x00008200 = 0x00000200 | 0x00008000`

| Bit | Sub-register | Name | Meaning here |
|----|--------------|------|--------------|
| 9 | **BFSR** | **PRECISERR** | A **precise** bus error occurred on a data access: the CPU can state exactly which instruction and which address caused it. |
| 15 | **BFSR** | **BFARVALID** | The contents of BFAR are a valid faulting address. |

Everything else is clear:

- **MMFSR (bits 7:0)** — all zero: no IACCVIOL/DACCVIOL/MMARVALID, no stacking errors (MSTKERR/MUNSTKERR/STKERR/UNSTKERR), no MLSPERR. This was *not* an MPU/memory-management fault.
- **BFSR bits 8 (IBUSERR) and 10 (IMPRECISERR)** — clear: not an instruction prefetch bus error, and the fault is *not* imprecise (the write buffer did not defer it), so the reported address is exact.
- **UFSR (bits 31:16)** — all zero: no UNDEFINSTR, no INVSTATE/INVPC/NOCP/UNALIGNED/DIV_BY_ZERO. This was *not* a usage/program error; the instruction itself is perfectly legal — only its address is bad.

**Implication:** exactly one fault, a precise data-access bus error to an address with no bus slave attached.

### BFAR tied to the struct layout and disassembly

On a 32-bit target, `sensor_t` lays out as:

| Field | Offset | Size |
|-------|--------|------|
| `uint32_t id` | 0 | 4 |
| `uint32_t flags` | 4 | 4 |
| `void (*cb)(uint32_t)` | **8** | 4 |

(sizeof = 12, alignment 4). `s->cb` therefore lives at `s + 8`. The faulting instruction is `ldr r3, [r0, #8]` — loading the `cb` member — and the stacked R0 (the `s` pointer) is `0x00000000`. So the access address is `0 + 8 = 0x00000008`, which is exactly **BFAR = 0x00000008**. Everything is mutually consistent: a NULL (or near-NULL) `sensor_t *` was passed to `sensor_poll()`.

### Stacked xPSR = 0x21000000

- **Bit 24 (T)** set: the interrupted context was in **Thumb state**, consistent with the Thumb code at PC.
- **Bit 29 (C)** set: the APSR carry flag, left over from an earlier arithmetic/comparison — incidental, not fault-related.
- The **exception number (IPSR) field is 0**: the fault occurred in **thread mode**, i.e. ordinary application code, not nested inside another exception handler.

---

## 2. Root cause and finding the caller

### Root cause

`sensor_poll()` dereferences a **NULL pointer**: `s == 0x00000000`. The first member touched by the generated code is `s->cb` at offset 8, producing a load from `0x00000008`, which has no bus slave in this memory map (nothing mapped at 0x00000000–0x00FFFFFF) → precise bus error.

### Finding the caller from the stacked values

The stacked **LR = 0x08001B21** is the return address pushed on exception entry — the instruction after the `bl`/`blx` that called `sensor_poll` (or after the inlined body).

1. **Clear the Thumb bit (bit 0):** 0x08001B21 & ~1 = **0x08001B20**. (LR bit 0 is always 1 for Thumb; the real address is even.)
2. **Back up over the call instruction:** in Thumb-2, `BL`/`BLX` (immediate form) are **32-bit** instructions, so the call site is most likely at **0x08001B20 − 4 = 0x08001B1C**. The only 16-bit branch-with-link in Thumb is `BLX Rm` (register form); if the call was made through a register, the call site would instead be at **0x08001B20 − 2 = 0x08001B1E**. Disassembling a couple of instructions around 0x08001B1C–0x08001B20 settles which.
3. **Symbolize with tooling:**
   - `arm-none-eabi-addr2line -f -C -e firmware.elf 0x08001B20` → file/line of the call site.
   - The linker **`.map` file**: look up `0x08001B20` to find the enclosing function.
   - **Debugger:** `disassemble /s 0x08001B00,0x08001B40` or `info line *0x08001B20`, plus inspecting the frame around the stacked R0–R3/R12 to reconstruct the caller's arguments.
   - (PC = 0x08001A3C symbolizes to the faulting `sensor_poll` body itself.)

### Caveat on LR reliability

The stacked LR is only the true caller if the compiler kept a normal call. With optimizations:
- **Inlining**: `sensor_poll` may have been inlined; the "LR" then belongs to the *inlining* caller's caller context.
- **Tail calls** (`b sensor_poll` instead of `bl`): LR is *not* overwritten, so it still points to the caller of the *caller* — one frame up.
- Frame-pointer omission makes manual stack walking unreliable; the stacked registers R4–R11 (also on the stack) may help reconstruct the frame.

### Fixed version

```c
#include <stddef.h>

void sensor_poll(sensor_t *s)
{
    if (s != NULL && s->cb != NULL) {
        s->cb(s->id);
    }
    /* else: log / error-count, or return an error code */
}
```

**Preventing recurrence:**
- Audit creation sites of `sensor_t` (uninitialized statics are zero; failed allocations; sensors not yet registered).
- Enable **BusFault and UsageFault handlers** (not just HardFault) so faults report CFSR/BFAR/stacked frame directly.
- Configure an **MPU region with base 0x00000000 and size 1 KB (0x400) as no-access** (the smallest legal region size is 32 bytes; 1 KB comfortably covers the low addresses where NULL/near-NULL pointers land) so NULL dereferences trap deterministically as MemManage faults with DACCVIOL/MMARVALID.
- Static analysis (MISRA C e.g. Rule 1.3 / pointer checks), `-Wnull-dereference`, and returning error codes instead of relying on callers.

---

## 3. Why HardFault instead of BusFault?

Control lives in **SCB->SHCSR** (System Handler Control and State Register, 0xE000ED24):

| Bit | Field | Effect |
|-----|-------|--------|
| 16 | MEMFAULTENA | enable MemManage exception |
| 17 | **BUSFAULTENA** | enable BusFault exception |
| 18 | USGFAULTENA | enable UsageFault exception |

**Reset default is 0 for all three.** With `BUSFAULTENA = 0`, a BusFault cannot be taken as its own exception (exception #12); instead it is **escalated to HardFault (exception #3)**, the highest-priority, always-enabled fault. That is the standard reason this fault surfaced as HardFault.

Other escalation conditions besides a disabled fault:
- A MemManage/BusFault/UsageFault occurring **while an exception of the same or higher priority (already active) is being handled** — it escalates to HardFault.
- A configurable fault occurring **while the corresponding handler is executing** (re-fault) escalates to HardFault.
- In this capture, **HFSR bit 30 (FORCED) is set** — exactly the signature of an escalated configurable fault (decoded in Q1) — while the underlying cause (BFSR.PRECISERR, BFAR = 0x00000008) is reported in **CFSR**. The routing decision itself is governed by the SHCSR enable bits as described.

**To get a BusFault instead:**

```c
SCB->SHCSR |= SCB_SHCSR_BUSFAULTENA_Msk;   /* bit 17 */
/* and provide the handler: */
void BusFault_Handler(void) {
    /* CFSR.BFSR.PRECISERR is set, BFAR holds 0x00000008,
       stacked frame (via __get_PSP()/MSP) gives R0-R3, LR, PC, xPSR */
    while (1) {}
}
```

Optionally also enable UsageFault/MemManage. In the fault handler, **read CFSR (plus HFSR, BFAR/MMAR) to identify the fault class, then clear it by writing 1 to the set bits** — CFSR and HFSR status bits are write-1-to-clear (reading them does not clear them, and exception entry does not clear them either); writing 0 has no effect. Leaving stale set bits behind would misattribute the next fault.

---

## 4. Same bug on an STM32F4 with flash aliased at 0x00000000?

On STM32F4 devices, when booting from main flash (BOOT0 = 0), the 1 MB flash at 0x08000000 is **aliased at 0x00000000** (and the aliasing of 0x00000000 can alternatively point at system memory or SRAM depending on boot configuration). So `0x00000008` is a **valid, readable address** there.

What physically lives there: 0x00000000 shows the start of flash, i.e. the **vector table** from the startup image:

- word @ **0x00000000** = initial MSP value (top of RAM, e.g. `0x2002xxxx`),
- word @ 0x00000004 = Reset handler address,
- word @ **0x00000008** = **NMI handler address**.

So the sequence `s->cb(s->id)` with `s = 0` would:

1. **Not fault.** `ldr r3, [r0, #8]` succeeds; **R3 receives the NMI vector** (a flash address like `0x08000xxx`).
2. The next load, `s->id` at offset 0, also succeeds; the **argument passed becomes the initial stack-pointer value** stored in vector word 0 (e.g. `0x2002xxxx`) — pure garbage as a `uint32_t` "sensor id".
3. The indirect call **branches to the NMI handler**. With a typical ST/CMSIS startup file, `NMI_Handler` is `Default_Handler: b .` — an infinite loop.

**Observable behaviour:** no exception, no CFSR/BFAR evidence — the system **silently hangs** right after `sensor_poll()` (until a watchdog resets it, if one runs). The program counter and registers look "busy in NMI", far from the real bug.

**Boot-configuration dependence:** this benign-looking behaviour holds only for flash-boot aliasing. If BOOT0 = 1 (system-memory/bootloader boot), 0x00000000 aliases **system flash**, so the load returns *bootloader* bytes and the "call" jumps into random system-memory code — erratic execution or a later, misleading fault. If the alias maps SRAM, the jump target is whatever data happens to sit in RAM. And on parts/configurations where nothing is mapped at 0x00000000 (the map assumed in this task), you get the precise BusFault seen here.

**Why this makes diagnosis harder:** on the bare map the bug is *self-reporting* — a precise fault with BFAR = 0x00000008 and a NULL R0 points straight at the NULL pointer. On the aliased STM32F4, the same bug is **silent**: memory reads succeed with plausible-looking vector-table data, control flow is hijacked into a handler that spins forever, and the symptom (a hang, or wild execution under a different boot mode) appears nowhere near the defective code. Debugging then relies on catching the hang (PC parked in `Default_Handler`), watchdog resets, or an MPU rule that forbids access to the NULL region — otherwise the corrupted "call" looks like perfectly legal code executing.

---

*Verification of hex decodes against the task data: HFSR 0x40000000 → bit 30 (FORCED, configurable fault escalated to HardFault) only, with bits 1 (VECTTBL) and 31 (DEBUGEVT) clear; CFSR 0x00008200 → bit 9 (PRECISERR) + bit 15 (BFARVALID) only; BFAR 0x00000008 = offset of `cb` with R0 = 0; LR 0x08001B21 → Thumb bit set, real address 0x08001B20; xPSR 0x21000000 → bits 29 (C) and 24 (T), IPSR = 0 (thread mode).*