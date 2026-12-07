# Cortex-M4 HardFault Analysis

Given state:

| Register | Value |
|---|---|
| HFSR | `0x40000000` |
| CFSR | `0x00008200` |
| BFAR | `0x00000008` |
| Stacked R0 | `0x00000000` |
| Stacked PC | `0x08001A3C` (contains `ldr r3, [r0, #8]`) |
| Stacked LR | `0x08001B21` |
| Stacked xPSR | `0x21000000` |

---

## 1. Decode every set bit in HFSR and CFSR

### HFSR = 0x40000000

`0x40000000` = exactly one set bit: **bit 30** → **FORCED**.

- **HFSR bit 30 — FORCED (forced hard fault):** The HardFault was *not* caused by a HardFault-level event. It was raised because another configurable fault (a MemManage fault or a BusFault in this case) escalated to HardFault because it was **not enabled** (its enable bit in `SCB->SHCSR` was clear), or because it occurred while disabled/while another fault was being handled. In other words: the HardFault is a *symptom*; the real cause is recorded in CFSR.

### CFSR = 0x00008200

`0x00008200` = `0b0000_0000_0000_0000_1000_0010_0000_0000` → bits **15** and **9** set.

The CFSR is divided into three 8-/16-bit status sub-registers: **MMFSR** (bits 0–7), **BFSR** (bits 8–15), **UFSR** (bits 16–31). Both set bits are in the BFSR:

| CFSR bit | Sub-register / field | Value of that field |
|---|---|---|
| bit 9  (`0x00000200`) | BFSR.**PRECISERR** (BFSR bit 1) | 1 |
| bit 15 (`0x00008000`) | BFSR.**BFARVALID** (BFSR bit 7) | 1 |

- **CFSR bit 9 — PRECISERR (BFSR.PRECISERR):** A **precise data bus error**. The faulting bus access is *precisely* identified: the stacked PC (`0x08001A3C`, the `ldr r3, [r0, #8]`) is the *exact* instruction that performed the offending access, and the fault address is valid in BFAR. (PRECISERR means a **data access** whose bus error is reported synchronously, so the stacked PC points at the faulting instruction itself. Instruction-fetch bus errors set BFSR.IBUSERR (bit 0) instead, which is not set here.)
- **CFSR bit 15 — BFARVALID (BFSR.BFARVALID):** The contents of the **BFAR** register are valid and correspond to the PRECISERR fault. So `BFAR = 0x00000008` is the exact address of the failed access — which matches `[r0 + #8]` with `r0 = 0x00000000`.

Nothing is set in the MMFSR (no MemManage fault, MMAR not valid) or UFSR (no usage faults: no undefined instruction, no invalid state/PC, no unaligned access, no division by zero). Note the stacked xPSR `0x21000000` shows IPSR = 0 (Thread mode, not a handler) and the T-bit/Thumb state consistent with a normal code fetch — again consistent with a plain data access fault, not a fault-on-fault. Decoding `0x21000000` bit by bit: bit 29 (C, carry flag) set, bit 24 (T, Thumb state) set, IPSR = 0 → Thread mode.

**Summary:** a precise data bus fault at address `0x00000008`, caused by the `ldr r3, [r0, #8]` instruction with `r0 = 0`, which escalated to HardFault (HFSR.FORCED).

---

## 2. Root cause, how to find the caller, and a fix

### Root cause

The struct layout is:

```c
typedef struct {
    uint32_t id;                  // offset 0x00
    uint32_t flags;               // offset 0x04
    void (*cb)(uint32_t);         // offset 0x08
} sensor_t;                       // sizeof == 12
```

`sensor_poll()` executes `s->cb(s->id)`. The disassembly at the faulting PC loads the callback pointer: `ldr r3, [r0, #8]` — i.e. it loads `s->cb` from byte offset 8. The evidence chain:

- **Stacked R0 = `0x00000000`**: the `s` argument is a **NULL pointer**.
- **BFAR = `0x00000008`**: exactly `NULL + 8`, the byte offset of `cb`.
- **PC = `0x08001A3C`** = the `ldr r3, [r0, #8]` that tried to read address 8.
- This chip has **nothing mapped in `0x00000000–0x00FFFFFF`** (flash is at `0x08000000`), so the bus cannot respond → precise bus fault.

So the root cause is: **`sensor_poll()` was called with a NULL `sensor_t *`, and the first member access `s->cb` (offset 8) dereferenced address `0x00000008`, which is unmapped, producing a precise bus fault at that address.** (It could also be read as "the caller passed an uninitialized/NULL handle"; the fault itself is a classic NULL-pointer dereference.)

### Finding the caller from the stacked registers

The exception entry pushed a stack frame `R0–R3, R12, LR, PC, xPSR`. Since the fault happened **inside the body** of `sensor_poll` (Thread mode, PC pointing at the instruction), the stacked registers are the values `sensor_poll` was using:

