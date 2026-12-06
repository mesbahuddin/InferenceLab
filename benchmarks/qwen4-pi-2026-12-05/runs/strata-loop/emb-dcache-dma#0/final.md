Done. I wrote `answer.md` covering:

**Why stale data occurs:** The Cortex-M7 D-Cache is non-coherent with DMA. AXI SRAM is written by the DMA bypassing the cache, so:
- **TX:** dirty cache lines holding the CPU's fresh data haven't been evicted, so the DMA reads old RAM contents → old data transmitted.
- **RX:** DMA writes RAM behind the cache's back, so the CPU reads stale cached copies → stale data received.

**Exact CMSIS calls:**
```c
/* Before TX DMA start: clean (write back) */
SCB_CleanDCache_by_Addr((uint32_t *)tx_buffer, ALIGN_UP(len, 32));

/* After RX DMA complete, before reading: invalidate */
SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buffer, ALIGN_UP(len, 32));
```

**Buffer requirement:** buffers must be 32-byte aligned (M7 cache line size) with lengths rounded up to 32-byte multiples — e.g. `alignas(32)` — otherwise cache maintenance on bounding lines corrupts neighboring data. The answer also notes that an MPU non-cacheable region for the buffers removes the problem entirely.