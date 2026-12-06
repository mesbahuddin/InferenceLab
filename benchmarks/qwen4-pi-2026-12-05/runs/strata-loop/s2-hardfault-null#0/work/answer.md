# HardFault post-mortem: `sensor_poll(NULL)`

## 1. Decoding the fault registers

### HFSR = 0x40000000

| Bit | Name | Set? | Meaning |
|-----|------|------|---------|
| 30 | `FORCED` | **yes** | The HardFault was *forced*: a different fault exception (here a BusFault) occurred while that exception was disabled, or during fault escalation. The original fault type is recorded in CFSR, not HFSR. |
| 1 | `VECTTBL` | no | No fault from a failed vector-table read during exception entry. |
| 25 | `DEBUGEVT` | no | Not debug-related. |

So HFSR tells us only: *this is an escalated fault*. The real story is in CFSR.

### CFSR = 0x00008200

CFSR is three 8-bit fields: MMFSR (bits 0–7), BFSR (bits 8–15), UFSR (bits 16–31).
`0x00008200` → BFSR = `0x82` → bits 9 and 15 of CFSR:

| Bit | Name | Set? | Meaning |
|-----|------|------|---------|
| 9 | `BFSR.PRECISERR` | **yes** | **Precise data bus error**: the faulting access is precisely identified — the stacked PC points exactly at the instruction that performed the offending load/store. |
| 15 | `BFSR.BFARVALID` | **yes** | The faulting address in `BFAR` is valid. |
| 8 | `IBITERR` | no | — |
| 10 | `IMPRECISERR` | no | — |
| 11–12 | `UNSTKERR`/`STKERR` | no | No stack-activation fault during exception entry. |

All MMFSR and UFSR bits are clear: not a memory-management problem, not a usage fault (no unaligned access, no divide-by-zero, no invalid PC/state/permission).

Supporting state:

- `BFAR = 0x00000008` — the exact address of the failing access.
- Stacked `R0 = 0x00000000`, `PC = 0x08001A3C`, instruction `ldr r3, [r0, #8]` → faulting address `0 + 8 = 0x00000008`, which matches BFAR exactly (consistent with PRECISERR).
- `xPSR = 0x21000000` → IPSR = 0 (Thread mode, not already inside an exception), T-bit set (Thumb state). So this is a plain application-mode crash, not a fault-on-fault.

## 2. Root cause and finding the caller

### Root cause

```c
typedef struct { uint32_t id; uint32_t flags; void (*cb)(uint32_t); } sensor_t;

void sensor_poll(sensor_t *s) { s->cb(s->id); }
```

Layout: `id` at offset 0, `flags` at offset 4, `cb` at offset 8. The faulting instruction
`ldr r3, [r0, #8]` is loading `s->cb` — i.e. `r0` holds `s`. Since `R0 = 0`,
**`sensor_poll()` was called with `s == NULL`** (a null `sensor_t *`). The very first
dereference, reading the callback pointer at `0x00000008`, is a precise bus error on this
part, because nothing is mapped in `0x00000000–0x00FFFFFF`.

It is the *struct pointer* that is null, not just the callback: the fault happens while
**reading** `cb`, and the address is `0 + offsetof(cb)`. (If `s` were valid but `cb == NULL`,
the crash would instead occur later, at the indirect call/branch to address 0.)

### Finding the caller

The stacked `LR = 0x08001B21` is the key. When `sensor_poll` was entered via `BL`, the link
register held the return address; it was pushed onto the exception stack by hardware. Strip
the Thumb bit (LSB): the return site is `0x08001B20`. The `BL` that called
`sensor_poll` therefore sits a few bytes before it (typically `0x08001B1C`):

1. Disassemble around the return address:
   ```sh
   arm-none-eabi-objdump -d firmware.elf --start-address=0x08001B00 --stop-address=0x08001B40
   ```
   The instruction just before `0x08001B20` will be the `BL sensor_poll`.
2. Map the address to a symbol using the ELF/map file:
   ```sh
   arm-none-eabi-addr2line -e firmware.elf -f -C 0x08001B20
   # or: nm -n firmware.elf | less   /  look up 0x08001B20 in firmware.map
   ```
3. If `sensor_poll` had been inlined or tail-called (`B` instead of `BL`), LR would point
   to a different frame — in that case walk the stack: scan the stacked frame and beyond
   for values that lie in the `.text` range (`0x08000000`–flash end) and resolve them with
   `addr2line` (a crude but effective stack unwind).

Also worth capturing in code, so future crashes are self-describing:

