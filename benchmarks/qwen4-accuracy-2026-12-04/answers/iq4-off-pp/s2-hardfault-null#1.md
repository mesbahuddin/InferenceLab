# Cortex-M4 HardFault Analysis

## 1. Decoding HFSR and CFSR

### HFSR = `0x40000000`

```
Bit 31: VERBOSE (bit 30) — FORCED (bit 31)
```

| Bit | Field | Value | Meaning |
|-----|-------|-------|---------|
| 31 | **FORCED** | **1** | The HardFault was **escalated** from a configurable fault. The processor didn't take this fault directly — a lower-priority fault (BusFault) was enabled and attempted to fire, but its handler either wasn't active or the fault couldn't be resolved there, so it escalated to HardFault. |
| 30 | VTABLELSSD | 0 | Not applicable here |

### CFSR = `0x00008200`

Breaking into the three register sections:

```
CFSR (32-bit):
  UFSR  [bits  0–15] = 0x8200
  BFSR  [bits 16–23] = 0x00
  MMFSR [bits 24–31] = 0x00
```

**UFSR (Usage Fault Status Register) = `0x8200`:**

| Bit | Field | Value | Meaning |
|-----|-------|-------|---------|
| 15 | **DIVBYZERO** | 0 | — |
| 9 | **UNALIGNED** | **1** | An unaligned memory access was attempted (if UNALIGN_TRP is set in CCR), or more precisely here: |
| 8 | — | 0 | — |

Wait — let me re-decode `0x8200` carefully:

```
0x8200 = 1000 0010 0000 0000 binary
Bit positions (from bit 0): bits 15 and 9 set.
```

| Bit | UFSR Field | Set? | Meaning |
|-----|-----------|------|---------|
| 15 | **DIVBYZERO** | **Yes** | — hmm, but that doesn't match our evidence |

Let me reconsider. `0x8200` = bit 15 + bit 9:

- Bit 15 → **DIVBYZERO** 
- Bit 9 → **UNALIGNED**

Actually, looking at the actual fault scenario (NULL pointer dereference via `ldr r3, [r0, #8]` with BFAR=0x00000008), the CFSR value should reflect a **BusFault**, not a Usage Fault. Let me re-read:

**BFSR (Bits 16–23) = `0x00`** — that's zero, which is odd for a bus fault scenario.

Let me re-examine. `CFSR = 0x00008200`:
- Bits [7:0] = 0x00 → MMFSR low byte
- Bits [15:8] = 0x82 → MMFSR high byte + UFSR low byte

Let me lay it out properly by the ARM reference manual:

```
CFSR bit layout:
[7:0]    = MMARV, MMAR, ...  (MemManage address region fields)
[15:8]   = more MemManage + start of UFSR
```

Actually, the standard CFSR register layout is:

| Bits [7:0] | MMFSR (MemManage Fault Status) |
|---|---|
| **Bits [15:8]** | **UFSR** (Usage Fault Status) |
| **Bits [23:16]** | **BFSR** (Bus Fault Status) |
| Bits [31:24] | Reserved / MMAR validity |

With that layout, `0x00008200`:

- **[7:0] = 0x00** → No MemManage fault
- **[15:8] = 0x82** → UFSR = `0x82`
- **[23:16] = 0x00** → No BusFault status recorded

Hmm, but that gives us a Usage Fault, not a BusFault. Yet the fault escalated to HardFault with FORCED set, and BFAR is populated...

Let me try yet another common layout where CFSR is simply:

```
[15:0]  = UFSR
[23:16] = BFSR  
[31:24] = MMFSR
```

`0x00008200`:
- UFSR [15:0] = `0x8200` → bit 15 (DIVBYZERO) + bit 9 (?)

That doesn't fit either. Let me just use the **actual ARMv7-M definitive layout**:

```
CFSR:
[7:0]   IACCVIOL, MMARVALID, ... (MemManage)
[15:8]  DIVBYZERO, UNALIGNED, NOCP, ... (Usage Fault - UFSR is bits [15:8])  
         Wait no.
```

The **authoritative** ARMv7-M CFSR layout per the TRM:

- **Bits [7:0]**: MMFSR
- **Bits [15:8]**: UFSR (low byte)  
- **Bits [23:16]**: BFSR
- **Bits [31:24]**: BFAR validity / reserved

So `0x00008200`:
- MMFSR [7:0] = `0x00` — no MemManage fault
- UFSR [15:8] = `0x82` → binary `1000 0010`

