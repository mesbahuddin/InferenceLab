Done. I read `TASK.md` and wrote the answer to `answer.md` in this folder.

**Summary of the answer:**

- **Why stale data:** The Cortex-M7's data cache is on and AXI SRAM is cacheable, but the DMA (BDMA/MDMA) is an AXI master with no cache coherence. For TX, the CPU's writes sit in dirty cache lines that haven't been written back, so the DMA reads old RAM contents. For RX, the CPU holds pre-DMA cache lines, so it reads stale copies instead of the DMA's fresh data in RAM.
- **Fixes (CMSIS):**
  - Before starting TX DMA: `SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, TX_BUF_SIZE);`
  - After RX DMA completes: `SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, RX_BUF_SIZE);`
- **Buffer requirement:** 32-byte (cache-line) aligned buffers, size a multiple of 32, and not sharing a cache line with other variables — since the maintenance ops round to line boundaries, an invalidate on a shared line would discard neighboring dirty writes.

The file also includes fenced C examples (buffer declarations, TX start sequence, RX-complete callback), the MPU non-cacheable-region alternative, and a summary table.