```c
void HardFault_Handler(void) {
    __asm volatile (
        "tst  lr, #4          \n"
        "ite  eq              \n"
        "mrseq r0, msp        \n"
        "mrsne r0, psp        \n"
        "b    fault_dump      \n"   /* r0 = pointer to exception stack frame */
    );
}

void fault_dump(uint32_t *frame) {
    volatile uint32_t r0  = frame[0];
    volatile uint32_t r1  = frame[1];
    volatile uint32_t r2  = frame[2];
    volatile uint32_t r3  = frame[3];
    volatile uint32_t r12 = frame[4];
    volatile uint32_t lr  = frame[5];
    volatile uint32_t pc  = frame[6];
    volatile uint32_t psr = frame[7];
    volatile uint32_t cfsr = SCB->CFSR;   /* PRECISERR|BFARVALID here */
    volatile uint32_t bfar = SCB->BFAR;   /* 0x00000008 here          */
    volatile uint32_t hfsr = SCB->HFSR;   /* FORCED here              */
    (void)r0; (void)r1; (void)r2; (void)r3; (void)r12;
    (void)lr; (void)pc; (void)psr;
    (void)cfsr; (void)bfar; (void)hfsr;
    for (;;) { }
}
```

## 3. Why HardFault instead of BusFault?

On Cortex-M4, BusFault is a **configurable, individually enableable** exception. After
reset, all three configurable fault handlers are disabled (`SCB->SHCSR` bits
`USGFAULTENA`, `BUSFAULTENA`, `MEMFAULTENA` are all 0). When a fault whose handler is
disabled occurs, the core *escalates* it to HardFault and sets `HFSR.FORCED`. That is
exactly the signature here: `HFSR = FORCED` + `CFSR = PRECISERR | BFARVALID`, with no
BusFault handler state.

So: the bus error did occur and was recorded precisely in CFSR/BFAR, but because
`SCB->SHCSR.BusFaultENA == 0` (the default — nothing enabled `SCB->SHCSR |= SCB_SHCSR_BUSFAULTENA_Msk`),
the fault was forced up to HardFault. (Even with BusFault enabled, escalation to
HardFault also happens if the BusFault handler itself faults, or on an imprecise error
with nowhere precise to route it — but the reason here is simply: BusFault is disabled by
default.)

The fix on the application side is to null-check `s` (and `cb`) before use:

```c
void sensor_poll(const sensor_t *s) {
    if (s != NULL && s->cb != NULL)
        s->cb(s->id);
}
```

## 4. Would the same bug fault on an STM32F4 (flash aliased at 0x00000000)?

**No — it would not fault, which makes it worse, not better.**

On STM32F4 parts, the flash array is aliased at address 0 (depending on boot
configuration), so `0x00000008` is a *legal, mapped* address. The load `ldr r3, [r0, #8]`
with `r0 = 0` would succeed silently, reading flash contents:

- Offset 8 of the aliased flash is a **vector-table entry** (`[0]=initial MSP`, `[4]=Reset`, `[8]=NMI`, ...), so `r3` would load the **NMI handler address** (or whatever code/data actually lives at flash offset 8) — a valid-looking `0x0800xxxx` address, not a null.
- The function would then "successfully" load that garbage into the callback slot and jump/call to it. Execution would continue at an arbitrary vector (e.g. the Reset or NMI handler) with a wrong stack state — effectively an **uncontrolled, silent re-vectoring / partial reset**, or execution of unrelated code as if it were the callback.

Either way the result is nondeterministic and hard to debug: no fault registers fire,
no HardFault, just corrupted control flow — the classic "null pointer works fine until it
quietly does something insane" memory-aliasing trap. It could even appear to work if the
garbage loaded happens to be benign. The bug must be fixed at the source (null check /
invariant that `s` is never NULL); relying on the address-0 unmapped-ness of some parts to
turn null dereferences into immediate faults is not a strategy.

---

### Summary

| Item | Value / verdict |
|------|-----------------|
| HFSR | `FORCED` (bit 30) — escalated fault |
| CFSR | `PRECISERR` (bit 9) + `BFARVALID` (bit 15) — precise data bus fault |
| BFAR | `0x00000008` = `0 + offsetof(sensor_t, cb)` |
| Root cause | `sensor_poll(NULL)` — null `sensor_t *` dereferenced at first use |
| Caller | Stacked LR `0x08001B21` → return site `0x08001B20`; disassemble/`addr2line` just below it |
| Why HardFault | BusFault handler disabled (default `SHCSR`), so the fault escalated with `HFSR.FORCED` set |
| On STM32F4 alias | No fault — silently reads the flash vector at 0x8 and branches into it; silent control-flow corruption |
