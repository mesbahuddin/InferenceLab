# HardFault analysis: NULL `sensor_t *` in `sensor_poll`

## 1. Register decode

### HFSR = 0x40000000

| Bit | Name | Meaning |
|-----|------|---------|
| 30 | **FORCED** | A configurable fault (MemManage, BusFault or UsageFault) could not be taken as itself, so it was escalated to HardFault. Look in CFSR for the original fault. |

No other bits are set. VECTTBL (bit 1) = 0, so the fault did not happen during a vector-table read. DEBUGEVT (bit 31) = 0.

### CFSR = 0x00008200

CFSR is made of three parts: MMFSR in bits [7:0], BFSR in bits [15:8] and UFSR in bits [31:16].

- MMFSR = 0x00: no MemManage fault.
- UFSR = 0x0000: no UsageFault.
- BFSR = 0x82:

| CFSR bit | BFSR bit | Name | Meaning |
|----------|----------|------|---------|
| 9 | 1 | **PRECISERR** | Precise data bus error. The stacked PC points at the exact instruction that caused it. |
| 15 | 7 | **BFARVALID** | BFAR contains the faulting address. That address is **0x00000008**. |

### Other captured state

- Stacked PC = `0x08001A3C`: `ldr r3, [r0, #8]`. Because the fault is precise, this is the faulting instruction.
- R0 = `0x00000000` and the offset is 8, which gives address 0x8 and matches BFAR.
- xPSR = `0x21000000`: T (bit 24) = 1 (Thumb state, as expected), C (bit 29) = 1 (a leftover flag, not relevant), and **IPSR = 0**. The fault happened in Thread mode, not inside an ISR.

## 2. Root cause and finding the caller

`sensor_poll()` was called with `s == NULL`. The struct layout is:

```c
typedef struct {
    uint32_t id;            /* offset 0 */
    uint32_t flags;         /* offset 4 */
    void (*cb)(uint32_t);   /* offset 8 */
} sensor_t;
```

`s->cb(s->id)` first loads the function pointer `s->cb`, which is `ldr r3, [r0, #8]`, from address `NULL + 8 = 0x00000008`. Nothing is mapped there, so the bus returns an error. That is the precise BusFault with BFAR = 8. The bug is in the **caller**, which passed a NULL pointer (or an uninitialized pointer that happened to be 0). `sensor_poll` itself is only where the fault shows up.

### Finding the caller

The faulting instruction is the first load in the function, and the call through `cb` can be a tail call (`ldr r3,[r0,#8]; ldr r0,[r0]; bx r3`). So LR has not been changed yet. The stacked LR is the return address into whatever called `sensor_poll`.

- LR = `0x08001B21`. Bit 0 is the Thumb bit, so the return address is `0x08001B20`.
- The call is a 4-byte `bl sensor_poll`, so it sits at `0x08001B1C`.
- Map that address to source:

```c
/* host side */
// arm-none-eabi-addr2line -e firmware.elf -f -i 0x08001B1C
// or: arm-none-eabi-objdump -d firmware.elf | grep -B8 -A2 "8001b1c:"
// or in GDB:  info symbol 0x08001B1C   /   list *0x08001B1C
```

Then look at where that caller gets its `sensor_t *`: an uninitialized table entry, a lookup that returned NULL, a sensor that was never registered, and so on. Two caveats:

- If the caller itself reached `sensor_poll` through a tail call (`b sensor_poll`), LR points one level further up. Use the stack: unwind with GDB `bt` on the stacked frame, or look further up the stack for return addresses.
- A fault handler that records the stacked R0–R3, R12, LR, PC and xPSR and the fault registers makes this analysis repeatable:

```c
void HardFault_Handler_C(uint32_t *sp)   /* called from naked asm stub with MSP/PSP */
{
    volatile uint32_t r0  = sp[0], lr = sp[5], pc = sp[6], psr = sp[7];
    volatile uint32_t cfsr = SCB->CFSR, hfsr = SCB->HFSR, bfar = SCB->BFAR;
    (void)r0; (void)lr; (void)pc; (void)psr; (void)cfsr; (void)hfsr; (void)bfar;
    __BKPT(0);
    for (;;) {}
}
```

### Fix

Make sure callers never pass NULL, and add a defensive check or assertion:

