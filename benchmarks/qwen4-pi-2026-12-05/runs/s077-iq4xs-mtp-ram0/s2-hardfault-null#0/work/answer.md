# HardFault Analysis

## 1. Decoding the fault status bits

### HFSR = 0x40000000

| Bit | Field | Value | Meaning |
|-----|-------|-------|---------|
| 30 | `FORCED` | 1 | The fault was **forced** upward: a fault that was not enabled (or that escalated) was routed to the HardFault handler. Nothing else in HFSR is set — no `VECTTBL`, no `DEBUGEVT`. |

### CFSR = 0x00008200

The CFSR has three 8-bit fields: MMFSR (bits 0–7), BFSR (bits 8–15), UFSR (bits 16–31). `0x00008200` has no MM or U bits set — this is purely a bus fault:

| Bit | Field | Value | Meaning |
|-----|-------|-------|---------|
| 9 | BFSR.`PRECISERR` | 1 | A **precise** bus error occurred: the bus error was attributed to a specific instruction and memory address (no write-buffering ambiguity, which is possible because the faulting access was a *read*). |
| 15 | BFSR.`BFARVALID` | 1 | The contents of `BFAR` are valid and hold the faulting data address. |

Everything else (`IBITERR`, `IMPREISERR`, `STKERR`, `UNSTKERR`, MMF/UFS bits) is clear. Combined with `BFAR = 0x00000008`, the picture is unambiguous: **a precise data bus error reading the word at address 0x00000008**.

## 2. Root cause and finding the caller

**Root cause: a NULL pointer dereference through a struct.**

```c
typedef struct {
    uint32_t id;        // offset 0x0
    uint32_t flags;     // offset 0x4
    void (*cb)(uint32_t); // offset 0x8
} sensor_t;

void sensor_poll(sensor_t *s) {
    s->cb(s->id);        // expands conceptually to:
    // load cb from [s + 8], load id from [s + 0], branch-to-register
}
```

The stacked `R0 = 0x00000000` and PC instruction `ldr r3, [r0, #8]` match exactly: the compiler passed `s` in R0, R0 is NULL, and it is reading the `cb` member at offset `0x8` — precisely the address in `BFAR = 0x00000008`. So `sensor_poll()` was called with a NULL (or otherwise invalid) `sensor_t *` — e.g., a sensor that was never initialized, a lookup that returned NULL, or a struct whose memory was freed.

**Finding the caller.** `LR = 0x08001B21`. On Cortex-M, LR at exception entry holds the return address with bit[0] set (Thumb state). So the instruction after the call is at:

```
0x08001B21 & ~1 = 0x08001B20   ->  the call site is at 0x08001B20 minus the call sequence length
```

Disassemble the ELF/`objdump` at 0x08001B20 (the caller's `bl sensor_poll` will be just below, typically 0x08001B1C–0x08001B20) to identify the calling function — e.g.:

```
arm-none-eabi-objdump -d firmware.elf | less    # look around 0x08001B20
```

or map the address to a source line with `addr2line -e firmware.elf 0x08001B20`. From there, follow how the `sensor_t *` was obtained (static init order, a `find_sensor()` that returned NULL, a not-yet-populated handle table, etc.). Note the stacked xPSR (`0x21000000`) shows the fault happened in Thread mode with no special flags relevant here; the real trail to the culprit is the LR.

## 3. Why HardFault and not BusFault?

Two mechanisms combined:

1. **The BusFault was not enabled.** `SCB->SHCSR` had `BUSFAULTENA` clear (the default), so the precise bus exception was not taken. Per the ARMv7-M architecture, a fault whose handler is disabled gets escalated.
2. **Escalation to HardFault is recorded as "forced."** That is exactly what HFSR.`FORCED = 1` (bit 30) means: the fault was escalated to HardFault because a higher-priority/configured fault wasn't enabled.

Also worth noting: even if BusFault had been enabled, Cortex-M prefers escalation when possible — but here the key evidence (`FORCED`) tells us the bus fault would otherwise have been taken. Additionally, since `PRECISERR` is set and BFAR is valid, *if* you enable BusFault (`SCB->SHCSR |= SCB_SHCSR_BUSFAULTENA_Msk`) and disable HardFault escalation (`SCB->SHCSR |= SCB_SHCSR_USGFAULTENA_Msk` as needed), you would trap at the exact faulting instruction — the recommended debug technique.

## 4. STM32F4 flash aliasing at 0x00000000 — would the same bug fault?

**No, it would not fault — and that makes it worse.**

On STM32F4 parts, the internal flash is aliased at 0x00000000 (as well as 0x08000000). Address 0x00000008 therefore maps to the flash word at offset 0x8 — the same word the CPU would fetch if it vector table were based at 0x00000000 (that offset is normally `Initial SP`; at 0x8 it is the **reset vector**). So `ldr r3, [r0, #8]` with R0 = 0 would silently succeed and load some flash word (e.g., the reset handler address or whatever data lives there) into R3 as if it were the callback pointer.

What actually happens is a **silent corruption / wild jump** instead of a fault:

- If the loaded value is used as a function pointer and called, the CPU branches to a garbage address (or to the flash word read as code) — leading to undefined behavior: an illegal instruction, another fault somewhere far from the root cause, or subtly wrong control flow.
- If it is merely read, `sensor_poll()` proceeds as if the sensor had a valid callback, producing wrong behavior.

This is the classic argument against relying on aliasing or NULL "working": it converts a deterministic, immediately diagnosable crash into non-deterministic, hard-to-reproduce misbehavior. It is also why such code fails on other Cortex-M4 parts (e.g., MKV4/Freedome, LPC, or any part without the 0x00000000 alias) but "works" on the F4 in testing — a portability and latent-bug hazard. The correct fix is to validate the pointer (`if (s && s->cb)`) and fix whatever produced the NULL `sensor_t *`.