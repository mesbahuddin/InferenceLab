# Cortex-M4 HardFault Analysis

## 1. Bit decode

### HFSR = 0x40000000
- **Bit 30 — FORCED**: set. The fault was not a directly-taken fault but a *configurable* fault (BusFault/MemManage/UsageFault) that was **escalated to a HardFault** because that fault's handler was not enabled.
- **VECTTBL (bit 1)** clear: no fault on vector table read.
- **DEBUGEVT (bit 31)** clear: not related to external debug event.

### CFSR = 0x00008200
Split into its three 8-bit status registers:
- **MMFSR (bits 0–7) = 0x00**: no MemManage fault (IACCVIOL, DACCVIOL, MUNSTKERR, MSTKERR, MLSPERR, MMARVALID all clear).
- **BFSR (bits 8–15) = 0x82**:
  - **Bit 9 — PRECISERR**: a *precise* data bus error — the bus error is tied exactly to the faulting access, so the stacked PC points at the faulting instruction (here, `ldr r3, [r0, #8]` itself).
  - **Bit 15 — BFARVALID**: BFAR holds the valid faulting data address — **0x00000008**.
  - IMPRECISERR (bit 8), STKERR (bit 10), UNSTKERR (bit 11), IBUSERR (bit 12) and the other BFSR bits are all clear — a plain precise data access error.
- **UFSR (bits 16–31) = 0x0000**: no UsageFault (no UNALIGNED, DIVBYZERO, NOCP, INVPC/INVSTATE, UNDEFINED_INSN, etc.).

### xPSR = 0x21000000 (sanity check)
- **IPSR = 0**: Thread mode — the fault did **not** occur inside an ISR.
- **T bit (bit 24)** set: Thumb state (normal for Cortex-M).
- **C flag (bit 29)** set: just a carry status bit from prior arithmetic; irrelevant to the fault.

## 2. Root cause and finding the caller

**Root cause:** `sensor_poll` was called with `s == NULL` (stacked **R0 = 0**). In `sensor_t`, the layout is `id` at offset 0, `flags` at offset 4, `cb` at offset 8, so `s->cb` lives at offset 8. The instruction `ldr r3, [r0, #8]` therefore tries to read address `0x00000000 + 8 = 0x00000008`, which is **unmapped** on this part → precise data bus error, exactly matching BFAR = 0x00000008 and PRECISERR.

**Finding the caller:** the stacked **LR = 0x08001B21** is the *return address into the caller*:
- Bit 0 is the Thumb state bit for stacked PCs/LRs; clear it to get the real address **0x08001B20**. The `BL`/`BLX sensor_poll` is the 4-byte instruction at **0x08001B1C**.
- The stacked LR *is* the caller's return address because the fault happened at the very first instruction of `sensor_poll`, before `LR` could be overwritten — the compiler almost certainly turned the call into a **tail call**:
  ```c
  ldr r3, [r0, #8]   // load s->cb   <- faulted here
  ldr r0, [r0]       // load s->id
  bx  r3             // tail-call the callback
  ```
  With a tail call (`bx r3`) there is no `push {lr}` prologue and LR is never modified, so the stacked LR is the caller's return address.
- **Don't confuse** the stacked LR with the value in the HardFault handler's own LR, which holds an **EXC_RETURN** value (0xFFFFFFF1/9/... encoding MSP/PSP, stack frame type, FP state).

Resolve the address to source with:
```c
arm-none-eabi-addr2line -e firmware.elf -f -i 0x08001B20
```
or in GDB: `info symbol 0x08001B20` / `list *0x08001B20`, or search the `.map` file / `objdump -d` around that address.

