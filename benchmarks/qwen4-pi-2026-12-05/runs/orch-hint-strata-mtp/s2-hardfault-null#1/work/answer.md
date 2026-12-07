# Cortex-M4 HardFault Analysis

**Given state:** `HFSR = 0x40000000`, `CFSR = 0x00008200`, `BFAR = 0x00000008`,
stacked `R0 = 0x00000000`, `PC = 0x08001A3C`, `LR = 0x08001B21`, `xPSR = 0x21000000`,
faulting instruction `ldr r3, [r0, #8]` with source `void sensor_poll(sensor_t *s) { s->cb(s->id); }`.

---

## 1. Decoding HFSR and CFSR

### HFSR = 0x40000000 (bit 30 set, everything else clear)

`0x40000000` = **bit 30**. Per the ARMv7-M Architecture Reference Manual, HFSR (SCB offset 0x28) has only **three defined status bits**: bit 31 **DEBUGEVT**, bit 30 **FORCED**, and bit 1 **VECTTBL**; all other bits are reserved/UNKNOWN (RES0 on read).

| Bit | Name | Meaning |
|-----|------|---------|
| **30** | **FORCED** | **SET.** A configurable fault (BusFault, MemManage, or UsageFault) was *forced* into a HardFault because the fault was disabled or otherwise escalated. This is the single set bit. |

Explicitly **NOT set**:
- **Bit 31 DEBUGEVT** — set when a debug event (e.g. BKPT with halting debug disabled) escalates to HardFault. Clear.
- **Bit 1 VECTTBL** — vector-table hard fault from a bus error during an instruction prefetch for vector-table read on exception entry. Clear, so this is not a vector-fetch problem.
- Note: DIVBYZERO, UNALIGNED, NOCP, INVPC, INVSTATE, UNDEFINSTR, etc. are **not HFSR bits** — they live in the UFSR portion of CFSR (bits 25:16). The rest of HFSR is reserved and reads as zero.

The only HFSR event is FORCED — i.e., this HardFault is an *escalation* of another fault, not a primary HardFault cause.

### CFSR = 0x00008200 = 0b1000_0010_0000_0000

CFSR is split into three 8-bit status regions: MMFSR (bits 7:0), BFSR (bits 15:8), UFSR (bits 31:16).

| Bit | Name | Meaning |
|-----|------|---------|
| **15** | **BFARVALID** (BFSR) | **SET.** The contents of `BFAR` are valid and hold the address of the faulting access. Here `BFAR = 0x00000008`. |
| **9** | **PRECISERR** (BFSR) | **SET.** A **precise** bus error occurred: the fault is reported synchronously with the faulting instruction, so the stacked PC points at exactly that instruction and BFAR holds the exact faulting address. |

Explicitly **NOT set** (BFSR = CFSR bits 15:8 layout: bit 8 IBUSERR, 9 PRECISERR, 10 IMPRECISERR, 11 UNSTKERR, 12 STKERR, 13 LSPERR, 14 reserved, 15 BFARVALID):
- **Bit 8 IBUSERR** (instruction bus error) — clear.
- **Bit 10 IMPRECISERR** — clear, confirming this is *not* an imprecise (buffered/deferred) bus error; BFAR can be trusted to point at the exact faulting operand.
- **Bit 11 UNSTKERR** (unstacking error on exception return), **bit 12 STKERR** (stacking error on exception entry), **bit 13 LSPERR** (floating-point lazy-state preservation error) — all clear; bit 14 is reserved (RES0).
- **MMFSR (bits 7:0)**: all clear — no **IACCVIOL** (bit 0), **DACCVIOL** (bit 1), **MUNSTKERR** (bit 3), **MSTKERR** (bit 4), **MLSPERR** (bit 5), or **MMARVALID** (bit 7).
- **UFSR (bits 31:16)**: all clear — no **UNDEFINSTR** (bit 16), **INVSTATE** (bit 17), **INVPC** (bit 18), **NOCP** (bit 19), **UNALIGNED** (bit 24), or **DIVBYZERO** (bit 25). So this was never an undefined-instruction or alignment fault.

