The task is complete. Here's a summary of what was delivered in `answer.md`:

### Root Cause
The Cortex-M7's **write-back D-cache** and DMA are not coherent — DMA operates on physical AXI SRAM directly, bypassing the cache:
- **TX stale**: CPU writes dirty data to cache → DMA reads old RAM
- **RX stale**: DMA writes fresh data to RAM → CPU reads old cached copy

### The Fix (CMSIS calls)
| Direction | Call | When |
|---|---|---|
| **TX** | `SCB_CleanDCache_by_Addr()` | Before starting DMA — flushes dirty cache lines to RAM so DMA reads fresh data |
| **RX** | `SCB_InvalidDCache_by_Addr()` | After DMA completes — discards stale cache lines so CPU re-fetches from RAM |

### Buffer Requirements (32-byte cache line)
1. Buffers must be **32-byte aligned** (Cortex-M7 cache line size)
2. Buffer size must be a **multiple of 32 bytes** (or rounded up)
3. DMA buffers must **not share cache lines** with other variables — partial cache lines would cause the maintenance operation to affect neighboring data