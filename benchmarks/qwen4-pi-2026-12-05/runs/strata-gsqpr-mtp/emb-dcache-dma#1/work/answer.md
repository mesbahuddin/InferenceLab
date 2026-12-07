# UART DMA + data cache on STM32H7: stale data and cache maintenance

## Why stale data occurs

On the STM32H7, the **Cortex-M7 core has its own L1 data cache** (DCache), but the
**DMA controller is not coherent with the core cache**. The DMA is an AXI master
that reads/writes **AXI SRAM directly in physical memory**, bypassing the CPU's L1
D-cache entirely. There is no hardware coherency path between the D-cache and the
DMA/other bus masters.

This produces two distinct failure modes:

### 1. Stale RX data (CPU reads old data from cache)

- The RX DMA writes incoming bytes into the receive buffer **in physical RAM**.
- The CPU previously read (or the buffer was previously used), so **stale copies of
  those addresses may still sit in the D-cache** from an earlier read.
- When the CPU reads the RX buffer, the cache returns the **old cached lines**
  instead of the freshly DMA-written data in RAM → stale received bytes.

### 2. Old TX data (DMA sends old memory contents)

- The CPU writes the transmit payload into the TX buffer. With the D-cache on,
  those writes may stay **only in the cache (dirty lines)** and not yet be pushed
  out to AXI SRAM (write-back policy, cache line eviction on demand).
- The TX DMA reads the buffer straight from **AXI SRAM**, so it fetches the
  **previous contents of that memory**, not the new data the CPU staged → old bytes
  transmitted.

In both cases the root cause is identical: **the DMA operates on memory, the CPU
operates on the cache, and nothing keeps the two in sync automatically.**

## The fix: cache maintenance + line-aligned buffers

CMSIS provides clean/invalidate operations that take a buffer address and size.
The requirements are:

- **Buffers must be cache-line (32-byte) aligned and their sizes a multiple of the
  cache line size**, or you must round outward to whole lines. If a buffer shares a
  cache line with unrelated variables, `invalidate` on the RX buffer can **discard
  dirty lines belonging to those other variables** (data loss), and partial lines
  cause subtle corruption.
- Clean (clean invalidate) before the DMA reads memory it will consume (TX).
- Invalidate after the DMA has written memory the CPU will read (RX), so the CPU
  refetches the fresh data from RAM. Do this only **after the DMA transfer is
  complete** (check the DMA completion flag / interrupt) — invalidating while the
  DMA is writing races with it.

```c
#include "stm32h7xx_hal.h"

/* Buffers: 32-byte aligned (cache line = 32 bytes on Cortex-M7), size rounded
 * up to a multiple of 32. */
__attribute__((aligned(32))) uint8_t tx_buf[TX_BUF_SIZE_ALIGNED];
__attribute__((aligned(32))) uint8_t rx_buf[RX_BUF_SIZE_ALIGNED];

void start_uart_tx_dma(void)
{
    /* 1. Push any dirty cache lines for tx_buf out to AXI SRAM so the DMA
     *    master sees the new payload (not old memory contents). */
    SCB_CleanDataCache((uint32_t *)tx_buf, TX_BUF_SIZE_ALIGNED);

    /* 2. Now safe to hand the buffer to the DMA. */
    HAL_UART_Transmit_DMA(&huart1, tx_buf, TX_LEN);
}

/* Call from the UART DMA-transfer-complete callback (RX complete). */
void uart_rx_dma_complete(void)
{
    /* 3. Discard stale cached copies so the CPU re-reads the DMA-written
     *    data from AXI SRAM. */
    SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, RX_BUF_SIZE_ALIGNED);

    /* Now rx_buf holds the freshly received bytes. */
    process(rx_buf, RX_LEN);
}
```

Notes:

- `SCB_CleanDataCache` (CMSIS: `SCB_CleanDCache_by_Addr`) cleans **and invalidates**
  the affected lines — safe and simple for the TX direction.
- Alternatively, make the buffers **non-cacheable** via the MPU (mark the region
  `Normal, Non-cacheable`) and skip maintenance entirely; that's the more robust
  long-term design for DMA buffers, but if the cache stays on and buffers stay
  cacheable, the calls above are required.
- Order matters: clean **before starting** TX DMA; invalidate **after** RX DMA
  completes, never concurrently with an in-flight transfer.