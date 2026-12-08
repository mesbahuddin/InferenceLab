# Cortex-M4 HardFault Analysis

## 1. Decoding the fault status registers

### HFSR = 0x40000000

| Bit | Field | Meaning |
|-----|-------|---------|
| 30 | **FORCED** | A configurable fault (BusFault/UsageFault/MemManage) occurred and was **escalated** to HardFault because that fault's exception was not enabled (handler disabled in `SHCSR`). If VECTTBL (bit 1) were set instead, the fault would have been caused by exception stacking/stacking overflow during vector table fetch. |

That is the only set bit: `FORCED = 1`, `VECTTBL = 0`.

### CFSR = 0x00008200

0x00008200 = bits **15** and **9**, both inside the BusFault Status Register (BFSR, bits 15:8):

| Bit | Field | Meaning |
|-----|-------|---------|
| 15 | **BFARVALID** | The contents of `BFAR` are a valid fault address. |
| 9 | **PRECISERR** | A **precise** data bus error — the faulting address is known exactly (stored in BFAR), not an imprecise/outstanding-buffer error. |

Nothing is set in MMFSR (bits 7:0) or UFSR (bits 31:16).

## 2. Root cause, and finding the caller

**Root cause: `sensor_poll()` was called with a NULL pointer.**

The disassembly at PC confirms it directly:

```asm
PC:  0x08001A3C   ldr r3, [r0, #8]   ; r3 = s->cb
```

with stacked `R0 = 0x00000000`. In `sensor_t`:

```c
typedef struct {
    uint32_t id;          // offset 0
    uint32_t flags;       // offset 4
    void (*cb)(uint32_t); // offset 8
} sensor_t;

void sensor_poll(sensor_t *s) { s->cb(s->id); }
```

`[r0, #8]` is the load of `s->cb` at address `0x00000000 + 8 = 0x00000008`, which exactly matches `BFAR = 0x00000008`. This is a NULL-pointer dereference — the caller passed `s = NULL` (e.g. a failed lookup, an uninitialized sensor handle, or a sensor that was never registered).

**Finding the caller:**

1. **Use the stacked LR.** Because the fault occurred inside `sensor_poll` at the very first loads (before any `BL` clobbered LR), the stacked `LR = 0x08001B21` is the return address into the *caller*. It has bit0 set (Thumb state), so the actual instruction address is **0x08001B20**.
2. **Disassemble around 0x08001B20** (e.g. `objdump -d` on the ELF, or look at the flash image at `0x08000000 + 0x1B20`). The instruction just before it will be the `BL sensor_poll` that made the call; the preceding code will show where the NULL pointer argument came from.
3. **Walk up the stack if needed:** each exception frames pushes `{R0–R3, R12, LR, PC, xPSR}`. The stacked PC/LR pair lets you unwind frame by frame through successive callers until you find the origin of the NULL. If frames are linked (EXC_RETURN chaining), the active stack pointers on the stack let you cross exception boundaries.
4. Optionally confirm with the ELF symbol table: `addr2line -e firmware.elf 0x08001A3C 0x08001B20` gives exact source lines.

## 3. Why HardFault instead of BusFault?

The original fault *was* a BusFault (BFSR: PRECISERR + BFARVALID). It became a HardFault because the **BusFault exception was not enabled**: bit 16 (`BUSFAULTENA`) of `SCB->SHCSR` is clear. Per the ARMv7-M architecture, when a configurable fault's exception is disabled, the fault is escalated to HardFault, and HFSR.FORCED (bit 30) is set to record exactly that. In other words: someone never called `SCB->SHCSR |= SCB_SHCSR_BUSFAULTENA_Msk` (and similarly for UsageFault/MemManage), which is common in startup code that leaves the defaults — all configurable faults are disabled by reset, so everything lands in HardFault.

(Had BusFault been enabled with `BFGARD`/priority handling, we would have taken the BusFault handler instead, and the precise BFAR could have been used to log the offending address.)

## 4. Same bug on an STM32F4 (flash aliased at 0x00000000)?

**No — it would not fault.** On STM32F4 devices the internal flash (e.g. 1 MB or 2 MB at `0x08000000`) is aliased to address `0x00000000` (bootstrap mapping, active when BOOT0 is low). Address `0x00000008` is therefore a valid read — it maps to flash offset 8, which is inside the vector table (the initial stack-top value's neighbor — actually offset 8 is the vector table's Reset... precisely, offset 8 holds the `Reset_Handler` vector; offsets 0–3 are the initial MSP, 4–7 the reset vector, **8–11 the NMI vector**).

So what actually happens:

```c
// s == NULL, but [0x00000008] reads the flash word at offset 8,
// which on STM32F4 is the vector-table entry, e.g. 0x08000xxx (NMI handler address)
r3 = *(uint32_t *)0x00000008;   // succeeds! r3 = some flash address, e.g. an IRQ vector
blx r3;                         // branch to whatever garbage is there
```

- The `ldr` succeeds — **no bus fault, no fault at all at the load**. The bug becomes *silent* at that point.
- The subsequent indirect call `s->cb(s->id)` jumps to the word found at flash offset 8 (an interrupt-vector value such as the NMI handler address, or arbitrary code/data on devices where that region isn't a vector table). Execution then runs from a wrong address: it may do random damage (corrupting RAM/peripherals), or eventually die with a UsageFault (INVSTATE/INVPC/UNALIGNED) or HardFault — with a *misleading* fault signature far from the real bug.
- If the alias only covers part of the flash range, or the NULL+offset fell outside the aliased window (e.g. a larger struct offset beyond the flash size), it would still bus-fault — but offset 8 is always inside the alias on real STM32F4 parts.

This is why the alias masks NULL-pointer bugs: they stop faulting immediately and turn into nondeterministic control-flow corruption. The fix is either to validate the pointer (`if (s && s->cb) s->cb(s->id);`) and/or disable the low alias / catch NULL early; enabling UsageFault + BusFault handlers and a debug build with e.g. MPU protection of address 0 would also surface it.