- **Stacked LR = `0x08001B21`** is the key. In Thumb state the processor only ever puts a **`bl`/`blx` return address with bit 0 set to 1** (the Thumb/interworking bit). The actual instruction address is `LR & ~1`:

  `0x08001B21 & 0xFFFFFFFE = 0x08001B20`

  `0x08001B20` is the **return address in the caller** — i.e. the instruction *immediately after* the `bl sensor_poll` call; the `bl` itself is a 4-byte instruction at `0x08001B1C` (0x08001B20 − 4). Caveat: the stacked LR is the return address into `sensor_poll`'s caller only because `sensor_poll` had **not yet called anything** (it is a leaf function that hasn't pushed LR). If the compiler had made `sensor_poll` a non-leaf that pushed LR, the stacked LR would instead hold a saved value, and you'd also read the real caller return address from the pushed LR slot on the stack. Also note that from inside the HardFault handler you obtain the interrupted frame from **MSP or PSP** based on **EXC_RETURN bit 2** (bit 2 = 0 → MSP, = 1 → PSP). So:
  1. **Do not** treat `0x08001B21` as a code address — clearing bit 0 gives the real address `0x08001B20`.
  2. Map `0x08001B20` back to source/assembly and look a few bytes earlier to see the `bl` to `sensor_poll` and which register held the NULL argument.

- **Stacked R0 = `0x00000000`** also tells you (within `sensor_poll`) that the first argument was NULL; by AAPCS the caller loaded R0 with the pointer before the `bl`.

Practical debugger / tooling steps:

1. **GDB/OpenOCD:**
   ```
   info registers              # see stacked/PC state
   x/8i 0x08001B10             # disassemble around the masked LR; find the bl sensor_poll just before 0x08001B20
   disassemble sensor_poll     # confirm PC 0x08001A3C is the ldr r3,[r0,#8]
   ```
2. **Symbolization from the ELF** (arm-none-eabi tools):
   ```
   arm-none-eabi-addr2line -e firmware.elf -f -i 0x08001B20 0x08001A3C
   ```
   This directly prints the caller file:line.
3. **Map file / `nm`:** locate `sensor_poll`'s address range and the containing function for `0x08001B20` (the function that owns the return address).
4. **Static stack scan (if LR was clobbered):** scan the stack from the stacked SP upward for values in the flash range (`0x0800xxxx` odd values); the first one that maps to a plausible caller frame points to the call chain. More robustly, walk frames if the ABI kept frame pointers, or use a backtracer (e.g. `bt` in GDB with the exception stack frame).
5. **Hardware watchpoint trick for the future:** enable BusFault/MemManage in `SCB->SHCSR`, or use an MPU region at address 0 (see Q4), so future NULL dereferences report directly as precise, debuggable faults instead of escalating to HardFault.

### Suggested code fix

Defensive validation at the API boundary (and fix whatever upstream produced the NULL):

```c
#include <stddef.h>

void sensor_poll(sensor_t *s)
{
    if (s == NULL || s->cb == NULL) {
        return;   /* or: log/handle the error per policy */
    }
    s->cb(s->id);
}
```

Better: make the NULL impossible by construction — have the caller obtain `sensor_t *` from a registry/creation function that cannot fail silently, and enable compiler static analysis (`-Wall -Wextra`, `cppcheck`, Coverity/MISRA C rules such as "check pointers before dereference") to catch unchecked arguments.

---

## 3. Why did this escalate to HardFault instead of BusFault?

The fault type that *would* have been taken is a **BusFault** (CFSR BFSR: PRECISERR + BFARVALID). On the Cortex-M4, the configurable faults — MemManageFault, BusFault, UsageFault — are individually enabled via `SCB->SHCSR` (`MEMFAULTENA`, `BUSFAULTENA`, `USGFAULTENA`). A configurable fault **escalates to HardFault** (with **HFSR.FORCED = 1** set to record the escalation) when either:

- **(a)** its enable bit in `SCB->SHCSR` (here `BUSFAULTENA`, bit 17) is **0** — which is the **reset default** — so the fault has no handler to be taken to; or
- **(b)** it is enabled but **cannot preempt**: the current execution priority is >= the fault's configured priority (e.g. `FAULTMASK` set, `BASEPRI`/`PRIMASK` interaction, or already inside a handler of equal/higher priority, including the BusFault handler itself).

Here `HFSR = 0x40000000` shows only FORCED set, and no MemManage/Usage bits in CFSR — so exactly what happened is:

