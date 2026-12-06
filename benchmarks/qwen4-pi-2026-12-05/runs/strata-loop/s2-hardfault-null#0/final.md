Done. `answer.md` is written in the working folder. Summary of the analysis:

**1. Register decode**
- `HFSR = 0x40000000` → only `FORCED` (bit 30): this HardFault was *escalated*, the original fault is recorded in CFSR.
- `CFSR = 0x00008200` → BFSR field `0x82`: `PRECISERR` (bit 9, precise data bus error) + `BFARVALID` (bit 15). No MMF/UFSR bits set; `BFAR = 0x00000008` matches `R0=0` + `ldr r3,[r0,#8]` exactly.

**2. Root cause** — `sensor_poll(NULL)`: `r0` holds `s`, and the faulting load is `s->cb` at offset 8, so the *struct pointer* itself is null, dereferenced on the very first access. The caller is found via the stacked `LR = 0x08001B21` → return site `0x08001B20`; disassemble/`addr2line` around `0x08001B1C` (the `BL`). The answer includes a HardFault handler snippet that grabs the stacked frame and CFSR/BFAR/HFSR.

**3. Why HardFault not BusFault** — BusFault is a configurable exception that is *disabled by default* (`SHCSR.BusFaultENA == 0`), so the precise bus fault escalated to HardFault and set `HFSR.FORCED`. CFSR/BFAR still record the original fault precisely.

**4. On an STM32F4 with flash aliased at 0x00000000** — no fault at all. `ldr r3, [r0,#8]` would silently read the vector table entry at flash offset 8 (the NMI vector) and the code would then branch/call into that address with a corrupted state — silent control-flow corruption, arguably worse than a clean fault.

Deliverable: `answer.md` (Markdown, with ```c blocks for the fix and the fault-dump handler).