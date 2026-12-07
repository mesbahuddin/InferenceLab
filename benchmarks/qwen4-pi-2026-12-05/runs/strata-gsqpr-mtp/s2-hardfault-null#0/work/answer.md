# HardFault Post-Mortem

## 1. Decoding the status registers

### HFSR = 0x40000000

| Bit | Field | Value | Meaning |
|----|-------|-------|---------|
| 31 | FORCED | 0 | Not set — HardFault was not *directly* forced by the core (e.g. no vector-table fetch failure escalated here). |
| 30 | VECTTBL | **1** | The core took an exception during a vector-table read. This flag is set when the fault was latched while the processor was fetching from the vector table (typically during exception entry/stacking or exception return). |

So the only set bit in HFSR is **VECTTBL** (bit 30).

### CFSR = 0x00008200

The CFSR is three 8-bit fields: MMFSR (bits 0–7), BFSR (bits 8–15), UFSR (bits 16–31).

| Bit | Field | Value | Meaning |
|----|-------|-------|---------|
| 9 | PRECISERR | **1** | **Precise data bus error**: the core knows exactly which instruction caused the failing access (PC on the stack is the faulting instruction). |
| 15 | BFARV | **1** | **BFAR is valid**: BFAR holds the address of the failing access — here `BFAR = 0x00000008`. |

No MMF* (memory management), no UFSR bits, no IBUSERR/IMPRECISERR set.

**Summary:** a *precise data bus error* at address `0x00000008`, escalated to a HardFault.

## 2. Root cause and finding the caller

### Root cause: NULL pointer dereference

`sensor_poll()` was called with `s == NULL`. The struct layout is:

```c
typedef struct {
    uint32_t id;            // offset 0
    uint32_t flags;         // offset 4
    void (*cb)(uint32_t);   // offset 8
} sensor_t;

void sensor_poll(sensor_t *s) { s->cb(s->id); }
```

The compiler emits `ldr r3, [r0, #8]` to load `s->cb` (offset 8). With `R0 = 0x00000000` (the NULL pointer, confirmed by the stacked R0), the load targets `0x00000000 + 8 = 0x00000008` — exactly the address in BFAR. On this part, **nothing is mapped at 0x00000000–0x00FFFFFF** (that's the SRAM/alias region, unmapped here), so the bus rejects the access → precise data bus error at PC `0x08001A3C`, the faulting `ldr`.

### Finding the caller

The stacked **LR = 0x08001B21** is the classic way back:

- LR is the return address saved by the `bl` that called `sensor_poll`. Because Thumb state is encoded in bit 0, the actual instruction address is `0x08001B21 & ~1 = 0x08001B20`, which is the instruction *after* the call.
- Map that address back to source:

```sh
arm-none-eabi-addr2line -e firmware.elf -f -C 0x08001B20
# or disassemble around it to find the actual `bl` instruction:
arm-none-eabi-objdump -d firmware.elf --start-address=0x08001B00 --stop-address=0x08001B30
```

Alternatively, search the linker map / symbol table for the function containing `0x08001B20`. If the caller itself was called from further up, walk the frame chain using the stacked frame: `sensor_poll` is a leaf, so its frame is minimal and the chained LR/frame pointer above it (in the stacked frame at SP) leads to the next caller, etc. Here, one `addr2line` hit on `0x08001B20` is enough to identify who passed a NULL `sensor_t *` (likely an uninitialized table entry, a failed allocation not checked, or a removed sensor left in the poll loop).

## 3. Why HardFault instead of BusFault?

BusFault is **disabled by default** on Cortex-M after reset: `SHCSR.BFENABLE = 0`. Per the ARMv7-M architecture, when a fault is enabled-fault but its escalation path is disabled, it is **escalated to HardFault** (which is always enabled and cannot be disabled). So the precise data bus error (BFSR.PRECISERR + BFARV) was promoted to a HardFault.

Two supporting details:

- This escalation is why debuggers on default-configured MC4 parts almost always land in `HardFault_Handler`: BusFault, MemManage, and usage faults all funnel into HardFault unless you explicitly enable them in SHCSR.
- The **BFARV=1 / PRECISERR=1** bits are still fully valid — the BFSR field keeps capturing details even when the fault is escalated — which is exactly why the dump gives us the exact bad address `0x00000008`.

The VECTTBL bit in HFSR indicates the core also observed a bus error while reading a vector table during exception entry/stacking context — consistent with the fault latching and escalating while the core was processing the exception (the HardFault entry path itself touches vector/stack fetches). Either way, the definitive fault information is in CFSR/BFAR; the HardFault is just the mandatory catch-all.

## 4. On an STM32F4 with flash aliased at 0x00000000

**No — the same bug would *not* fault at `0x00000008`.** When BOOT0 is low, STM32F4 aliases the flash controller at 0x00000000. `ldr r3, [r0, #8]` with `r0 = 0` reads address `0x00000008`, which now maps to flash offset 8 — i.e. **the vector table**:

```
0x08000000 / 0x00000000: initial MSP
0x08000004 / 0x00000004: Reset_Handler
0x08000008 / 0x00000008: NMI_Handler      <-- what [r0, #8] actually reads
```

So `r3` gets the NMI handler's vector value (a valid code address in flash), no bus error occurs, and the following indirect call `blx r3` (to invoke `s->cb`) would branch into **NMI_Handler** with `r0 = s->id` (whatever garbage `flags`/`id` area contained — here it would be reading flash, so `id` at offset 0 is the low word of the initial MSP).

The result is not a crash but **silent, severe misbehavior**:

- The NMI handler executes as if it were the sensor callback, with the wrong stack expectations and wrong arguments. It will run, likely misbehave, possibly corrupt state or appear to "work", then return into whatever the stack shows — nondeterministic behavior.
- Whether a fault happens *later* depends on what the NMI handler does; if it returns cleanly, you may simply get wrong program flow.

This is the classic reason NULL-deref bugs "work in debug, crash in production" or vice versa: with the alias enabled, a NULL dereference reads *something* (the vector table / first flash bytes) instead of trapping, turning a deterministic fault into a latent logic bug. If you want the NULL dereference to trap even on the aliased map, put an MPU region over 0x00000000–0x00FFFFFF marked as no-access (or run with BOOT0 high / disable the alias), so the first NULL load faults precisely.

**Hardening the actual bug** regardless of memory map:

```c
void sensor_poll(const sensor_t *s) {
    if (s == NULL || s->cb == NULL) return;   // or assert / log
    s->cb(s->id);
}
```

plus enabling BusFault (`SHCSR |= SHCSR_BFENABLE`) and a `HardFault_Handler` that prints stacked PC/LR/BFAR, so precise bus errors are diagnosable instead of only surfacing as HardFault.