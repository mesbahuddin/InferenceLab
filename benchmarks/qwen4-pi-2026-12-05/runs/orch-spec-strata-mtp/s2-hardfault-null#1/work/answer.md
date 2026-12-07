# Cortex-M4 HardFault Analysis

## Q1 — Decoding HFSR and CFSR

### HFSR = 0x40000000

Arithmetic: `0x40000000 = 2^30`. Binary: bit 30 set, all others clear.

| Bit | Name | Meaning |
|-----|------|---------|
| 30 | **FORCED** (HFSR register) | The HardFault was *forced* — it was escalated from a configured fault (BusFault, MemManage, or UsageFault) because that fault was not enabled (its enable bit in SCB->SHCSR was 0), or because a bus error occurred on the exception-entry stacked-frame push/pop (which always forces a HardFault). Only one bit is set, so exactly one of these escalation causes applies (here: a disabled BusFault — see Q3). |

All other HFSR bits are clear, notably:
- **VECTTBL (bit 1) = 0**: the fault did *not* arise from a failed vector-table read during exception entry/return.

### CFSR = 0x00008200

Arithmetic: `0x00008200 = 0x8000 + 0x0200 = 2^15 + 2^9`. Binary: bits 15 and 9 set, all others clear.

The CFSR is three 8-bit sub-registers: MMFSR = CFSR[7:0] = 0x00, BFSR = CFSR[15:8] = 0x82, UFSR = CFSR[31:16] = 0x00.

| Bit | Sub-register (bit within) | Name | Meaning |
|-----|---------------------------|------|---------|
| 15 | **BFSR** (bit 7) | **BFARVALID** | The faulting address in BFAR is a valid, precise representation of where the bus error occurred. |
| 9 | **BFSR** (bit 1) | **PRECISERR** | A **precise** bus error: the bus error was caused by the instruction at the stacked PC, and BFAR holds the exact offending data address. |

BFAR = 0x00000008 confirms the exact offending address (consistent with BFARVALID).

All other CFSR bits are clear, and this matters:

- **MMFSR (CFSR[7:0]) = 0x00**: no MemManage fault bits (no IACCVIOL, DACCVIOL, MMARVALID, etc.) — the MPU did not reject the access; this was purely a bus-level failure (no memory/response at the address).
- **UFSR (CFSR[31:16]) = 0x00**: no UsageFault — the instruction itself is legal; no UNALIGNED, INVPC, INVSTATE, UNDEFINSTR, etc.
- **BFSR other bits clear**:
  - **IMPREC (bit 8) = 0** and **IBUSERR (bits 1:0) = 0**: the error was *not* an imprecise bus error and not an instruction prefetch bus error.
  - **STKERR (bit 4) / UNSTKERR (bit 3) = 0**: exception entry/exit stacking did not fail.
  - **LSPERR (bit 5) = 0**: no floating-point lazy-stacking error.
  - Together, PRECISERR=1 with the others 0 means the exception frame is fully trustworthy: stacked PC points exactly at the offending instruction, and BFAR is the exact address. (If IMPRECISERR had been set instead, the PC would not reliably identify the faulting instruction and BFAR would be unusable.)

## Q2 — Root cause and finding the caller

### Root cause

The faulting instruction is `ldr r3, [r0, #8]` at PC = 0x08001A3C, with stacked **R0 = 0x00000000** and **BFAR = 0x00000008**: the CPU dereferenced a NULL `sensor_t *` pointer.

In `sensor_poll(sensor_t *s) { s->cb(s->id); }`, the compiler loads the struct members through `s`. The struct layout (AAPCS, 4-byte alignment) is:

| Member | Offset | Size |
|--------|--------|------|
| `id`   | 0x00 | 4 bytes |
| `flags`| 0x04 | 4 bytes |
| `cb`   | 0x08 | 4 bytes |

The instruction `ldr r3, [r0, #8]` is the load of **`s->cb`** (offset 0x08) into r3, immediately before the indirect call `blx r3`. With `s = R0 = 0x00000000`, the access address is 0x00000000 + 8 = **0x00000008**, exactly the value in BFAR. Nothing is mapped at 0x00000000–0x00FFFFFF on this device, so the bus returns an error → precise bus error at BFAR = 0x00000008.

Root cause: `sensor_poll()` was called with a NULL `sensor_t *` (an uninitialized/unassigned sensor handle passed by the caller).

### Finding the caller from the stacked registers

