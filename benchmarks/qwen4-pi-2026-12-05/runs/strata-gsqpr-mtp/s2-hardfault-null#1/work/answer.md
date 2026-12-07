# HardFault Post-Mortem

## 1. Decoding the fault status registers

### HFSR = 0x40000000

| Bit | Field | State |
|-----|-------|-------|
| 31 | `FORCED` | **1** — the current exception is a HardFault that was *forced*: some other exception (here, a BusFault) occurred while BusFault handling was disabled, so it was escalated to HardFault. |
| 30 | `VECTTBL` | 0 — not a vector-table read fault. |
| 29 | `DEBUGEVT` | 0 — not caused by debug event. |

So HFSR tells us only that HardFault is a *proxy* — the real fault is recorded in CFSR.

### CFSR = 0x00008200

CFSR splits into MMFSR (bits 0–7), BFSR (bits 8–15), UFSR (bits 16–31).
`0x8200 = 0b1000_0010_0000_0000`, i.e. bits 9 and 15:

| Bit | Field | State |
|-----|-------|-------|
| 15 | `BFARVALID` (BFSR) | **1** — the address in BFAR is valid. |
| 9  | `PRECISERR` (BFSR) | **1** — a **precise data bus error**: the faulting access is exactly identified (PC and BFAR both accurate). No imprecise ambiguity. |
| all others | MMFSR / rest of BFSR / UFSR | 0 — no memory-management fault, no stack error, no usage fault. |

BFAR = 0x00000008 confirms the offending access: a data read at address 0x00000008.

## 2. Root cause and finding the caller

### Root cause

`sensor_poll` was called with `s == NULL`:

```c
typedef struct { uint32_t id; uint32_t flags; void (*cb)(uint32_t); } sensor_t;
// offsets: id=0, flags=4, cb=8
void sensor_poll(sensor_t *s) { s->cb(s->id); }
```

- The stacked R0 = 0x00000000 is `s` (first argument register at entry).
- The faulting instruction `ldr r3, [r0, #8]` reads `s->cb` at address `R0 + 8 = 0x00000008`, matching BFAR = 0x00000008 exactly.
- This is the classic NULL-pointer struct dereference: on Cortex-M there is nothing mapped at 0x00000008, so the bus returns an error → precise data bus error (`PRECISERR`), escalated to HardFault (`FORCED`).

Typical upstream culprits: a sensor handle that failed to initialize/init, a `calloc`/`malloc` returning NULL that was passed straight in, or a static/const table entry left zeroed.

### Finding the caller

The stacked frame on exception entry gives the caller directly:

- `PC = 0x08001A3C` — the exact faulting instruction (`sensor_poll`'s `ldr`), valid because the fault is *precise*.
- `LR = 0x08001B21` — the return address from `sensor_poll`. Clear bit 0 (it's the Thumb bit): the call site is at **0x08001B20 − 4 … 0x08001B20** (i.e., the `bl sensor_poll` instruction sits just before the return address; disassemble a few bytes below 0x08001B20 to see it).
- `xPSR = 0x21000000` — just the Thumb state bit; IPSR was 0 at fault time (not nested in another exception), so the LR on the stack is the genuine caller link.

So: disassemble flash around `0x08001B20` to find the `bl` to `sensor_poll`, then look at where the `sensor_t*` argument came from (trace R0 back through the caller, then repeat the LR-unwind up the call chain if needed). If the compiler inlined `sensor_poll`, the `ldr` at 0x08001A3C is in the caller itself and you unwind one frame further up using the stacked frame.

Quick way to pin it down: `arm-none-eabi-objdump -d firmware.elf` and locate `0x08001B20`, or in a debugger: `info symbol 0x08001B20` (subtract the Thumb bit first).

## 3. Why HardFault and not BusFault?

By default at reset, the BusFault exception is **disabled** (`SCB->SHCSR.BUSFAULTENA = 0`). ARMv7-M rules state that any enabled-configured exception that cannot be taken (because its handler/enable is off) is escalated to HardFault. Since the precise data bus error (BFSR) occurred with BusFault handling disabled, the core set `HFSR.FORCED = 1` and took the HardFault vector instead.

The underlying fault is still fully reported in CFSR (`PRECISERR | BFARVALID`) and BFAR — that's exactly why we can diagnose it precisely. HardFault here is just the container. (If `BUSFAULTENA` had been 1, the same access would have delivered a BusFault with the identical CFSR/BFAR state.)

## 4. Would the same bug fault on an STM32F4 with flash aliased at 0x00000000?

**No — it would not fault at the load.** On STM32F4 the flash controller aliases flash at address 0x00000000, so `ldr r3, [r0, #8]` with `r0 = 0` reads the word at flash offset 8 — a legal bus access. No BusFault, no HardFault at the load. Instead you get **silent corruption / undefined behavior**:

- You read whatever is programmed in flash at offset 8 (typically the vector table's initial SP value, or `0xFFFFFFFF` if that word is erased).
- `r3` = that garbage; `sensor_poll` then does `blx r3` (indirect call through `s->cb`) to a bogus address:
  - If the word is `0xFFFFFFFF` (erased flash): the PC becomes 0xFFFFFFFF, an unmapped region → instruction fetch bus error. This would fault (likely escalated HardFault), but now **imprecise or at a shifted PC**, so the stacked PC may not point at the `blx` — much harder to debug than today's precise fault.
  - If the word contains a plausible-looking code/data address (e.g. the initial stack pointer, ~`0x2000xxxx`, which is not executable): you jump into RAM or random code and execute garbage → undefined instruction / INVSTATE usage fault → HardFault at a confusing location, or worse, silently executing wrong code.
  - If the word happens to be a valid flash address, you quietly call the wrong function with the wrong arguments — **no fault at all**, just data corruption that may be discovered much later, far from the cause.

So on the F4 the NULL check is skipped by hardware, and the bug turns from a *deterministic, precisely-located fault* into *silent memory corruption or a misattributed fault* — strictly harder to debug.

**Lesson:** don't rely on the hardware to catch NULL dereferences. Guard at the API boundary:

```c
void sensor_poll(sensor_t *s) {
    if (s == NULL || s->cb == NULL) return;  /* or assert */
    s->cb(s->id);
}
```

Or enable BUSFAULT/MEMFAULT handlers (`SCB->SHCSR |= SCB_SHCSR_BUSFAULTENA_Msk;`) plus an `__attribute__((section(".isr_busfault")))` handler that logs `CFSR`/`BFAR` — so even on chips where low addresses are mapped, bus/usage faults are reported precisely instead of escalating blindly to HardFault.
