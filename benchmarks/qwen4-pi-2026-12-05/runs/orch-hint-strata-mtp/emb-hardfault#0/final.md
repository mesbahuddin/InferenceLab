I've checked `answer.md` and it is done. It decodes HFSR = 0x40000000 as FORCED (bit 30), meaning a BusFault was escalated to a HardFault. CFSR = 0x00008200 is PRECISERR (bit 9) plus BFARVALID (bit 15), so BFAR is the valid register and the fault was a precise data access to 0x20030000, the first byte past the end of 192 KB SRAM (last byte 0x2002FFFF).

**Most likely cause:** a buffer overrun or off-by-one at the top of RAM, dereferencing the `_estack` symbol (which equals 0x20030000), or a linker script that claims more RAM than the part has. The answer says it is not a stack overflow, because Cortex-M stacks grow down. It also includes a HardFault handler in C that reads the stacked PC to find the faulting instruction.

It took three rounds with the junior to get there:
- **First draft:** it named bit 30 as VECTTBL (it is FORCED), blamed exception stacking, and called the cause a stack overflow.
- **Second round:** I gave it those corrections and it fixed them, but its C handler snippet still wouldn't compile.
- **Third round:** I gave it the exact replacement code and wording fixes.

Nothing was compiled or run: the handler code has only been read, not built.