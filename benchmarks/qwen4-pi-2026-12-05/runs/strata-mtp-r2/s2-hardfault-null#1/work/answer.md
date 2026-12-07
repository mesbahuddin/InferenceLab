# HardFault post-mortem: NULL `sensor_t *` on Cortex-M4

## 1. Decoding HFSR and CFSR

Recall the register layouts (ARMv7-M):

- **HFSR** (`SCB->HFSR`): bit 30 = `FORCEDHARD`, bit 29 = `DEBUGEVT`, bit 1 = `VECTTBL`.
- **CFSR** (`SCB->SCB_CFSR`): bits [7:0] = MMFSR, bits [15:8] = **BFSR**, bits [31:16] = UFSR.

### HFSR = 0x40000000

| Bit | Name | Set? | Meaning |
|-----|------|------|---------|
| 30 | `FORCEDHARD` | **yes** | A fault was *escalated* to HardFault because the originating fault exception was disabled (or unimplemented) at the time it occurred. The real cause is recorded in CFSR. |
| 29 | `DEBUGEVT` | no | Not fault-related debug event. |
| 1 | `VECTTBL` | no | Not a failed vector-table read during exception entry. |

### CFSR = 0x00008200 → BFSR byte = 0x82

Only the BFSR byte (bits [15:8]) is nonzero, so **MMFSR and UFSR are clean** — no MemManage fault, no usage fault (no unaligned access, no undefined instruction, no invalid state/PC load):

| Bit | Field | Name | Set? | Meaning |
|-----|-------|------|------|---------|
| 9 | BFSR | `PRECISERR` | **yes** | Precise bus error: the faulting address is known exactly, and the fault was reported synchronously at the offending instruction (no write-buffer deferral). |
| 15 | BFSR | `BFARVALID` | **yes** | The contents of `BFAR` are valid. |
| — | BFSR | `IBUSERR`/`IMPRECISERR`/`STKERR`/`UNSTKERR`/`LSPERR` | no | Not an instruction bus error, imprecise error, or exception stacking error. |

Combined with `BFAR = 0x00000008`, stacked `R0 = 0x00000000` and `PC = 0x08001A3C` (`ldr r3, [r0, #8]`): the CPU attempted a **word read from address 0x00000008** — exactly `R0 + 8 = 0 + 8`. That address is below 0x08000000, on this part there is no bus/slave there (and nothing at 0x00000000), so the bus returned an error → precise bus fault.

## 2. Root cause and finding the caller

**Root cause:** `sensor_poll()` was called with a **NULL `sensor_t *`** (equivalently, an object whose `cb` field was loaded through a NULL base). The compiler emits roughly:

```c
void sensor_poll(sensor_t *s) {
    // s == 0x00000000
    s->cb(s->id);   // load cb: ldr r3, [r0, #8]  <-- faults at address 0x00000008
}
```

`R0` holds `s = 0`, the load of `cb` at offset 8 targets `0x00000008`, which is not mapped → precise bus error at the exact instruction (hence `PC` points at the `ldr`, not after it, and `BFAR` is exact).

**Finding the caller:**

1. The stacked frame contains the caller's return address in **LR**: `LR = 0x08001B21`. The low bit is the Thumb interworking bit (always 1), so the actual return address is **`0x08001B20`** — the instruction *after* the `bl sensor_poll` in the caller.
2. Map it to source with the ELF from the exact firmware build:
   ```sh
   arm-none-eabi-addr2line -e firmware.elf -f -i 0x08001B20
   ```
   or disassemble around it (`arm-none-eabi-objdump -d firmware.elf`) and look a few instructions back for the `bl`/`blx` to `sensor_poll` and the code that produced the NULL pointer (e.g., a failed allocation, an uninitialized handle, an un-checked `malloc`/lookup result).
3. If the caller is itself unknown or frames are needed further up the stack, walk the stack: on exception entry the core pushes `R0–R3, R12, LR, PC, xPSR`; chained frames can be traced via saved registers/`PSP`/`MSP` and the frame pointer if `-fno-omit-frame-pointer` was used (or use a tool like CPython-independent `addr2line`-based unwinding).
4. To catch this class of bug *before* it faults: add an entry check (`__ASSERT(s != NULL)`), or enable the usage faults and compile with `-fno-omit-frame-pointer` plus a fault handler that dumps the stacked frame and uses `SCB->CFSR`/`BFAR`/`HFSR` as above.

## 3. Why HardFault instead of BusFault?

`HFSR.FORCEDHARD = 1` is the direct answer: **BusFault was not enabled** when the precise bus error occurred.

On Cortex-M, exceptions escalate when the targeted handler is disabled (or unimplemented). Per the ARMv7-M exception model, a BusFault with `SHCSR.BUSFAULTENA = 0` (the reset default; Startup code typically enables only `MEMFAULT`/`BUSFAULT`/`USAGEFAULT` selectively, and many projects never enable BusFault) is **promoted to HardFault**, and the core sets `HFSR.FORCEDHARD` to record that promotion, keeping the original status in CFSR. Since this part has no memory at 0x00000008 and nothing catches MemManage either, we end up with:

- CFSR: `PRECISERR | BFARVALID` (the *real* fault: bus error at 0x00000008)
- HFSR: `FORCEDHARD` (the escalation marker)

Rule of thumb when debugging: **if `HFSR.FORCEDHARD` is set, ignore HFSR's "cause" and decode CFSR** — it tells you what would have happened had the specific fault been enabled.

## 4. Same bug on an STM32F4 (flash aliased at 0x00000000)

**No, the read itself would not fault** — but the bug does not become harmless; it turns from a clean fault into silent data corruption / wild control transfer, which is worse to debug.

On STM32F4, the alias at 0x00000000 is determined by boot pins: booting from Main Flash means 0x00000000 aliases the **flash** (the vector table region). So:

```c
sensor_t *s = NULL;        // 0x00000000
s->id;    // read of 0x00000000 -> vector[0] = initial MSP value (e.g. 0x2002xxxx)
s->flags; // read of 0x00000004 -> vector[1] = reset handler address
s->cb;    // read of 0x00000008 -> vector[2] = NMI handler address  <-- no bus error!
s->cb(s->id); // branch to the real NMI handler, with R0 = initial MSP
```

What actually happens:

1. The `ldr r3, [r0, #8]` succeeds — 0x00000008 is backed by flash, containing the **NMI vector** (the address of the NMI handler, a valid Thumb address). No bus fault, no HardFault from the load.
2. `s->cb(s->id)` then calls the **NMI handler** with `R0` = the initial-main-stack-pointer value instead of a sensor id. The NMI handler runs with garbage assumptions; it may touch peripherals wrongly, read its own locals off a "frame" that is really vector-table data, or trigger a subsequent fault (or worse, appear to "work" and corrupt state silently).
3. If boot pins selected System memory or SRAM alias instead, the content at 0x00000008 would be arbitrary — the indirect branch target could be non-Thumb or unmapped → `INVPC`/`INVSTATE` usage fault or another bus fault, again likely escalated to HardFault.

So the address-range "no memory at 0x00000000–0x00FFFFFF" assumption is what makes this device fail *loudly and precisely* at the NULL dereference. The STM32F4's alias converts the same bug into reading vector-table "fields" and jumping to the NMI handler — undefined behavior that may not fault at all at the dereference site. This is a classic reason NULL-dereference checks (or `MPU`-configured NULL-region protection, which can be set to a no-access region at 0x00000000 to force a MemManage fault even on aliasing parts) are worth having.