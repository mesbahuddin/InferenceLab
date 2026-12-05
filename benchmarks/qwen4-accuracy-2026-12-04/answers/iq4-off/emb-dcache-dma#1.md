# Why Stale Data Occurs with DMA + D-Cache on STM32H7

## The Root Cause

The Cortex-M7 D-Cache sits **between the CPU and the bus matrix**. The DMA controller, however, accesses memory **directly via the bus matrix**, completely bypassing the cache.

```
CPU  ──►  D-Cache  ──►  Bus Matrix  ──►  AXI SRAM
                                      ▲
DMA  ─────────────────────────────────┘   (bypasses cache)
```

Two independent failure modes result:

| Direction | Problem |
|---|---|
| **TX** (CPU → DMA → peripheral) | CPU writes new data into **cache lines** that are never written back to AXI SRAM. DMA reads the **old** memory contents. |
| **RX** (peripheral → DMA → memory) | DMA writes new data into **AXI SRAM**, but the cache still holds **stale** lines. CPU reads old values. |

---

## The Fix — CMSIS Cache Maintenance Calls

### Before starting TX DMA — Clean (flush dirty lines to RAM)

```c
/* Ensure the buffer address AND size are aligned to 32-byte cache lines.
   SCB_CleanDCache_by_Addr() rounds DOWN the start address and rounds UP
   the end address, so any over-cleaned adjacent lines are harmless
   (they are clean data being written back). But if the buffer is
   unaligned and adjacent memory is dirty with data the CPU is still
   using, that data gets flushed too — usually fine, but be aware. */

SCB_CleanDCache_by_Addr((uint32_t *)tx_buffer, TX_BUFFER_SIZE);

HAL_UART_Transmit_DMA(&huart1, tx_buffer, TX_BUFFER_SIZE);
```

### After RX DMA completes (in the DMA-complete callback) — Invalidate (discard stale lines)

```c
void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart)
{
    /* Buffer must be cache-line aligned and its size a multiple of 32
       bytes.  If you invalidate a range that overlaps a dirty cache
       line belonging to OTHER data, that data is LOST. */

    SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buffer, RX_BUFFER_SIZE);

    /* Now safe to read rx_buffer — CPU will fetch from AXI SRAM */
    process_received_data(rx_buffer, RX_BUFFER_SIZE);
}
```

### If the same buffer is used for both TX and RX, or if you re-use the RX buffer for a subsequent transfer, also invalidate before starting a new RX:

```c
SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buffer, RX_BUFFER_SIZE);
HAL_UART_Receive_DMA(&huart2, rx_buffer, RX_BUFFER_SIZE);
```

---

## Critical Buffer Alignment Requirements

The cache line size on Cortex-M7 is **32 bytes**. The CMSIS functions operate on whole cache lines:

```
SCB_CleanDCache_by_Addr()      rounds addr DOWN to 32-byte boundary
                               rounds (addr+size) UP to 32-byte boundary

SCB_InvalidateDCache_by_Addr() same rounding — and this is DANGEROUS
                               if the padding bytes belong to another
                               variable that is still dirty in cache
                               (that data is silently discarded)
```

### Recommended buffer declaration (place in a dedicated section):

```c
/* Align to 32 bytes, pad size up to multiple of 32 */
#define CACHE_LINE_SIZE  32U

__attribute__((aligned(CACHE_LINE_SIZE)))
uint8_t tx_buf[TX_BUF_SIZE] __attribute__((aligned(CACHE_LINE_SIZE)));

__attribute__((aligned(CACHE_LINE_SIZE)))
uint8_t rx_buf[ROUND_UP(RX_BUF_SIZE, CACHE_LINE_SIZE)]
    __attribute__((aligned(CACHE_LINE_SIZE)));
```

Or, more robustly, place DMA buffers in a dedicated `.dma_buffer` section in a linker-script region (e.g., AXI SRAM `D2` domain at `0x24000000`) that is **not** in the MPU cacheable region — or is cacheable but with the maintenance calls above.

---

## Summary Table

| Operation | When | CMSIS Call | Why |
|---|---|---|---|
| **TX** | After CPU fills buffer, **before** `HAL_UART_Transmit_DMA()` | `SCB_CleanDCache_by_Addr()` | Push dirty cache lines → RAM so DMA sees fresh data |
| **RX** | After DMA-complete interrupt, **before** CPU reads buffer | `SCB_InvalidateDCache_by_Addr()` | Discard stale cache lines so CPU fetches from RAM |
| **Both** | Buffer must be **32-byte aligned**, size **multiple of 32** | — | Prevents adjacent data corruption (especially invalidate) |

> **Alternative (zero-maintenance) approach:** Use the MPU to mark the DMA buffer region as **non-cacheable** (`ARM_CACHE_IRGN = 0, ORGN = 0` in `ARM MPU_RASR`). This eliminates all cache-maintenance calls but slows CPU access to that buffer. Many STM32H7 projects use this for small DMA buffers.