# Cortex-M4 HardFault Post-Mortem

## 1. Decoding the fault registers

### HFSR = 0x40000000

| Bit | Field | Meaning |
|-----|-------|---------|
| 30 (`FORCED`) | HFSR.FORCED | A configurable fault was **escalated (forced)** into a HardFault. The real fault details live in `CFSR`; HFSR itself carries no fault of its own here. (Bits 0–2 `VECTTBL`, `DEBUGEVT`, `DEBUGEVT` are clear, so this isn't a fault-during-exception or debug event.) |

### CFSR = 0x00008200

0x00008200 = bit 9 + bit 15, which fall in the **BFAR status register (BFSR)** field (bits 8–15):

| Bit | Field | Meaning |
|-----|-------|---------|
| 9 (`PRECISERR`) | `CFSR.PRECISERR` | **Precise data bus error** — the bus error was reported synchronously *on the access that caused it*. BFAR holds the exact offending address (no ambiguity, safe to trust). |
| 15 (`BFARVALID`) | `CFSR.BFARVALID` | The value in `BFAR` is valid: **BFAR = 0x00000008** is the exact address that faulted. |

Nothing is set in MMFSR (bits 0–7, MemManage) or UFSR (bits 16–31, UsageFault), so MPU and instruction-usage checks are not implicated.

Summary: **a precise bus error reading address `0x00000008`, which the bus could not decode, forcibly escalated to HardFault.**

## 2. Root cause and finding the caller

### Root cause

The faulting instruction is `ldr r3, [r0, #8]`, which in

```c
typedef struct { uint32_t id; uint32_t flags; void (*cb)(uint32_t); } sensor_t;

void sensor_poll(sensor_t *s) { s->cb(s->id); }
```

is the load of `s->cb` (offset 8). The stacked `R0 = 0x00000000`, and BFAR = 0x00000008 = `R0 + 8`. So **`sensor_poll()` was called with a NULL `sensor_t *`** — the compiler ordered the `cb` load first (it's needed for the call), producing the NULL-pointer dereference at address 8. `PC = 0x08001A3C` is inside `sensor_poll`; `LR = 0x08001B21` is the return address from the call.

### Finding the caller

Because the fault is **precise** (`PRECISERR | BFARVALID`), the stacked state is exact and the chain is trustworthy:

1. `LR` was stacked because the fault happened inside a normal function call frame in thread mode (`xPSR = 0x21000000` → IPSR = 0, Thumb state, so LR holds a real return address with the Thumb bit set).
2. Mask off the Thumb bit: caller return address = `0x08001B21 & ~1 = 0x08001B20`.
3. Disassemble backwards from `0x08001B20` in flash; the `BL sensor_poll` instruction sits just before it (within ±16 MB). That `BL` identifies the call site — i.e., the function that passed NULL (or an uninitialized/un-set `s`) into `sensor_poll()`.
4. To go further up the chain, walk the stacked frame: the caller's saved `R0–R3`, `R12`, `LR`, `PC`, `xPSR` live on the stack at the exception entry frame (or at `{SP}` per the calling convention's stack frame), letting you reconstruct the grandparent call and the local variable that should have held a valid `sensor_t *` (e.g., a failed `malloc`/lookup that wasn't NULL-checked).

In short: **`LR` (minus the Thumb bit) points directly at the call site; the NULL came from the caller's setup of `s`.**

## 3. Why HardFault instead of BusFault?

A precise bus error would normally be taken as a **BusFault** (exception 13), but it only is if BusFault is *enabled*. Here it escalated, which is exactly what `HFSR.FORCED = 1` records: the fault was **forced** into HardFault. The usual reasons:

- **BusFault is not enabled** in `SCB->SHCSR` (`BUSFAULTENA`, bit 16, is clear). When a configurable fault is enabled-off, the escalation path is: MemManage-off → BusFault → HardFault. This is the most common cause, especially on minimal startup code where only the default handlers exist.
- (Less likely here) the fault occurred while already handling an exception, or a previous fault/lockup was in progress — ruled out because the fault arose from a plain `ldr` in thread mode with IPSR = 0.

HardFault is "unavoidable": it is enabled by default and cannot be disabled, guaranteeing the core always traps into *some* handler rather than continuing with undefined behavior. So the correct fix in the debugger is to read `CFSR`/`BFAR` (as done above), and optionally enable BusFault (`SCB->SHCSR |= SCB_SHCSR_BUSFAULTENA_Msk;`) in production so future bus errors arrive with the exact PC and a dedicated handler.

## 4. Same bug on an STM32F4 where flash is aliased at 0x00000000?

**No, it would almost certainly not fault at the load** — and that's worse.

On an STM32F4 (when booting from main flash), the flash at `0x08000000` is aliased to `0x00000000`. So `ldr r3, [r0, #8]` with `r0 = 0` becomes a **perfectly legal read of physical flash byte-offset 8** — the memory is mapped, so there is no bus error.

What happens instead is **silent corruption leading to an unpredictable crash**:

- `s->cb` is loaded from flash offset 8 — some arbitrary constant stored in your program image (an interrupt-vector-table entry, a literal, etc.), not a valid function pointer.
- `sensor_poll` then executes `blx`/`bx` to that garbage address. Possible outcomes:
  - If the garbage value has bit 0 = 0 (not Thumb-aligned) → **`INVPC` UsageFault** (`CFSR` bit 18) on the branch, escalating to HardFault if UsageFault is disabled.
  - If the garbage value happens to be an odd, in-flash address → **wild execution into the middle of code or data** (flash read as instructions). The program may wander, corrupt RAM/peripherals, or run for a while before eventually touching an unmapped region (e.g., `0x2000_xxxx` past RAM, or the `0xE000_xxxx`/peripheral holes) → BusFault/prefetch fault at some *unrelated* PC, far from the original bug.
  - If the "call" happens to hit a semihosting/debug region or a valid routine, side effects occur with `s->id` read from flash offset 0 as the argument.

So on the aliased part the NULL check *masks* the bug instead of catching it: the fault is deferred and relocated (INVPC or a spurious bus fault at an unrelated address), and the post-mortem is much harder. This is precisely why embedded parts often provide **NULL-deref protection**: either leaving `0x00000000` unmapped (as in the system described in this task) or configuring `0x00000000` as an SRAM/ECC region that traps, so that `p == NULL` bugs like this one die immediately and precisely at the offending instruction with `R0 = 0` and a trustworthy `LR`.

The correct fix in either case is the same: validate the pointer before use.

```c
void sensor_poll(sensor_t *s)
{
    if (s == NULL) {
        return; /* or log / assert */
    }
    s->cb(s->id);
}
```

(And ideally the caller should not be able to pass NULL in the first place — check whatever lookup/registration produces the `sensor_t *`.)