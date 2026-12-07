# Cortex-M4 HardFault Analysis

## 1. Bit decode

**HFSR = 0x40000000**

Only bit 30 is set: **FORCED**. This means a *configurable fault* — here a BusFault — was escalated into a HardFault, rather than the HardFault arising directly (e.g. from a vector table read error during exception entry, or a fault occurring while already in the HardFault handler). The other status bits are clear: **VECTTBL** (bit 1, vector table read fault during exception processing) is 0, and **DEBUGEVT** (bit 31) is 0.

**CFSR = 0x00008200**

Splitting CFSR into its three status-byte fields:

- **MMFSR** (bits 0–7) = 0x00 — no MemManage fault.
- **UFSR** (bits 16–31) = 0x0000 — no UsageFault (no undefined instruction, no invalid state, etc.).
- **BFSR** (bits 8–15) = 0x82 — two BusFault status bits set:
  - **Bit 9 = BFSR bit 1: PRECISERR** — a *precise* data bus error. The stacked PC therefore points exactly at the faulting instruction, i.e. `ldr r3, [r0, #8]` at `PC = 0x08001A3C`.
  - **Bit 15 = BFSR bit 7: BFARVALID** — the BFAR register holds the valid faulting address, which is `0x00000008`.

**xPSR = 0x21000000**

- Bit 24, the **T bit**, is set — the core is executing Thumb code (as it always is on Cortex-M).
- The **C flag** is set.
- **IPSR = 0** — the exception number field is zero, so the fault occurred in **Thread mode**, not inside any exception handler. This matters for question 3: the fault was *not* taken at a priority where BusFault could not preempt, so escalation is explained by the disabled BusFault handler, not by nesting.

## 2. Root cause and finding the caller

**Root cause.** `sensor_poll` was called with `s == NULL` (`R0 = 0x00000000`). The layout of `sensor_t` is:

- `id` at offset 0
- `flags` at offset 4
- `cb` at offset 8

The faulting instruction `ldr r3, [r0, #8]` therefore tries to load `s->cb` from address `0x00000008` — i.e. `NULL + offsetof(sensor_t, cb)`. On this part nothing is mapped at `0x00000000`, so the access produces a precise data bus error: PRECISERR set, BFAR = `0x00000008`, and the stacked PC (`0x08001A3C`) is the faulting `ldr` itself.

**Finding the caller.** `sensor_poll` is a leaf function (and here effectively tail-calling): it faults *before* executing any `push` or `bl`. Consequently the stacked **LR** (`0x08001B21`) is still the genuine return address into the caller — it has not been overwritten with an EXC_RETURN value, and no stack frame was set up inside `sensor_poll`.

To recover the call site:

