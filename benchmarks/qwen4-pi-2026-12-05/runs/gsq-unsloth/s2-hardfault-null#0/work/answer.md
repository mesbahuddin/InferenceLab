# HardFault post-mortem

## 1. Decoding HFSR and CFSR

**HFSR = 0x40000000** — exactly one bit set: bit 30.

| Bit | Field | Set? | Meaning |
|----|-------|------|---------|
| 1  | DEBUGEVT | no | External debug event caused a fault |
| 30 | VECTTBL | **yes** | A bus error occurred during a vector-table fetch (exception entry/exit) |
| 31 | FORCED  | no | Fault was *escalated* to HardFault (e.g. an enabled-but-unhandled BusFault/MemManage fault, or a nested fault) |

Note a subtlety worth flagging: the escalation flag is **FORCED (bit 31, `0x80000000`)**, and it is *not* set in this capture — bit 30 (`VECTTBL`) is. Strictly read, this HFSR says the HardFault arose from a bus error while fetching exception vectors. In the classic scenario below (a fault escalated because BusFault was not enabled), you would expect `HFSR = 0x80000000`. Either way, the HardFault status bits point at a fault that escalated/was forced rather than one taken cleanly, and the CFSR carries the real fault information:

**CFSR = 0x00008200** — two bits set: bit 9 and bit 15. The CFSR is three byte fields: MMFSR (bits 7:0), BFSR (bits 15:8), UFSR (bits 31:16).

| Field | Bits | Value | Decoding |
|-------|------|-------|----------|
| MMFSR | 7:0  | 0x00 | No MemManage faults (no MPU violation, no access-to-undefined-region) |
| BFSR  | 15:8 | 0x82 | bit 9 **PRECISERR**: precise data bus error (bit 8 IBUSERR not set — so this was *not* an instruction prefetch fault); bit 15 **BFARVALID**: BFAR holds the faulting data address |
| UFSR  | 31:16| 0x00 | No UsageFault (no undefined instruction, invalid PC/SP, etc.) |

So: a **precise bus error on a data access**, with the faulting address recorded in **BFAR = 0x00000008**.

## 2. Root cause and how the caller is found

### Root cause: `sensor_poll(NULL)`

Match the faulting access to the source:

```c
typedef struct {
    uint32_t id;      // offset 0
    uint32_t flags;   // offset 4
    void (*cb)(uint32_t); // offset 8
} sensor_t;

void sensor_poll(sensor_t *s) { s->cb(s->id); }
```

- `cb` sits at **offset 8** in `sensor_t`.
- The faulting instruction is `ldr r3, [r0, #8]` — the compiler loading `s->cb` into a register before the indirect call.
- The stacked **R0 = 0x00000000**, so `s == NULL`.
- **BFAR = 0x00000008 = NULL + offsetof(sensor_t, cb)** — precisely the address the load targeted.

There is no memory at 0x00000000 on this device, so the load of `[0 + 8]` hits a bus error. The classic NULL-pointer-with-nonzero-offset pattern.

### Finding the caller

- **LR = 0x08001B21.** The Low bit is the Thumb-state bit; the real return address is `0x08001B20`. `sensor_poll` was called with `BL`, so LR points just past the branch. Disassembling around `0x08001B20` (a few bytes earlier you will find the `BL sensor_poll`) shows the call site. Mapping that address through the ELF (`addr2line -e firmware.elf 0x08001B20`) gives the exact source line of the caller that passed `NULL`.
- **Stack unwinding:** the exception frame (R0–R3, R12, LR, PC, xPSR) is on the stack. In the frame above the faulted one, the stacked LR gives the *next* frame up the chain, so you can walk back several callers. (With `-fno-omit-frame-pointer` or DWARF CFI this is mechanical.)
- **xPSR = 0x21000000** confirms a normal, non-nested context: bit 24 (T) = 1 (Thumb), ISR number = 0 (we were in Thread mode when the fault happened, not inside another exception), and bit 29 (C) is just the carry flag from prior arithmetic.

## 3. Why HardFault instead of BusFault

On Cortex-M, BusFault and MemManage are *optionally* implemented as separate exceptions, enabled via `SCB->SHCSR` (`BUSFAULTENA` bit 17, `MEMFAULTENA` bit 16). **If the corresponding exception is disabled, any bus fault escalates to HardFault**, and the HFSR records the escalation with `FORCED`.

Here `BUSFAULTENA` was evidently not set, so the precise bus error from `ldr r3, [r0, #8]` was taken as a HardFault rather than a BusFault handler. (The other escalation path — a fault *while inside* an exception handler, or a double fault — also sets `FORCED`; the VECTTBL bit in the captured HFSR is the vector-table-fetch variant of that escalation, which is why I flag the register-value subtlety in §1. Either way: a precise bus error with BFAR valid is the underlying event, and HardFault is the catch-all it escalated into.)

This is why enabling BusFault in the startup code is recommended for diagnosis: a BusFault handler gets you a clean, non-escalated fault with the same CFSR/BLAR information, instead of landing you in the generic HardFault vector.

## 4. Would the same bug fault on an STM32F4 (flash aliased at 0x00000000)?

**No — the load would not fault.** On STM32F4 devices the 0x00000000 region is aliased to whichever memory the boot pins select (typically main Flash at 0x08000000, sometimes system memory or SRAM). So `ldr r3, [r0, #8]` with R0 = 0 reads **flash offset 8**, which succeeds.

What happens instead is arguably worse — the fault turns into **silent corruption / wild control flow**:

```c
void sensor_poll(sensor_t *s) { s->cb(s->id); }
// s == NULL
// r3 = *(uint32_t *)(0x00000008)  // = flash word at offset 8, no fault
// blx r3                          // calls a bogus "function"
```

- Flash offset 8 lies in the **vector table** (offsets 0x00 = initial MSP, 0x04 = Reset, 0x08 = NMI handler, ...). So `s->cb` becomes the *NMI handler address* (e.g. some `0x0800xxxx` value), and `s->id` reads the initial-MSP value.
- The CPU then makes an indirect call to the NMI vector. It is valid code, so nothing faults immediately — the NMI handler runs as if it were the callback, with `r0` holding garbage. It will return, corrupt registers/state, or fault later at a completely different PC. The tight "fault at the NULL load" signal is gone, making the bug much harder to diagnose: you get misbehavior or a delayed fault far from the root cause.
- If the boot configuration aliased 0x00000000 to SRAM or system memory instead, `*(uint32_t*)0x8` is arbitrary data — the indirect call jumps to a random address, which then typically does fault (precise bus error / INVSTATE / UNDEF), but at a different PC with different CFSR bits, breaking the clean NULL+offset signature.

**Lesson:** the alias masks the bug rather than fixing it. The correct fix is defensive: never call through an unchecked pointer, e.g.

```c
void sensor_poll(const sensor_t *s) {
    if (s == NULL || s->cb == NULL) return;
    s->cb(s->id);
}
```

or, better, make the NULL case structurally impossible at the API level.