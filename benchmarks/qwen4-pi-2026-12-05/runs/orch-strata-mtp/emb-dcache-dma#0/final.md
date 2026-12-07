I've written the answer to `answer.md` and read it through; it covers everything TASK.md asks for. Nothing was compiled or run because the task only asks for a written explanation.

**Why it happens:** The Cortex-M7 data cache and the DMA both work on AXI SRAM, but the DMA doesn't see the cache. TX sends old data because the new bytes are still dirty in the cache and haven't been written to SRAM yet. RX shows stale data because the CPU reads old copies from the cache instead of what the DMA just wrote.

**The fix:**
- **Before TX DMA:** call `SCB_CleanDCache_by_Addr` on the buffer.
- **After RX DMA completes:** call `SCB_InvalidateDCache_by_Addr` on the buffer. It's also safest to invalidate (or clean and invalidate) the buffer before starting RX.
- **Buffer requirement:** each buffer must start on a 32-byte boundary and be a multiple of 32 bytes long (`ALIGN_32BYTES`).

The answer also gives the alternative of an MPU non-cacheable region.