**Fix:** add defensive checks in `sensor_poll` and fix the caller that passed NULL (e.g. an uninitialized pointer or a failed lookup whose result wasn't checked).

```c
#include <stddef.h>

int sensor_poll(sensor_t *s)
{
    if (s == NULL || s->cb == NULL) {
        return -1;               /* or assert(s != NULL); */
    }
    s->cb(s->id);
    return 0;
}
```

Minimal HardFault handler that extracts the stacked frame (MSP vs PSP chosen by bit 2 of the exception's LR, per the EXC_RETURN encoding):

```c
/* Called from the naked handler with the exception frame pointer in r0 */
static void fault_dump(uint32_t *frame)
{
    /* frame layout: R0 R1 R2 R3 R12 LR PC xPSR (8 words) */
    log("PC = %08lX LR = %08lX R0 = %08lX\n",
        frame[6], frame[5], frame[0]);
}

__attribute__((naked)) void HardFault_Handler(void)
{
    __asm volatile (
        "tst   lr, #4            \n"  /* EXC_RETURN bit 2: 0 = MSP, 1 = PSP */
        "ite   eq                \n"
        "mrseq r0, MSP           \n"  /* basic frame on MSP */
        "mrsne r0, PSP           \n"  /* (use PSP; add FP regs if EXC_RETURN says so) */
        "b     fault_dump        \n"
    );
}
```
(Stacked frame offsets: R0–R3 at 0x00–0x0C, R12 0x10, LR 0x14, PC 0x18, xPSR 0x1C. Log PC and LR, then reset.)

## 3. Why it escalated to HardFault instead of BusFault

BusFault is a *configurable* fault and is **disabled by default after reset**: `SCB->SHCSR` bit 17 (**BUSFAULTENA**) was not set. When a bus error occurs with the BusFault handler disabled, the ARMv7-M architecture **escalates it to a HardFault** and sets **HFSR.FORCED** (bit 30) — exactly what we see. (BFARVALID is captured by hardware even when the BusFault handler is disabled, which is why we can still see BFAR = 0x00000008 despite the escalation to HardFault.)

Other escalation paths — ruled out or less likely here:
- The fault occurring while already executing at or above the BusFault escalation priority (priority >= configurable BusFault priority) — can't tell for sure, but IPSR = 0 shows no active exception, so the BusFault priority check is not the trigger unless BASEPRI/PRIMASK was raised.
- Fault occurring while **PRIMASK or FAULTMASK** is set (which raises execution priority and forces escalation) — possible even in Thread mode, so check whether the caller runs inside a critical section; IPSR = 0 only rules out an ISR context.

To get precise BusFaults (and UsageFaults/MemManage) instead of escalation, enable them:

```c
SCB->SHCSR |= SCB_SHCSR_BUSFAULTENA_Msk
            | SCB_SHCSR_MEMFAULTENA_Msk
            | SCB_SHCSR_USGFAULTENA_Msk;
```

## 4. STM32F4 with flash aliased at 0x00000000 — would it fault?

**No fault.** With `BOOT0 = 0` the STM32F4 boots from main flash and flash is **aliased at 0x00000000**, so the address `0x00000008` is a valid, readable flash location.

What actually happens:
- `ldr r3, [r0, #8]` reads word `0x00000008` = **vector table entry 2** (after the initial SP at 0x0 and Reset at 0x4) = the **NMI_Handler address** (Thumb, so odd). So `r3` = NMI_Handler.
- The `ldr r0, [r0]` (tail-call sequence) loads word `0x00000000` = **vector table entry 0** = the **initial stack pointer value**, so `r0` = initial MSP value.
- `bx r3` then **branches into NMI_Handler in Thread mode** with `r0` = initial MSP — no exception, no fault.
- Typically `NMI_Handler` is the weak alias for `Default_Handler` (`b .`), so the CPU **silently hangs** with no fault recorded anywhere (a watchdog reset may eventually fire and mask the symptom).
- If `NMI_Handler` were a real function ending in `bx lr`, it "returns" to 0x08001B20 as if `sensor_poll` had completed — the NULL-pointer bug goes **completely unnoticed**, or worse, runs NMI code spuriously with garbage arguments.

Additional notes:
- Any *writes* through the NULL pointer would target the flash alias; flash cannot be written by normal stores (it needs the FLASH_CR unlock/program sequence), so on STM32F4 this typically sets a flash programming error flag (e.g. PGSERR/WRPERR) and may raise a bus error — different symptom from the read case, and not something to rely on.
- With other boot modes (boot from system memory or SRAM at 0x00000000), a different value is read from that address, leading to an arbitrary branch — even more unpredictable.

**Mitigation:** don't rely on fault behavior at all. Use the **MPU** to mark region **0x00000000–0x000000FF** (or larger) as **no-access** so NULL dereferences fault reliably (a MemManage fault, if enabled) even on parts that alias flash at 0, and add explicit NULL checks in code like `sensor_poll`.
