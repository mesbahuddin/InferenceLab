# HardFault decode

Registers as reported:

- `HFSR  = 0x40000000`
- `CFSR  = 0x00008200`
- `BFAR  = 0x20030000`
- `MMFAR = 0x20030000`

## 1. HFSR = 0x40000000

Binary: `0100 0000 0000 0000 0000 0000 0000 0000`

| Bit | Name | Value |
|-----|------|-------|
| 31  | DEBUGEVT | 0 |
| 30  | **FORCED** | **1** |
| 1   | VECTTBL  | 0 |
| 0   | reserved | 0 |

The only status bit set is **bit 30 — FORCED**.

- **FORCED (bit 30)** — set when the processor *forces* the HardFault exception entry (a forced HardFault), rather than the exception being a plain fault-generated exception. All other bits (DEBUGEVT at bit 31, VECTTBL at bit 1, reserved bits 0 and 2–29) are clear, i.e. the fault was **not** forced by a debug event and **not** a vector-table-forced entry.

## 2. CFSR = 0x00008200

Binary: `0000_0000_0000_0000_1000_0010_0000_0000`

The Configurable Fault Status Register is split into three fields:

| Field | Bits | Contents |
|-------|------|----------|
| MMFSR | 0–7  | IACCVIOL (0), DACCVIOL (1), MUNSTKERR (3), MSTKERR (4), MLSPERR (5), MMARVALID (7) |
| BFSR  | 8–15 | IBUSERR (8), **PRECISERR (9)**, IMPRECISERR (10), UNSTKERR (11), STKERR (12), LSPERR (13), BFARVALID (15) |
| UFSR  | 16–31 | UNDEFINSTR (16), INVSTATE (17), INVPC (18), NOCP (19), UNALIGNED (24), DIVBYZERO (25) |

Exactly two bits are set:

- **bit 9 — PRECISERR (precise data bus error)** — a data bus error occurred and it is *precise*: the processor can identify the exact faulting instruction (the stacked PC points to the instruction that performed the bad access).
- **bit 15 — BFARVALID** — the **BFAR** register contains the address of the access that caused the fault.

Not set (of importance here):

- **bit 7 — MMARVALID = 0** → **MMFAR is NOT valid.** Do **not** trust the value sitting in MMFAR (it reads `0x20030000`, but that is a stale/meaningless value and must be discarded).
- All other CFSR bits (MMFAULT/IACCVIOL, DACCVIOL, MUNSTKERR/MSTKERR/MLSPERR, IMPRECISERR, IBUSERR, UNALIGNED, DIVBYZERO, ...) are clear.

In plain C, the decoder looks like:

```c
#define SCB_HFSR_FORCED_Msk   (1UL << 30)
#define SCB_HFSR_DEBUGEVT_Msk (1UL << 31)
#define SCB_HFSR_VECTTBL_Msk  (1UL << 1)

#define SCB_CFSR_PRECISERR_Msk (1UL << 9)   /* BFSR bit 1 */
#define SCB_CFSR_BFARVALID_Msk (1UL << 15)  /* BFSR bit 7 */
#define SCB_CFSR_MMARVALID_Msk (1UL << 7)   /* MMFSR bit 7 */

static void decode_hardfault(void)
{
    uint32_t hfsr  = SCB->HFSR;
    uint32_t cfsr  = SCB->CFSR;
    uint32_t bfar  = SCB->BFAR;
    uint32_t mmfar = SCB->MMFAR;

    if (hfsr & SCB_HFSR_FORCED_Msk)
        /* processor forced the HardFault entry */;
    if (hfsr & SCB_HFSR_DEBUGEVT_Msk)
        /* forced by a debug event (NOT set here) */;
    if (hfsr & SCB_HFSR_VECTTBL_Msk)
        /* forced entry via the vector table (NOT set here) */;

    if (cfsr & SCB_CFSR_PRECISERR_Msk)
        /* precise data bus error -- PC points at the faulting access */;
    if (cfsr & SCB_CFSR_BFARVALID_Msk) {
        /* bfar is valid: the faulting data access targeted bfar */;
        (void)bfar;
    } else {
        /* BFAR must not be trusted */;
    }

    if (cfsr & SCB_CFSR_MMARVALID_Msk)
        /* MMFAR is valid -- NOT the case here */;
    else
        /* MMFAR (0x20030000) is stale; ignore it */;
    (void)mmfar;
}
```

## 3. Which address register is valid — BFAR, not MMFAR

**BFAR is the valid register** (`BFARVALID` is set, bit 15 of CFSR). Its contents are:

```c
/* BFAR == 0x20030000 : the address of the faulting data access */
```

`MMFAR` is **not** valid: `MMARVALID` (CFSR bit 7) is clear, so its value `0x20030000` is stale/uninitialized and must be ignored.

## 4. What the faulting access was

A **precise data bus error** — a data access (load/store) to the address `0x20030000` that the bus could not complete. Because the error is precise, the stacked PC in the exception frame points to the faulting instruction. The registers given do not tell us whether it was a read or a write — only that it was a data-bus access to `0x20030000`.

## 5. Most likely cause (192 KB SRAM at 0x20000000)

A 192 KB SRAM region at `0x20000000` spans:

```c
/* SRAM: 0x20000000 .. 0x2002FFFF  (0x20000000 + 0x00030000 - 1) */
```

The faulting address `0x20030000` is **exactly one byte past the end of the SRAM region** (`0x20000000 + 192 KB`). So the most likely cause is an **out-of-bounds SRAM access** — e.g. a buffer/array written (or read) past the end of an SRAM-resident object: classic buffer-overflow / off-by-one overrun, a pointer advanced past the region, or an index that exceeds the buffer. Nothing backs `0x20030000`, so the bus cannot complete the access and the processor takes the precise data bus error.

Recommended debugging path:

1. Read the stacked PC from the exception frame (or the `xPSR`/`LR` of the HardFault handler) to find the exact faulting instruction.
2. Inspect the SRAM/buffer it touches at that PC — check buffer sizes, indices, and pointer arithmetic around the call site.
3. Confirm no peripheral/region is (or should be) mapped at `0x20030000`.
4. Re-run with stack guard / bounds checking (e.g. MPU region for the SRAM) to catch the overrun early.

**Bottom line:** `HFSR` bit 30 (FORCED) and `CFSR` bits 9 (PRECISERR) + 15 (BFARVALID) are the only set status bits. The valid faulting address is in **BFAR = `0x20030000`** — one word past the 192 KB SRAM region — i.e. a precise data access to an invalid address just beyond the SRAM (almost certainly an out-of-bounds buffer access). The value in MMFAR is not valid and must be ignored.
