# Cortex-M4 HardFault analysis

## 1. Bit decode

**HFSR = 0x40000000** — single bit set, bit 30:

| Bit | Value | Meaning (ARMv7-M) |
|-----|-------|-------------------|
| 30  | 0x40000000 | **BFSR** — a BusFault occurred. The HFSR is set to indicate that any earlier fault was a bus fault that then escalated. |

Bit 31 `FORCEFAULT` (0x80000000) is **not** set — the fault was not forced by software. Bit 16 `IACCVIOL` is **not** set — the fault was not an instruction-access problem at the vector fetch. Bit 0 `DEBUGEVT` is **not** set.

**CFSR = 0x00008200** — two bits set:

| Bit | Value | Meaning (ARMv7-M) |
|-----|-------|-------------------|
| 9   | 0x00000200 | **PRECISERR** — a precise data access error (the load from address 0x8). |
| 15  | 0x00008000 | Reserved in the ARMv7-M CFSR (no architectural meaning; reads as 0 in a normal capture). It does not change the analysis — the actionable bit is 9. Worth double-checking against the actual capture/datasheet, but it cannot plausibly be a defined Cortex-M fault condition. |

Bit 8 `IACCVIOL` (0x00000100) and bit 10 `IMPRECISERR` (0x00000400) are **not** set — this is a precise data fault, not an imprecise access or an instruction fetch.

`BFAR = 0x00000008` confirms the faulted address: `ldr r3, [r0, #8]` with r0 = 0 faulted on the load of `cb` from struct offset 8 (address 8). The fault is synchronous and precise — PC still points at the faulting instruction.

## 2. Root cause and how to find the caller

**Root cause: NULL pointer dereference.**

```c
typedef struct { uint32_t id; uint32_t flags; void (*cb)(uint32_t); } sensor_t;
void sensor_poll(sensor_t *s) { s->cb(s->id); }
```

The stacked R0 = 0x00000000 and the disassembly at PC (`ldr r3, [r0, #8]`) mean the caller passed `s == NULL`. `sensor_poll` reads the `cb` pointer from `s + 8`, i.e. from address `0x8` — exactly what BFAR (`0x00000008`) reports. (Reading `s->id` first would fault at address 0, so the NULL-ness was already broken at the very first dereference of the struct; the fault shown is the load of the `cb` field.) Fix: guard the entry (`if (s == NULL) return;` / assert / fail loudly) and/or never hand out a NULL `sensor_t` at the call sites; validate pointer lifetimes at the source of the pointer.

**Finding the caller:** LR (stacked = `0x08001B21`) is the return address for the call into `sensor_poll` — it is the instruction immediately after the `bl sensor_poll` (or `bl`/`blx` from an indirect path) in the caller. With the image disassembled/symbolized:

- Find the instruction at `0x08001B21` — it identifies the call site in the caller (and the function via symbols).
- Disassemble `sensor_poll` (around `0x08001A3C`) and look for the call-site in that function that targets `sensor_poll`'s entry. Equivalently, find every `bl`/`blx` whose target is `0x08001A3C` and whose return address is `0x08001B21`.
- In a debugger, examine the fault stack: the stacked frame is `{R0, R1, R2, R3, R12, LR, PC, xPSR}` — walk it (and the outer frames the fault interrupted) to the caller's frame. xPSR = `0x21000000` is just Thumb state (bit 24) plus the exception mode bits — it is not fault information.

With a build that has symbols, `0x08001B21` and `0x08001A3C` resolve directly to the caller and `sensor_poll`; without symbols, the disassembly around both addresses does the same job.

## 3. Why HardFault instead of BusFault

The fault itself is a precise data abort (BusFault-class: `PRECISERR`, and the HFSR bit 30 `BFSR` — "BusFault occurred"). It escalated to HardFault for the usual Cortex-M reason, not because the processor escalated the fault itself:

- On Cortex-M, `BusFault`/`MemManage`/`UsageFault` escalate to `HardFault` when the fault cannot be serviced — e.g. the BusFault vector is absent/unusable (missing or invalid entry in the vector table) or the fault handler itself faults (an escalation). Here the data access failed on an unmapped address, and whatever BusFault path existed could not be completed — the escalation path lands on `HardFault`, whose HFSR `BFSR` bit tells you the original fault was a bus fault (and HFSR `FORCEFAULT` is unset, so it was not a software-forced fault).
- The result is the HardFault frame: execution does not return into `sensor_poll`; it lands in the HardFault handler with the fault state in HFSR/CFSR/BFAR preserved.

(Note this is the architecturally standard escalation result, not a hardware "choice": ARMv7-M hard-faults are what remain when a fault can't be handled normally. In practice firmware builds that omit a real BusFault handler or whose handler faults on entry produce exactly this pattern.)

## 4. On an STM32F4 (flash aliased at 0x00000000)

**It would not fault.** On STM32F4 (and most Cortex-M parts with a flash alias at `0x00000000`), flash is mapped at both `0x08000000` and `0x00000000`, so the load from `0x00000008` reads the first 32 bytes of flash — i.e. the reset vector from the application vector table — instead of faulting.

What would happen instead:

- `s->cb` would load the reset vector (or part of it) from the low address, e.g. the handler address of whatever is at `0x0`/`0x8`. Actually `ldr r3,[r0,#8]` at address 0x8 loads the 4 bytes starting at `0x00000008` — the NMI vector (entry 2 in the vector table at 0x4 is reset; entries: reset=0x0, NMI=0x4, HardFault=0x8, ...). Specifically `cb` would be the HardFault handler address stored at `0x00000008`.
- `sensor_poll` would then **call that vector** (`cb(s->id)`) — in this case effectively a tail-jump/branch to the HardFault handler, i.e. it would re-enter fault handling rather than cleanly return, and the crash would be *disguised*: control flow jumps into fault handling from what looks like normal code. The precise data fault never happens because address 0x8 is mapped.

So: no BusFault/HardFault at the faulting instruction (the access succeeds); the bug becomes "calls a garbage function pointer that happens to point into fault-handler territory / vector-table area," which would typically still drop the device into the HardFault logic or an uncontrolled branch — but the *mechanism* is very different from a genuine BusFault. The NULL-pointer bug remains; on that part it just doesn't produce a faulting load.

## Summary table

| Field | Value | Decode |
|-------|-------|--------|
| HFSR  | 0x40000000 | bit 30 BFSR (bus fault occurred) — not forced |
| CFSR  | 0x00008200 | bit 9 PRECISERR (precise data access); bit 15 reserved |
| BFAR  | 0x00000008 | load faulted at address 0x8 (`cb` pointer from `s+8`) |
| R0    | 0x00000000 | `s == NULL` |
| PC    | 0x08001A3C | `ldr r3, [r0, #8]` faulting |
| LR    | 0x08001B21 | return address — the caller's call site (`bl sensor_poll`) |
| xPSR  | 0x21000000 | Thumb state; exception-mode bits |