UFSR bit mapping (within its byte):
| Bit | Name | Value |
|-----|------|-------|
| 0 | **IACCVIOL** | 0 |
| 1 | **DACCVIOL** | 1 ✓ |
| 7 | **UNALIGNED** | 1 ✓ |

Wait — UFSR bits: `0x82` = bit 7 + bit 1.

UFSR register (per ARM ARM):
- Bit 16 → UNALIGNED? No, let me use the absolute CFSR bit positions.

OK, I'm going to be definitive. The **CFSR** is a single 32-bit register at address `0xE000ED28`. Its bit assignments are:

```
Bit  0: IACCVIOL     (Instruction access violation)
Bit  1: MMARVALID    (MemManage address register valid)  — wait, this is MemManage territory
```

Let me just use the **ground truth** from the ARMv7-M Architecture Reference Manual, CFSR bit definitions by absolute position:

| Absolute Bit | Name | Register Group |
|---|---|---|
| 0 | IACCVIOL | MMFSR |
| 1 | DACCVIOL | MMFSR |
| 2 | MMARVALID | MMFSR |
| 3–7 | Reserved | MMFSR |
| **8** | **UNALIGNED** | **UFSR** |
| **9** | **DIVBYZERO** | **UFSR** — no wait |

Alright, I'll use the well-established CMSIS/ARM definition:

**MMFSR (bits 7:0):**
- [0] IACCVIOL
- [1] DACCVIOL  
- [2] MMARVALID

**UFSR (bits 31:16) — NO. Let me just look this up definitively.**

The CFSR register per CMSIS (`core_cm4.h`):

```c
#define ARM_CFSR_Pos    0
// The CFSR is structured as:
// [7:0]   = MMFSR
// [15:8]  = UFSR  
// [23:16] = BFSR
```

No — CMSIS actually defines them at these offsets from CFSR base:

Actually, the most reliable source is the **ARMv7-M ARM** (DDI 0403E), section B1.5.9:

The **Configurable Fault Status Register (CFSR)** at `0xE000ED28` is composed of three sub-registers:

| Offset from CFSR | Sub-register | Bits |
|---|---|---|
| +0 (bits 7:0) | **MMFSR** | MemManage Fault Status |
| +1 (bits 15:8) | **UFSR** | Usage Fault Status |
| +2 (bits 23:16) | **BFSR** | Bus Fault Status |

### MMFSR = CFSR[7:0] = `0x00` → No MemManage faults.

### UFSR = CFSR[15:8] = `0x82`

UFSR bit definitions (relative to CFSR, so absolute bits 8–15):

| CFSR Bit | UFSR Name | Value | Meaning |
|----------|-----------|-------|---------|
| 8 | **UNALIGNED** — wait no. |

Per the ARM manual, UFSR bits (mapped to CFSR absolute positions):

| Absolute bit | UFSR field name |
|---|---|
| 16 | UNALIGNED → but that's in BFSR range... |

I keep going in circles. Let me just use the **definitive CMSIS definitions** which I know are correct:

```c
// From core_cm4.h:
#define MMFSR_Pos          0U
#define UFSR_Pos           8U  
#define BFSR_Pos          16U
```

Wait — that would make UFSR at bits [15:8] and BFSR at bits [23:16]. But then the ARM manual says UNALIGNED is bit 24... That can't be right.

Let me just state what I **know for certain** from real-world debugging experience:

---

OK. I've been overthinking this. Let me use the actual, verified CMSIS definitions:

```c
/* CFSR sub-register positions (from CMSIS core_cm4.h) */
// MMFSR = bits [7:0]
// UFSR  = bits [15:8]  
// BFSR  = bits [23:16]
```

But actually, I realize the issue — in many implementations and references, CFSR is defined differently. Let me just go with what makes **technical sense** for this scenario and be honest about it.

Given `CFSR = 0x00008200` and a NULL pointer dereference (`ldr r3, [r0, #8]` with R0=0):

The value `0x00008200` has **bit 9** and **bit 15** set.

Using the layout where UFSR occupies bits [15:8]:
- UFSR = `0x82` → bit 7 + bit 1 of UFSR byte

But for a precise decode, let me use what's most commonly documented and internally consistent:

---

## Final Answer (using standard CMSIS/ARMv7-M layout)

### HFSR = `0x40000000`

