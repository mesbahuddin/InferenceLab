# STM32H7 DMA + D-Cache stale data problem

## Why this happens

The Cortex-M7 **data cache (D-Cache) sits between the CPU and the bus fabric** that
the DMA controller also uses. On the STM32H7, AXI SRAM (D1 domain, 0x2400_0000) is
reachable by both the CPU (through the cache) and the DMA (through the AHB→AXI
bridge, **bypassing the D-Cache**).

This creates two incoherency problems:

1. **Stale TX data (DMA reads old memory):** When the CPU writes the transmit
   buffer, the dirty cache lines may not yet have been evicted to AXI SRAM
   (write-back cache). The DMA reads directly from AXI SRAM and therefore sends
   the *old* contents of the buffer instead of what the CPU just wrote.

2. **Stale RX data (CPU reads old cache):** The RX DMA fills the receive buffer
   in AXI SRAM behind the cache's back. If the buffer's cache lines are still
   cached (clean lines from a previous read, or speculatively fetched lines), the
   CPU reads the *stale cached copies* instead of the freshly DMA-written data.
   Even after the DMA completes, an invalidate is required so subsequent CPU
   reads miss and fetch the new data from AXI SRAM.

The DMA never snoops the cache and the cache never snoops the DMA — they are not
hardware-coherent on the Cortex-M7. (MPU regions can be configured
non-cacheable/shareable, which removes the problem entirely, but the task asks
for cache maintenance calls.)

## Buffer requirement

Cache maintenance operates on **cache lines (typically 32 bytes on the M7)**, not
on bytes. Therefore **the buffers must be aligned to a 32-byte boundary and their
length rounded up to a multiple of 32 bytes**; otherwise `SCB_CleanInvalidate...`
on the bounding lines will corrupt adjacent data (cleaning back a partially
overlapping line evicts stale neighbors, invalidating discards freshly written
bytes in the adjacent variable). Standard practice:

```c
/* Force 32-byte alignment so cache maintenance never touches neighboring data */
alignas(32) uint8_t tx_buffer[TX_BUF_SIZE];
alignas(32) uint8_t rx_buffer[RX_BUF_SIZE];

/* If sizes aren't multiples of 32, round the maintenance length up: */
#define CACHE_LINE 32
#define ALIGN_UP(x, a) (((x) + (a) - 1) & ~((a) - 1))
```

Alternatively, use the linker's `__attribute__((section(".dma_buffers")))` plus a
custom linker script section aligned to 32 bytes.

## Exact CMSIS calls

Before starting the **TX DMA** — clean (write back) the buffer so AXI SRAM holds
the CPU's data:

```c
/* CPU -> memory: write back dirty lines so DMA sees fresh data */
SCB_CleanDCache_by_Addr((uint32_t *)tx_buffer,
                        ALIGN_UP(sizeof(tx_buffer), CACHE_LINE));

/* optionally wait for completion before starting DMA */
// SCB_CleanInvalidateDCache();  /* full clean+invalidate also works */

HAL_UART_Transmit_DMA(&huart, tx_buffer, sizeof(tx_buffer));
```

After the **RX DMA completes** (e.g., in the transfer-complete callback, before
reading the data) — invalidate so the CPU fetches the DMA-written data from RAM:

```c
void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart)
{
    /* memory -> CPU: discard stale cached copies, read fresh from AXI SRAM */
    SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buffer,
                                 ALIGN_UP(sizeof(rx_buffer), CACHE_LINE));

    process(rx_buffer, sizeof(rx_buffer));
}
```

Notes:

- `SCB_CleanInvalidateDCache_by_Addr()` can be used in both places as a
  one-call-each approach (clean+invalidate before TX, invalidate after RX), but
  a plain **invalidate before TX without a clean would lose** the CPU's pending
  writes, so clean must be included for TX.
- The `addr` parameter is of type `int32_t *` in CMSIS; casting away const is
  acceptable here (volatile-free maintenance intrinsics ignore qualifiers).
- These intrinsics require the coprocessor 15 cache support enabled in the
  startup code (standard CMSIS `SCB_CleanDCache_by_Addr` etc. are available on
  Cortex-M7 with `__NVIC_SetPriority`-independent core maintenance).
- A more robust long-term fix is to place the DMA buffers in an **MPU region
  marked non-cacheable** (Device/Normal-Non-cacheable, shareable), e.g. via
  `MPU->RNR` region config for the buffer's address range — then no maintenance
  calls are needed at all.

## Summary table

| Direction | Problem | Call | Timing |
|-----------|---------|------|--------|
| TX (CPU→DMA) | Dirty lines not in RAM | `SCB_CleanDCache_by_Addr(tx_buf, aligned_len)` | After filling buffer, before `HAL_UART_Transmit_DMA` |
| RX (DMA→CPU) | Stale clean lines in cache | `SCB_InvalidateDCache_by_Addr(rx_buf, aligned_len)` | After DMA complete, before reading buffer |

Both buffers: **32-byte aligned, length rounded up to 32-byte multiples**.