**Summary:** a *precise bus error* on data access to address `0x00000008`, with BFAR valid, escalated to HardFault (HFSR.FORCED, bit 30).

---

## 2. Root cause, finding the caller, and fix

### Root cause

`s` (passed in **R0**) is **NULL**. In `sensor_poll`:

```c
typedef struct {
    uint32_t id;             /* offset 0 */
    uint32_t flags;          /* offset 4 */
    void (*cb)(uint32_t);    /* offset 8 */
} sensor_t;

void sensor_poll(sensor_t *s) { s->cb(s->id); }
```

The compiler emits (at PC `0x08001A3C`):

```
ldr r3, [r0, #8]    ; load s->cb  (member at byte offset 8)
```

With `R0 = 0x00000000`, the effective address is `0 + 8 = 0x00000008` — exactly the value in **BFAR**. The CPU attempted to read from unmapped address `0x00000008` (the task states nothing is mapped in 0x00000000–0x00FFFFFF), producing a precise bus error at precisely this instruction. The `#8` in the disassembly is not a mystery constant — it is the byte offset of the `cb` member within `sensor_t` (4-byte `id` at offset 0, 4-byte `flags` at offset 4, pointer `cb` at offset 8).

### Finding the caller from the stacked registers

When the fault was taken, the processor automatically stacked `{R0–R3, R12, LR, PC, xPSR}` onto the current stack. Note that `sensor_poll` is **not** a leaf function — it goes on to call `s->cb` (a `blx r3`) — but the stacked **LR** is still the return address of the call into `sensor_poll`, because the faulting `ldr` executes **before** the `blx` executes, so LR has not yet been overwritten with the return address into the callback caller. (Even if the prologue contained `push {lr}`, that copies LR onto the stack; it doesn't change the contents of the LR register.) Therefore the **caller** is identified from the stacked LR:

- Stacked `LR = 0x08001B21`. Thumb state is encoded in the LSB of branch/return addresses (the `T` bit in xPSR is set: `xPSR = 0x21000000`, bit 24 T = 1), so **clear bit 0**: the caller's return address is `0x08001B20` (in flash).
- LR points to the instruction *after* the call. Given the return address `0x08001B20`, the call site is the **32-bit `BL` ending at `0x08001B20`**, i.e. located at **`0x08001B1C`** (a 32-bit `BL` occupies two halfwords: `0x08001B1C`–`0x08001B1F`). Alternatively, if the call went through a function pointer, it could be a 16-bit `BLX Rm` at `0x08001B1E`. Disassembling flash around `0x08001B1C`–`0x08001B1E` will show the branch to `sensor_poll`'s entry; that instruction's location identifies the caller function, and you can inspect around it in the ELF (e.g. `addr2line`, or disassembly with symbols) to see which struct pointer it passed — evidently NULL (perhaps an unregistered sensor or a failed init path that returned NULL without checking).

In practice with symbols: map `LR & ~1 = 0x08001B20` with the linker map / `arm-none-eabi-addr2line -e firmware.elf 0x08001B20` to get the caller's source line.

### Fix

Validate the pointer (defensive), and/or fix the caller that passed NULL:

```c
void sensor_poll(sensor_t *s)
{
    if (s == NULL || s->cb == NULL) {
        return;   /* or report an error */
    }
    s->cb(s->id);
}
```

And at the call site identified via LR, ensure the sensor pointer is checked after allocation/lookup before being passed:

```c
sensor_t *s = sensor_lookup(id);
if (s != NULL) {
    sensor_poll(s);
} else {
    /* handle missing sensor */
}
```

(Enabling BusFault with a diagnostic handler, e.g. `SCB->SHCSR |= SCB_SHCSR_BUSFAULTENA_Msk;`, would have delivered a precise BusFault with BFAR pointing directly at the bad access — see Part 3.)

---

## 3. Why HardFault instead of BusFault

The CFSR shows a genuine, precise **BusFault** (`PRECISERR` + `BFARVALID`). Whether the core takes `BusFault_Handler` or escalates depends on the **System Control Block**:

- **`SCB->SHCSR` (System Handler Control and State Register)** contains the enable bits:
  - bit 16 **MEMFAULTENA** (MemManage fault enable)
  - **bit 17 BUSFAULTENA (BusFault fault enable)**
  - bit 18 USGFAULTENA (UsageFault enable)

  A configurable fault is only delivered as its own exception if its enable bit is set **and** the corresponding handler has non-zero priority/handling path. Here, **`BUSFAULTENA` (bit 17 of `SCB->SHCSR`) was clear (0)** — BusFault was not enabled — so the precise bus error could not be taken as a BusFault exception.

- Per the Cortex-M4 (ARMv7-M) escalation rules, a configurable fault that is disabled — or that occurs at an insufficient priority — is escalated to **HardFault**, and this escalation sets **`HFSR.FORCED` (bit 30)** — which is exactly the only bit set in the captured `HFSR = 0x40000000`. (If BusFault had been enabled and taken normally, `CFSR` would look the same but `BusFault` would have been taken, `HFSR` would be 0, and `BFAR = 0x00000008` would still be valid.)

- **The other escalation condition:** an *enabled* BusFault is also escalated to HardFault if it occurs while the **current execution priority is >= BusFault's own priority** — e.g. while already executing inside a handler at equal or higher (numerically lower or equal) priority than BusFault, or with **FAULTMASK set** (which masks all configurable exceptions and raises execution priority to level -1). In this case the stacked `xPSR = 0x21000000` has **IPSR = 0** (Thread mode, no exception active), which rules out the in-handler/priority case here.

So: the fault was escalated because **BusFault was disabled in `SCB->SHCSR` (BUSFAULTENA = 0, the typical reset default)**, and the core's default behavior for a disabled configurable fault is to force it into HardFault, recording `HFSR[30] = FORCED`.

---

## 4. STM32F4 with flash aliased at 0x00000000

On STM32F4 devices, address `0x00000000` is boot-configurable and can be aliased to the **flash memory aperture** (e.g. boot from main Flash memory: 0x00000000 aliases 0x08000000). So `0x00000008` **would be mapped** — it reads the same byte as `0x08000008`.

**Would the load fault? No.** `ldr r3, [r0, #8]` with `R0 = 0` would read the 32-bit word at physical address `0x00000008` (= `0x08000008`), which is a valid flash location. No bus error, no fault.

**What is at that address?** At 0x08000000 sits the **Cortex-M vector table** produced by the linker/startup file:

| Address | Vector |
|---------|--------|
| 0x08000000 (word 0) | Initial Main Stack Pointer (MSP) value |
| 0x08000004 (word 1) | **Reset** handler address |
| **0x08000008 (word 2)** | **NMI** handler address |
| 0x0800000C (word 3) | HardFault handler address |
| ... | ... |

Offset `#8` = **the third word = the NMI vector entry**. So `r3` would be loaded with the **address of `NMI_Handler`** as stored in the vector table — a valid flash address with the Thumb bit set (odd, e.g. `0x08000xxx | 1`), because exception vector entries encode Thumb state.

**What happens next:** `sensor_poll` continues as if the load succeeded. It would then branch to the loaded function pointer (`blx r3`, using `s->id`, read from offset 0, i.e. the initial-SP word, as the argument — also garbage). Execution transfers control to **`NMI_Handler`** (or whatever the vector table entry points to — typically the weak default `NMI_Handler`, which in ST/CMSIS startup code is an infinite loop `b .`). So instead of a diagnosable HardFault, the system would **silently hang** (jump to the default NMI trap loop) or, if the application overrode `NMI_Handler`, execute application code in a completely wrong context with a bogus argument.

This is the classic danger: aliasing at 0x00000000 converts a NULL-pointer dereference from an immediate, precise fault into **silent corruption/misbehavior** — no exception fires, and the bug becomes far harder to debug (the CPU appears to "run" but branches into the vector table's NMI handler with the argument (`s->id`, read from `0x00000000`) holding the initial-stack-pointer value rather than any real sensor ID). Enabling MPU regions to forbid execution from 0x00000000, or defensive NULL checks, are the mitigations.