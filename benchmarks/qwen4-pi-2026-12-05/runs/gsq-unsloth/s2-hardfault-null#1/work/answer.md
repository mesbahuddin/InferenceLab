# HardFault Post-Mortem

## 1. Decoding HFSR and CFSR

**HFSR = 0x40000000**

| Bit | Field | Meaning |
|-----|-------|---------|
| 30  | `FORCED` | The HardFault was *not* taken because of a HardFault-priority exception directly — it was **forced (escalated)** from another faulted exception (a BusFault here). |

No other bits set (no VECTTBL, DEBUGEVT, EBF...).

**CFSR = 0x00008200**

CFSR layout: MMFSR = bits 0–7, BFSR = bits 8–15, UFSR = bits 16–31.
`0x00008200` → BFSR = `0x8200` → bits 9 and 15:

| Bit | Field | Meaning |
|-----|-------|---------|
| 15  | `BFARVALID` | The address in BFAR is a valid, reliable fault address. |
| 9   | `PRECISERR` | **Precise** bus error: the access that caused the fault is the one being reported (PC is the exact offending instruction, not a deferred/imprecise access). |

Nothing in MMFSR (so not an MPU violation) and nothing in UFSR.

Together with **BFAR = 0x00000008**: a precise bus error on the access to address 0x00000008.

## 2. Root cause and finding the caller

The faulting instruction is:

```
ldr r3, [r0, #8]      ; load s->cb  (offset 8 in sensor_t)
```

Stacked **R0 = 0x00000000**, so the CPU tried to load from `0x0 + 8 = 0x00000008` — exactly BFAR. This on this part has no memory mapped there (flash is at 0x08000000), so the bus decode fails → BusFault.

Root cause: **`sensor_poll()` was called with a NULL `sensor_t *`** (or a struct whose first 16 bytes are unreachable/zero-filled such that `s` itself resolves to NULL). Reading `s->cb` at offset 8 dereferences NULL+8.

```c
typedef struct { uint32_t id; uint32_t flags; void (*cb)(uint32_t); } sensor_t;

void sensor_poll(sensor_t *s) {   // s == NULL
    s->cb(s->id);                 // ldr r3, [r0, #8] -> read at 0x00000008 -> BusFault
}
```

**Finding the caller:** on exception entry the hardware stacks `xPSR, PC, LR, R12, R3–R0`. The stacked **LR = 0x08001B21** is the return address out of `sensor_poll` (the Thumb bit, bit 0, is always 1 in Cortex-M; the real address is `0x08001B20`, i.e. the instruction *after* the `bl sensor_poll`). Since `sensor_poll` does not tail-call, LR still holds a genuine caller address. Map it back with the ELF:

```
arm-none-eabi-addr2line -e firmware.elf -f -C 0x08001B20
# or: binwalk / objdump -d and look around 0x08001B20 for the "bl" call site
```

The disassembly just before 0x08001B20 will show the `bl sensor_poll` and reveal which variable/pointer was passed — that's where the NULL comes from (uninitialized pointer, a table lookup that returned NULL, a failed registration, etc.). If LR had been overwritten (e.g., an inlined/optimized frame or a corrupted stack), you'd walk the stack instead, but here PRECISERR + intact LR gives a clean answer. Note: R0–R3 and LR are caller-saved, so LR is only trustworthy because the fault happened on the *first* load in the callee before any further call — which is exactly the case here.

## 3. Why HardFault instead of BusFault?

A precise BusFault is escalated to HardFault (`HFSR.FORCED = 1`) when the BusFault exception is **disabled** (`SHCSR.BFEN = 0`, the reset default) — unless the fault is imprecise-with-BFAR-valid edge cases, the standard path is:

- If `BFEN = 1`, you'd get a **BusFault** exception handler with the stacked frame and CFSR as-is.
- If `BFEN = 0` (and no higher-priority fault in flight), the processor takes the **HardFault** and sets `HFSR.FORCED` to record that a BusFault was escalated into it.

That is precisely what we see: `CFSR.PRECISERR + BFARVALID` intact *and* `HFSR.FORCED`. (The other escalation routes — a fault occurring *while already handling* a fault, or a config error — don't apply here because CFSR still shows the original fault cleanly.) So the firmware simply never enabled `SCB->SHCSR |= SCB_SHCSR_BUSFAULTENA_Msk`, and all bus faults defaulted to HardFault.

## 4. STM32F4 with flash aliased at 0x00000000

Yes, the *same C code* would still be a NULL-dereference bug — but **it would not fault on the load**. On STM32F4, the flash memory-mapping is aliased at 0x00000000, so the address 0x00000008 is a legal fetch/load: it reads **flash offset 8**.

Flash offset 8 is the third entry of the vector table — `vector[2]`, the **initial Main Stack Pointer value** (e.g., something like `0x20020000` on an STM32F4). So:

```c
s->cb    = *(void**)(0x00000008)   // = stacked initial MSP, e.g. 0x20020000 — garbage "function pointer"
s->id    = *(uint32_t*)(0x00000000) // = vector[0], the initial SP low word again
```

`s->cb(s->id)` then **calls whatever value the vector table holds at offset 8** (the initial SP, a RAM address like 0x2002_0000). Cortex-M4 is a von-Neumann core, so SRAM *is* executable — the branch succeeds, and the CPU starts executing whatever data/code lives at the top of SRAM (often erased 0xFF-filled flash-alias... no, at SRAM it's whatever the startup code put there). The result:

- **No fault at the point of the bug** — a silent wrong-behavior bug.
- Whatever executes at 0x2002_0000 will run with the "argument" R0 = the initial-SP value and will almost immediately crash, loop, or corrupt memory unpredictably. Any *later* fault is imprecise and misattributed (blamed on innocent code), which is far worse to debug than the precise fault you just diagnosed.

This is why STM32 parts ship the **`FPEC` (Flash/EEPROM protection) bit in `FLASH_CR`**, which makes reads of the 0x00000000 alias raise an error — restoring a fault (and `FPEC` faults route through the same BusFault path) on alias reads, so NULL-pointer bugs fault consistently whether or not the alias exists. There is also an optional MPU/ARMv8-M style "NULL trap," but on Cortex-M4 the practical answer is `FPEC`.

**Summary of Q4:** the bug doesn't fault at 0x00000008 there; it silently loads the vector-table entry (initial MSP) as `s->cb` and jumps to it — undefined execution from RAM, corrupting or crashing later with a misattributed fault. With `FLASH_CR.FPEC` set, the aliased read faults exactly like the original case.
