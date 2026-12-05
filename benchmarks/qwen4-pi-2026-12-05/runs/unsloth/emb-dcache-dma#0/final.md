Done. The answer is in `answer.md`.

**Summary of the task answer:**

- **Why it happens:** On the STM32H7, the Cortex-M7 D-cache sits between the core and AXI SRAM, but the DMA masters access AXI SRAM directly, bypassing the cache. For TX, the CPU's writes stay in dirty cache lines and the DMA reads old RAM contents; for RX, the DMA writes RAM while the CPU reads stale cached lines.

- **The fix (CMSIS):**
  - Before starting TX DMA: `SCB_CleanDCache_by_Addr((uint32_t const *)tx_buf, size);` — writes back dirty lines.
  - After RX DMA completes: `SCB_CleanInvalidateDCache_by_Addr((uint32_t *)rx_buf, size);` — discards stale lines so the CPU re-fetches the DMA-written data.

- **Buffer requirement:** buffers must be **32-byte aligned** with lengths **rounded up to a multiple of 32** (one cache line), otherwise the maintenance op touches lines shared with neighboring variables and discards/clobbers their data. Alternative: place DMA buffers in a non-cacheable MPU region to avoid maintenance calls entirely.