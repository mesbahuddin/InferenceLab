# Cortex-M4 HardFault Analysis

## 1. Decoding HFSR and CFSR

### HFSR = `0x40000000`

| Bit | Name | Meaning |
|-----|------|---------|
| **Bit 30** | **FORCED** | A fault was forced upward into a HardFault because the corresponding configurable fault (BusFault) was either disabled or itself escalated. This is the key bit — it tells us this wasn't a *direct* HardFault request but an escalation. |

### CFSR = `0x00008200`

The CFSR splits into two 16-bit regions. `0x00008200` breaks down as:

**UFSR (bits 0–15) = `0x8200`:**

| Bit | Name | Meaning |
|-----|------|---------|
| **Bit 15** | **BFARVALID** | The BFAR register holds a valid faulting address. |
| **Bit 9** | **PRECISERR** | A precise bus error occurred — the PC on the stack points to the *exact* instruction that caused the fault (not an imprecise/deferred write-buffer error). |

**HFSR bits in CFSR region = `0x00`:** No additional usage-fault flags set.

**MMFAR / other fields = 0:** Not relevant here.

### BFAR = `0x00000008`
The faulting address is `0x00000008`. Combined with PRECISERR + BFARVALID, this is the exact address that triggered the bus error.

---

## 2. Root Cause and Finding the Caller

### Root Cause: NULL pointer dereference of `sensor_t *s`

The disassembled instruction at PC is:

```asm
ldr r3, [r0, #8]    ; load from address (R0 + 8)
```

With **R0 = `0x00000000`**, this attempts to read address `0x00000008` — which matches BFAR exactly.

Mapping back to the C source:

```c
void sensor_poll(sensor_t *s) { s->cb(s->id); }
```

The struct layout is:

| Offset | Field | Size |
|--------|-------|------|
| `+0` | `uint32_t id` | 4 bytes |
| `+4` | `uint32_t flags` | 4 bytes |
| `+8` | `void (*cb)(uint32_t)` | 4 bytes |

The compiler loaded `s->cb` from `[r0, #8]`. Since `s == NULL`, this is a **NULL pointer dereference** — someone called `sensor_poll(NULL)`.

### Finding the caller

The stacked **LR = `0x08001B21`**. On Cortex-M, LR in an exception frame holds the return address (with bit 0 set for Thumb state). To find the actual call site:

```
Actual return address = 0x08001B21 & ~1 = 0x08001B20
```

Then disassemble backwards from `0x08001B20` to find the `BL sensor_poll` instruction that called it. Alternatively, if you have an ELF/map file, look up `0x08001B20` in the symbol table to identify which function and line passed NULL.

---

## 3. Why HardFault Instead of BusFault?

This is directly explained by **HFSR.FORCED = 1**.

On Cortex-M4, a precise bus error on a load (like our `ldr`) would normally raise a **BusFault** — *if* BusFault is enabled. The escalation to HardFault happens when:

> **BUSFAULTENA (bit 16 in SCB->SHCSR) is not set**, meaning BusFault exceptions are disabled.

When a fault occurs and its configurable handler is disabled, the fault escalates to HardFault (which cannot be disabled). The FORCED bit in HFSR records that this escalation happened.

The firmware simply never enabled the BusFault exception:

```c
// Missing initialization:
SCB->SHCSR |= SCB_SHCSR_BUSFAULTENA_Msk;  // This was not set
```

This is common in bare-metal firmware where developers only enable HardFault and maybe MemManage, assuming BusFault will "just work" through the default HardFault handler — which it does, but with less diagnostic information unless you (like here) inspect CFSR.

---

## 4. Same Bug on STM32F4 with Flash Aliased at `0x00000000`

On many STM32F4 devices, the boot configuration pins alias flash to address `0x00000000`, so `0x00000000–0x08FFFFFF` maps to the same physical flash.

### Would it fault? **No.**

The load `ldr r3, [r0, #8]` with R0=0 would read from address `0x00000008`, which is now a valid, readable location — it's byte offset 8 in flash, i.e., the third entry of the vector table area (actually part of the initial stack pointer / reset vector region depending on exact layout).

### What would actually happen? **Silent data corruption → wild jump or garbage behavior.**

The value at `0x00000008` in flash is typically the **reset handler address** from the vector table (offset 4 in a standard Cortex-M vector table — but offset 8 is the NMI handler address). Let's be precise:

| Flash Offset | Vector Table Entry |
|---|---|
| `+0x00` | Initial MSP (stack top) |
| `+0x04` | Reset_Handler |
| `+0x08` | **NMI_Handler** |

So `r3` would get the NMI handler address loaded into it. Then the code proceeds to call through this garbage "callback pointer." The function `sensor_poll` would:

1. Load `s->id` from `[r0, #0]` → gets initial MSP value (garbage as an ID)
2. Load `s->cb` from `[r0, #8]` → gets NMI_Handler address (garbage as a callback)
3. Call `r3(id)` → **jumps to NMI_Handler** with a garbage argument

This would either:
- Trigger the actual NMI handler in an unexpected context (possibly causing another fault or bizarre behavior)
- Or if the vector table layout differs slightly, jump to some arbitrary code address

**This is arguably worse than the HardFault.** The NULL dereference produces a deterministic crash that's easy to debug. The aliasing masks the bug and produces **undefined behavior with no immediate indication something is wrong** — the system might appear to "work" until it corrupts state or crashes unpredictably much later. This is why relying on flash aliasing to paper over pointer bugs is dangerous.