Done. Wrote `answer.md` explaining:

**Why stale data occurs:** The Cortex-M7's D-cache is not coherent with the DMA — the UART DMA reads/writes AXI SRAM directly, bypassing the cache. TX buffers' fresh data stays dirty in cache (DMA transmits old SRAM contents), and RX buffers' old cached lines shadow DMA-written data when the CPU reads them.

**The fix (CMSIS calls):**
- Before TX DMA: `SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, TX_BUF_BYTES);`
- After RX DMA completes: `SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, RX_BUF_BYTES);`

**Buffer requirements:** 32-byte aligned buffers (M7 cache line size) with sizes rounded up to 32-byte multiples, placed in AXI SRAM (not TCM). Also warned against using clean+invalidate on the RX buffer, since flushing dirty lines would overwrite DMA data.