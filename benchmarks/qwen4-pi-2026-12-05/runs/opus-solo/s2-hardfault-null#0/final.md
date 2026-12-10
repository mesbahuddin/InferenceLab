I've written the answers to all four questions in `answer.md`. In short, `sensor_poll` was called with a NULL pointer, so reading `s->cb` at offset 8 from address 0 hit unmapped memory.

1. **Register decode:**
   - HFSR = 0x40000000 is bit 30, FORCED: a different fault was escalated to HardFault.
   - CFSR = 0x00008200 sets only two bits, both in the BusFault part: PRECISERR (bit 9) and BFARVALID (bit 15). So the stacked PC is the exact faulting instruction, and BFAR = 0x8 is the address it tried to read.
2. **Root cause and caller:** R0 = 0 plus the offset of 8 gives 0x8, which matches BFAR. The real bug is in whatever called `sensor_poll` and passed NULL. The stacked LR, 0x08001B21, is the return address into that caller (the low bit only marks Thumb code). The call instruction is at 0x08001B1C, and `addr2line` or GDB maps it to a source line. If the caller reached `sensor_poll` through a tail call, LR points one level higher, so you'd need to unwind the stack.
3. **Why HardFault:** the separate BusFault handler is disabled at reset (SHCSR bit 17, BUSFAULTENA), so the fault was escalated. The other possible reason is priority masking, but the fault happened in Thread mode (IPSR = 0), which makes that unlikely unless PRIMASK was set.
4. **STM32F4:** the same bug would not fault, because flash is readable at 0x0.
   - Offset 8 holds the NMI handler's address in the vector table, and offset 0 holds the initial stack pointer value.
   - So the code silently calls `NMI_Handler` as an ordinary function, with that stack pointer value as its argument.
   - With the default handler (an infinite loop) the program hangs and the debugger shows it in `NMI_Handler`, even though no NMI happened. If the handler returns instead, the program keeps running with no visible error.
   - To catch this, block access to the lowest addresses with an MPU region. A NULL dereference then raises a clear MemManage fault.

The answer also includes a fault-handler snippet that saves the registers, the code to enable the separate fault handlers, the MPU setup, and a NULL check for `sensor_poll`.