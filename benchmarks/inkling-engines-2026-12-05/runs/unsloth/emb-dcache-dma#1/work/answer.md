# Why the data can be stale

On the STM32H7 (Cortex-M7), the AXI SRAM region is mapped as normal, cacheable memory and the CPU owns a 32-byte-line data cache (D-Cache). The UART's DMA engine does **not** go through the CPU's cache hierarchy:

- The DMA reads/writes AXI SRAM directly over the AXI bus and never snoops or invalidates the CPU data cache.
- The CPU, however, caches the buffer contents normally.

This produces two failure modes:

- **TX: stale data transmitted.** The CPU fills the transmit buffer in cache. As long as the modified lines remain dirty in the D-Cache, the contents of AXI SRAM still hold the old data (e.g. the buffer filled with the previous message or zeros). When the TX DMA is triggered the DMA reads the *memory*, not the cache, so it sends the old/stale bytes.
- **RX: stale data received.** The RX DMA writes the new bytes into AXI SRAM directly. The CPU's D-Cache may still hold lines for that address range (e.g. from a previous transfer or an earlier read). When the CPU then reads the buffer it is served from the cache, returning the *old* contents instead of the bytes the DMA just wrote.

In short: CPU writes are invisible to the DMA until flushed, and DMA writes are invisible to the CPU until the CPU's cached copies are thrown away.

# Correct cache maintenance

Clean before TX, invalidate after RX. In CMSIS use the address-range variants (not whole-cache operations) so only the buffer is touched.

## TX — clean (write back) before starting the DMA

```c
#include "cmsis_gcc.h"  /* (CMSIS core header) SCB_CleanDCache_by_Addr */

void uart_tx_dma(UART_HandleTypeDef *huart, uint8_t *tx_buf, uint32_t tx_len)
{
    /* Push modified buffer lines from the D-Cache to AXI SRAM */
    SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, tx_len);

    HAL_UART_Transmit_DMA(huart, tx_buf, tx_len);  /* DMA reads from SRAM */
}
```

## RX — invalidate after the DMA completes

Do this only after DMA completes (e.g. in `HAL_UART_RxCpltCallback()` or once the TC flag is set), so the DMA has finished its writes:

```c
void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart)
{
    /* Discard stale cache lines so the next CPU read fetches from SRAM */
    SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, rx_len);

    /* ... now safe to read rx_buf ... */
}
```

Notes:

- `SCB_CleanDCache_by_Addr()` flushes modified lines to memory (write-back); it does not discard anything, so adjacent data in the same lines is harmless.
- `SCB_InvalidateDCache_by_Addr()` discards cached lines. It must **not** be used on a range that also contains dirty (modified) data that the CPU still needs — writing it back would be wrong, and the inverse (clean + invalidate) is not what you want for a fresh RX buffer.
- Both calls include the required barriers; do not reorder them across the DMA start/completion.

# Buffer requirements

Because maintenance operates on 32-byte cache lines, the buffers in AXI SRAM must:

- be **aligned to the cache line size** (32 bytes on Cortex-M7), e.g.

```c
#define CACHE_LINE_SIZE 32u

__attribute__((aligned(32))) uint8_t tx_buf[TX_BUF_LEN] __attribute__((aligned(32)));
__attribute__((aligned(32))) uint8_t rx_buf[RX_BUF_LEN] __attribute__((aligned(32)));
```

- have a size that is a **multiple of the cache line size** (pad the transfer length and the allocation), so clean/invalidate never cover lines that belong to other data — an invalidate of a line shared with live data would discard that data, and an unaligned clean would write back neighboring lines unnecessarily.
- live in a **cacheable region** (AXI SRAM). Buffers placed in a non-cacheable region (e.g. ITCM/DTCM) would not need maintenance at all, which is why this only matters for the AXI SRAM case.
- not be accessed by the CPU (or another agent writing them) between the maintenance call and the DMA transfer, otherwise the flush/invalidate could be defeated.