- `SCB->SHCSR.BUSFAULTENA == 0` (BusFault handler not enabled — typical of a bare startup image that never enables it),
- the precise bus fault on the load at `0x00000008` could not be taken as a BusFault exception, so it was **forced into the HardFault handler**, with the original status preserved in CFSR (that's why you can still decode it from inside the HardFault handler).

Since the stacked xPSR shows **IPSR = 0 (Thread mode)**, condition (b) does not apply — the fault was not taken from within any masked handler context — so **cause (a), `BUSFAULTENA` clear in `SCB->SHCSR` (the reset default), is the most likely escalation path**.

**Fix for diagnosability:** enable BusFault (and MemManage/UsageFault) in `SCB->SHCSR` so this reports as a BusFault with a clean, non-forced HFSR — escalation to HardFault loses the distinct vector and can mask which fault actually happened.

---

## 4. On an STM32F4 with flash aliased at 0x00000000 — would it fault?

On STM32F4 devices, the main flash at `0x08000000` is **aliased at `0x00000000`** (when booting from main flash), and the alias is byte-addressable and readable. So:

### Would the same bug fault there?

**No.** The load `ldr r3, [r0, #8]` with `r0 = 0` reads physical flash word at `0x00000008` (== `0x08000008`). The bus responds; there is **no bus fault, no MemManage fault, and no HardFault at all**. The load silently succeeds.

### What would actually happen?

At `0x08000000` the flash holds the vector table: word 0 = initial MSP, word 1 = Reset handler, word 2 = **NMI handler**. So the load returns the **NMI vector value** — e.g. some `0x0800xxxx` odd (Thumb-bit-set) address — into `r3`. The code then proceeds:

1. It loads `s->id` (word at `0x00000000`) — i.e. the **initial MSP value** (something like `0x2002xxxx`) — as the "id" argument.
2. It executes `blx r3` with `r3` = NMI handler address.

So instead of faulting, the code **jumps into the NMI handler as if it were the sensor callback**, with garbage arguments. The NMI handler is not a normal function: it expects to be entered by hardware, may assume a particular stack state, and will execute `hard_fault`-style code or an infinite loop (`while(1)`) or return into meaningless addresses. Possible outcomes:

- The handler loops forever or asserts (e.g. a default `hard_fault`/`error` trap) → **hang**, or
- It returns to a stack it doesn't own / uses corrupted registers → cascading corruption, then an unrelated HardFault or UsageFault later, or
- In the best case for debugging: **nothing obvious happens for a while, and the bug corrupts state silently** — a latent, non-deterministic failure that is far *harder* to diagnose than the original fault. This is the classic "it works on the eval board with the alias, fails elsewhere / fails intermittently" trap.

In short: the NULL dereference does **not** fault on the alias, it **misexecutes** — you trade a precise, immediately diagnosable fault for undefined behavior. (This is also why the same firmware crashes when the linker places things differently, or when BOOT0 selects system memory and the alias mapping differs.)

### MPU-based mitigation

Configure the **Cortex-M4 (ARMv7-M) MPU** — which uses `MPU->RNR`, `MPU->RBAR`, `MPU->RASR` (not `RLAR`; that is an ARMv8-M register) — with a region covering the low alias: region base `0x00000000`, size 256 bytes (or as small as 32 bytes for `0x00000000–0x0000001F`), **no access** (`AP = 0b000` in `RASR`) and execute-never (`XN = 1`). Then *any* access to `0x00000000–0x0000000F`, including this NULL dereference of `s->cb` at `0x00000008`, is rejected by the MPU **immediately and on every device**, producing a deterministic **MemManage fault (DACCVIOL, MMARVALID, MMAR = 0x00000008)** — even where flash is aliased — and even on the first member touch (`s->id` at 0x0) if the region covers offset 0. Enable MemManageFault (`SCB->SHCSR.MEMFAULTENA = 1`) so it's caught cleanly rather than escalated, and enable the MPU (`MPU->CTRL.ENABLE = 1`; optionally `PRIVDEFENA = 1` so privileged accesses outside any region still work). Example configuration for a 256-byte no-access region at 0x00000000:

```c
#include "stm32f4xx.h"

void mpu_block_null(void)
{
    MPU->RNR  = 0;                                        /* region 0 */
    MPU->RBAR = 0x00000000;                              /* base 0x00000000 */
    MPU->RASR = (0 << MPU_RASR_AP_Pos)                   /* AP = 000: no access   */
              | (1 << MPU_RASR_XN_Pos)                   /* XN = 1: never execute */
              | (7 << MPU_RASR_SIZE_Pos)                 /* size = 2^(7+1) = 256 B */
              | MPU_RASR_ENABLE;                         /* region enable         */

    SCB->SHCSR |= SCB_SHCSR_MEMFAULTENA_Msk;             /* take MemManage cleanly */
    MPU->CTRL  = MPU_CTRL_ENABLE_Msk | MPU_CTRL_PRIVDEFENA_Msk;
}
```

Note that **exception vector fetches are not affected by the MPU** (it is never consulted for exception entry vector loads), and on STM32F4 the **VTOR normally points to `0x08000000`** anyway, so blocking the `0x00000000` alias is safe. This converts a device-dependent silent corruption into a consistent, precisely-located, debuggable fault everywhere. (A cheaper software variant: never rely on address 0; the MPU approach is the robust one.)