```c
void sensor_poll(sensor_t *s)
{
    if (s == NULL || s->cb == NULL) {
        /* assert / log / count error */
        return;
    }
    s->cb(s->id);
}
```

## 3. Why HardFault and not BusFault?

BusFault, MemManage and UsageFault are **disabled after reset**. The enable bits are SHCSR.BUSFAULTENA (bit 17), MEMFAULTENA (bit 16) and USGFAULTENA (bit 18), and all of them reset to 0. When a configurable fault occurs while its handler is disabled, the core escalates it to HardFault and sets HFSR.FORCED. The original cause is still recorded in CFSR/BFAR, which is why the decode above works.

The other way to get escalation is when the BusFault cannot preempt because of priority: the current execution priority is ≥ BusFault's priority. Examples are code running with PRIMASK/FAULTMASK set, or inside a handler of equal or higher priority. IPSR = 0 here (Thread mode), so unless PRIMASK was set, the cause is almost certainly that BUSFAULTENA was never set.

To get a dedicated BusFault (and better diagnostics):

```c
SCB->SHCSR |= SCB_SHCSR_BUSFAULTENA_Msk
           |  SCB_SHCSR_MEMFAULTENA_Msk
           |  SCB_SHCSR_USGFAULTENA_Msk;
```

## 4. Same bug on an STM32F4 (flash aliased at 0x00000000)

**It would not fault.** With the default boot configuration (BOOT0 = 0, SYSCFG_MEMRMP = main flash), addresses 0x00000000 and up are a readable alias of flash at 0x08000000. Offsets 0 and 8 hold the start of the **vector table**:

| Address | Vector table entry | Read as |
|---------|-------------------|---------|
| 0x00000000 | Initial MSP value (e.g. `0x20020000`) | `s->id` |
| 0x00000004 | Reset_Handler | `s->flags` |
| 0x00000008 | **NMI_Handler** address (Thumb bit set) | `s->cb` |

So `s->cb(s->id)` reads valid data and does `blx` to **`NMI_Handler`**, passing the initial stack pointer value as the argument. This is an ordinary function call in Thread mode, not a real NMI exception: IPSR stays 0 and no exception entry happens.

What happens next depends on `NMI_Handler`:

- **The default startup handler / CubeMX stub** (`Default_Handler: b .` or `while (1) {}`): the firmware **hangs silently** in an infinite loop. A debugger shows the PC in `NMI_Handler`/`Default_Handler`, which looks like a mysterious NMI even though no NMI happened and no fault registers are set. A watchdog, if one is enabled, then resets the chip, which looks like a random reset.
- **An NMI_Handler that returns** (for example one that just clears a flag such as the CSS/clock-security bit): it runs with the wrong context, may change peripheral state, then returns. `sensor_poll` returns normally and the program **keeps running with no visible error**. This is the worst outcome, because the bug is hidden.

Other memory maps give other results. If SYSCFG remaps 0x0 to SRAM (MEM_MODE = 11) or to system memory (bootloader), the loaded `cb` is whatever value sits there. The result is a jump to an arbitrary address and a later, much less obvious fault (for example an INVSTATE UsageFault if bit 0 is clear, or an IACCVIOL/IBUSERR).

**How to catch it on STM32F4:** use the MPU to make the low addresses a no-access region (for example a 256-byte or 1-KB region at 0x00000000 with AP = no access, and PRIVDEFENA set so the rest of the map behaves normally). Code and the vector fetch use the 0x08000000 address (VTOR), so this costs nothing in normal operation. NULL dereferences then raise a precise MemManage fault (DACCVIOL + MMARVALID, MMFAR = 0x8) instead of silently calling `NMI_Handler`.

```c
/* Cortex-M4 MPU: region 0, base 0x0, 256 B, no access, XN */
MPU->RNR  = 0;
MPU->RBAR = 0x00000000;
MPU->RASR = (0u << MPU_RASR_AP_Pos)        /* no access */
          | MPU_RASR_XN_Msk
          | (7u << MPU_RASR_SIZE_Pos)      /* 2^(7+1) = 256 bytes */
          | MPU_RASR_ENABLE_Msk;
MPU->CTRL = MPU_CTRL_PRIVDEFENA_Msk | MPU_CTRL_ENABLE_Msk;
__DSB(); __ISB();
SCB->SHCSR |= SCB_SHCSR_MEMFAULTENA_Msk;
```
