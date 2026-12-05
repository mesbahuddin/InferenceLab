# Cache Coherency Problem: DMA + Cortex-M7 D-Cache on STM32H7

## Root Cause

The Cortex-M7 has a **separate L1 D-cache** that sits between the CPU and the bus matrix (AXI/AHB). DMA operates on **physical memory in AXI SRAM**, completely bypassing the cache. This creates two independent coherency failures:

```
┌─────────┐   ┌──────────┐   ┌──────────────┐
│  CPU     │──▶│ D-Cache  │──▶│              │
└─────────┘   └──────────┘   │  AXI SRAM    │
                              │  (buffers)   │
┌─────────┐   ┌──────────┐   │              │
│  DMA     │──────────────▶──│              │
└─────────┘  (bypasses     └──────────────┘
              cache)
```

### TX path — stale data sent
1. CPU writes new payload into `tx_buf` → data lands in **D-cache dirty lines**
2. DMA reads `tx_buf` from **AXI SRAM** → gets **old data** (cache never flushed back)

### RX path — stale data read
1. DMA writes new received bytes into `rx_buf` in **AXI SRAM**
2. CPU reads `rx_buf` → hits **stale cache lines** (old data still cached, never invalidated)

---

## Buffer Alignment Requirement

Cache maintenance operates on **32-byte cache lines**. If the buffer does not start and end on 32-byte boundaries, the maintenance call will touch **adjacent memory** that belongs to other variables, potentially corrupting them.

You must align buffers to 32 bytes and round up the length:

```c
#include "cmsis_gcc.h"  // or stm32h7xx_hal.h

// Align to 32-byte cache line boundary
#define CACHE_LINE_SIZE  32U

__attribute__((aligned(CACHE_LINE_SIZE)))
static uint8_t tx_buf[256];

__attribute__((aligned(CACHE_LINE_SIZE)))
static uint8_t rx_buf[256];

// Round length up to next cache-line boundary
static inline uint32_t cache_align_size(uint32_t size)
{
    return (size + CACHE_LINE_SIZE - 1U) & ~(CACHE_LINE_SIZE - 1U);
}
```

> **Alternative:** Place buffers in a section mapped to a non-cacheable MPU region (see note at end).

---

## Exact CMSIS Calls

### Before starting TX DMA — **Clean** (flush dirty lines to RAM)

This writes any modified cache lines back to AXI SRAM so DMA sees the latest data.

```c
SCB_CleanDCache_by_Addr(
    (uint32_t *)tx_buf,
    cache_align_size(tx_len)
);

// Now safe to start DMA
HAL_UART_Transmit_DMA(&huart1, tx_buf, tx_len);
```

### After RX DMA completes — **Invalidate** (discard stale cache lines)

This discards cached copies so the next CPU read fetches fresh data from AXI SRAM.

```c
// Wait for DMA complete (or call from callback)
while (__HAL_UART_GET_FLAG(&huart1, UART_FLAG_RXNE) == 0) { }

SCB_CleanInvalidateDCache_by_Addr(
    (uint32_t *)rx_buf,
    cache_align_size(rx_len)
);

// Now CPU reads see DMA-written data
process_data(rx_buf, rx_len);
```

### If using bidirectional DMA simultaneously (full-duplex)

```c
// --- Before starting TX ---
SCB_CleanDCache_by_Addr(
    (uint32_t *)tx_buf,
    cache_align_size(tx_len)
);

// --- After RX complete (in UART_RxHalfCpltCallback or UartRxCallback) ---
SCB_CleanInvalidateDCache_by_Addr(
    (uint32_t *)rx_buf,
    cache_align_size(rx_len)
);
```

---

## Why `Clean` vs `CleanInvalidate`?

| Operation | TX (CPU→DMA) | RX (DMA→CPU) |
|---|---|---|
| **`SCB_CleanDCache_by_Addr`** | Writes back dirty lines. CPU data is now in RAM. | Would write back stale data, **overwriting DMA's work** — wrong! |
| **`SCB_CleanInvalidateDCache_by_Addr`** | Safe but slightly slower (also discards lines). | Safest choice. Discards stale lines AND handles any edge-case dirty lines. |
| **`SCB_InvalidateDCache_by_Addr`** | Discards dirty lines — **loses CPU writes** — wrong! | Works if you're certain lines are clean, but `CleanInvalidate` is safer. |

For RX, `SCB_CleanInvalidateDCache_by_Addr` is the **recommended** choice — it is immune to race conditions where the cache line might have been dirtied by a speculative write or partial read.

---

## Alternative: MPU Non-Cacheable Region

Instead of manual maintenance, configure the MPU to map the DMA buffers to a **non-cacheable** region:

```c
MPU_Region_InitTypeDef mpu_init = {0};
MPU_Config();

// Region for DMA buffers (e.g., specific AXI SRAM area)
MPU_Region_InitTypeDef region = {
    .Enable       = MPU_REGION_ENABLE,
    .Number       = 0,
    .BaseAddress  = 0x24000000,  // AXI SRAM start
    .Size         = MPU_REGION_SIZE_128KB,
    .SubRegionDisable = 0x00,
    .TypeExtField = MPU_TEX_LEVEL1,
    .AccessPermission = MPU_ACCESS_FULL,
    .DisableCache    = ENABLE,   // ← non-cacheable
    .ExportMemoryAttribute = ENABLE,
    .ShareableMemoryAttribute = ENABLE,
    .InstructionAccess = MPU_INSTRUCTION_ACCESS_DISABLE,
};
HAL_MPU_ConfigRegion(&region);
```

This eliminates all cache maintenance calls but at the cost of **no caching** for that region (slower CPU access to those buffers). For high-throughput DMA this is often the better tradeoff.