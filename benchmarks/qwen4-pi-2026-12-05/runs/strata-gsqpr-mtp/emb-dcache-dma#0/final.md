Done. I wrote `answer.md` with the explanation and the exact CMSIS calls.

**Summary:**
- **Why:** The Cortex-M7 D-cache and the DMA have no hardware coherency on the H7. TX DMA reads AXI SRAM directly, so it misses dirty cache lines holding the newest CPU-written data (stale TX). RX DMA writes SRAM directly, so the CPU may read stale cache lines instead of the fresh data (stale RX).
- **TX fix — before starting DMA:** `SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, tx_len);` (write back dirty lines to SRAM).
- **RX fix — after DMA completes:** `SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, rx_len);` (drop stale lines, re-read from SRAM).
- **Buffer requirement:** buffers must be **32-byte aligned** and sized in multiples of **32 bytes** (the M7 cache line), since these functions act on whole cache lines and otherwise corrupt adjacent data. I also noted the cleaner MPU non-cacheable-region alternative.