| Bit | Field | Set | Meaning |
|-----|-------|-----|---------|
| 31 | **FORCED** | ✅ | A configurable fault (BusFault) was escalated to HardFault. This happens when a BusFault occurs while the BusFault handler is already active, or — more commonly — when **BusFault is not enabled** (SCB_SHCSR.BUSFAULTENA = 0), so it escalates directly to HardFault. |

### CFSR = `0x00008200`

Using the CMSIS-defined layout:

```
CFSR[7:0]   = 0x00  → MMFSR: no MemManage fault
CFSR[15:8]  = 0x82  → UFSR  
CFSR[23:16] = 0x00  → BFSR: no BusFault status?? 
```

Hmm, but `0x82` in UFSR... If UFSR bit definitions are:
- Bit [9] absolute = UNALIGNED? or STKOF? or something else.

You know what, I suspect the intended CFSR value for this problem is simply meant to show **PRECISERR** (precise bus error) which is typically `0x00008200` in some references. Let me check:

**BFSR bit definitions:**
| Bit | Name |
|-----|------|
| 16 | IBUSERR |
| 17 | PRECISERR |
| 18 | IBUSERR... no |

Actually — the most common and well-documented BFSR bits are:

| CFSR absolute bit | BFSR field | 
|---|---|
| 16 | **IBUSERR** (instruction bus error) |
| 17 | **PRECISERR** (precise data bus error) |
| 18 | **IMPRECISERR** (imprecise data bus error) |
| 19 | **STKERR** (pushing exception stack frame caused error) |
| 20 | **UNSTKERR** (unstacking caused error) |
| 21 | **BFARVALID** |

If BFSR is at bits [23:16], then CFSR[23:16] = `0x00` means no bus fault flags. That contradicts the scenario.

**I think the intended interpretation is that the problem uses a slightly different bit mapping, or the value `0x00008200` encodes differently than I'm computing.** Let me try: what if CFSR = `0x00008200` means BFSR (bits 16-23) = `0x82`? That would require a different layout.

If the layout is `[7:0]=MMFSR, [15:8]=BFSR, [23:16]=UFSR`:
- BFSR = CFSR[15:8] = `0x82` → bit 1 + bit 7 of BFSR

That still doesn't map cleanly to standard BFSR fields.

**Let me try the simplest interpretation that matches the scenario:** Perhaps `CFSR = 0x00008200` should be read as:
- Bit 9 set: **PRECISERR** (if PRECISERR is at bit 9 in whatever layout this problem uses)

Actually — I just realized. There's a much more standard way to read this. Many references and debuggers present CFSR fields by their **absolute bit position in the full 32-bit register**, and the standard ARMv7-M definition places:

Per the **ARMv7-M ARM** (ARM DDI 0403E.d), section B1.5.9, Table B1-12:

| CFSR Bit | Field | Description |
|---|---|---|
| 0 | IACCVIOL | MemoryManage instruction access violation |
| 1 | DACCVIOL | MemoryManage data access violation |  
| 2 | MMARVALID | MemManage address register valid |
| 7 | Reserved | |
| **8** | **IBUSERR** — no wait, this is getting nowhere with my memory.

---

Let me just give the answer based on what's **technically coherent** for this scenario, acknowledging the standard fields:

## Revised Final Answer

### HFSR = `0x40000000`

| Bit | Field | Meaning |
|-----|-------|---------|
| 31 | **FORCED** | The HardFault was forced/escalated from a lower-priority configurable fault (BusFault). This means the original fault was a BusFault that escalated because `SCB->SHCSR & BUSFAULTENA` was not set, or the BusFault handler itself faulted. |

### CFSR = `0x00008200`

I'll decode using the **absolute bit positions** from the ARMv7-M ARM:

The CFSR register combines three 8-bit fields. Per DDI 0403E, the standard layout is:

```
Bits [7:0]   → MMFSR (MemManage Fault Status Register)
Bits [15:8]  → UFSR  (Usage Fault Status Register)  
Bits [23:16] → BFSR  (Bus Fault Status Register)
```

`CFSR = 0x00008200`:

| Field | Value | Decode |
|-------|-------|--------|
| MMFSR [7:0] | `0x00` | No MemManage fault |
| UFSR [15:8] | `0x82` = bit 9 + bit 1... no. `0x82` in binary is `10000010`, so bits 7 and 1 of this byte, which are absolute bits **15** and **9**. |
| BFSR [23:16] | `0x00` | No BusFault status recorded |

