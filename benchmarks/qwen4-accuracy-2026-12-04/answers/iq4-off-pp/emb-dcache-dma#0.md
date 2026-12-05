# DMA + D-Cache Coherency on STM32H7

## The Root Cause

The Cortex-M7 has a **separate** data cache (D-Cache) from the DMA bus master. AXI SRAM sits behind the interconnect, accessible by both the CPU and DMA, but there is **no hardware coherency** between them:

```
CPU  ──writes──►  D-Cache  (dirty lines stay here)
                         ╲
                          ✗  no coherency path
                         ╱
DMA  ──reads/writes──►  AXI SRAM  (stale copy)
```

### TX direction (CPU → DMA → UART)
1. CPU writes data into the TX buffer. Dirty cache lines are **not** evicted to AXI SRAM.
2. DMA reads from AXI SRAM and gets the **old** contents, not what the CPU just wrote.

### RX direction (UART → DMA → CPU)
1. DMA writes received bytes directly into AXI SRAM.
2. CPU later reads the same buffer addresses; if those lines are still in the D-Cache (from a prior read), the CPU sees **stale cached data**, not what DMA just placed in RAM.

---

## The Fix — CMSIS Cache Maintenance Calls

### Before starting TX DMA — Clean (flush dirty lines to RAM)

```c
/* Ensure start address and length are cache-line aligned */
SCB_CleanDCache_by_Addr(
    (uint32_t *)tx_buffer,
    tx_length);          /* must be multiple of 32 */

HAL_UART_Transmit_DMA(&huart1, tx_buffer, tx_length);
```

`SCB_CleanDCache_by_Addr` writes back all dirty cache lines covering the range to AXI SRAM **without invalidating** them (the CPU copy stays valid). This guarantees DMA sees the latest data.

### After RX DMA completes — Invalidate (discard stale cache lines)

```c
/* Called after DMA-complete interrupt / transfer-done check */
SCB_InvalidateDCache_by_Addr(
    (uint32_t *)rx_buffer,
    rx_length);          /* must be multiple of 32 */

/* Now safe for CPU to read rx_buffer — it will fetch from AXI SRAM */
process_received_data(rx_buffer, rx_length);
```

`SCB_InvalidateDCache_by_Addr` discards any cached copies **without writeback**, so the next CPU access is a miss that fetches fresh data from AXI SRAM (what DMA wrote). We invalidate rather than clean here because we do *not* want to overwrite DMA's work with stale cache contents.

---

## Buffer Alignment Requirement

Both CMSIS functions operate on **entire 32-byte cache lines**. If the buffer start or length is not aligned, an adjacent variable sharing a partial cache line will be incorrectly cleaned/invalidated.

### Correct declaration pattern:

```c
/* Place buffers in AXI SRAM (D2 domain) and align to 32 bytes */
__attribute__((section(".ram_d2"), aligned(32)))
uint8_t tx_buffer[256];

__attribute__((section(".ram_d2"), aligned(32)))
uint8_t rx_buffer[256];
```

### Runtime rounding (if you can't control placement):

```c
static inline uint32_t align_up_32(uint32_t addr) {
    return (addr + 31U) & ~31U;
}
static inline uint32_t align_down_32(uint32_t addr) {
    return addr & ~31U;
}

void dma_tx_prepare(void *buf, size_t len)
{
    uint32_t start = align_up_32((uint32_t)buf);
    uint32_t end   = align_down_32((uint32_t)buf + len);
    if (end > start) {
        SCB_CleanDCache_by_Addr((uint32_t *)start, end - start);
    }
}

void dma_rx_done(void *buf, size_t len)
{
    uint32_t start = align_up_32((uint32_t)buf);
    uint32_t end   = align_down_32((uint32_t)buf + len);
    if (end > start) {
        SCB_InvalidateDCache_by_Addr((uint32_t *)start, end - start);
    }
}
```

---

## Summary Table

| Direction | When | Operation | Why |
|-----------|------|-----------|-----|
| **TX** (CPU→DMA) | Before DMA start | `SCB_CleanDCache_by_Addr` | Push dirty CPU writes to RAM so DMA reads fresh data |
| **RX** (DMA→CPU) | After DMA done | `SCB_InvalidateDCache_by_Addr` | Discard stale cached lines so CPU reads DMA-written data from RAM |

> **Note:** If a buffer is used for both directions (e.g., loopback or half-duplex), clean *before* TX and invalidate *after* RX — never invalidate before cleaning, or you lose the CPU's writes.