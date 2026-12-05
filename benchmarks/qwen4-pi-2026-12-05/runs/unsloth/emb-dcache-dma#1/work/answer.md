# Why stale data appears on the STM32H7

The Cortex-M7's data cache (D-cache) and the DMA controller **do not share a coherent view of AXI SRAM**:

- **TX (DMA reads a buffer to send it):** When you `printf`/copy data into the transmit buffer, the CPU writes it into the **data cache**, and dirty cache lines are only written back to AXI SRAM later (on eviction). The DMA reads **AXI SRAM directly, bypassing the cache**. If the cache line hasn't been evicted yet, the DMA transmits whatever old content sits in RAM — hence *old transmitted data*.
- **RX (DMA writes into a buffer):** The DMA writes received bytes straight into **AXI SRAM**, but the CPU may still hold a **stale clean copy of that same region in the cache** from a previous read. When the application then reads the buffer, it gets the cached stale copy instead of the freshly DMA'd bytes — hence *stale received data*.

The cache is snooped/aware only of the TCM and of coherent AXI traffic in some configurations; on the H7 the D-cache is **not** hardware-coherent with the DMA, so software must perform cache maintenance around every DMA transfer.

# Required buffer requirement

Cache maintenance operates on whole **cache lines (32 bytes on Cortex-M7)**. Therefore:

- Both buffers must be **aligned to a 32-byte boundary** (ideally each buffer in its own cache-line-aligned region, no two DMA buffers sharing a cache line, otherwise maintenance on one transfer corrupts/stomps the other).
- The length passed to the maintenance functions must be **rounded up to a multiple of 32 bytes**.

(Alternatively, place the DMA buffers in a memory region configured **non-cacheable** via the MPU — then no maintenance calls are needed at all — but the question asks for the CMSIS maintenance approach.)

# The CMSIS calls

```c
// TX buffer: 32-byte aligned, length rounded up to 32 bytes
// RX buffer: 32-byte aligned, length rounded up to 32 bytes

#define ALIGN_DOWN(x, a) ((x) & ~((a) - 1))
#define ALIGN_UP(x, a)   (((x) + (a) - 1) & ~((a) - 1))

#define CACHELINE 32

// ---- Before starting the TX DMA ----
// Push (clean) any dirty cached copies of the TX buffer out to AXI SRAM
// so the DMA reads the data the CPU just wrote.
uint32_t tx_start = ALIGN_DOWN((uint32_t)tx_buf, CACHELINE);
uint32_t tx_end   = ALIGN_UP((uint32_t)tx_buf + tx_len, CACHELINE);
SCB_CleanDCache_by_Addr((uint32_t *)tx_start,
                        (int32_t)(tx_end - tx_start));
HAL_UART_Transmit_DMA(&huart, tx_buf, tx_len);

// ---- After the RX DMA completes (e.g., in the TxCplt/RxCplt callback) ----
// Discard any stale cached copies so the CPU re-reads the bytes the DMA
// actually wrote into AXI SRAM.
uint32_t rx_start = ALIGN_DOWN((uint32_t)rx_buf, CACHELINE);
uint32_t rx_end   = ALIGN_UP((uint32_t)rx_buf + rx_len, CACHELINE);
SCB_InvalidateDCache_by_Addr((uint32_t *)rx_start,
                             (int32_t)(rx_end - rx_start));
```

Summary of the operations:

| Direction | Problem | Call | When |
|---|---|---|---|
| CPU → DMA (TX) | Dirty data stuck in cache | `SCB_CleanDCache_by_Addr()` | After writing the buffer, **before** starting the DMA |
| DMA → CPU (RX) | Stale clean data in cache | `SCB_InvalidateDCache_by_Addr()` | **After** the DMA completes, before reading the buffer |

Notes:
- Use *invalidate* (not *clean*) for RX — cleaning first would write the stale cache contents back over the DMA data.
- Don't touch the buffer (read/write) between the invalidate and the actual use, or a new stale copy could be cached; likewise don't write the TX buffer between the clean and the DMA start.
- If transfers are circular/ring buffers, perform the invalidate per received chunk (at each half/full transfer callback) and keep alignment accordingly.
- Related CMSIS helpers: `SCB_CleanInvalidateDCache_by_Addr()` if you want clean+invalidate; `SCB_EnableDCache()` / `SCB_DisableDCache()` manage the cache itself.