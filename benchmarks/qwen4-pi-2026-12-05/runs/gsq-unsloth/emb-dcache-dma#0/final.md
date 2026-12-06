The answer is written to `answer.md`. Here's a summary of what it covers:

### Root Cause
The Cortex-M7's DCache sits between the CPU and the bus matrix, but the DMA controller bypasses the cache entirely. This creates two failure modes:
- **TX**: CPU writes to the buffer land in cache (dirty lines), but DMA reads from physical SRAM → stale data sent.
- **RX**: DMA writes to physical SRAM, but CPU reads stale cached copies → received data lost.

### The Fix
- **Before TX DMA**: `SCB_CleanDCache_by_Addr((uint32_t *)tx_buffer, tx_size)` — flushes dirty cache lines to SRAM.
- **After RX DMA completes**: `SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buffer, rx_size)` — discards stale cache lines so the CPU re-fetches from SRAM.

### Buffer Requirement
Both functions operate on **entire 32-byte cache lines**. Buffers must be:
1. **32-byte aligned** in address.
2. **Size rounded up to a multiple of 32 bytes**.

Otherwise, cache maintenance spills into neighboring cache lines, risking silent corruption of adjacent variables (especially on invalidate). An alternative is to mark the DMA buffer region as non-cacheable via the MPU, eliminating manual maintenance at the cost of cache performance.