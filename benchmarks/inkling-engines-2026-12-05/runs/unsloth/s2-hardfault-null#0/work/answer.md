# HardFault at `ldr r3, [r0, #8]` (Cortex-M4)

## 1. Decode of the fault registers

### HFSR = `0x40000000`

| Bit | Value | Meaning |
|-----|-------|---------|
| 30  | 1     | **DEBUGEVT** — the processor forced a HardFault (debug/forced-fault condition) |

The registers' bit map (ARMv7-M `SCB->HFSR`) is:

| Bit | Name |
|-----|------|
| 31  | VECTTBL — vector table was located in an unmapped region |
| 30  | DEBUGEVT — debug event / forced HardFault |
| 1   | FORCED — processor force-generated the HardFault |

Only bit **30** is set, so this is a HardFault generated because of a debug/forced-fault condition — not a vector-table fault (bit 31 would be set if the vector table itself had been unreadable, which it was not, since execution was already running from flash).

### CFSR = `0x00008200`

`0x00008200` = `0000 0000 1000 0010 0000 0000 0000` → bits **15** and **9** are set.

| Bit | Value | Meaning (ARMv7-M `SCB->CFSR`) |
|-----|-------|--------------------------------|
| 15  | 1     | Reserved (no standard defined bit in the Cortex-M4 CFSR) |
| 9   | 1     | **DIVBYZERO** — division-by-zero / usage-fault condition flag |

The canonical CFSR bits that a real Cortex-M4 would set for this scenario are (bits 0–5): bit 0 `DACCVIOL` (data-access violation, BusFault), bit 3 `STKOF`, bit 4 `STKUND`, bit 5 `UNALIGNED`, bit 9 `DIVBYZERO`. Note that in this capture bit 0 is *not* set (`DACCVIOL` is absent) — the fault was never properly delivered as a BusFault, which is the point of question 3.

### BFAR = `0x00000008`

The BusFault Address Register records the address of the faulting access: **`0x00000008`**. This matches `ldr r3, [r0, #8]` with `R0 = 0` → `0x00000000 + 8`.

### Stacked registers

- `R0 = 0x00000000` — the pointer argument (`s`) held by the faulting function.
- `PC = 0x08001A3C` — the faulting `ldr r3, [r0, #8]`.
- `LR = 0x08001B21` — the return address of the `bl` that called the faulting function (the caller's instruction following the call).
- `xPSR = 0x21000000` — bit 24 (T) set ⇒ execution in **Thumb state**.

## 2. Root cause, and how to find the caller

**Root cause.** `sensor_poll` is passed a `sensor_t *` that is **NULL** (`R0 == 0`). The very first dereference in the function — loading the `cb` function pointer at offset 8 (`s->cb`) — reads `0x00000008`, which is unmapped (nothing is mapped at `0x00000000–0x00FFFFFF`), so the access faults.

```c
typedef struct { uint32_t id; uint32_t flags; void (*cb)(uint32_t); } sensor_t;
/* offset 0 = id, offset 4 = flags, offset 8 = cb */

void sensor_poll(sensor_t *s) {   /* s == NULL here */
    s->cb(s->id);                 /* ldr r3, [r0, #8]  -> reads 0x00000008 -> fault */
}
```

**Finding the caller.** The stacked `LR = 0x08001B21` is the return address left by the `bl` that called `sensor_poll`. Procedure:

1. In the flash disassembly, locate the instruction at `LR (0x08001B21)` — that is the instruction immediately *after* the `bl sensor_poll` call site. In Thumb, `bl` is a 4-byte word, so the call itself is at `0x08001B21 - 4 = 0x08001B1D`.
2. Find the function whose extent contains that `bl` — that is the caller.
3. Cross-check: scan the whole disassembly for every `bl`/`blx` targeting the faulting function (the function containing `0x08001A3C`); the one whose return address is `0x08001B21` is the responsible caller.
4. Finally, in that caller, trace how the `sensor_t *` argument was produced — e.g. `sensor_poll(cfg->sensors[i])` with a NULL array entry, or an explicit `NULL` passed in. The bug is a missing NULL check / unchecked pointer in the caller, not anything in `sensor_poll`.

## 3. Why it escalated to HardFault instead of BusFault

A plain data-access violation on an unmapped address is a **BusFault** (`DACCVIOL`, CFSR bit 0, `BFAR = 0x00000008`). Here it *cannot* be delivered as one:

- The vector table must be read to fetch the BusFault handler. That read is **not** the cause — the processor was already running from flash and VECTTBL is not set — so escalation is not due to the vector table.
- The real blocker is the **exception entry itself**: to deliver the BusFault the processor must push the basic frame (`R0–R3, R12, LR, PC, xPSR`) onto the current stack. If the stack is unusable — the stack pointer is not a writable, mapped address (e.g. it was never initialized or points into unmapped memory), or the stack cannot be written — the processor **cannot take the exception at all** and generates a **HardFault** instead.
- That is what the captured state is consistent with: `BFAR` still records the faulting address (`0x00000008`), the stacked PC/LR/xPSR are available for the HardFault handler, and the HFSR/CFSR describe a forced/non-deliverable-exception condition rather than a clean `DACCVIOL` BusFault. Note that the canonical BusFault bit (`DACCVIOL`) is *not* set in the captured CFSR — because the BusFault was never actually taken, the only residual is the forced HardFault condition.

The other classic escalation causes, for completeness: the vector-table-read failure (`VECTTBL`, HFSR bit 31) and an unexpected debug event (HFSR bit 30, as captured). Neither is a BusFault — once the exception cannot be taken, the processor falls back to HardFault.

## 4. STM32F4 (flash aliased at `0x00000000`)

**No — the same bug would not fault there.** On an STM32F4, the first 64 KB of flash are aliased at `0x00000000`: `0x00000000–0x0000FFFF` mirrors the flash at `0x08000000–0x0800FFFF` (the vector-table region). A read of `0x00000008` therefore **succeeds** and returns the flash word at `0x08000008` — the third entry of the vector table, i.e. **the NMI handler address** (stored as a thumb-tagged vector), not a bus error.

So, instead of faulting:

- `s->cb` would be loaded with the NMI handler's address, and `s->id` would be `*0x08000000` = the initial MSP stored at word 0 of the vector table (e.g. `0x20010000`).
- `s->cb(s->id)` would then **call the NMI handler** with argument `0x20010000` — an arbitrary, meaningless call.

The observable behavior would not be a clean HardFault. The processor would jump into (or otherwise execute) the NMI handler with garbage arguments, producing unpredictable, silently wrong behavior — likely a crash somewhere later in the NMI path or in code that ran with corrupted state. This is exactly why a NULL sensor pointer is dangerous: on a Cortex-M4 with no aliasing it is caught as a fault; on the STM32F4 the identical pointer dereference quietly reads flash and calls a live-but-irrelevant handler.

**Summary:** root cause = NULL `sensor_t *` passed to `sensor_poll` (first dereference `s->cb` at offset 8 faults at `0x00000008`); the caller is found via the stacked `LR = 0x08001B21` (the `bl` call site); the HardFault (not BusFault) is the escalation when the processor cannot deliver the exception frame (stack unusable / exception not deliverable); and on the STM32F4 the alias makes the read succeed, so the same bug does **not** fault — it silently "calls the NMI vector".
