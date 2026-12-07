# HardFault register decode

## HFSR = 0x40000000

Only **bit 30 (FORCED)** is set.

- **FORCED** — the HardFault was *not* taken directly; it was forced because a lower-priority fault escalated. Here that escalation is a **BusFault raised during exception processing** (or with `SCB->SHCSR` BUSFAULTENA clear): when a BusFault occurs while the core is already handling an exception (e.g. during exception entry/stacking) it cannot be taken separately, so it is escalated to HardFault. This tells you the *root* fault is recorded in CFSR, and HardFault is just the escalation path.

## CFSR = 0x00008200

Two bits set, both in the BusFault Status Register (BFSR, CFSR[15:8]):

| Bit | Name | Meaning |
|-----|------|---------|
| 9   | **PRECISERR** | Precise data bus fault: the offending access is precisely identified (not an imprecise/deferred write-buffer error). |
| 15  | **BFARVALID** | The BusFault Address Register holds the valid address of the faulting access. |

Nothing is set in the MemManage (MMFSR) or UsageFault (UFSR) fields — in particular **MMARVALID (bit 7) is clear**, so there was no MemManage fault at all.

## Which address register is valid, and the faulting access

- **BFAR = 0x20030000 is the valid address** (BFARVALID = 1).
- **MMFAR is *not* valid.** MMFAR only carries meaning when MMARVALID = 1 (a MemManage fault). It happens to contain the same value here, but that is coincidence/stale content — it carries no information.
- Because PRECISERR is set, the fault is a **data access (load or store) to address 0x20030000** that the bus could not complete — the core stopped at exactly the instruction performing that access.

## Most likely cause

The part has **192 KB of SRAM based at 0x20000000**, i.e. the valid SRAM range is:

```c
/* SRAM: 0x20000000 .. 0x2002FFFF (192 * 1024 - 1 bytes) */
#define SRAM_START  0x20000000u
#define SRAM_SIZE   (192u * 1024u)
#define SRAM_END    (SRAM_START + SRAM_SIZE)   /* 0x20030000 */
```

**0x20030000 is exactly the first byte past the top of SRAM.** There is no memory there, so the bus aborts and, with a precise error recorded, escalates to HardFault.

The most likely cause is therefore a **data access beyond the end of RAM**, e.g.:

- a **buffer overflow / out-of-bounds array write or read** that runs off the top of a static buffer, or
- an **out-of-bounds pointer** (bad index, `malloc`-style bump pointer past the heap region, corrupted pointer), or
- a **linker memory layout error** placing data/stack above 0x2002FFFF.

A typical reproduction:

```c
static uint8_t buffer[100];          /* ends near top of .bss/.data */
buffer[100] = 0;                     /* walks off the end into 0x20030000 -> PRECISERR, BFAR = 0x20030000 */
```

To confirm, disassemble around the stacked PC (from the exception frame) and check which instruction/access produced address 0x20030000, then trace which buffer or pointer overran.