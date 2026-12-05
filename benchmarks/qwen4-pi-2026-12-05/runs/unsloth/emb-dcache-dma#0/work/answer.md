# Why the DMA data is stale on STM32H7 with D-cache on

## Root cause

On the STM32H7 (Cortex-M7), the **L1 data cache sits between the CPU core and AXI SRAM**, but the **DMA controllers (MDMA/BDMA) are bus masters that access AXI SRAM directly through the interconnect — they completely bypass the D-cache**. The cache and the DMA therefore have two different views of the "same" buffer:

- **TX (CPU → DMA → UART):** The CPU writes the data to transmit. Those writes usually land only in the data cache. The cache lines are *dirty* and are written back to AXI SRAM only when evicted (or on an explicit clean). When the DMA starts, it reads AXI SRAM directly and finds **old/never-written bytes** — the UART transmits stale data.

- **RX (DMA → CPU → UART receive buffer):** The DMA writes incoming bytes straight into AXI SRAM. Any cache lines covering the buffer that are resident in the D-cache (e.g. from a previous read or a memset of the buffer) still hold **stale copies**. When the CPU reads the buffer, it hits those stale cache lines and never sees the freshly DMA-received data.

So both directions of corruption come from the same asymmetry: *cached CPU view vs. uncached DMA view of AXI SRAM*.

## The fix: explicit cache maintenance with CMSIS

```c
/* Buffers MUST be 32-byte aligned and their length rounded up to a
   multiple of 32 (one cache line) — see the requirement below. */
#define CACHELINE 32

/* ---- Transmit: before enabling/starting the TX DMA ---- */
/* Clean (write back) the dirty lines so AXI SRAM holds the new data.
   Lines are left valid & clean afterwards (CPU can still read them). */
SCB_CleanDCache_by_Addr((uint32_t const *)tx_buf, tx_buf_size_aligned);
/* then start the DMA: e.g. HAL_UART_Transmit_DMA(&huart, tx_buf, len); */

/* ---- Receive: after the RX DMA has completed (TC/HT + complete flag) ---- */
/* Invalidate the stale lines so the next CPU read fetches the DMA-written
   data from AXI SRAM. CleanInvalidate is used defensively so that any
   dirty lines in the buffer's cache lines are written back first rather
   than silently discarded. */
SCB_CleanInvalidateDCache_by_Addr((uint32_t *)rx_buf, rx_buf_size_aligned);
/* only now read/process rx_buf */
```

Typical usage:

```c
uint8_t tx_buf[64] __attribute__((aligned(32)));
uint8_t rx_buf[64] __attribute__((aligned(32)));

/* TX */
fill_tx(tx_buf);
SCB_CleanDCache_by_Addr((uint32_t const *)tx_buf, sizeof(tx_buf));
HAL_UART_Transmit_DMA(&huart, tx_buf, sizeof(tx_buf));

/* RX complete (call from the DMA/UART complete callback) */
SCB_CleanInvalidateDCache_by_Addr((uint32_t *)rx_buf, sizeof(rx_buf));
process(rx_buf);
```

(A `DSB`/barrier is not strictly needed with the CMSIS functions — they end with a DSB internally — but the clean must complete *before* the DMA is enabled.)

## Mandatory requirement on the buffers: alignment and size

Cache maintenance by address operates on **whole 32-byte cache lines**. Therefore:

1. **Buffer start address must be aligned to a 32-byte boundary** (`__attribute__((aligned(32)))`, or a struct aligned to 32).
2. **Buffer size must be rounded up to a multiple of 32 bytes** for the maintenance call (`ALIGN_UP(size, 32)`).

If this is not done, the maintenance operation touches cache lines that overlap **neighboring variables** sharing the first/last cache line:

- `CleanDCache_by_Addr` on an unaligned buffer writes back a partial neighbor's line — mostly harmless but the neighbor's data isn't flushed.
- `InvalidateDCache_by_Addr` / `CleanInvalidateDCache_by_Addr` on an unaligned buffer can **discard dirty data of the adjacent variable** or clobber DMA data in the shared line, causing exactly the kind of random corruption you are seeing.

Alternative (often cleaner) solution: define an **MPU region covering the DMA buffers as non-cacheable** (Device or Normal Non-cacheable, e.g. via `ARM_MPU_Disable()` → `ARM_MPU_SetRegion` → `ARM_MPU_Enable`, or a linker-placed `.dma_buffers` section mapped by the MPU). Then no per-transfer maintenance calls are needed at all, at the cost of losing caching for those buffers. Do **not** enable the cache while stale cacheable mappings of the buffer region still exist — reconfigure the MPU before `SCB_EnableDCache()`.