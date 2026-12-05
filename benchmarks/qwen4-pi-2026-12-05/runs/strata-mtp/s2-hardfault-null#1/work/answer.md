# HardFault analysis — `ldr r3, [r0, #8]` with R0 = 0

## 1. Decoding the status registers

### HFSR = 0x40000000

| Bit | Field | Value | Meaning |
|-----|-------|-------|---------|
| 30 | `VECTTBL` | 0 | No bad vector-table fetch |
| 31→ bit 30... | **`FORCED` (bit 30)** | **1** | A fault was **escalated (forced) to HardFault** rather than being taken as its configured fault (here: a BusFault that was escalated). |

So the only set bit is `HFSR.FORCED`: something other than a HardFault occurred but was routed to the HardFault handler.

### CFSR = 0x00008200

CFSR layout: MMFSR (bits 0–7), BFSR (bits 8–15), UFSR (bits 16–31).

0x00008200 = bit 9 + bit 15, both inside BFSR:

| Bit | Field | Value | Meaning |
|-----|-------|-------|---------|
| 9 | `BFSR.PRECISERR` | **1** | **Precise data bus error** — the failing access is exactly the one named by BFAR (the access retired/stalled at the faulting instruction, so the stacked PC/registers are trustworthy). |
| 15 | `BFSR.BFARVALID` | **1** | `BFAR` holds the faulting address. |

Everything else — all MMFSR bits (IACCVIOL, DACCVIOL, MUNSTKERR, …) and all UFSR bits (UNDEFINSTR, INVSTATE, NOCP, UNALIGNED, DIVBYZERO, STKOF…) — is clear.

And `BFAR = 0x00000008` is valid.

## 2. Root cause and finding the caller

**Root cause: a NULL `sensor_t *`.**

- `sensor_t` is `{ uint32_t id; uint32_t flags; cb; }` → `cb` is at **offset 8**.
- The faulting instruction `ldr r3, [r0, #8]` is exactly the compiler's load of `s->cb` for `s->cb(s->id)` (load the function pointer, then `blx r3`; `r0` already holds `s->id` = 0).
- Stacked `R0 = 0x00000000`, `BFAR = 0x00000008` = `0 + 8`. Perfect match: `sensor_poll(NULL)` dereferenced a NULL struct pointer.

This is the classic signature: the caller passed an uninitialized/failed-init handle and didn't check it. `s->cb(s->id)` has no NULL check, and on bare metal the first touch is a read from near-address 0.

**Finding the caller:**

The stacked `LR (R14) = 0x08001B21`. Since the code is Thumb, the LSB is the Thumb-state marker (always 1), so the return address is:

```
caller_return_addr = LR & ~1 = 0x08001B20
```

- That address lies in flash (0x0800_0000 region), which strongly suggests a plain `BL sensor_poll` (a non-tail call), so LR is the *real* caller's return point.
- Disassemble around `0x08001B20` and step *backwards* 2 or 4 bytes to find the `BL` instruction that targeted `sensor_poll` (PC = 0x08001A3C is inside `sensor_poll`, consistent with a small function).
- Caveats:
  - If `sensor_poll` had ended in `BX LR` (tail call), the stacked LR would belong to the caller's caller — then you'd need to walk the stack instead.
  - With a frame pointer (`PUSH {r4-r7, lr}` prologue), you can scan the stacked MSP region for saved-LR words pointing into flash and unwind the chain.
  - Better tooling: the ELF + map file — `0x08001B20` → symbol via `addr2line -e firmware.elf 0x08001B20` gives file:line of the caller directly.

Fix: validate the handle, e.g.

```c
void sensor_poll(sensor_t *s) {
    if (s == NULL || s->cb == NULL) return; /* or assert / error-return */
    s->cb(s->id);
}
```

and, more importantly, fix the caller that passed NULL (check the init/allocation result).

## 3. Why HardFault instead of BusFault?

On Cortex-M4, MemManage, BusFault and UsageFault are **individually configurable and disabled by default** (`SHCSR` = `MEMFAULTENA | BUSFAULTENA | USGFAULTENA` = 0 at reset). The faulting access (a precise bus error reading 0x00000008) would have been reported as a **BusFault** (`BFSR.PRECISERR`, `BFARVALID`) **only if `SCB->SHCSR.BUSFAULTENA = 1`**.

Since BusFault was not enabled (and there's no evidence another fault was in flight — no other CFSR bits set), the fault could not be taken as a BusFault, so it was **escalated to HardFault**, which is unconditional. That escalation is exactly what set `HFSR.FORCED = 1` (0x40000000), while the original fault details (PRECISERR, BFARVALID, BFAR) were still recorded in CFSR/BFAR for diagnosis.

(Another escalation path — a bus fault occurring *during* fault-handler execution — doesn't apply here; the FORCED bit plus a clean single-fault CFSR points to the disabled-BusFault case. Note also the premise: this core has nothing mapped at 0x00000000–0x00FFFFFF, so the read genuinely errors on the bus.)

## 4. Same bug on an STM32F4 (flash aliased at 0x00000000)

**No, it would not fault on the load itself** — but the bug gets *worse*, turning a deterministic crash into silent corruption.

On STM32F4, `0x00000000` is boot-aliased to flash (and to the SRAM alias at 0x2000_0000 region etc.), so `ldr r3, [r0, #8]` with `r0 = 0` reads flash address `0x08000008` successfully — no bus error, no fault at all.

What actually happens: at reset, the flash/vector table at `0x0800_0000` contains:

- `0x08000000`: initial MSP value (stack top, e.g. `0x20020000`)
- `0x08000004`: reset handler address
- `0x08000008`: **NMI handler address**

So `sensor_poll(NULL)` would:

1. Read `s->id` = the initial stack-top value (`0x20020000`-ish) — garbage passed as the id.
2. Load `s->cb` = the **NMI vector's address** and `blx` into the **NMI handler**, with completely wrong arguments and no sane call context.

The NMI handler would then execute in an unexpected state (wrong R0, whatever stack/register state), almost certainly misbehaving or eventually faulting for an unrelated reason — or, in the worst case, "returning" to a corrupted context and behaving nondeterministically.

That's precisely why vendors alias flash to 0x00000000 (so vector-table-position-independent code and jumpers work) and why NULL-pointer dereferences *should* be caught: the Cortex-M MPU can be configured to trap accesses to the first pages, or developers rely on the un-aliased-memory / no-special-peripheral-map behavior of other cores. On the F4, the NULL deref becomes **silent data corruption + a wild jump into the vector table**, which is far harder to debug than the crisp `PRECISERR` HardFault in the scenario above.