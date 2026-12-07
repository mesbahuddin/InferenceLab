# HardFault Post-Mortem

## 1. Decoding HFSR and CFSR

### HFSR = 0x40000000 (bit 30 only)

| Bit | Field | State | Meaning |
|----:|-------|-------|---------|
| 31 | DEBUGEVT | 0 | No debug event. |
| **30** | **VECTTBL** | **1** | **Bus fault on a vector-table read during exception processing.** A fault occurred while the core was fetching exception vector entries / performing exception entry, i.e. this is (part of) a *chained* fault, not just the original one. |
| 1 | FORCED | 0 | The HardFault was not raised because a lower-priority fault was escalated with `FORCED` set — consistent with VECTTBL: the core faulted *during* exception handling itself. |

### CFSR = 0x00008200 (bits 9 and 15)

CFSR splits into MMFSR (bits 0–7), BFSR (bits 8–15), UFSR (bits 16–31). `0x8200` touches only the BFSR:

| Bit | Register.Field | State | Meaning |
|----:|----------------|-------|---------|
| **9** | **BFSR.PRECISERR** | **1** | **Precise data access bus error** — the fault is attributable to one specific instruction (the `ldr` at PC). |
| **15** | **BFSR.BFARVALID** | **1** | **BFAR holds the faulting address** — here `BFAR = 0x00000008`. |

No MMFSR or UFSR bits are set, so this is not an MPU violation, an unaligned access, a DIV-by-zero, or a stack overflow.

## 2. Root cause, and how to find the caller

**Root cause: a NULL (or otherwise zeroed) `sensor_t *` passed into `sensor_poll()`.**

The struct layout on 32-bit ARM is:

```c
typedef struct {
    uint32_t id;             // offset 0
    uint32_t flags;          // offset 4
    void (*cb)(uint32_t);    // offset 8
} sensor_t;

void sensor_poll(sensor_t *s) { s->cb(s->id); }
//                              ^ compiled as: ldr r3, [r0, #8]  (load cb)
//                                            followed by ldr r1, [r0] ; blx r3
```

R0 = 0x00000000, so `ldr r3, [r0, #8]` reads address **0x00000008**. Nothing is mapped in
0x00000000–0x00FFFFFF, so the bus returns an error → **precise bus fault** (PRECISERR,
BFAR = 0x8 = offsetof(sensor_t, cb)). Everything else in the register dump is consistent:
PC points at the faulting `ldr`, and the stacked xPSR has the Thumb bit (bit 24 region,
T=1) set as expected.

**Finding the caller:** exception entry stacks the pre-exception LR, which is the *return
address* into the caller of `sensor_poll`. So:

- Stacked LR = `0x08001B21`. The low bit is the Thumb indicator, not part of the address.
- Actual caller return address = `LR & ~1` = **`0x08001B20`**.
- Map that address back to source:
  - `arm-none-eabi-addr2line -e firmware.elf -f -C 0x08001B20` → function + source line, or
  - `arm-none-eabi-objdump -d firmware.elf` / `nm` → find the symbol containing that address.
- The instruction *before* 0x08001B20 is the `bl`/`blx` to `sensor_poll`, so disassembling
  one or two instructions back shows which pointer variable was passed. Audit that caller
  for the path where it passes NULL (e.g. a failed lookup not checked before calling
  `sensor_poll(s)`).

Caveats: if the caller's frame was optimized (tail call / inlining), LR may point further up
the chain; then unwind using the stacked frames (each exception frame's stacked LR/SP) or
walk the stack looking for saved LR values. Also `VECTTBL` being set (see §3) warns that some
of the stacked context may be suspect.

## 3. Why HardFault instead of BusFault?

On Cortex-M, bus fault is only delivered as its own exception if it is **enabled** in
`SCB_SHCSR` (`BFENA`, bit 16). After reset all fault handlers except HardFault are disabled,
and *any enabled-elsewhere fault that is not enabled escalates to HardFault* (HardFault can
never be disabled). So the default configuration turns this precise bus fault into a
HardFault. If `BFARVALID`/`PRECISERR` are recorded but no BusFault exception was taken, that
escalation is exactly what happened (check `SCB->SHCSR`; if `BFHFEN` bit 18 is set instead,
the BusFault handler ran and itself faulted).

The `HFSR.VECTTBL` bit tells the second half of the story: during exception processing —
i.e. while the core was doing exception entry and reading the exception vector table —
*another* bus fault occurred. That points at the vector-table base: if `SCB->VTOR` still
points to 0x00000000 (or to an unmapped region) and 0x00000000–0x00FFFFFF is unmapped, then
fetching the vector entries (MSP, Reset, and the fault-handler slots) bus-faults. Because
the fault happened while fetching the vectors themselves, there is nowhere to run: this is
the unrecoverable case where the core halts (or locks up) instead of entering a handler.
Fix both: validate the pointer before the call, and make sure VTOR points at the flash
vector table (0x08000000) at boot.

## 4. On an STM32F4 with flash aliased at 0x00000000

**No, it would not fault** — and that makes the bug *worse*, not better.

With `BOOT0` high, the STM32F4 aliases flash at 0x00000000, so address 0x00000008 is a
valid read: it is vector slot 2 of the vector table, i.e. the **Reset handler address**
(something like `0x08000xxx` with the Thumb bit set). Concretely:

```c
// s == NULL, aliased flash at 0:
ldr r3, [r0, #8]   // r3 = vector[2] = Reset_Handler address  (no fault!)
ldr r1, [r0, #0]   // r1 = vector[0] = initial MSP value
blx r3             // branches into Reset_Handler!
```

`sensor_poll` would silently "call" the Reset handler with `s->id` (the initial MSP value)
in R0. The MCU would either jump into the startup code — resetting the device — or, if the
vector contents differ, branch to some arbitrary address and execute garbage. There is no
bus fault, no exception, no crash signal: the failure mode is a **silent, non-deterministic
reset or code execution from the wrong address**, and it would only show up as "the system
randomly reboots under load." The same NULL-pointer bug that is caught loudly (precise
bus fault → HardFault) on a device with 0x00000000 unmapped becomes an undiagnosable
mystery on an aliased STM32F4.

Either way the fix is the same: never let a NULL `sensor_t *` reach `sensor_poll`:

```c
void sensor_poll(sensor_t *s) {
    if (s == NULL || s->cb == NULL) return;   // or assert / log
    s->cb(s->id);
}
```

(plus fixing whichever caller passed NULL, which §2 shows how to find at `0x08001B20`).