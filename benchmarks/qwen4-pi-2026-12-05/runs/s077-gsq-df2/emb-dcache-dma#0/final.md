Done. The answer is in `answer.md`. Summary:

**Why stale data occurs:** The DMA is a bus master that accesses AXI SRAM directly, while the M7's D-Cache sits between the core and memory with no coherency. TX: CPU writes stay in dirty cache lines, so DMA reads old RAM contents. RX: DMA writes RAM, but the CPU may hit stale clean cache lines instead of the new data.

**Fixes:**
- Before TX DMA: `SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, TX_BUF_SIZE);`
- After RX DMA: `SCB_InvalidateDCache_by_Addr(...)` (or `SCB_CleanInvalidateDCache_by_Addr(...)` for both)

**Buffer requirements:** buffers must be 32-byte aligned (cache-line granularity), sizes rounded to 32-byte multiples, and nothing else important may share the edge cache lines — or alternatively place them in a non-cacheable MPU region.