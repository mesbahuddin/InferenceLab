# STM32H7 + DMA cache coherency problem

## Why stale data occurs

On the STM32H7 (Cortex-M7), the CPU core sits behind **L1 data caches (DCache)** and an **L2 cache**, while the DMA controller is a bus master that accesses **AXI SRAM directly, bypassing the caches**. The DMA never sees or invalidates cache lines. With the DCache enabled, two failure modes appear:

1. **TX DMA sends old data (dirty cache lines).**
   The CPU writes the transmit buffer. Those writes land in the DCache; the backing store in AXI SRAM is not updated until the lines are evicted. When the DMA starts reading the buffer from AXI SRAM, it reads whatever is in memory — often stale/zero content — while newer data is still sitting in the cache.

2. **RX data appears stale to the CPU (invalidation needed after RX).**
   The DMA fills the receive buffer in AXI SRAM. If the CPU had previously read that buffer region (or a neighbouring line was fetched speculatively), the stale copy remains in the DCache. Subsequent CPU reads are served from the cache instead of the freshly DMA-written RAM, so received data looks stale.

## The fix: CMSIS cache maintenance calls

Use the CMSIS `SCB_CleanDCache_by_Addr()` (writeback + invalidate dirty lines, needed for **TX**) and `SCB_CleanInvalidateDCache_by_Addr()` (needed for **RX** after the transfer completes), passing the buffer address and its size.

### Buffer requirement

**The buffers must be cache-line aligned and their size rounded up to whole cache lines (32 bytes on Cortex-M7).** The maintenance operations work on whole lines:

- If a buffer starts mid-line, cleaning/invalidating that line also affects *other variables sharing the line*. For TX, cleaning is still safe (it writes back correct data). For RX, invalidating a partially-shared line can discard dirty data belonging to a neighbour variable — so alignment is essential, or neighbour data is lost.
- If the size isn't a multiple of 32 bytes, the "end padding" bytes in the final line also get cleaned/invalidated — again risking corruption of adjacent data on RX.

The cleanest approaches: `__ALIGNED(32)` each buffer, size rounded up to 32, and/or place buffers in a dedicated section.

```c
/* 32-byte cache line on Cortex-M7 */
#define CACHE_LINE_SIZE 32U

__ALIGNED(32) uint8_t tx_buf[256];          /* size already a multiple of 32 */
__ALIGNED(32) uint8_t rx_buf[256];

/* TX: clean (write back) before handing the buffer to the DMA,
 * after the CPU has filled it and before enabling/starting DMA. */
SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, sizeof(tx_buf));

HAL_UART_Transmit_DMA(&huart1, tx_buf, sizeof(tx_buf));

/* RX: invalidate AFTER the DMA-complete event (e.g. in the
 * UART RX-complete / half-complete callback or after polling the
 * DMA done flag), before the CPU reads the buffer. */
SCB_CleanInvalidateDCache_by_Addr((uint32_t *)rx_buf, sizeof(rx_buf));
process(rx_buf);
```

If the buffer size may not be a multiple of 32 bytes, round it up:

```c
size_t sz = ((sizeof(buf) + CACHE_LINE_SIZE - 1) & ~(CACHE_LINE_SIZE - 1));
SCB_CleanDCache_by_Addr((uint32_t *)buf, sz);   /* TX */
SCB_CleanInvalidateDCache_by_Addr((uint32_t *)buf, sz); /* RX */
```

And with dynamically sized/partially-aligned buffers, align the start address used for the call upward and handle edges:

```c
uintptr_t start = ALIGN_DOWN((uintptr_t)buf, CACHE_LINE_SIZE);
uintptr_t end   = ALIGN_UP((uintptr_t)buf + len, CACHE_LINE_SIZE);
SCB_CleanDCache_by_Addr((uint32_t *)start, end - start);
```

### Notes

- On the H7 the L1 and L2 caches must be considered; STM32CubeH7 helpers or `HAL_MDMA`/MPU-based schemes handle this, but the core calls above are the CMSIS ones. The L2 cache (if enabled and used for SRAM) needs coherency attention too, since `SCB_Clean...` only covers L1; many designs simply map DMA buffers via the MPU as non-cacheable to avoid all of this.
- **Alternative/complementary fix:** configure the MPU to mark the AXI SRAM region containing the DMA buffers as **non-cacheable** (or write-through with no write-allocate). Then no cache maintenance calls are needed at all, at the cost of cache performance for that region.
- For **RX with streaming DMA** (data consumed while DMA runs), invalidate only the region already received (e.g. current DMA count), leaving not-yet-received tail lines untouched.
