# Why stale data appears on STM32H7 with DCache enabled

## Root cause

The Cortex-M7 has a data cache (DCache) that sits between the CPU core and the bus fabric. When the CPU writes to a buffer in AXI SRAM, those writes land in the **D-cache**, not in the actual SRAM — the dirty cache lines are not automatically flushed to memory. DMA, however, is a bus master that reads/writes **physical memory directly**, completely bypassing the CPU's cache.

This produces two distinct staleness bugs:

1. **RX buffers stale (CPU reads old data):** The UART RX DMA writes received bytes into AXI SRAM directly. The D-cache is never informed, so when the CPU later reads that buffer it may hit a **cached line that predates the DMA transfer** (often stale zeros from a previous memset or an untouched line), and never sees the DMA-written bytes at all.

2. **TX buffers stale (transmitted data is old):** The CPU writes the payload into the TX buffer, but the data sits dirty in the D-cache while AXI SRAM still holds the old contents. The TX DMA then reads AXI SRAM and transmits the **old bytes** that were there before the CPU's write.

(Secondary case, same class of bug: the cache *line* containing the buffer may also hold other variables; cleaning before starting DMA avoids write-back races, and invalidating after RX avoids the CPU seeing pre-transfer contents.)

## Required buffer requirements

Cache maintenance operates on **cache lines (typically 32 bytes on M7), not on individual bytes**. Therefore:

- **Align both DMA buffers to a 32-byte boundary.**
- **Round the buffer sizes up to a multiple of 32 bytes** (pad the buffers), so no cache line containing unrelated data is invalidated/cleaned as a side effect.

If the buffers are not aligned and sized to whole lines, cleaning/invalidating a partial line would clobber neighboring variables (invalidation can discard dirty data of adjacent variables that happens to share a line).

## Exact CMSIS calls

### Before starting the TX DMA (clean cache — push CPU writes out to RAM so DMA reads fresh data)

```c
/* TX buffer: 32-byte aligned, size rounded up to a multiple of 32 bytes */
SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, tx_buf_size);
/* then start the UART TX DMA */
```

### After the RX DMA completes (invalidate cache — discard stale cached lines so CPU reads what DMA wrote)

Called only once the DMA transfer has fully finished (e.g. in the transfer-complete interrupt/callback or after polling the DMA flag), never while the DMA is still writing:

```c
/* RX buffer: 32-byte aligned, size rounded up to a multiple of 32 bytes */
SCB_CleanInvalidateDCache_by_Addr((uint32_t *)rx_buf, rx_buf_size);
/* now read rx_buf from the CPU */
```

Notes:

- `SCB_CleanInvalidateDCache_by_Addr` (clean **then** invalidate) is the safe choice for the RX buffer: it guarantees no dirty lines are discarded and any stale cached contents are dropped. A plain `SCB_InvalidateDCache_by_Addr` also works if you are certain the buffer's lines aren't dirty, but clean-invalidate is the robust call.
- `SCB_CleanDCache_by_Addr` flushes dirty lines back to AXI SRAM without invalidating them, so the CPU keeps seeing its own writes — correct for TX.
- `size` must be the buffer length rounded up to a 32-byte multiple; the CMSIS functions round addresses/sizes to cache lines internally, which is exactly why alignment + padding is mandatory.

Example of correctly prepared buffers:

```c
#define CACHE_LINE 32

static uint8_t tx_buf_raw[128];
static uint8_t rx_buf_raw[128];

/* Aligned to 32 bytes; size already a multiple of the cache line */
__attribute__((aligned(CACHE_LINE))) uint8_t tx_buf[128];
__attribute__((aligned(CACHE_LINE))) uint8_t rx_buf[128];

/* TX path */
SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, sizeof(tx_buf));
start_uart_tx_dma(tx_buf, sizeof(tx_buf));

/* RX path — in the DMA transfer-complete handler */
SCB_CleanInvalidateDCache_by_Addr((uint32_t *)rx_buf, sizeof(rx_buf));
process_received_data(rx_buf, rx_len);
```

Alternatively, with HAL/SDRAM-style helpers: `HAL_DMAEx_...` doesn't do cache ops, so use the CMSIS `SCB_*` calls above (or the DCache driver `dcache_clean_invalidate()` on top of these).