# HardFault Analysis — NULL-pointer dereference in `sensor_poll`

## 1. Decoding every set bit

### HFSR = 0x40000000

| Bit | Field | Meaning |
|-----|-------|---------|
| 30 (`0x40000000`) | **FORCED** | A fault that occurred while a bus fault (or other configurable fault) was not enabled/handled, or in a context that cannot be escalated, was *forced* to become a HardFault. The real origin is recorded in CFSR. |

Note `VECTTBL` (bit 1) is **not** set — this is not a fault caused by a failing vector-table read.

### CFSR = 0x00008200

CFSR = MMFSR (bits 0–7) | BFSR (bits 8–15) | UFSR (bits 16–31).

| Bit | Field | Meaning |
|-----|-------|---------|
| 9 (`0x0200`) | **PRECISERR** (BFSR) | A *precise* data bus error: the faulting access is exactly at the address in BFAR, and the instruction that did it is the one at the stacked PC (no imprecise/deferred write-back). |
| 15 (`0x8000`) | **BFARVALID** (BFSR) | The address in BFAR is the address of the faulting access — trustworthy. |

No MMF or UF bits are set: this is purely a precise bus error on a memory read, escalated to HardFault.

Stacked state corroborates this:

- `BFAR = 0x00000008` — the faulting access address.
- `PC = 0x08001A3C` at `ldr r3, [r0, #8]` with `R0 = 0x00000000` → the access is at `0x00000000 + 8 = 0x00000008`. Matches BFAR exactly → confirms PRECISERR.
- `xPSR = 0x21000000` → Thumb bit set (T=1), IPSR = 0: we were in **Thread mode** (no exception was active), so this is a plain runtime fault, not a fault-on-exception-return.

## 2. Root cause and how to find the caller

**Root cause:** `sensor_poll` was called with a **NULL `sensor_t *`**. The instruction
`ldr r3, [r0, #8]` loads the `cb` field (offset 8: `id`@0, `flags`@4, `cb`@8) from
`r0 = NULL`, i.e. it reads physical address `0x00000008` — on this part (flash only at
`0x08000000`, nothing mapped at `0x00000000`) nothing responds to that read, so the bus
raises a precise error. There is no NULL check in the source:

```c
typedef struct { uint32_t id; uint32_t flags; void (*cb)(uint32_t); } sensor_t;
void sensor_poll(sensor_t *s) { s->cb(s->id); }   // no NULL guard on s
```

Typical origin: a lookup that failed (sensor not registered / not found / malloc failed) and the caller passed the resulting NULL into `sensor_poll` without checking.

**Finding the caller:** the stacked `LR = 0x08001B21`.

- Cortex-M uses Thumb code, so the least-significant bit of LR is the Thumb bit, not a data bit. The real return address is `0x08001B20` (mask off bit 0; equivalently, LR holds the address of the instruction *after* the `BL/BLX`, and `BL` is 2 bytes... more precisely LR = return address + 1, so the call site is at or just below `0x08001B20`).
- Disassemble around `0x08001B20` in the firmware image (e.g. `objdump -d` and look for the `bl`/`blx` targeting `sensor_poll` at/near `0x08001A30`, or simply read the words preceding `0x08001B20`) to identify the caller function.
- Cross-check with the stack: since IPSR = 0 and we faulted in Thread mode, the exception frame sits on the main stack (MSP); the caller's frame and any saved LR chain below it can be walked to reconstruct the call stack. Map `0x08001B20` back to a source line using the ELF symbol table / `addr2line`.
- Then inspect that caller: what does it pass as `s`? Most likely a failed sensor lookup returning NULL.

## 3. Why HardFault instead of BusFault?

BusFault is a *configurable* fault on Cortex-M. Per the ARMv7-M architecture, a bus error is escalated to HardFault when any of these hold:

1. **BusFault handling is not enabled** (`SCB->SHCSR.BUSFAULTENA == 0`). On a bare-metal project where `BusFault_Handler` was never enabled (many startup templates only enable HardFault, or enable nothing), *any* bus fault becomes a HardFault.
2. The fault occurred while an exception was active and could not be escalated to the appropriate priority (not the case here — IPSR = 0, Thread mode).
3. `SCB->SHCSR` has `SYSRESETREQ`/implementation choices such as a bus fault occurring during exception return (again not the case here).

`HFSR.FORCED = 1` is the direct evidence: the core took the underlying precise bus error (recorded in CFSR as PRECISERR + BFARVALID) but the BusFault exception was disabled/unhandled, so the core **forced** it into HardFault. Enabling `SHCSR.BUSFAULTENA` and installing a BusFault handler would have turned this into a diagnosable BusFault instead.

## 4. Same bug on an STM32F4 (flash aliased at 0x00000000)

On STM32F4 the main flash block is aliased at `0x00000000` (the first flash bank is visible there, e.g. via BOOT0 selection), so address `0x00000008` **is** mapped — it mirrors flash `0x08000008`. **The read would not fault at all.** That makes this bug *worse*, not better: instead of an immediate fault you get **silent corruption**.

Concretely, flash at `0x08000000` holds the vector table:

```c
/* flash @ 0x08000000 == aliased 0x00000000 */
/* +0x00: initial SP      +0x04: Reset_Handler      */
/* +0x08: NMI_Handler     +0x0B... etc.             */
```

So on an F4, `sensor_poll(NULL)` would execute:

- `r3 = *(uint32_t *)0x00000008` → the **NMI_Handler vector address** (a valid code pointer, not garbage).
- `s->id` → `*(uint32_t *)0x00000000` → the **initial stack pointer value** (top of SRAM, e.g. `0x200xxxxx`).
- Then `s->cb(s->id)` → it *calls NMI_Handler* passing the stack-top value as the argument.

Result: no fault, no diagnostic — a bogus call into the NMI handler with a meaningless argument. Depending on what that handler does, this may hang, re-enter a faulting context, or silently corrupt state, and the real bug (the NULL sensor) escapes detection entirely. This is the classic reason NULL-deref bugs "disappear" when code is moved to parts where NULL aliases to a real peripheral/flash region.

**Fix regardless of silicon:** validate at the API boundary and enable BusFault/MemManage handling so NULL dereferences trap loudly:

```c
void sensor_poll(sensor_t *s) {
    if (s == NULL) return;            /* or assert / error path */
    if (s->cb != NULL) s->cb(s->id);  /* also guard the callback */
}
```

```c
/* at startup */
SCB->SHCSR |= SCB_SHCSR_MEMFAULTENA | SCB_SHCSR_BUSFAULTENA;  /* trap bad accesses */
```

(On an F4 you could additionally poison the alias region, but the portable fix is the NULL check — never rely on NULL faulting.)

## Summary

- **HFSR.FORCED**: bus fault escalated to HardFault because BusFault wasn't enabled.
- **CFSR.PRECISERR + BFARVALID**: precise bus error, address `BFAR = 0x00000008` is valid.
- **Root cause**: `sensor_poll(NULL)` — `ldr r3, [r0, #8]` reads `0x00000008`, unmapped on this part.
- **Caller**: mask Thumb bit from stacked `LR = 0x08001B21` → `0x08001B20`, disassemble/symbolize.
- **On STM32F4**: no fault — the aliased flash turns the NULL read into a silent, corrupting call (jumps to the NMI vector with the initial-SP as the argument).