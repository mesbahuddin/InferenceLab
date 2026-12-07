# Cortex-M4 HardFault Analysis

## 1. Decode Every Set Bit in HFSR and CFSR

### HFSR = 0x40000000

| Bit | Name      | Value | Meaning |
|-----|-----------|-------|---------|
| 31  | DEBUG\_EVENT | 0 | Fault not caused by external debug event |
| 30  | FORCED    | **1** | A configurable fault (MemManage, BusFault, or UsageFault) was escalated to HardFault |

### CFSR = 0x00008200

The CFSR register (0xE000ED28) is a 32-bit composite of three 8-bit fault status registers:

- **Bits [7:0] — MFSR (MemManage Fault Status)** = 0x00 → no MemManage faults
- **Bits [15:8] — BFSR (BusFault Status)** = 0x82
- **Bits [31:16] — UFSR (UsageFault Status)** = 0x0000 → no UsageFault faults

Decoding BFSR (0x82 = 0b1000\_0010):

| CFSR Bit | BFSR Bit | Name      | Value | Meaning |
|----------|----------|-----------|-------|---------|
| 8        | 0        | IBUSERR   | 0     | No instruction prefetch/bus fault |
| 9        | 1        | PRECIS    | **1** | The bus fault is **precise** — the stacked PC points to the exact faulting instruction |
| 10–14    | 2–6      | (reserved)| 0     | — |
| 15       | 7        | BFARVALID | **1** | The BFAR register holds a valid faulting address |

**Summary of set bits:**
- **HFSR bit 30 (FORCED):** BusFault was escalated to HardFault.
- **CFSR bit 9 (PRECIS):** The bus fault is precise; PC = 0x08001A3C is the exact instruction that triggered it.
- **CFSR bit 15 (BFARVALID):** BFAR = 0x00000008 is the address that caused the bus fault.

---

## 2. Root Cause and Finding the Caller

### Root Cause

The faulting instruction is `ldr r3, [r0, #8]` at PC = 0x08001A3C, attempting to read from address **0x00000008** (= R0 + 8 = 0x00000000 + 8), which matches BFAR exactly.

Given the struct layout:

```c
typedef struct {
    uint32_t id;        // offset 0
    uint32_t flags;     // offset 4
    void (*cb)(uint32_t); // offset 8
} sensor_t;

void sensor_poll(sensor_t *s) { s->cb(s->id); }
```

The compiler emits `ldr r3, [r0, #8]` to load `s->cb`. With **R0 = 0x00000000**, the pointer `s` is **NULL**. The function `sensor_poll` was called with a NULL sensor pointer, and the very first memory access — dereferencing `s->cb` at address 0x00000008 — triggers a bus fault because nothing is mapped in the 0x00000000–0x00FFFFFF region (on this device; flash starts at 0x08000000).

### Finding the Caller

The stacked **LR = 0x08001B21** holds the return address to whoever called `sensor_poll`:

1. **Mask the Thumb bit:** Clear bit 0 → actual return address is **0x08001B20**.
2. **Disassemble** around 0x08001B20 to identify the call site (look for the `bl sensor_poll` instruction just before it).
3. **Use tooling:** Run `addr2line -e firmware.elf 0x08001B20` (or the equivalent with your map file) to get the source file and line number of the caller.
4. **Inspect the caller** to determine why it passed NULL — e.g., an uninitialized sensor struct, a failed allocation, or a missing NULL check.

---

## 3. Why Did This Escalate to HardFault Instead of BusFault?

On Cortex-M4, the configurable faults (MemManage, BusFault, UsageFault) have dedicated exception handlers, but they are **disabled by default** at reset. Only the HardFault handler is always enabled.

The System Handler Control and State Register (SHCSR, 0xE000ED24) controls this:

| SHCSR Bit | Name         | Effect when set |
|-----------|--------------|-----------------|
| 16        | MEMFAULTENA  | Enable MemManage exception |
| 17        | BUSFAULTENA  | Enable BusFault exception |
| 18        | USGFAULTENA  | Enable UsageFault exception |

If **BUSFAULTENA = 0** (the default), a BusFault cannot be taken to its own handler and instead **escalates to HardFault**. This escalation sets HFSR.FORCED = 1, which is exactly what we observe.

**Fix:** Enable the BusFault handler early in startup:

```c
#define SHCSR (*(volatile uint32_t *)0xE000ED24)
SHCSR |= (1 << 17);  // Set BUSFAULTENA
```

Then a precise BusFault will be delivered to the BusFault handler with accurate PC/BFAR, making debugging far easier.

---

## 4. STM32F4 Flash Aliasing at 0x00000000

On STM32F4 devices, flash is mapped at **both** 0x08000000 and 0x00000000 (boot pins select the alias). Address 0x00000008 therefore maps to flash offset 8, which is part of the **vector table**:

| Address (alias) | Vector Table Entry       |
|-----------------|--------------------------|
| 0x00000000      | Initial Stack Pointer    |
| 0x00000004      | Reset Handler            |
| 0x00000008      | NMI Handler              |
| 0x0000000C      | HardFault Handler        |

### Would the same bug fault?

**No.** The `ldr r3, [r0, #8]` instruction would succeed because 0x00000008 is valid flash memory. No bus fault would occur.

### What would actually happen?

1. `ldr r3, [r0, #8]` reads from flash alias address 0x00000008 → loads the **NMI_Handler vector** (a flash address, e.g., 0x0800xxxx | 1) into R3.
2. `s->cb` is now a bogus function pointer pointing at the NMI handler.
3. The next instruction loads `s->id` from `[r0]` (address 0x00000000) → reads the **initial stack pointer value** as the argument.
4. `blx r3` (or equivalent) jumps to the NMI handler with the wrong argument register.

The result is **silent, undefined behavior**: the NMI handler executes as if it were the callback, with a garbage argument (the SP value). Depending on what the NMI handler does, this could corrupt state, trigger nested faults later, or appear to "work" until something else breaks. This is a classic example of a latent NULL-pointer bug masked by address aliasing — the program is broken but doesn't fault at the point of the bug, making it far harder to diagnose.

> **Key takeaway:** The absence of a fault on STM32F4 does NOT mean the code is correct. It means the NULL dereference silently reads flash vector-table data, producing corrupted control flow that will manifest unpredictably.