# HardFault register decode

## Raw values

| Register | Value | Binary (bits set) |
|---|---|---|
| HFSR | `0x40000000` | bit 31 |
| CFSR | `0x00008200` | bits 15 and 9 |
| BFAR | `0x20030000` | — |
| MMFAR | `0x20030000` | — |

## Bit-by-bit decode

### HFSR = 0x40000000

- **Bit 31 — FORCED**: The HardFault was *forced* — an escalated fault, not a direct HardFault. Some other configured exception (here, a BusFault) took the exception path while HardFault escalation was in effect. This happens when the fault occurs while the originating fault handler is disabled (e.g. `SHCSR.BUSFAULTENA = 0`, or the fault happened before it was enabled / while the bus-fault handler wasn't active), so the BusFault is routed to the HardFault handler instead.

### CFSR = 0x00008200

The CFSR is split into three status registers: MMFSR = bits [7:0], BFSR = bits [15:8], UFSR = bits [31:16].

- **Bit 15 — BFARVALID (BFSR)**: The BFAR register holds a valid fault address. **BFAR = 0x20030000 is meaningful.**
- **Bit 9 — SETALL (BFSR)**: A *precise* bus error: the BusFault occurred on the exact instruction that accessed the bad address, the stack frame corresponds to the currently active exception, and BFAR is valid. This means the faulting instruction can be identified from the stacked PC in the exception frame.

No other bits are set — in particular:

- **MMFARVALID (bit 7) is *not* set**, and no MMFSR bits are set at all → the MemManage fault status is clean and **MMFAR is stale/meaningless**. (The MMFAR value equaling BFAR is a red herring; MMFAR is only valid when MMFARVALID = 1.)
- No UFSR bits (no usage fault: not UNALIGNED, DIVBYZERO, INVSTATE, etc.).
- BFSR IMPRECIS (bit 8) is clear → the fault is precise, not deferred.

## Which address register is valid, and the faulting access

- **BFAR is the valid address register** (BFARVALID = 1). **MMFAR is not valid** (MMFARVALID = 0).
- The faulting access was a **precise bus error on a data access to address `0x20030000`** (read or write — the BusFault itself doesn't encode direction, but it is an access to an address that has no responder on the bus). Because SETALL is set, the stacked PC identifies the exact faulting instruction.

## Most likely cause

The device has **192 KB of SRAM at 0x20000000**, so SRAM occupies:

```
0x20000000 .. 0x2002FFFF   (192 KB = 0x30000 bytes)
```

The faulting address **0x20030000 is exactly the first byte past the end of SRAM** — an address with no memory (and no peripheral) mapped behind it, so the bus returns an error.

This is the classic signature of a **buffer overrun / out-of-bounds array access**: code walked (or wrote) one element past the end of a SRAM-resident buffer. Typical culprits:

```c
uint8_t buf[64];              // last valid byte at 0x2002FFFF
buf[64] = x;                  // off-by-one -> access at 0x20030000 -> BusFault
```

or an unchecked `memcpy`/loop index that runs to one element beyond the buffer's end.

Other candidates worth ruling out, given the address lands exactly at the SRAM boundary:

- **Stack overflow**: if a thread/main stack grew downward past 0x20000000 it would fault at 0x20000000, not 0x20030000 — but a stack placed high in SRAM growing upward is not typical; still, verify with the stacked SP.
- A pointer computed from a buffer end (`&buf[len]` with `len == capacity`) or a DMA descriptor overrun.

**Diagnosis:** precise bus fault writing/reading the first word past the end of the 192 KB SRAM — almost certainly an off-by-one buffer overflow in firmware. The stacked PC (valid because SETALL/precise) points directly at the offending instruction.