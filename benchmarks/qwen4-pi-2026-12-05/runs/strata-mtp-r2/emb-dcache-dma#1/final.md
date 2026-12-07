Done. Wrote `answer.md` explaining:

**Why stale data occurs:** AXI SRAM on the H7 is cacheable by default and the Cortex-M7 cache isn't coherent with DMA. TX data stays dirty in the D-Cache (DMA reads old RAM contents); RX DMA writes RAM while the CPU keeps reading stale cached lines.

**Fixes in `answer.md`:**
- **Before TX DMA:** `SCB_CleanInvalidateDCache_by_Addr((int32_t *)tx_buf, size)` — writes dirty lines back so the DMA sees current data.
- **After RX DMA completes:** `SCB_InvalidateDCache_by_Addr((int32_t *)rx_buf, size)` before the CPU reads — discards stale lines (must invalidate, not clean, or stale dirty lines would overwrite DMA-received data).

**Buffer requirements:** 32-byte alignment (`__attribute__((aligned(32)))`), size a multiple of 32 bytes (M7 cache line granularity), and don't share cache lines between DMA buffers and other variables. Also mentions the MPU non-cacheable-region alternative.