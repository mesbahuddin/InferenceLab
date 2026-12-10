Wrote `answer.md`. Summary of the answer:

**Root cause:** On the Cortex-M7, DMA bypasses the CPU data cache and moves data directly to/from AXI SRAM, so the cache and memory diverge. TX: CPU-written payload stays in dirty cache lines, so DMA reads stale bytes from AXI SRAM. RX: DMA writes land in memory but cached lines stay stale, so the CPU reads old bytes.

**Fix:**
- Before starting the TX DMA: `SCB_CleanDCache_by_Addr((uint32_t *)tx_buffer, aligned_len);`
- After the RX DMA completes: `SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buffer, aligned_len);`

**Buffer requirement:** start addresses aligned to the 32-byte cache line and lengths rounded up to a 32-byte multiple (or use full-cache clean/invalidate, or a non-cacheable AXI SRAM MPU region).