1. Clear the Thumb bit from the stacked LR: `0x08001B21 & ~1 = 0x08001B20`. That is the return address, the instruction *after* the call.
2. The `BL`/`BLX` instruction sits just before it — for a 32-bit BL, at `0x08001B1C` (4 bytes back).
3. Resolve the address to symbol/source with:

   ```
   arm-none-eabi-addr2line -f -e firmware.elf 0x08001B1C
   ```

   (or `0x08001B20` to get the caller's function directly), or cross-check with `objdump -d` / the linker `.map` file.
4. Then inspect that caller to find out *why* it passed NULL — e.g. an uninitialized pointer, a lookup function (`sensor_get_by_id` etc.) that returned NULL and was used without checking, or a failed allocation.

If the situation were messier — LR containing an EXC_RETURN value, or the function having pushed registers / opened a frame — you would instead unwind from the stacked SP, walking saved LR/PC chains (or using a debugger backtrace built on the exception frame) to find the origin.

To make this reproducible in firmware, a HardFault handler can capture the exception frame and the fault status registers:

```c
// Selects the correct stack pointer based on EXC_RETURN (LR at exception entry)
__attribute__((naked)) void HardFault_Handler(void) {
    __asm volatile(
        "tst   lr, #4        \n" // bit 2 of EXC_RETURN: 0 = MSP, 1 = PSP
        "ite   eq            \n"
        "mrseq r0, msp       \n"
        "mrsne r0, psp       \n"
        "b     hard_fault_c  \n"
    );
}

void hard_fault_c(uint32_t *frame) {
    volatile uint32_t cfsr = *(volatile uint32_t *)0xE000ED28; // CFSR
    volatile uint32_t hfsr = *(volatile uint32_t *)0xE000ED2C; // HFSR
    volatile uint32_t bfar = *(volatile uint32_t *)0xE000ED38; // BFAR
    // frame[6] = stacked PC, frame[5] = stacked LR, frame[0] = R0, ...
    (void)cfsr; (void)hfsr; (void)bfar; (void)frame;
    for (;;) { }
}
```

## 3. Why HardFault and not BusFault

The BusFault exception is **disabled by default after reset**: bit 17 (`BUSFAULTENA`) of `SCB->SHCSR` (address `0xE000ED24`) is 0. When a configurable fault (MemManage, BusFault, UsageFault) occurs while its handler is disabled, the core *escalates* it to HardFault and sets `HFSR.FORCED` — exactly the `HFSR = 0x40000000` we see. (Escalation can also occur if the fault happens at a priority where BusFault cannot preempt — e.g. inside a handler running at equal/higher priority, or with FAULTMASK set — but `IPSR = 0` proves we were in Thread mode, so the disabled handler is the explanation here.)

To get a dedicated BusFault exception instead, enable the configurable fault handlers at startup:

```c
SCB->SHCSR |= SCB_SHCSR_BUSFAULTENA_Msk;   // bit 17: BusFault
SCB->SHCSR |= SCB_SHCSR_MEMFAULTENA_Msk;   // bit 16: MemManage
SCB->SHCSR |= SCB_SHCSR_USGFAULTENA_Msk;   // bit 18: UsageFault
```

With `BUSFAULTENA` set, the same NULL dereference would raise a plain BusFault, giving a precise, handler-level diagnosis (with BFAR) instead of a generic HardFault.

## 4. STM32F4 with flash aliased at 0x00000000

**No, the same bug would NOT fault on an STM32F4.** On that part, address `0x00000000` aliases boot memory — flash by default (BOOT0 = 0) — and the flash contents start with the vector table.

Walking through what happens with `s == NULL`:

- `s->cb` is loaded from `0x00000008` — that is **vector table entry 2**, which contains the address of `NMI_Handler` (with the Thumb bit set).
- `s->id` is read from `0x00000000` — vector table entry 0, i.e. the **initial MSP value** (e.g. `0x20020000`).

So `s->cb(s->id)` **silently calls `NMI_Handler(0x20020000)` from Thread mode as if it were an ordinary function**, with no fault recorded anywhere. The typical generated `NMI_Handler` / `Default_Handler` is an infinite loop (`b .`), so the system simply **hangs** — no registers, no BFAR, no CFSR bits to point you at the bug. If the NMI handler happened to do real work and return, execution would continue with corrupted behavior. (A NULL *write* would likewise either be ignored or fail silently on flash, again without a clean fault, depending on configuration.)

This silent hang is far harder to debug than the clean, precise BusFault with a valid BFAR observed on the original part — a classic case of aliasing memory masking a latent NULL-pointer bug.

**Mitigation:** configure an MPU region covering `0x00000000` (e.g. the first 256 bytes or more) as **no-access**, so NULL dereferences fault on STM32F4 too and the bug surfaces consistently across parts. Alternatively, remap the alias away, but the MPU no-access region is the standard defensive approach.

## Fix

```c
void sensor_poll(sensor_t *s) {
    if (s == NULL || s->cb == NULL) { /* log / assert */ return; }
    s->cb(s->id);
}
```

In addition:

- Fix the caller identified in section 2 so it never passes NULL to `sensor_poll` (check lookup/allocation return values).
- Enable the configurable fault handlers at startup so NULL dereferences produce precise, dedicated exceptions:

```c
SCB->SHCSR |= SCB_SHCSR_BUSFAULTENA_Msk | SCB_SHCSR_MEMFAULTENA_Msk | SCB_SHCSR_USGFAULTENA_Msk;
```