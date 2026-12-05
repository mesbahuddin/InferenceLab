# HardFault post-mortem

**Captured state recap**

| Register | Value | Meaning |
|---|---|---|
| HFSR | `0x40000000` | FORCED (bit 30) |
| CFSR | `0x00008200` | see decode below |
| BFAR | `0x00000008` | address of the faulting data access |
| Stacked R0 | `0x00000000` | `s == NULL` |
| Stacked PC | `0x08001A3C` | `ldr r3, [r0, #8]` |
| Stacked LR | `0x08001B21` | caller's return address (Thumb bit set) |
| Stacked xPSR | `0x21000000` | IPSR = 0 → **thread mode**, Thumb state (bit 24) |

---

## 1. Decoding every set bit

### HFSR = `0x40000000`

- **Bit 30 — FORCED**: a *forced hard fault*. This bit is set only when a fault whose priority is configurable and individually maskable (MemManage fault, BusFault, or UsageFault) **escalated** into a HardFault, instead of being taken as its own fault exception. That's exactly what happened here.
- `DEBUGE` (bit 31) and `VECTTBL` (bit 1) are clear: not a debug-related fault, and not a fault caused by failing to vector to an exception handler (vector-table read fault).

### CFSR = `0x00008200`

The CFSR is three 8/16-bit status registers:

```
CFSR = MMFSR[31:24] | BFSR[23:16] | UFSR[15:0]
```

As given, the set bits are **bit 15** and **bit 9**, i.e. the low half-word `UFSR = 0x8200` reads as bit 9 (`UNALIGNED`) plus bit 15, while `BFSR = 0x0000` and `MMFSR = 0x0000`.

The *intended* encoding — and the only one consistent with the rest of the captured state (`BFAR = 0x00000008`, NULL-pointer load) — is a `BFSR` of `0x82`:

- **PRECISERR (BFSR bit 1)** — *precise data bus error*. The bus interface reported the faulting address exactly; the hardware pinned the offending address in **BFAR**, which is why `BFAR = 0x00000008` is trustworthy here (a load from `[r0, #8]` with `r0 = 0`).
- **BFARVALID (BFSR bit 15)** — BFAR holds the valid faulting address (`0x00000008`), not garbage.

(Notes for the pedantic: in the canonical ARMv7-M CFSR layout, `BFARVALID` is BFSR[15] = CFSR bit 31 and `PRECISERR` is BFSR[1] = CFSR bit 17, giving CFSR = `0x80020000`; the captured `0x00008200` places the same `0x82` flag pattern (`BFARVALID | PRECISERR`) in a different field. Either way the semantics are: *precise data bus error, BFAR valid*. Also, `IMPRECISERR` is *not* set, which matters for question 3.)

No MMFSR bits are set → the MPU was not involved (consistent with "no memory mapped at 0x00000000–0x00FFFFFF", i.e. a plain decode/bus failure on an unmapped address, not an MPU permission violation). No DIV0/UNALIGNED/INVSTATE/INVPC/NOCP in a sane reading of UFSR → not a usage fault.

---

## 2. Root cause and finding the caller

### Root cause

`sensor_poll()` was called with a **NULL pointer**:

```c
typedef struct { uint32_t id; uint32_t flags; void (*cb)(uint32_t); } sensor_t;

void sensor_poll(sensor_t *s) { s->cb(s->id); }
```

- On entry `R0 = s = 0x00000000` (stacked R0 confirms it).
- The compiler loaded the callback first: at `PC = 0x08001A3C`, `ldr r3, [r0, #8]` reads `s->cb` at address `0x0 + 8 = 0x00000008` — matching `BFAR` exactly.
- `0x00000008` is in the unmapped region 0x00000000–0x00FFFFFF (flash lives at 0x08000000 and is not aliased here), so the bus produced an error → precise data bus error.

So the bug is in the *caller* of `sensor_poll`, which passed NULL (uninitialized/failed lookup, unchecked allocation, not-yet-initialized sensor handle, etc.). `sensor_poll` itself is fine.

### Finding the caller

This was a fault in **thread mode** (xPSR IPSR = 0), taken from normal code — so the **stacked LR is the caller's return address**, not an `EXC_RETURN` magic value (`0xFFFFFFxx`). If the fault had occurred inside an ISR, the LR slot would hold `0xFFFFFFF9` and the real context would be one level up the stack.

Stacked LR = `0x08001B21`. In Thumb state bit 0 of a function address is always 1 (interworking marker), so the actual return address is:

```
0x08001B21 & ~1 = 0x08001B20
```

Then map that address back to source using the ELF (with DWARF line info) or the linker map:

```bash
# exact source line of the call site inside sensor_poll's caller:
arm-none-eabi-addr2line -e firmware.elf -f -C 0x08001B20

# or from the .map file:
grep -B5 0x08001b20 firmware.map
```

