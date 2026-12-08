Done. I read `TASK.md` and wrote the answer to `answer.md` in the current folder.

**Summary of the answer:**

- **Why stale:** The Cortex-M7's D-cache sits between CPU and bus; DMA masters access AXI SRAM directly, bypassing the cache. TX: CPU writes leave dirty data in cache lines, DMA reads old RAM contents → transmits old data. RX: DMA writes fresh data to RAM only, CPU reads stale cache lines → sees old data.

- **Fix (CMSIS calls):**
  ```c
  /* Before starting TX DMA */
  SCB_CleanInvalidateDCache_by_Addr((uint32_t *)tx_buf, TX_SIZE);

  /* After RX DMA completes */
  SCB_DCacheInvalidateRange((uint32_t *)rx_buf, RX_SIZE);
  ```
  Clean+Invalidate for TX (flush dirty lines to RAM), Invalidate-only for RX (discard stale lines — never clean, or you'd overwrite DMA's fresh data with stale cache contents).

- **Buffer requirements:** 32-byte (cache-line) aligned start addresses (`__attribute__((aligned(32)))`), sizes rounded to 32-byte multiples, and no unrelated data sharing those cache lines; RX invalidation only after transfer-complete. Alternative: mark the DMA buffers non-cacheable via MPU so no maintenance is needed.