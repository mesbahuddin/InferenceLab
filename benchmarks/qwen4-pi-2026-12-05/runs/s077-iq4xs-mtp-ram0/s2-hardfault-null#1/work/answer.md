# HardFault post-mortem

## 1. Decoding the fault registers

### HFSR = 0x40000000

| Bit | Field | Value | Meaning |
|-----|-------|-------|---------|
| 31 | `DEBUGEVT` | 0 | — |
| **30** | **`FORCED`** | **1** | A *configurable* fault (BusFault, or MemManage) was **forced to escalate to HardFault** because its handler/enable was not active. |
| 1 | `VECTTBL` | 0 | Not a vector-table read error. |
| 0 | `UNDDEF` | 0 | Not an undefined-instruction fault. |

So the HardFault is **not the primary fault** — it is an escalated one (see §3).

### CFSR = 0x00008200

`CFSR` = `MMFSR` (bits 7:0) + `BFSR` (bits 15:8) + `UFSR` (bits 31:16).

- `MMFSR` = 0x00 → no MemManage fault (MPU passed; note there is no MPU here anyway).
- `UFSR` = 0x0000 → no usage fault (no undefined instruction, no bad register, no unaligned access, no divide by zero).
- `BFSR` = 0x8200:

| Bit | Field | Value | Meaning |
|-----|-------|-------|---------|
| **15** | **`BFARVALID`** | **1** | The contents of `BFAR` are a valid faulting address. |
| **9** | **`IBUSERR`** | **1** | The bus controller returned an **error response for an access issued on the instruction/prefetch side of the bus** (external bus error, not an internal MPU/permission violation). The address it happened at is in `BFAR`. |
| 8 | `PRECISERR` | 0 | (This particular core reported the error via the I-bus-error flag rather than the precise-data-error flag, but the effect is the same: the slave at the target address returned an error / nothing is mapped there.) |

Consistency check with the stacked state:

- Faulting instruction: `ldr r3, [r0, #8]` (a **read** at `PC = 0x08001A3C`)
- Stacked `R0 = 0x00000000` → effective address `= R0 + 8 = 0x00000008`
- `BFAR = 0x00000008` ✔ — exact match. This is a **precise** fault at the load, in `sensor_poll`, reading a field of a struct through a **NULL pointer**.

## 2. Root cause and finding the caller

**Root cause:** `sensor_poll()` was called with `s == NULL` (stacked `R0 = 0x00000000` is the `this`/first-argument register at function entry). The source is:

```c
typedef struct { uint32_t id; uint32_t flags; void (*cb)(uint32_t); } sensor_t;
void sensor_poll(sensor_t *s) { s->cb(s->id); }
```

`s->cb` lives at offset **8** in `sensor_t` (id: 0, flags: 4, cb: 8). The compiler loads `s->cb` first (`ldr r3, [r0, #8]`), so the very first instruction faults while reading address `0x00000008` — exactly what `BFAR` and the stacked `R0` show. Nothing is mapped at `0x00000000–0x00FFFFFF` on this part, so the bus returns an error response.

**Finding the caller** — via the **stacked `LR`** (`0x08001B21`):

1. `sensor_poll` is a leaf function that never pushed `LR`, so the stacked `LR` is the **return address** into the caller. `LR` was captured as an address with the Thumb bit set (odd value), so the actual instruction is at `0x08001B21 - 1 = 0x08001B20` — this is the instruction *after* the `BL`/`BLX` (LR = return address, i.e. PC of the next instruction).
2. Disassemble backward from `0x08001B20` to find the `BL sensor_poll` that targeted this call site.
3. Look at how `R0` was set up before that `BL` — you will find it loaded with `0` or with a pointer that failed to initialize (e.g. a sensor handle that was never registered / an unchecked `malloc`/lookup result).
4. If frames are nested, walk further: check whether `sensor_poll`'s caller pushed `{R4–LR}` on the stack (standard Cortex-M prologue), then read the next stacked `LR` from that stack memory. (`xPSR = 0x21000000` → IPSR bits 0:8 = 0, so the fault came from thread mode with EPSR bit 24 (big-endian/`0x2100_0000` flags) set — a normal exception frame layout applies.)

Typical fixes: check `s != NULL` (or better, eliminate the NULL path), and enable `PRECISERR`/`BUSFAULT` diagnostics so the exact instruction faults instead of escalating (see §3).

## 3. Why HardFault instead of BusFault?

A precise bus fault was correctly detected (`BFARVALID = 1`, `BFAR` valid), but the escalation is confirmed by **`HFSR.FORCED = 1`**: `FORCED` is set only when a configurable fault becomes a HardFault because it was **not enabled** (or, for MemManage, had no handler / was disabled while the base priority blocked it).

Concretely: `SCB->SHCSR` has `USGFAULTENA`, `BUSFAULTENA`, `MEMFAULTENA` bits, all **cleared by default after reset**. If `BUSFAULTENA == 0`, any BusFault is automatically escalated to HardFault. So the sequence was:

1. `ldr r3, [r0, #8]` with `r0 = 0` → bus error at `0x00000008` → BusFault exception, `BFARVALID` latched.
2. `SHCSR.BUSFAULTENA = 0` → BusFault never taken → escalated to HardFault, `HFSR.FORCED` set.
3. HardFault is always enabled and has priority -1, so it wins.

(Alternative cause of `FORCED`: BusFault *was* enabled but occurred at a priority at which it's masked, e.g. from an ISR at equal-or-lower priority, or during exception entry/exit. On a plain `main()`-context bug the overwhelmingly common cause is simply `BUSFAULTENA = 0`.) Enabling BusFault (and/or MemManage) in `SHCSR` would have given you a `BusFault` handler where `CFSR.BFSR`, `BFAR` and the stacked frame let you pinpoint the exact instruction — the usual recommendation for fault diagnostics on Cortex-M.

## 4. Same bug on an STM32F4 (flash aliased at 0x00000000)?

**No, it would not fault — which is worse.** On STM32F4, depending on boot mode, the flash at `0x08000000` is aliased at `0x00000000`, so address `0x00000008` is a **valid, readable address**: it's flash word 2, i.e. offset 8 in the vector table — the **reset vector** (reset handler address).

What happens instead:

- `s->id` = word at `0x00000000` = the **initial MSP value** from the vector table (e.g. `0x20020000`) — used as garbage argument data.
- `s->flags` = word at `0x00000004` = initial `PC` (main address).
- `s->cb` = word at `0x00000008` = the **reset handler address** from the vector table — which the CPU happily loads into `r3` and then branches to via the indirect call `cb(id)`.

So instead of a crash, the MCU **silently jumps to the reset handler with `R0` = garbage**, i.e. it **re-runs startup**: clocks/relocations re-initialized, `main()` runs again from the top (or, depending on what the reset handler assumes about the stack, misbehaves). The result is a subtle **reset-loop / state-corruption bug** — the system reboots itself with no fault flags set, no `HardFault`, no `BFAR` evidence — which is far harder to diagnose than the crash you get on the non-aliased part.

This is a classic reason to *not* rely on the 0x00000000 alias for NULL-pointer "protection": it converts loud, precise failures into silent, spooky action-at-a-distance ones.