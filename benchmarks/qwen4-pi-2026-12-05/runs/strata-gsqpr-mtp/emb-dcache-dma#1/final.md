Done. Wrote `answer.md` covering:

**Why it happens:** On the STM32H7 the Cortex-M7 D-cache is not coherent with the DMA — the DMA master accesses AXI SRAM directly, bypassing the L1 cache.
- **Stale RX:** the CPU reads old cached lines while DMA wrote fresh data directly to RAM.
- **Old TX:** CPU writes sit in dirty cache lines while DMA reads the pre-existing memory contents.

**Fix (with CMSIS calls):**
- Before starting TX DMA: `SCB_CleanDataCache((uint32_t *)tx_buf, size);` to flush dirty lines to RAM.
- After RX DMA completes (in the transfer-complete callback): `SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, size);` so the CPU refetches fresh data.

**Buffer requirement:** buffers must be cache-line aligned (32 bytes on M7) with sizes rounded to whole cache lines, otherwise invalidation can discard dirty lines of neighboring variables. Also noted the alternative MPU non-cacheable region approach.