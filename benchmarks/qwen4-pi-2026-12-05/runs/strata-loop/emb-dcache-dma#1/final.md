Done. Wrote `answer.md` covering:

- **Why stale data occurs**: The Cortex-M7's L1 D-cache is not snooped by the DMA. TX: the CPU's buffer writes stay in dirty cache lines, so the DMA reads old AXI SRAM contents. RX: the DMA writes to RAM, but the CPU reads back stale cached lines.
- **Exact CMSIS calls**:
  - Before starting the TX DMA: `SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, TX_BUF_SIZE);`
  - After RX DMA completion (before the CPU reads it): `SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, RX_BUF_SIZE);`
- **Buffer requirement**: buffers must be 32-byte aligned (M7 cache-line size) with lengths rounded up to whole cache lines, otherwise maintenance on a shared boundary line corrupts neighboring data.
- Also mentions the alternative fix: mapping the buffers as non-cacheable via the MPU (with a sample `HAL_MPU_ConfigRegion` snippet).