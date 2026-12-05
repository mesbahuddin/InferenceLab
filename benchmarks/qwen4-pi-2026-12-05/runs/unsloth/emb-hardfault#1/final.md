I decoded the fault registers and wrote the answer to `answer.md`.

**Summary of the decode:**

- **HFSR = 0x40000000** → bit 30 `FORCED`: the HardFault is an escalated fault; the real cause is in CFSR.
- **CFSR = 0x00008200** → bit 9 `PRECISERR` (precise bus error — exact instruction identifiable) and bit 15 `BFARVALID` (BFAR holds the correct faulting address).
- **Valid address register: BFAR = 0x20030000.** MMFAR is invalid (`MMARVALID` clear) and must be ignored.
- The faulting access was a **precise data access** (load/store) to 0x20030000.

**Most likely cause:** with 192 KB SRAM at 0x20000000, valid RAM ends at 0x2002FFFF. The faulting address 0x20030000 is exactly the first word past the end of SRAM — an out-of-bounds array access / buffer overflow (off-by-one write, oversized `memcpy`, or stack running past the end of RAM) hit an unmapped address, causing a bus decode error escalated to a HardFault.