# STM32H7 UART DMA Cache Coherency Problem

## Why stale data occurs

The Cortex-M7 core has a write-through data cache (DCache) that sits between the CPU and the AXI/AHB bus matrix. The DMA controller, however, accesses memory **directly via the bus matrix**, completely bypassing the CPU's DCache. This creates a classic cache-coherency problem with two distinct failure modes:

### TX DMA reads stale data from SRAM

When the CPU prepares a transmit buffer in AXI SRAM, it writes data into the buffer. Those writes land in the DCache (as dirty cache lines) and may not be flushed to the physical SRAM yet. When the DMA controller starts reading from that buffer, it reads the **physical SRAM contents**, which are stale — the latest data only exists in the cache, not in RAM.

### RX DMA data is invisible to the CPU

When the DMA writes received data into a buffer in AXI SRAM, it writes directly to physical RAM. The CPU's DCache may still hold **stale copies** of that buffer from a previous read. When the CPU later reads the buffer, it gets the old cached data instead of the freshly DMA-written data.

## The fix: CMSIS cache maintenance calls

### Before starting the TX DMA — clean the DCache

`SCB_CleanDCache_by_Addr` writes back (evicts) any dirty cache lines covering the TX buffer, forcing the latest data into physical SRAM where the DMA can see it:

```c
SCB_CleanDCache_by_Addr((uint32_t *)tx_buffer, tx_buffer_size);
// Now safe to start TX DMA — SRAM holds the correct data.
```

### After the RX DMA completes — invalidate the DCache

`SCB_InvalidateDCache_by_Addr` discards any cached copies of the RX buffer, forcing the next CPU read to fetch fresh data from physical SRAM (where the DMA wrote it):

```c
// Wait for DMA transfer complete (e.g., check DMA ISR / TC flag)
SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buffer, rx_buffer_size);
// Now safe for the CPU to read rx_buffer — it gets the DMA-written data.
```

## Buffer alignment and size requirements

These cache maintenance functions operate on **entire cache lines** (32 bytes on the Cortex-M7). If the buffer's address or size doesn't align to cache-line boundaries, the clean/invalidate operation spills over into adjacent cache lines belonging to other variables. This causes two problems:

- **Invalidate on a non-aligned buffer** can discard valid cached data for neighboring variables, causing them to be re-fetched from stale SRAM — silent data corruption.
- **Clean on a non-aligned buffer** is less dangerous but still writes back unrelated dirty lines unnecessarily.

### Requirements

1. **Align the start address** of each DMA buffer to a 32-byte boundary.
2. **Make the buffer size a multiple of 32 bytes** (round up if necessary).

Example:

```c
// Place buffers in a dedicated section with cache-line alignment.
__attribute__((align(32))) uint8_t tx_buffer[256];
__attribute__((align(32))) uint8_t rx_buffer[256];

// Use aligned sizes (already multiples of 32 here).
#define TX_BUF_SIZE 256
#define RX_BUF_SIZE 256
```

If the actual data payload is smaller than a cache-line-aligned buffer, the extra padding is harmless. The key rule is: **the address passed to the cache maintenance function and the length must both be multiples of the cache-line size (32 bytes)**, so that only the intended buffer's cache lines are affected.

### Alternative: non-cacheable MPU region

If alignment constraints are unacceptable, you can configure an MPU region covering the DMA buffers as **non-cacheable** (Device or Strongly-Ordered memory, or Normal-Non-Cacheable). This eliminates the need for manual cache maintenance entirely, at the cost of losing cache acceleration for those buffers.