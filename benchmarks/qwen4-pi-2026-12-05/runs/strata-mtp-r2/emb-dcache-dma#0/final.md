Done. Wrote `answer.md` covering:

**Why stale data:** The Cortex-M7 DCache caches AXI SRAM, but the DMA controller is a non-coherent bus master that reads/writes AXI SRAM directly. TX fails because dirty cache lines hold CPU-written data not yet in memory; RX fails because the CPU reads stale cache lines instead of DMA-written memory.

**Fix (CMSIS):**
- TX, before starting DMA: `SCB_CleanDCache_by_Addr((uint32_t *)tx_buffer, size)` — writes back dirty lines.
- RX, after DMA completion: `SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buffer, size)` — discards stale lines so the CPU re-fetches from AXI SRAM.

**Buffer requirement:** Buffers must be 32-byte (cache-line) aligned with sizes rounded to cache-line multiples, so maintenance operations don't touch partial lines shared with unrelated variables.