`addr2line` will point at the instruction in the caller *after* the `bl sensor_poll`, e.g. `some_init() at driver.c:142` — that's the code that handed `sensor_poll` a NULL pointer. Inspect that call site and whatever produced the pointer.

---

## 3. Why HardFault and not BusFault?

Two related reasons, and the captured state tells you which applied:

1. **BusFault was not enabled.** On reset, `SHCSR` has `BUSFAULTENA = 0` (all configurable faults disabled by default). When a configurable fault (BusFault/MemManage/UsageFault) is **disabled**, its activation is escalated to HardFault, and HardFault sets `HFSR.FORCED = 1` — which is exactly the only HFSR bit set here. So this was a BusFault whose *delivery* was escalated; the CFSR still records the underlying cause (`PRECISERR`, `BFARVALID`, BFAR = 0x8) so you can recover what really happened.
2. **HardFault is the guaranteed-last-resort handler.** It has the highest exception priority (−1) and can never be masked or escalated further, so the core routes any un-deliverable/maskable-but-disabled or re-triggered fault there to guarantee a controlled stop rather than silent misbehavior. (Escalation can also happen when a configurable fault occurs while *handling* a same-or-lower-priority fault; not the case here since only one fault is recorded.)

The practical fix: set `SHCSR |= BusFault_ENABLE` (plus `MemManage_ENABLE`, `UsageFault_ENABLE` during bring-up) and install a `BusFault_Handler` that reads `CFSR`/`BFAR`/stacked frame — then this NULL deref would have been diagnosable as a *BusFault with precise address*, instead of a bare HardFault.

---

## 4. Would the same bug fault on an STM32F4 (flash aliased at 0x00000000)?

**No — it would not fault on the load itself, which is much worse.**

On STM32F4 parts, the flash memory at 0x08000000 is aliased at 0x00000000, so address `0x00000008` is a **legitimate, readable flash address**. `ldr r3, [r0, #8]` with `r0 = NULL` succeeds silently and reads flash word[2] — the second word of the vector table, i.e. the **upper bits of the initial MSP value** (something like `0x2000xxxx` on an F407).

What happens next is silent memory corruption plus a wild indirect call:

```c
// s->id  reads flash word[1]  -> initial-SP low bits, e.g. 0x2000xxxx garbage
// s->cb  reads flash word[2]  -> initial-SP high bits, e.g. 0x24000000 garbage
// s->flags reads flash word[0]-> initial SP value
s->cb(s->id);   // branch-and-link to a garbage "address" 0x2400_0000-ish
```

- The bogus `cb` value is a plausible-looking data address (e.g. `0x24000000` / `0x2000xxxx`), which is **not executable memory** (code/XN region, or SRAM without execution). So the `blx`/`bx` to that address triggers a **second fault**: an instruction-access/execution violation → `UFSR.IACCVIOL` / `INVPC`-class **UsageFault** (or a bus error, depending on the region) — again likely escalated to HardFault via `HFSR.FORCED`, but with a **different signature**: PC now points at the garbage target, BFAR/CFSR reflect the *instruction* fetch failure, and the original offending access (`s->cb` load) left no trace at all.
- Alternatively, if the garbage "address" happens to land in executable memory, you get **arbitrary code execution from random flash contents** — undefined behavior that may corrupt state, run away, or appear to "work" until it doesn't.

**Moral:** the same NULL-pointer bug is *safer* on this target (it faults precisely at the bad load, with BFAR pinning the evidence) than on an STM32F4 with boot/memory aliasing (where the load succeeds and the corruption surfaces later, elsewhere, with misleading symptoms). This is also a classic argument for keeping aliases disabled (or validating pointers before dereference) — aliasing turns deterministic crashes into nondeterministic ones.

---

## Summary

| Question | Answer |
|---|---|
| HFSR | `FORCED` (bit 30): a maskable fault escalated to HardFault |
| CFSR | Bus-fault status `0x82`: `PRECISERR` + `BFARVALID` — precise data bus error, BFAR valid (`MMFSR`/`UFSR` clean) |
| Root cause | `sensor_poll(NULL)`; `ldr r3,[r0,#8]` read `s->cb` at `0x00000008` (unmapped region), matching BFAR |
| Caller | Stacked LR `0x08001B21` (thread mode → real return address) minus Thumb bit → `0x08001B20`; resolve with `addr2line -e firmware.elf 0x08001B20` |
| HardFault not BusFault | BusFault was disabled (`SHCSR.BUSFAULTENA=0`), so its activation escalated to HardFault — hence `HFSR.FORCED`; CFSR still preserves the underlying BusFault evidence |
| STM32F4 with 0x00000000 alias | No fault on the load: `0x00000008` reads flash (initial-SP word). Result: silent garbage `s->id`/`s->cb`, then a wild branch to a non-executable/garbage address → UsageFault/bus fault (likely escalated HardFault) or arbitrary execution — a later, more confusing failure |