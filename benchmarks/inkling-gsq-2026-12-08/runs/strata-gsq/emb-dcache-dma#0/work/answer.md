# Why TX/RX data is stale on an STM32H7

The Cortex‑M7 on the STM32H7 has a 32‑byte data cache (and an I‑cache). The DMA engine does **not** snoop the CPU's cache — it accesses AXI SRAM directly through the AXI interconnect. So the cache and the memory the DMA sees can diverge:

- **TX (stale transmitted data):** the CPU writes bytes into the TX buffer. Those writes land in the CPU's D‑cache and may never make it to AXI SRAM before the DMA starts. The DMA then reads the actual memory and transmits the old/stale contents instead of what the CPU wrote.
- **RX (stale received data):** the DMA writes received bytes directly into AXI SRAM. If the CPU previously touched that region, stale lines remain in the D‑cache (possibly also marked dirty). When the CPU later reads the buffer, it consumes the cached stale data instead of the fresh DMA‑written data — and, worse, an eventually‑evicted dirty stale line could overwrite the fresh DMA bytes in memory.

Cache is maintained by the CPU's MMU/cache, not by the DMA, so explicit CMSIS cache maintenance around the DMA transfers is required.

## Buffer requirements

Cache operations work on **32‑byte cache lines**, not byte ranges. Therefore:

- Allocate both buffers in memory aligned to 32‑byte cache‑line boundaries (e.g. 32‑byte aligned, or in a dedicated AXI‑SRAM region).
- Round each buffer's size up to a multiple of 32 bytes.
- Do not place any other live data (CPU‑written or shared) in the first or last cache line of either buffer — the maintenance operations touch every whole line covering the range, and would evict/discard neighbouring data. (If such padding is needed, treat the padded area as part of the buffer.)
- The CPU must not keep writing to the RX buffer between DMA completion and the invalidate (or it must clean the range first).

## Calls to add

Before starting the TX DMA — clean the D‑cache so the dirty CPU writes are flushed down to AXI SRAM before the DMA reads:

```c
SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, tx_size_rounded_up_to_32);
// then start the TX DMA (e.g. HAL_UART_Transmit_DMA / DMA channel config)
```

After the RX DMA completes — invalidate the range so the CPU does not read stale cached lines; the next read pulls the DMA‑written data from memory:

```c
SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, rx_size_rounded_up_to_32);
// then read rx_buf
```

(The equivalent whole‑cache calls, if no range-based maintenance is possible, are `SCB_CleanDCache()` before TX and `SCB_InvalidateDCache()` after RX, at the cost of evicting unrelated cache contents.)

Note the asymmetry: for TX you must only *clean* (write back) — an `Invalidate` would discard the CPU's unwritten dirty data. For RX you must *invalidate* (and not clean, unless the CPU has written the region since the DMA — in which case clean first). Both calls perform the required barriers internally, so no extra `DSB`/`ISB` is needed around them, but they must come after the CPU's writes (TX) and after DMA completion / interrupt handling confirms the RX write is visible (RX).

An alternative is to mark the buffer memory non‑cacheable (e.g. via the MPU), which avoids these calls, but the question's standard approach is the maintenance calls above.