The exception frame captured **LR = 0x08001B21**. The hardware does not modify the LR slot when stacking: it contains the literal value of the LR register at the moment of the fault. Because `sensor_poll` was entered with a BL/BLX, LR held the **return address** — the instruction after the call site — and in Thumb state a BL/BLX writes that return address with **bit 0 = 1** set (the Thumb-state bit is part of the value the branch instruction stores in LR). So bit 0 = 1 here is completely normal, not anomalous.

To map it to source, mask off the Thumb bit: the code address is `LR & ~1 = 0x08001B20`. That is the caller's next statement; the call to `sensor_poll` is the 32-bit BL (or 32-bit BLX-immediate) instruction occupying 0x08001B1C–0x08001B1F — in Thumb/Thumb-2 there is **no 16-bit BL**; both link-immediate forms are 32-bit. If the call instead went through a register — the 16-bit `BLX Rm` form (e.g. via a function pointer) — it still writes the same kind of return address, so the analysis is unchanged.

**Is the stacked LR guaranteed to be `sensor_poll`'s caller's return address?** Not always. The LR slot holds whatever was in the LR *register* when the fault occurred, which is the caller's return address only if the compiler hasn't reused it. Common caveats:

- The compiler **pushed LR** at `sensor_poll` entry (e.g. because the function is non-leaf) — but this is *not* a concern for this fault: `push {lr}` copies LR, it does not change it. And the faulting `ldr r3, [r0, #8]` executes *before* any call — it is the load of the callback pointer later used by `blx r3` — so no nested BL could have reloaded LR yet. The live LR register still holds `sensor_poll`'s return address, so the stacked LR is reliable here. The live LR only becomes unreliable when the fault occurs in a context where it has since been overwritten: e.g. a fault deeper in a call chain (inside the callback or any callee that executed its own BL), where the exception frame's LR slot belongs to an inner frame and the original caller must be recovered by walking the stack of saved LR slots from the stacked SP.
- A **tail call** (e.g. the caller did `b sensor_poll` or a tail-optimized `bl`) would make LR belong to *that* function's caller instead, skipping one frame.

Fallback: walk the stack from the exception frame's stacked **SP**. `sensor_poll`'s prologue typically stores LR at `[sp]`; reading the word at the stacked SP recovers the saved return address even when the live LR register is stale. Cross-check candidates against the disassembly/map file to confirm which is the true call site.

Practical tooling:

```
# Map the return address (bit 0 masked) to source line/file:
arm-none-eabi-addr2line -e firmware.elf -f -i 0x08001B20
# → e.g. driver.c:142 (call_sensor), inline chain if inlined

# Or in gdb against the ELF (or live via OpenOCD/JTAG):
arm-none-eabi-gdb firmware.elf
(gdb) info line *0x08001B20
(gdb) disassemble /s 0x08001B18,0x08001B24   # see the BL and surrounding source
```

If a fault handler captures the context and then re-raises into a debugger, you can additionally confirm the registers there with `info registers` and inspect the stacked frame (`x/8x $sp` in the handler) to verify the LR/SP analysis above.

