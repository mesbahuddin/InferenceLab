# HardFault post-mortem

## 1. Decoding HFSR and CFSR

**HFSR = 0x40000000**

| Bit | Field | Value | Meaning |
|-----|-------|-------|---------|
| 30 | `FORCED` | 1 | A HardFault was **forced by escalation** from a configurable fault (MemManage or BusFault). This was *not* a "real" hard fault; it was promoted because the originating fault could not be taken (it was disabled, or occurred while already handling a fault). |

All other HFSR bits (`VECTTBL`, `DEBUGEVT`, `DISDEFWBUF`, `UF`, `BF`, `MMFSR`…) are clear — note `BF` (bit 16) stays clear because that bit means "BusFault taken", which never happened.

**CFSR = 0x00008200** — split into the three status bytes:

- `MMFSR` = 0x00 (bits 7:0) — no MemManage fault.
- `BFSR` = 0x82 (bits 15:8):
  - bit 9 `PRECISERR` = 1 → **precise data bus error**: the bus error is attributable to one exact instruction, and `BFAR` is trustworthy.
  - bit 15 `BFARVALID` = 1 → the value in `BFAR` is the exact address of the offending access.
- `UFSR` = 0x0000 (bits 31:16) — no usage fault (no UNDEFINSTR, INVSTATE, INVPC, NOCP, UNALIGNED, DIV0, STKOF).

So the CFSR says: **one instruction performed a precise data access to address `BFAR = 0x00000008`, and the bus (not the MPU) rejected it.**

Consistent with the stacked state:

- `PC = 0x08001A3C`: `ldr r3, [r0, #8]` — a data load, matching a precise bus error.
- `R0 = 0x00000000`, so the effective address is `0x0 + 8 = 0x00000008` = `BFAR`. Exact match.
- `xPSR = 0x21000000`: `IPSR = 0` → the fault happened in **thread mode** (not nested inside an ISR); `T = 1` (Thumb).
- `LR = 0x08001B21`: Thumb return address (clear bit 0 → `0x08001B20`), i.e. the caller of the faulting function.

## 2. Root cause and how to find the caller

The faulting instruction loads the third field of the struct:

```c
typedef struct { uint32_t id; uint32_t flags; void (*cb)(uint32_t); } sensor_t;
//            id @0        flags @4          cb @8
void sensor_poll(sensor_t *s) { s->cb(s->id); }
```

`ldr r3, [r0, #8]` with `R0 = 0` is the load of `s->cb`. Therefore **`sensor_poll()` was called with a NULL pointer** (`s == NULL`). The caller passed NULL — e.g. a sensor that was never registered/initialized, a failed lookup whose return value wasn't checked, or a struct pointer zeroed and used anyway.

Finding the caller:

1. The stacked `LR = 0x08001B21` is `sensor_poll`'s return address (bit 0 is the Thumb bit). The call site is a `bl sensor_poll` shortly before it, around `0x08001B20`.
2. Look that address up in the `.map` file / disassembly (`arm-none-eabi-objdump -d`, or the ELF with `addr2line`):
   ```
   arm-none-eabi-addr2line -e firmware.elf -f 0x08001B20
   ```
   This gives the exact source line of the `sensor_poll(...)` call.
3. If more context is needed, continue unwinding: the stacked `SP` (from the exception frame) points to the caller's frame; on ARM EABI with a frame pointer, walk the `SP`-relative saved-FP/`LR` chain, or scan the stack for values in flash range. But in this case the stacked LR alone already identifies the caller.
4. Fix: validate the pointer (`if (s && s->cb) ...`) and, better, fix the caller so it never obtains a NULL sensor handle (check registration/lookup results).

## 3. Why HardFault instead of BusFault?

Because **BusFault handling is not enabled** (`SCB->SHCSR |= SCB_SHCSR_BUSFAULTENA_Msk` was never done, or the reset default is 0), or the fault occurred while BusFault handling was already in progress.

When a MemManage/BusFault cannot be taken (disabled, or escalated inside fault handling), the core promotes it to a HardFault, and sets `HFSR.FORCED = 1` — which is exactly what we see. The BusFault *status* (CFSR's `PRECISERR | BFARVALID`) is preserved precisely so you can still tell what happened after the escalation.

Note the nuance: this was an *escaping, precise* bus fault — had `BFENAB` been set, the core would have taken a BusFault exception with a trustworthy `BFAR` and could have logged and recovered. Enabling BusFault (and ideally MemManage with an MPU region guarding low addresses) is what makes such bugs diagnosable instead of fatal.

## 4. Would the same bug fault on an STM32F4 (flash aliased at 0x00000000)?

**No — the load would not fault, which makes the bug more insidious, not less.**

On STM32F4, `0x00000000–0x001FFFFF` is alias-mapped to the flash at `0x08000000`. So `ldr r3, [r0, #8]` with `r0 = 0` reads flash word at `0x08000008` — the third entry of the vector table: the **NMI handler address**.

What actually happens next:

1. `r3` gets whatever the compiler-loaded value of `s->cb` is — here the NMI vector (e.g. the address of `NMI_Handler`, typically a `Default_Handler` stub).
2. The code then does the indirect call `s->cb(s->id)` with `r0 = s->id` = garbage read from offset 0 (the initial stack-pointer value from the vector table).
3. Control transfers into the NMI/default handler with a bogus argument. On ST-style startup code, `Default_Handler` is usually `b .` — so the most likely outcome is a **silent infinite loop / hang**, not a fault. If the vector happened to point to real code, you get arbitrary wrong behavior with corrupted argument register.

So on the original part the bug is *loud but diagnosable* (precise bus fault with exact address), while on the F4 it is *silent*: no fault, no BFAR, just a hang or undefined behavior that's much harder to trace back to the NULL pointer. This is exactly the kind of bug the aliasing masks. The robust defenses are the same either way:

```c
void sensor_poll(sensor_t *s) {
    if (s != NULL && s->cb != NULL) {
        s->cb(s->id);
    }
    /* or: bug_on(!s); — fail fast at the point of misuse */
}
```

plus enabling MemManage with an MPU region that traps unprivileged accesses to `0x00000000`–`0x1FFFFFFF`, which turns "alias read of the vector table" back into a fault even on parts where the alias exists.