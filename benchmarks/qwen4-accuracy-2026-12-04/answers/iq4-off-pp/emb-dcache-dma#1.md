# DMA Cache Coherency Problem on STM32H7

## Root Cause: D-Cache vs. DMA Mismatch

The Cortex-M7's L1 D-cache sits **between the CPU core and the AXI bus**. The DMA controller is a separate bus master that accesses AXI SRAM **directly, bypassing the cache entirely**. This creates two independent failure modes:

| Direction | What happens | Result |
|-----------|-------------|--------|
| **TX** (CPU → peripheral) | CPU writes new data into cache lines; dirty lines are *not* evicted to AXI SRAM. DMA reads stale data from RAM. | Peripheral transmits old buffer contents |
| **RX** (peripheral → CPU) | DMA writes fresh data into AXI SRAM. Cache still holds old copies of those lines. CPU reads stale cached values. | Application sees old/garbage data |

---

## Required Buffer Alignment

Cache maintenance operates on **entire 32-byte cache lines**. If a buffer is not aligned to 32 bytes and its length is not a multiple of 32, the `Clean`/`Invalidate` operations will touch adjacent memory that belongs to other variables — silently corrupting them.

**Rules:**
1. **Align** each DMA buffer start address to a 32-byte boundary.
2. **Round up** the transfer length to a multiple of 32 bytes (or ensure the buffer is exactly a multiple of 32).

```c
/* Place buffers on 32-byte boundaries, sized in multiples of 32 */
__attribute__((aligned(32))) uint8_t tx_buf[64];   /* 2 cache lines  */
__attribute__((aligned(32))) uint8_t rx_buf[128];  /* 4 cache lines  */
```

---

## CMSIS Cache Maintenance Calls

These are the ARM CMSIS functions (provided via `cmsis_gcc.h` / `core_cm7.h`):

### Before starting TX DMA — Clean (flush dirty lines to RAM)

```c
/* Ensure the CPU's written data reaches AXI SRAM before DMA reads it */
SCB_CleanDCache_by_Addr(
    (uint32_t *)tx_buf,
    sizeof(tx_buf)          /* must be multiple of 32 */
);

/* Now safe to start TX DMA */
HAL_UART_Transmit_DMA(&huart1, tx_buf, sizeof(tx_buf));
```

> **Why Clean and not Invalidate?** The cache holds the *authoritative* copy (newest data). We flush it down to RAM so the DMA sees current values. Invalidating would discard the new data.

### After RX DMA completes — Invalidate (discard stale cached lines)

```c
/* DMA has written fresh data into AXI SRAM.
   Discard any cached copies so next CPU read fetches from RAM. */
SCB_InvalidateDCache_by_Addr(
    (uint32_t *)rx_buf,
    sizeof(rx_buf)          /* must be multiple of 32 */
);

/* Now safe to process rx_buf — reads come from AXI SRAM */
process_received_data(rx_buf, sizeof(rx_buf));
```

> **Why Invalidate and not Clean?** The cache holds *stale* data (pre-DMA). We must throw it away. Cleaning would write the stale cached values back over the DMA-written data — corrupting it.

---

## Complete Example with Both Directions

```c
__attribute__((aligned(32))) uint8_t tx_buf[64];
__attribute__((aligned(32))) uint8_t rx_buf[128];

void uart_start(void)
{
    /* ── TX: clean cache so DMA reads current data ── */
    SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, sizeof(tx_buf));
    HAL_UART_Transmit_DMA(&huart1, tx_buf, sizeof(tx_buf));

    /* ── RX: start receive DMA ── */
    HAL_UART_Receive_DMA(&huart1, rx_buf, sizeof(rx_buf));
}

void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart)
{
    /* ── RX complete: invalidate cache so CPU reads fresh data ── */
    SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, sizeof(rx_buf));

    process_received_data(rx_buf, sizeof(rx_buf));
}
```

---

## Summary Table

| Operation | When | CMSIS Call | Why |
|-----------|------|------------|-----|
| **TX prep** | Before `HAL_UART_Transmit_DMA()` | `SCB_CleanDCache_by_Addr` | Flush CPU's dirty cache lines → RAM so DMA sees new data |
| **RX post** | After RX DMA completes (callback/flag) | `SCB_InvalidateDCache_by_Addr` | Discard stale cache lines so CPU reads DMA-written data from RAM |

**Alternative:** Place DMA buffers in a section mapped as **non-cacheable** via the MPU (MPU region with `TEX=0b101, S=1, C=0, B=0`). This eliminates all maintenance calls but costs cache performance for any other data in those lines.