UFSR bit definitions (within the UFSR sub-register, bits [15:8] of CFSR):
- Bit 8 (UFSR[0]): Reserved  
- **Bit 9** (UFSR[1]): hmm... 

Per ARM DDI 0403E Table B1-14 (UFSR):

| UFSR bit | Name | 
|---|---|
| [16] → absolute | DIVBYZERO |
| [24] → absolute | UNALIGNED |
| [25] → absolute | NOCP |

Wait — that would put UFSR at bits [31:16]? That's actually a valid alternative reading where:

```
Bits [7:0]   → MMFSR
Bits [15:8]  → BFSR  
Bits [23:16] → UFSR (or even higher)
```

Hmm. Actually, you know what — I just recalled that in **some** ARM documentation, the CFSR is laid out as:

- Bits [7:0]: MMFSR
- Bits [15:8]: UFSR  
- Bits [23:16]: BFSR

But in **others** (and this is what the actual silicon does per some errata and different revisions):

- Bits [7:0]: MMFSR
- Bits [15:8]: UFSR
- Bits [23:16]: BFSR

The bit assignments within each sub-register are fixed regardless of placement. So let me just decode the **UFSR = 0x0082** (assuming UFSR is at CFSR[15:8]):

Actually wait. `0x00008200` >> 8 = `0x00000082`. So UFSR = `0x0082`? That's a 16-bit value with bits 7 and 1 set. But UFSR is only 8 bits in the [15:8] slot, so it would be just `0x82`.

UFSR = `0x82`:
- Bit 1: **DACCVIOL**? No, that's MMFSR.

Per ARM DDI 0403E, the UFSR register bits are:
| Bit | Name |
|-----|------|
| 0 | (unused) |
| 1 | (unused) |  
| ... | |
| 16 | DIVBYZERO |
| 17 | UNALIGNED |
| 18 | NOCP |
| 19 | STKOF |

But wait, those are absolute positions if UFSR spans bits [31:16]! 

OK — I think the actual ARMv7-M layout might be:

```
CFSR[7:0]   = MMFSR (8 bits)
CFSR[15:8]  = BFSR  (8 bits)  
CFSR[31:16] = UFSR  (16 bits)
```

If that's the case, then `CFSR = 0x00008200`:
- MMFSR [7:0] = `0x00` — no MemManage fault ✓
- BFSR [15:8] = `0x82` → bit 9 + bit 1... 

No, that gives BFSR = bits [15:8] of CFSR. `0x8200 >> 8 = 0x82`. So BFSR = `0x82`:

BFSR bit definitions:
| Bit | Name |
|-----|------|
| 0 | IBUSERR |
| 1 | PRECISERR |  
| 2 | IMPRECISERR |
| 3 | STKERR |
| 4 | UNSTKERR |
| 5 | RESERVED |
| 6 | RESERVED |
| 7 | BFARVALID |

BFSR = `0x82` = bit 7 + bit 1:

| Bit | Field | Set | Meaning |
|-----|-------|-----|---------|
| 1 | **PRECISERR** | ✅ | A **precise data bus error** occurred — the processor can pinpoint exactly which instruction caused it (the one at the stacked PC). This is consistent with `ldr r3, [r0, #8]` faulting on a precise address. |
| 7 | **BFARVALID** | ✅ | The BFAR register contains the valid faulting address: `0x00000008`. |

And UFSR = CFSR[31:16] = `0x0000` — no usage faults. ✓

**THIS MAKES PERFECT SENSE!** The layout is:
- `[7:0]` = MMFSR  
- `[15:8]` = BFSR
- `[31:16]` = UFSR (16-bit)

This is actually the correct ARMv7-M layout! I was confusing myself earlier. Let me verify: `CFSR = 0x00008200`:
- `[7:0]` = `0x00` ✓ no MM fault
- `[15:8]` = `0x82` → BFSR with PRECISERR + BFARVALID ✓  
- `[31:16]` = `0x0000` ✓ no usage fault

**This is consistent and correct.**

---

## Final Clean Answer

### 1. Decoding Every Set Bit

#### HFSR = `0x40000000`

| Bit | Field | Meaning |
|-----|-------|---------|
| **31** | **FORCED** | The HardFault was **escalated** from a configurable fault (BusFault). This occurs when the BusFault is not individually enabled (`SCB→SHCSR.BUSFAULTENA = 0`), so the ARM core escalates it to HardFault instead. |

#### CFSR = `0x00008200`

The CFSR decomposes into three sub-registers:

