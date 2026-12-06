# HardFault register decode

## HFSR = 0x40000000

| Bit | Field | Meaning |
|-----|-------|---------|
| 30 | **FORCED** = 1 | A configured fault exception that is **not enabled** was taken, and the core escalated ("forced") it into a HardFault. Bits 0 (VECTTBL) and 1 (DEBUGEVT) are clear. |

FORCED is the only bit set. This tells us the underlying fault was a *masked/disabled* exception — almost certainly the **BusFault** exception, since BusFault is disabled by default unless the firmware sets `SCB->SHCSR |= SCB_SHCSR_BUSFAULTENA_Msk`. Because it was disabled, the bus fault became a HardFault.

## CFSR = 0x00008200

0x00008200 = bit 9 + bit 15. Both live in the **BFSR** (bus fault status register, bits 15:8):

| Bit | Field | Meaning |
|-----|-------|---------|
| 9 | **PRECISERR** = 1 | **Precise data bus error**: the offending bus access is precisely attributable to the current instruction — the faulting access is synchronous and the PC in the stack frame points at the exact instruction that performed it. |
| 15 | **BFARVALID** = 1 | The **BFAR** register holds the address of the faulting bus access, so BFAR is valid and trustworthy. |

Everything else is clear, notably:
- **MMARVALID (bit 7) = 0** → this is *not* an MPU/memory-management fault; the MMFAR value is meaningless (stale), despite also reading 0x20030000.
- No IMPRECISERR (bit 10), STKERR/UNSTKERR/LSPERR (bits 11–14), IBUSERR (bit 8).
- No UFSR bits (bits 31:16) → not an undefined instruction, INVSTATE, NOCP, UNALIGNED, DIVBYZERO, etc.

## Which address register is valid, and the faulting access

**BFAR is the valid address register** (BFARVALID = 1). The faulting access was a **data access (read or write) to address 0x20030000** on the bus, reported precisely: the instruction at the saved PC is the one that touched 0x20030000. MMFAR = 0x20030000 is a red herring — MMARVALID is clear, so MMFAR must be ignored.

## Most likely cause

On this part, SRAM is 192 KB starting at 0x20000000, so valid SRAM is:

```
0x20000000 .. 0x2002FFFF   (0x20000000 + 0x30000 - 1)
```

**0x20030000 is exactly the first word *above* the top of SRAM** — there is no memory/bus slave there, so any access to it raises a bus (decode) error. This is the classic signature of an **out-of-bounds access just past the end of SRAM**:

- a buffer/array or stack-based object overflowing past its end (e.g. writing `buf[len]` one element too far, or `memcpy`/`sprintf` overrun), or
- a pointer incremented/walked past the end of an SRAM-resident buffer, or a corrupted index/pointer that lands in the unmapped region, or
- an oversized stack/heap allocation that grows past the end of the SRAM region.

Because PRECISERR is set, the exact offending instruction is known: disassemble at the pushed PC from the exception stack frame to find the load/store that touches 0x20030000 and trace which buffer overran.

The reason the CPU landed in `HardFault_Handler` rather than a `BusFault_Handler` is the HFSR FORCED bit: BusFault was never enabled in `SCB->SHCSR`, so the precise bus error escalated to a HardFault. Enabling `SCB_SHCSR_BUSFAULTENA_Msk` would give a dedicated BusFault handler with the same BFAR/CFSR information.

## Quick verification snippet

```c
void HardFault_Handler(void) {
    uint32_t hfsr = SCB->HFSR;   /* 0x40000000 -> FORCED           */
    uint32_t cfsr = SCB->CFSR;   /* 0x00008200 -> PRECISERR|BFARVALID */
    uint32_t bfar = SCB->BFAR;   /* 0x20030000 -> valid fault address */

    if ((cfsr & SCB_CFSR_BFARVALID_Msk) && (cfsr & SCB_CFSR_PRECISERR_Msk)) {
        /* Precise data bus error at 0x20030000: one word past the
           192 KB SRAM end (0x2002FFFF) -> out-of-bounds access. */
    }
    for (;;) {}
}
```