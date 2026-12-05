# Cortex-M4 HardFault Analysis

## 1. Decoding HFSR and CFSR

### HFSR = 0x40000000

| Bit | Field | Value | Meaning |
|-----|-------|-------|---------|
| 30 | **FORCED** | **1** | The HardFault was **escalated** from a prior configurable fault (BusFault, MemManage, or UsageFault) — it was not generated directly by the core as a HardFault |

All other HFSR bits are clear. No VECTTBL (vector table fault) or DEBUGEVT.

### CFSR = 0x00008200

**UFSR (bits 0–15) = 0x8200:**

| Bit | Field | Value | Meaning |
|-----|-------|-------|---------|
| 15 | **UNALIGNED** | **1** | An unaligned memory access was attempted |
| 9 | **INVSTATE** | **1** | An attempt was made to load EXC\_RETURN with an invalid (non-zero bit 0) value, or a BX/BLX branched to an address with bit 0 = 0 |

**BFSR (bits 16–23) = 0x00:** No bus faults recorded.
**MMFSR (bits 8–15) = 0x00:** No memory management faults recorded.

---

## 2. Root Cause and Finding the Caller

### Root Cause: NULL pointer dereference with cascading failure

The `sensor_t` pointer `s` was **NULL (0x00000000)**:

```
s = 0x00000000
s->cb is at offset 8  →  address 0x00000008
```

The instruction `ldr r3, [r0, #8]` with `R0 = 0x00000000` attempts to read the function pointer from address **0x00000008**, which is unmapped. This triggers a **precise BusFault** (BFAR = 0x00000008 confirms this).

But there's a **second fault** — INVSTATE. Here's the cascade:

1. The `ldr r3, [r0, #8]` faults with a BusFault → escalates to HardFault (FORCED=1)
2. The HardFault handler begins exception entry, which pushes the stacked frame
3. During stack unwinding or exception return preparation, the processor encounters an invalid EXC\_RETURN value — likely the stacked LR or a subsequent `bx`/`blx` to an address with bit\[0\]=0 (a non-Thumb address), **or** the stacked LR itself was corrupted

The INVSTATE flag being set alongside FORCED suggests the initial BusFault escalated, and during the fault-handling path (or in the instruction sequence that led here), an invalid state transition also occurred.

### Finding the Caller

The **stacked LR = 0x08001B21**:

- Strip bit\[0\] (Thumb indicator): return address is **0x08001B20**
- This is in flash (0x08000000 region), so it's a valid code address
- Disassemble at **0x08001B20** to find the call site that passed NULL as the `sensor_t *` argument

The stacked **xPSR = 0x21000000** tells us:
- IPSR = 0 → Thread mode (not in a handler)
- EPSR bit 24 (T-bit) = 1 → Thumb state (consistent with Cortex-M4)
- APSR flags: N=0, Z=0, C=0, V=0

To find the caller definitively:
```
# Disassemble around the return address
arm-none-eabi-objdump -d firmware.elf | grep -A5 -B5 "08001b20"
```

Or in a debugger, look at the call stack frame — the saved registers on the stack (if FPU/lazy stacking wasn't used, the full context is at the stacked frame) will show what R0 was set up with before the call.

---

## 3. Why HardFault Instead of BusFault?

Two possible explanations (either or both):

**Most likely: BusFault is not enabled.** By default, the BusFault is routed to HardFault. For a BusFault to be taken independently, you must set:

```c
SCB->SHCSR |= SCB_SHCSR_BUSFAULTENA_Msk;  // bit 16
```

If this bit is **clear** (the default after reset), any bus error escalates to HardFault. The **FORCED=1** bit in HFSR confirms exactly this — a configurable fault was escalated because its handler wasn't enabled.

**Secondary possibility:** Even if BusFault were enabled, the INVSTATE flag suggests a UsageFault condition also occurred. If UsageFault is also not enabled (SHCSR bit 16 for BUSFAULTENA, bits 18–16 for USGFAULTENA), those escalate too.

The fix for proper fault isolation:
```c
SCB->SHCSR |= SCB_SHCSR_MEMFAULTENA    // bit 17
            | SCB_SHCSR_BUSFAULTENA    // bit 16
            | SCB_SHCSR_USGFAULTENA;   // bit 18
```

---

## 4. Behavior on STM32F4 with Flash Aliased at 0x00000000

This is the critical question. On STM32F4, the flash memory is **aliased** at 0x00000000, meaning addresses 0x00000000–0x08000000 map to flash content.

### Would the same bug fault? **No — it would silently execute garbage.**

With `s = NULL`:

```c
// s->id  → read from 0x00000000 → first word of flash (typically the initial SP value, e.g., 0x20001000)
// s->cb  → read from 0x00000008 → second word of flash (typically the reset vector, e.g., 0x08000xxx)
```

The function call `s->cb(s->id)` would:

1. **Read R3 = flash\[0x08\]** — this is the **reset vector** (initial PC value), which is a valid flash address with bit\[0\]=1 (Thumb)
2. **Branch to that address** — this would jump to the **reset handler** (`Reset_Handler`)
3. Pass `s->id` (= flash\[0x00\] = initial stack pointer value) as the argument

**Result:** Instead of a fault, you get **silent corruption** — the program jumps to the reset handler with garbage arguments. The reset handler would re-initialize the system (clocks, stack pointer, data sections), effectively performing an **unintended software reset** with no indication that a NULL pointer dereference occurred.

### Why this is worse

| Scenario | Behavior |
|----------|----------|
| **No aliasing** (given problem) | Immediate HardFault → debuggable, BFAR pinpoints the bad address |
| **Aliased at 0x00000000** | Silent jump to reset vector → system resets or enters undefined state → extremely difficult to debug |

This is a classic reason why some embedded systems deliberately **disable the flash alias** (via option bytes like STM32's `nBOOT1`/`BOOT_ADD0` configuration) — to turn silent NULL-pointer bugs into immediate, catchable faults.

### The defensive fix

```c
void sensor_poll(sensor_t *s) {
    if (s == NULL) return;       // or assert, or log
    if (s->cb == NULL) return;   // guard against uninitialized callback
    s->cb(s->id);
}
```

Plus enabling all configurable faults so that even in aliased configurations, you can catch problems through other means (MPU regions marking 0x00000000 as no-access, for example).