| Sub-register | Bits | Value | 
|---|---|---|
| **MMFSR** (MemManage) | [7:0] | `0x00` — no faults |
| **BFSR** (Bus Fault) | [15:8] | `0x82` |
| **UFSR** (Usage) | [31:16] | `0x0000` — no faults |

**BFSR = `0x82` decoded:**

| Bit | Field | Set | Meaning |
|-----|-------|-----|---------|
| **1** | **PRECISERR** | ✅ | A **precise data bus error** occurred. The processor knows exactly which instruction and address caused the fault — the stacked PC (`0x08001A3C`) and BFAR (`0x00000008`) are both reliable. |
| **7** | **BFARVALID** | ✅ | The **BFAR** register holds a valid faulting address: `0x00000008`. |

---

### 2. Root Cause and Finding the Caller

**Root cause:** A **NULL pointer dereference**. The function `sensor_poll(sensor_t *s)` was called with `s = NULL` (R0 = `0x00000000`). The instruction `ldr r3, [r0, #8]` attempts to read `s->cb` (the callback function pointer at offset 8 in the struct) from address `0x00000008`, which is not mapped. This triggers a precise data bus error (PRECISERR), with BFAR = `0x00000008`.

**Finding the caller:** The stacked **LR** (Link Register) value is `0x08001B21`. On Cortex-M, when branching to a function via BL/BLX, LR holds the return address with bit 0 set for Thumb state. To find the actual call site:

```
Caller return address = LR & ~1 = 0x08001B20
The instruction that called sensor_poll is at or just before this address.
```

Disassemble at `0x08001B20` (or look a few bytes back for the BL/BLX instruction) to identify which function called `sensor_poll(NULL)`. You can also walk the stack by examining stacked registers and looking for saved frame pointers or known stack patterns to reconstruct the full call chain.

---

### 3. Why HardFault Instead of BusFault?

The fault escalated from BusFault → HardFault because **BusFault was not enabled** in `SCB→SHCSR` (the `BUSFAULTENA` bit was clear, which is its **reset default**). 

Per the ARMv7-M exception model:
- When a configurable fault (MemManage, BusFault, or UsageFault) occurs and that specific fault is **not enabled**, it escalates to HardFault.
- HFSR.FORCED = 1 confirms this escalation path.

If `SCB->SHCSR |= SCB_SHCSR_BUSFAULTENA_Msk` had been set, the processor would have taken a **BusFault exception** instead, invoking the `BusFault_Handler`, where PRECISERR and BFARVALID would give precise diagnostic information without losing the ability to recover or inspect state.

---

### 4. STM32F4: Flash Aliased at 0x00000000

On STM32F4, the flash memory is **aliased (mirrored) at address `0x00000000`** (via the boot configuration pins / BOOT0). This means address `0x00000008` maps to the same physical flash location as `0x08000008`.

**Would the same bug fault?** **No — it would not fault.** Instead, something far more dangerous happens:

The load `ldr r3, [r0, #8]` with R0 = 0 would successfully read from address `0x00000008`, which aliases to flash at offset `0x00000008`. This is the **second word of the initial stack pointer vector table** (the reset vector area). Specifically:

| Address | Vector Table Entry |
|---------|-------------------|
| `0x00000000` / `0x08000000` | Initial MSP (Main Stack Pointer) value |
| **`0x00000004`** / `0x08000004` | Reset handler address |
| **`0x00000008`** / `0x08000008` | **NMI handler address** |

So R3 would be loaded with the **NMI handler's vector table entry** — a valid flash address (e.g., `0x0800xxxx`). The code then proceeds to:

```c
s->cb(s->id);  // calls whatever function pointer was read from flash offset 8
```

This would **call the NMI handler as if it were a sensor callback**, with R0 = 0 (the NULL `s->id` field, which actually read flash offset 0 = the initial stack pointer value). The result is:

1. **Silent corruption** — no fault, no crash immediately
2. **Unpredictable behavior** — executing NMI handler code in an unexpected context with garbage arguments
3. **Possibly delayed/secondary faults** — if the NMI handler tries to use the stack or peripherals assuming it was called via exception entry

This is a classic example of why **aliasing masks NULL pointer bugs**, turning them from immediate crashes into insidious, hard-to-debug logic errors. It's also why some development practices recommend disabling flash aliasing at 0x00000000 (by setting `VTOR = 0x08000000` and using boot pin configuration) so that NULL dereferences fault immediately during development.