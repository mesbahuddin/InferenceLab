# STM32H7 DMA + D-Cache Coherency Problem

## Why Data Goes Stale

The Cortex-M7 core has a **write-back data cache (D-cache)**. The DMA controller is an AXI bus master that reads and writes **physical SRAM directly**, completely bypassing the CPU's cache. This creates two distinct coherency failures:

### TX — DMA transmits stale data

1. The CPU writes application data into the TX buffer. Because the D-cache is write-back, the dirty data sits in cache lines and **has not yet been evicted to AXI SRAM**.
2. The UART TX DMA is started and reads from AXI SRAM. It sees the **old contents of RAM**, not the fresh data held in cache.

### RX — CPU reads stale received data

1. The UART RX DMA writes received bytes into the RX buffer in AXI SRAM.
2. The CPU had previously loaded (or the cache pre-fetched) that same memory region, so the D-cache holds a **stale copy** of the buffer.
3. When the CPU reads the RX buffer, it gets a cache hit and returns the **old cached value**, never seeing the DMA-written data in RAM.

---

## The Fix: CMSIS Cache Maintenance Calls

The CMSIS core header (`core_cm7.h`) provides these functions:

| Call | Effect |
|---|---|
| `SCB_CleanDCache_by_Addr()` | Writes back (flushes) all dirty cache lines in the range to RAM. Cache lines remain valid (clean). |
| `SCB_InvalidDCache_by_Addr()` | Discards all cache lines in the range without writing them back. Forces subsequent reads to fetch from RAM. |

### Before starting the TX DMA — Clean the TX buffer

Flush dirty cache lines to RAM so the DMA controller reads the latest data:

```c
// Clean TX buffer so DMA reads up-to-date data from RAM
SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, TX_BUF_SIZE);
// Now safe to start TX DMA
```

### After the RX DMA completes — Invalidate the RX buffer

Discard stale cache entries so the CPU re-reads from RAM (where DMA deposited the new data):

```c
// After DMA transfer-complete interrupt / flag:
SCB_InvalidDCache_by_Addr((uint32_t *)rx_buf, RX_BUF_SIZE);
// Now CPU reads will fetch fresh data from RAM
```

> **Why `Invalidate` and not `Clean` for RX?** If you called `SCB_CleanDCache_by_Addr` on the RX buffer you would write stale cache lines *over* the DMA-written data in RAM, destroying the received payload. Invalidating simply discards the stale entries so the next CPU access pulls from RAM.

> **Why not `CleanInvalidate` for TX?** After a clean the lines are valid-and-clean, which is perfectly fine — no need to also invalidate. Using `CleanInvalidate` would work but is unnecessary overhead.

---

## Buffer Alignment Requirements (Critical)

The Cortex-M7 D-cache line size is **32 bytes**. Cache maintenance operations work on **whole cache lines**, not on byte ranges. If a DMA buffer does not start on a 32-byte boundary, or its size is not a multiple of 32, the cache maintenance operation will also affect **adjacent memory that shares a partial cache line** with the buffer. This can:

- **TX**: Flush unrelated dirty variables sitting in the same cache line (harmless but wasteful), or worse, if the buffer is at the end of a cache line and the next line belongs to another buffer, you may flush data you didn't intend to.
- **RX**: Invalidate cache lines containing **other live variables**, forcing them to re-fetch from RAM (correctness is preserved for those, but it can silently corrupt a buffer that shares a line if another thread wrote to it).

### Required buffer constraints

1. **32-byte align** the start of every DMA buffer.
2. **Round the size up** to a multiple of 32 bytes.
3. **Do not share cache lines** between a DMA buffer and any other variable.

### Example: declaring properly aligned buffers

```c
#include "cmsis_gcc.h"  // or stm32h7xx_hal.h which pulls in CMSIS

// Align to cache line (32 bytes) and pad size to 32-byte multiple
#define CACHE_LINE_SIZE 32

__attribute__((aligned(CACHE_LINE_SIZE)))
uint8_t tx_buf[256] __attribute__((aligned(CACHE_LINE_SIZE)));  // 256 = 8 * 32, already aligned

__attribute__((aligned(CACHE_LINE_SIZE)))
uint8_t rx_buf[256] __attribute__((aligned(CACHE_LINE_SIZE)));

// Helper to round size up to cache-line boundary
static inline uint32_t round_up_cache(uint32_t size) {
    return (size + (CACHE_LINE_SIZE - 1)) & ~(CACHE_LINE_SIZE - 1);
}
```

### Full usage pattern

```c
// ---- Transmit ----
uint32_t tx_len = round_up_cache(actual_data_len);
SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, tx_len);
// start UART TX DMA ...

// ---- Receive (called from DMA complete ISR or after polling) ----
uint32_t rx_len = round_up_cache(bytes_received);
SCB_InvalidDCache_by_Addr((uint32_t *)rx_buf, rx_len);
// process rx_buf[0..bytes_received-1]
```

### Alternative: place DMA buffers in a non-cacheable region

If cache maintenance is too error-prone, you can mark the DMA buffer region as **non-cacheable** using the MPU (Memory Protection Unit). Configure the region covering the DMA buffers with `Shareable = yes`, `Cacheable = no`, `Bufferable = yes`. This eliminates cache coherency issues entirely at the cost of losing cache acceleration for those buffers. This is a valid but heavier-weight approach; the cache-maintenance approach above is preferred for performance-critical paths.