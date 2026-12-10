# DMA vs. the data cache on the STM32H7 (Cortex-M7)

## Why data is stale / old

The Cortex-M7's AXI-based DMA does **not** interact with the CPU data cache.
The DMA moves data directly to/from AXI SRAM, and the D-cache sits between the CPU
and AXI SRAM. As a result, the cache and memory become inconsistent:

- **TX (stale/old transmitted data):** the CPU writes the TX payload into the TX
  buffer. With the cache enabled, that data lives in a dirty D-cache line and may
  never be evicted to AXI SRAM before the DMA starts. The DMA then reads the
  buffer from AXI SRAM and transmits the *old* contents that were still there
  (or nothing new).
- **RX (stale received data):** the DMA writes the received bytes into the RX
  buffer in AXI SRAM. Nothing invalidates the CPU's cache, so the CPU may hold a
  stale copy of the RX buffer's cache line (from a previous use). Reading the
  buffer after the RX DMA completes can therefore return old/stale bytes instead
  of the freshly received ones.

The fix is to explicitly clean the TX buffer before starting the TX DMA and
invalidate the RX buffer after the RX DMA completes, so memory and cache stay
consistent. (Note: invalidating is safe only *after* the DMA has finished
writing — never invalidate a line that contains data the CPU is about to write.)

## Required buffer properties

Cache maintenance by address operates on whole cache lines (32 bytes on the
Cortex-M7). Therefore:

- The buffer **start address must be aligned to 32 bytes**.
- The **length passed to the maintenance call must be a multiple of 32 bytes**
  (so round the length up to the next 32-byte boundary, which may read/clean a
  little beyond the used data — keep padding bytes valid/unused memory).

## CMSIS calls

Before starting the TX DMA (push dirty cache lines out to AXI SRAM):

```c
SCB_CleanDCache_by_Addr((uint32_t *)tx_buffer, tx_len_rounded_to_32);
DMA_Start(tx_dma_stream);   /* start the TX DMA */
```

After the RX DMA completes (drop any stale cached lines so the fresh DMA data is
read from memory):

```c
SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buffer, rx_len_rounded_to_32);
/* now safe to read rx_buffer */
```

Example buffers:

```c
#define CACHE_LINE 32

_Alignas(32) uint8_t rx_buffer[RX_BUF_SIZE];   /* RX_BUF_SIZE a multiple of 32 */
_Alignas(32) uint8_t tx_buffer[TX_BUF_SIZE];   /* TX_BUF_SIZE a multiple of 32 */
```

If you cannot guarantee line alignment/size, clean/invalidate the whole cache
instead (`SCB_CleanDCache()` / `SCB_InvalidateDCache()`), which is simpler but
slower. An alternative design is to configure the AXI SRAM region as non-cacheable
(MPU/cache policy); then no cache maintenance is needed, but that makes CPU access
to that region slower.
