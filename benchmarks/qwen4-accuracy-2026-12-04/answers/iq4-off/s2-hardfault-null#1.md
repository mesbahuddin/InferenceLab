# Cortex-M4 HardFault Analysis

## 1. Decoding HFSR and CFSR

### HFSR = 0x40000000

```
Bit 31  VECTTBL  = 1  → Fault occurred during vector table fetch (exception entry/exit)
```

VECTTBL is set as a **side effect**: the HardFault handler was entered via exception entry (stacked PC/LR/xPSR confirm this). It does **not** mean the vector table fetch itself faulted — it's just a flag that the fault escalated through the exception mechanism.

### CFSR = 0x00008200

```
0x00008200 = 0000 0000 0000 0000 1000 0000 1000 0000 0000

Bit 15  BFARVALID      = 1  → BFAR holds the valid faulting address
Bit  9  IMPISERR       = 1  → Imprecise data bus error (asynchronous)
Bit  8  PRECISERR      = 0  → (not set)

UsageFault registers (bits 16–31): all zero — no usage fault occurred.
```

**IMPISERR** means the bus error was detected *after* the instruction retired — the write/read already completed (or was posted to the bus) before the slave returned an error. The address in BFAR is the one that caused the error.

### BFAR = 0x00000008

This is the faulting address — exactly matching `[r0, #8]` where `r0 = 0x00000000`.

---

## 2. Root Cause and Finding the Caller

### Root Cause: NULL pointer dereference

```c
typedef struct {
    uint32_t id;        // offset 0x00
    uint32_t flags;     // offset 0x04
    void (*cb)(uint32_t); // offset 0x08
} sensor_t;

void sensor_poll(sensor_t *s) {
    s->cb(s->id);   // s == NULL → ldr r3, [r0, #8] → load from 0x00000008
}
```

`s` was passed as `NULL`. The instruction `ldr r3, [r0, #8]` tries to read the callback pointer from address **0x00000008**, which is unmapped → bus fault → HardFault.

### Finding the caller

The **stacked LR** gives the return address into the caller:

```
Stacked LR = 0x08001B21
```

This is a **return address** (bit 0 = 1, indicating Thumb state). The actual caller instruction is at:

```
0x08001B20  (LR & ~1)
```

Disassemble at `0x08001B20` to find the call site that passed `NULL` as the `sensor_t *` argument.

---

## 3. Why HardFault Instead of BusFault?

The Cortex-M has a configurable fault escalation path controlled by the **SCB SHCSR** register (System Handler Control and State Register):

```
SCB_SHCSR bits:
  Bit 16: MEMFAULTENA  (MemManage fault enable)
  Bit 17: BUSFAULTENA  (BusFault enable)
  Bit 18: USGFAULTENA  (UsageFault enable)
```

**If `BUSFAULTENA = 0`** (the default after reset), BusFaults are **unconditionally escalated to HardFault**. This is almost certainly what happened here — the firmware never enabled the BusFault handler, so:

```
Bus fault (IMPISERR) → escalated → HardFault (HFSR.FORCED would also be set,
                                     but here VECTTBL is the visible bit)
```

> **Note:** HFSR should also have **bit 30 (FORCED)** set when a fault escalates to HardFault. The given value `0x40000000` only shows VECTTBL. In practice, a real capture would show `0xC0000000` (VECTTBL | FORCED). If only VECTTBL is set, the fault may have occurred during exception entry itself — but the CFSR/BFAR clearly point to the `ldr` instruction as the source.

**To get a BusFault instead**, you would set `BUSFAULTENA = 1` in `SCB_SHCSR` and provide a `BusFault_Handler`.

---

## 4. On STM32F4 with Flash Aliased at 0x00000000

On STM32F4, the internal flash is **aliased** (mirrored) at address `0x00000000`. So address `0x00000008` is not unmapped — it maps to flash content at offset 8.

### What actually happens?

Recall the ARM Cortex-M boot memory map at `0x00000000`:

```
0x00000000: Initial MSP (Main Stack Pointer)
0x00000004: Initial PC (Reset vector)
0x00000008: NMI handler address
0x0000000C: HardFault handler address
...
```

With flash aliased at `0x00000000`, address `0x00000008` contains the **NMI vector** — a valid flash-resident 32-bit value (the NMI handler address, e.g., `0x08000xxx`).

So `ldr r3, [r0, #8]` with `r0 = 0` would **succeed** — no bus fault. `r3` would be loaded with the NMI handler address (something like `0x08000123`).

Then execution continues:

```c
s->cb(s->id);
// s->id   = *(uint32_t *)(0x00000000) = initial MSP value (e.g., 0x20020000)
// s->cb   = *(void (**)(uint32_t))(0x00000008) = NMI handler address
```

The CPU would **jump to the NMI handler** with `r0` set to the stack pointer value (garbage argument). This causes:

- **Corrupted execution** — the NMI handler runs with nonsensical register state
- Likely a **second fault** (UsageFault from an invalid instruction, or another bus fault)
- Or silent data corruption if the NMI handler happens to survive

### Summary

| Platform | Address 0x00000008 | Result |
|---|---|---|
| Generic M4 (no alias) | Unmapped | **BusFault → HardFault** (deterministic crash) |
| STM32F4 (flash aliased) | Flash content (NMI vector) | **Silent corruption** → jump to NMI handler with garbage state |

This is why NULL pointer dereferences on STM32 are *especially dangerous* — they don't always crash cleanly. The aliased flash turns a deterministic fault into unpredictable behavior, making the bug much harder to diagnose.