Alternatively, disassemble the whole function containing 0x08001B20 (`arm-none-eabi-objdump -dS firmware.elf`) and walk back to the `bl` to `sensor_poll` (0x08001A3C's callee) — the caller function and source line follow directly.

### Fix recommendation

Validate the pointer (and, if the design allows, the callback) at the API boundary:

```c
void sensor_poll(sensor_t *s)
{
    if (s == NULL || s->cb == NULL) {
        return;  /* or log/handle the error per driver policy */
    }
    s->cb(s->id);
}
```

Better still, fix the caller so it never passes a NULL handle (check initialization before registering/polling a sensor).

## Q3 — Why HardFault and not BusFault

The escalation is controlled by **SCB->SHCSR** (System Handler Control and State Register, 0xE000ED24). Bit 16 is **BUSFAULTENA** (Bus Fault enable), bit 17 is USGFAULTENA, bit 18 MEMFAULTENA. On reset (and unless code enables them), all three are 0: the Cortex-M core has no individually-enabled BusFault, MemManage, or UsageFault exception.

When a precise bus error occurs and the corresponding fault is *not enabled*, the core cannot take the BusFault exception, so it takes the **HardFault** exception instead and sets **HFSR.FORCED (bit 30) = 1** — exactly the state captured here (HFSR = 0x40000000). The CFSR still records the underlying precise bus error (BFSR: PRECISERR | BFARVALID), which is why the full diagnosis is possible from the HardFault handler.

To get a dedicated BusFault exception instead:

```c
/* CMSIS (preferred): SCB->SHCSR at 0xE000ED24 */
SCB->SHCSR |= SCB_SHCSR_BUSFAULTENA_Msk | SCB_SHCSR_USGFAULTENA_Msk;
/* USGFAULTENA is optional, for clean UFSR diagnostics. With BUSFAULTENA set,
   the NULL dereference is taken as a BusFault exception instead of being
   escalated to a forced HardFault. */

/* Raw-address equivalent if no CMSIS header is available:
#define SCS_SHCSR      (*(volatile uint32_t *)0xE000ED24u)
#define SHCSR_BUSFAULTENA  (1u << 16)
#define SHCSR_USGFAULTENA  (1u << 17)
SCS_SHCSR |= SHCSR_BUSFAULTENA | SHCSR_USGFAULTENA;
*/
```

(Note: bus errors during exception stacking/unstacking still always force a HardFault, per the architecture.)

## Q4 — Same bug on an STM32F4 with flash aliased at 0x00000000

On STM32F4 devices, 0x00000000 aliases the flash via the BOOT memory mapping, so the address 0x00000008 is *readable* — it returns flash content, not a bus error. No fault occurs; the bug becomes **silent misbehavior**.

What is at 0x00000008? The flash at 0x08000000 (aliased to 0x00000000) holds the vector table. The Cortex-M vector table layout is:

| Offset | Entry |
|--------|-------|
| 0x00 | Initial stack pointer (initial MSP) |
| 0x04 | Reset vector |
| **0x08** | **NMI vector** |
| 0x0C | HardFault vector |

So `ldr r3, [r0, #8]` with R0 = 0 returns the **NMI handler address** from the vector table — a valid, nonzero code address in flash with bit 0 set (Thumb bit), e.g. something like 0x08000125.

Then the code executes `blx r3` (the call through `s->cb`). `blx` interprets bit 0 of the target: bit 0 = 1 selects Thumb state, and the actual branch target is the vector value with bit 0 masked (e.g. 0x08000124 for a vector entry of 0x08000125). Since the vector entry legitimately has bit 0 set, **no INVSTATE UsageFault occurs**. The CPU does not crash on the call; it simply **calls the NMI handler as if it were the sensor callback**. The argument follows AAPCS: the callback receives `s->id`, and with `s = 0` that is the word at 0x00000000 — the **initial MSP value from the vector table** (e.g. 0x20010000) — so the NMI handler is entered with r0 = that bogus value.

What happens next:

- The typical default NMI handler in STM32 startup code / CubeMX-generated projects is `NMI_Handler: b .` — an infinite loop (it never returns). So the most likely practical outcome is a **silent hang**: the "callback" is the NMI stub, the CPU spins in `b .` forever, no fault is ever raised, and the bug presents as a mysterious freeze rather than a crash. If a project instead supplies an NMI handler that reads/clears NMI status and returns (`bx lr`), it runs once in Thread mode with no exception frame (no stacking occurred — this was a plain branch), returns cleanly into the code after `blx r3` in `sensor_poll`, and execution continues — silent misbehavior with nothing logged. Either way, nothing faults.
- Edge case: if the vector table slot were 0 (erased flash), the `blx r3` operand is 0, with bit 0 = 0. The branch itself still completes: an interworking branch writes PC from Rm[31:1] and sets EPSR.T from Rm[0], so with Rm = 0 the CPU branches to address 0 with **EPSR.T cleared**. On the Thumb-only Cortex-M4 (ARMv7-M has no ARM state), the fault arises when the core tries to **execute the next instruction with T = 0**, not at the branch attempt itself: it raises an **INVSTATE UsageFault** — **UFSR bit 1** within the UFSR sub-register, i.e. **CFSR bit 17** overall (CFSR value 0x00020000). Consequently the **stacked PC is the attempted fetch address** — the branch target 0x00000000 with bit 0 masked, *not* the address of the `blx` instruction — while the **stacked LR** holds the return address the `blx` already wrote (the instruction following the `blx` in `sensor_poll`, with bit 0 = 1). With UsageFault unenabled (the usual case), it escalates to a forced HardFault, but with UFSR.INVSTATE set rather than BFSR.PRECISERR — so BFAR/CFSR would look quite different from the captured state. But for a normally programmed STM32F4, offset 8 holds a real NMI vector, so the practical outcome is the silent wrong-call described above.

**Bottom line:** on the STM32F4 the NULL-pointer load reads the NMI vector instead of faulting, and the program silently calls the NMI handler instead of the sensor callback — a classic "works on the dev board's alias, hidden memory-corruption-style bug" that the faulting device (with nothing mapped at 0x00000000) surfaced as a precise bus error precisely because that alias does not exist there.