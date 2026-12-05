# HardFault post-mortem

## 1. Decoding the fault status registers

### HFSR = 0x40000000

```
HFSR bit layout (CMSIS core_cm4.h):
  bit 31: 0            (reserved)
  bit 30: VECTTBL      (0x40000000)  <-- SET
  bit 1:  FORCED       (0x00000002)  (not set)
```

- **VECTTBL (bit 30)**: the HardFault was caused by a bus error on an
  instruction *fetch of the exception vector table* — i.e. a bus error occurred
  while the core was performing exception (pre)stacking / vector read, rather
  than on the original faulting instruction itself.

Note: a bus fault that is *promoted* to HardFault normally sets **FORCED
(bit 1, 0x00000002)** in HFSR. The captured value 0x40000000 sets only VECTTBL.
Both encodings point the same direction here: the original imprecise/vector-read
bus error was *escalated* into a HardFault, and the stacked frame (PC/LR/xPSR)
describes the context of the original faulting access, which the CFSR below
pinpoints precisely.

### CFSR = 0x00008200

```
CFSR layout: MMFSR bits[7:0] | BFSR bits[15:8] | UFSR bits[31:16]

0x00008200:
  MMFSR: 0x00        -> no MemManage fault
  BFSR:  0x0200
    bit 9:  PRECISERR (0x00000200)  <-- SET: precise bus error on a data access
    bit 15: BFARVALID (0x00008000)  <-- SET: BFAR holds the faulting address
  UFSR:  0x0000      -> no usage fault
```

- **PRECISERR**: the bus error was reported precisely — BFAR is guaranteed to
  contain the exact address of the offending data access (no imprecision from
  write buffers/AXI bridges).
- **BFARVALID**: `BFAR = 0x00000008` is the exact address that faulted.

Cross-check with the disassembly:

```
PC = 0x08001A3C:  ldr r3, [r0, #8]    with R0 = 0x00000000  ->  access to 0x00000008
BFAR = 0x00000008                                       matches exactly
```

## 2. Root cause and finding the caller

**Root cause: a NULL-pointer dereference.** `sensor_poll()` was called with
`s == NULL`. The compiler laid out `sensor_t` as:

```c
typedef struct {
    uint32_t id;          // offset 0
    uint32_t flags;       // offset 4
    void (*cb)(uint32_t); // offset 8
} sensor_t;
```

so `s->cb` is the load `ldr r3, [r0, #8]` at PC=0x08001A3C with `R0=0`.
Reading address `0x00000008` hits no implemented memory on this device
(nothing is mapped at 0x00000000–0x00FFFFFF) → precise bus error, recorded in
BFAR as 0x00000008.

The bug is in the *caller*, not in `sensor_poll`: it passed NULL (an
uninitialized/failed sensor handle — e.g. a driver that returns NULL on open
and whose result was not checked).

**Finding the caller** — use the stacked exception frame:

- Stacked `LR = 0x08001B21`. In Thumb state, a stacked return address has
  bit 0 set (it encodes `EXC_RETURN`-adjacent Thumb bit). The true return
  address is `LR & ~1 = 0x08001B20`.
- Look up 0x08001B20 in the ELF/map file (`arm-none-eabi-addr2line -e
  firmware.elf 0x08001B20` or the linker map / disassembly). That tells you
  which function called `sensor_poll`, and the instruction at that address
  shows which argument register held the NULL.
- Walk further up the chain if needed: each nested exception/handler frame
  stacks its own LR, so repeatedly subtract-frame + `addr2line` reconstructs
  the full call path. Stacked `xPSR = 0x21000000` (EPSR.T = 1) confirms
  Thumb state, consistent with the `LR|1` encoding.

## 3. Why HardFault instead of BusFault?

On Cortex-M4, a precise bus error (BFSR.PRECISERR) is delivered to the
**BusFault** handler only if the debugger/bus-fault handling is configured for
it; otherwise it escalates to HardFault. Escalation happens when:

1. **BusFault is not enabled** (`SHCSR.BFEN = 0`, the reset default). If no
   BusFault handler is installed/needed, firmware leaves BFEN cleared, so a
   bus error has no exception to go to and is forced into HardFault (this
   normally also sets HFSR.FORCED).
2. Escalation from an active exception (a second fault while already faulting).
3. An **imprecise** bus error (write-buffer/AXI delayed response), which is
   inherently uncontainable and always escalates.

Here the original error was a bus error on address 0x8. Since the BusFault
handler was not enabled, the core promoted it to the always-enabled HardFault
— which is what captured the R0/PC/LR/xPSR frame and the CFSR status. In short:
*the CPU tried to hand a BusFault to a handler that wasn't there, so HardFault
became the catch-all*. (Enabling `SCB->SHCSR |= SCB_SHCSR_BUSFAULTENA_Msk`
would have delivered this to `BusFault_Handler` with the same PRECISERR/BFAR
information, and — being precise — even allowed a clean recovery/report.)

## 4. Would the same bug fault on an STM32F4 (flash aliased at 0x00000000)?

**No — it would not fault. It would do something worse: silently execute the
wrong code.**

On STM32F4 the internal flash is aliased at both 0x00000000 and 0x08000000, so
address 0x00000008 is a valid read: it maps to flash offset 8, i.e. the third
word of the vector table. Reading `0x00000008` returns a *vector table entry*,
not garbage-bus data:

```
0x00000000: initial MSP value      -> s->id    (a RAM address, e.g. 0x2001xxxx)
0x00000004: Reset_Handler address  -> s->flags (a code address, e.g. 0x08000xxx|1)
0x00000008: NMI_Handler address    -> s->cb    (a code address!)
```

So `s->cb` would load a **valid code address** (the NMI vector), and the very
next step of `sensor_poll` — the indirect call — would branch to
`NMI_Handler` with `s->id` (a stack-top RAM value) as its argument:

```c
s->cb(s->id);   // instead of faulting: calls NMI_Handler(0x2001xxxx)
```

The result is silent corruption: the NMI handler (which expects no arguments)
runs, returns, and execution continues at whatever the compiler assumed came
next — effectively an uncontrolled control-flow transfer with a bogus
argument. Depending on what NMI_Handler does it may hang, return into nonsense,
or corrupt state, and the failure may surface far away from its cause or not at
all (a Heisenbug) instead of an immediate, diagnosable HardFault.

This is the classic argument for the "NULL dereference must fault" design
(leave 0x00000000 unmapped, or use an MPU region / `BOR`-style guard): on
devices without the alias, the same bug produces a precise, recoverable,
easily-localized fault (as in parts 1–3), whereas the alias hides the bug
behind plausible-looking memory.

### Takeaway fixes

```c
void sensor_poll(sensor_t *s) {
    if (s == NULL || s->cb == NULL) return;   // defensive check (or assert)
    s->cb(s->id);
}
```

and/or enable BusFault (`SCB->SHCSR |= SCB_SHCSR_BUSFAULTENA_Msk`) so NULL
dereferences land in a BusFault handler with PRECISERR + BFAR instead of a
generic HardFault.