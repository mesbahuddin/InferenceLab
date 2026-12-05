Done. I read `TASK.md` and wrote the answer to `answer.md`.

**Summary of the answer:**

- **Why:** The Cortex-M7 D-cache is not coherent with the DMA. TX buffers written by the CPU sit dirty in cache while the DMA reads stale AXI SRAM; RX data written by the DMA into AXI SRAM is masked by stale cached copies when the CPU reads them back.
- **Buffer requirement:** 32-byte (cache-line) alignment for DMA buffers, with lengths rounded up to multiples of 32 bytes; avoid sharing a cache line between buffers (or use an MPU non-cacheable region instead).
- **Calls:**
  - Before starting TX DMA: `SCB_CleanDCache_by_Addr()` (flush dirty data to RAM).
  - After RX DMA completes: `SCB_InvalidateDCache_by_Addr()` (discard stale cached copies — clean would corrupt the DMA data).

The file includes a fenced C block with alignment macros and both maintenance calls with the exact timing requirements.