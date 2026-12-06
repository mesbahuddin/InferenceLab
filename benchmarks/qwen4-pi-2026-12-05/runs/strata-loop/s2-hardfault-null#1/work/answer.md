# HardFault Post-Mortem

## 1. Decoding the fault status registers

### HFSR = 0x40000000

| Bit | Field | Value | Meaning |
|-----|-------|-------|---------|
| 30 | `FORCED` | 1 | A fault was **escalated** (forced) into a HardFault. This bit is set by the hardware when a configurable fault (BusFault, or a MemManage fault whose configuration makes it non-configurable) is routed to the HardFault handler instead of its own handler. |
| 1 | `VECTTBL` | 0 | No exception/vector-table read error. |
| 0 | `DFS` | 0 | No debug (DFSR) fault. |

### CFSR = 0x00008200

`0x8200 = 0x0200 | 0x8000`, both bits in the **BFSR** (BusFault Status) field, bits 8–15:

| Bit | Field | Value | Meaning |
|-----|-------|-------|---------|
| 15 | `BFARVALID` | 1 | The contents of **BFAR are valid** — the fault address in BFAR is trustworthy. |
| 9 | `PRECISERR` | 1 | **Precise bus error**: the faulting bus transaction corresponds *exactly* to the instruction at the stacked PC. The core stalled the write-buffer / precisely attributed the error to this load. |
| others (`IBUSERR`, `IMPRECISERR`, `UNALIGNED`, stack/memory-manage/usage bits) | | 0 | Not set. |

Corroborating state: `BFAR = 0x00000008`, stacked `R0 = 0x00000000`, and the faulting instruction `ldr r3, [r0, #8]` — a load from `0x0 + 8 = 0x00000008`, exactly BFAR.

## 2. Root cause and finding the caller

**Root cause: a NULL pointer dereference.** `sensor_poll()` was called with `s == NULL`. The compiler laid out `sensor_t` as `{id @0, flags @4, cb @8}`, so `s->cb(s->id)` compiles to loading the callback pointer at offset 8: `ldr r3, [r0, #8]` with `R0 = s = 0`. That read of address `0x00000008` — in the region where this part has **no memory mapped at all** (nothing is at 0x00000000–0x00FFFFFF on this device) — returns a bus error, not data.

**Finding the caller.** Because the fault is *precise* (`PRECISERR=1`), the stacked context is exact: stacked PC (0x08001A3C) is the faulting instruction, and the **stacked LR is the return address into the caller**.

- LR = `0x08001B21`. This is a Thumb return address (bit 0 = 1 is the Thumb marker).
- Mask off bit 0: caller code is at **0x08001B20**.
- Look 0x08001B20 up in the linker `.map` file / `arm-none-eabi-objdump -d` listing / disassembly around that address: the instruction just before it is the `bl sensor_poll` (or the `BLX`/`BX` to a function pointer), and the enclosing function symbol is the caller.
- Then inspect the caller's frame (it may have its own `sensor_t*` variable set to NULL, e.g. a failed `malloc`/lookup that wasn't checked) to see *why* `s` was NULL.

```c
void sensor_poll(sensor_t *s) {
    // No NULL check: s == NULL -> ldr r3, [r0, #8] reads 0x00000008 -> bus fault
    s->cb(s->id);
}
```

Fix: validate at the entry point (and audit all call sites):

```c
void sensor_poll(sensor_t *s) {
    if (s == NULL) return;           /* or assert / error propagate */
    if (s->cb != NULL) s->cb(s->id); /* callback presence is a separate question */
}
```

## 3. Why HardFault instead of BusFault?

A BusFault only gets taken as its own exception if it is **enabled and at a lower (higher-priority-number) escalation level than HardFault**. Per the Cortex-M4 fault model, a configurable fault is forced into HardFault (setting `HFSR.FORCED`) when any of these hold:

1. The BusFault exception is **not enabled** (`SHCSR` bit 16, `BUSFAULTENA = 0`) — the default after reset, unless the RTOS/startup code enables it.
2. The BusFault **priority equals HardFault's priority**, so the hardware can't take it separately.
3. The fault occurs while the core is already inside a fault handler (that would be a lockup/escalation case).

Here `PRECISERR` and `BFARVALID` are recorded (so the bus fault definitely *happened* and was precise), but the exception was delivered as a HardFault with `HFSR.FORCED = 1`. On this system that means case (1): **BusFault was never enabled** (or was at HardFault priority), so the bus fault escalated to HardFault. HardFault is enabled and has the highest exception priority by default, so it always has somewhere to land.

## 4. Same bug on an STM32F4 with flash aliased at 0x00000000?

On an STM32F4, when boot pins select flash boot, the flash at 0x08000000 is **aliased (mirrored) at 0x00000000** — the first 512 KB (actually the whole flash is aliased in the memory map) is visible at 0x00000000. So the address `0x00000008` **is mapped**: it aliases flash word at `0x08000008`.

**The same bug would NOT fault.** Instead:

- `ldr r3, [r0, #8]` succeeds and reads the word at flash `0x08000008` — the **second entry of the vector table: the initial Main Stack Pointer value** (typically something like `0x20020000` on an STM32F42x/43x, or `0x2000xxxx` range in RAM).
- `s->id` similarly reads flash `0x08000000` = initial `SP`... precisely, offset 0 is the initial SP itself, so `id` gets the low 32 bits of the initial MSP as well.
- Then `s->cb(s->id)` does `BLX`/`BX` to the "callback pointer" = the initial MSP value, e.g. `0x20020000` — an **address in SRAM** (or any garbage), with bit 0 = 0, i.e. a non-Thumb-aligned target.

Consequences:
- Branching to an SRAM address executes whatever bytes happen to be in RAM (garbage, since RAM there is likely zero-filled → `movs r0, #0` sled → runs off into the zero region, which on many parts also faults).
- The jump to a halfword-aligned (bit 0 clear) address immediately raises an **INVPC / INVSTATE UsageFault** — and since UsageFault is also disabled by default, that too escalates to **HardFault**, but now as an *instruction fetch* error (`IBUSERR`/`INVSTATE`), likely **imprecise** in timing terms and with completely different (and misleading) registers.

So the aliasing converts an *early, precise, easy-to-diagnose* NULL-dereference fault into a *delayed, corrupting, non-NULL-safe failure mode*: the code silently reads vector-table contents as sensor data (wrong `id` passed as if valid in the "best" case where cb happened to point somewhere sane) and then jumps to garbage. This is exactly why relying on the 0x00000000 alias to paper over NULL dereferences is dangerous — the bug becomes intermittent, data-corrupting, and much harder to debug. Aliasing also isn't guaranteed: if boot is from RAM or system memory (different BOOT pin config), 0x00000000 is not flash and you get the original precise bus fault.

## Summary

| Item | Value |
|------|-------|
| Fault | Precise bus error reading `0x00000008` (`BFARVALID`, `PRECISERR`) |
| Cause | `sensor_poll(NULL)` → `ldr r3, [r0, #8]` with R0 = 0; address unmapped on this part |
| Escalation | BusFault not enabled / at HF priority → `HFSR.FORCED = 1`, delivered as HardFault |
| Caller | Stacked LR `0x08001B21`, mask Thumb bit → `0x08001B20`, resolve symbol via map file / disassembly |
| On STM32F4 alias | No immediate fault; reads vector-table word (initial MSP) as `cb`, then branches to garbage in SRAM → UsageFault (INVSTATE/INVPC) → escalated HardFault, with far more confusing symptoms |