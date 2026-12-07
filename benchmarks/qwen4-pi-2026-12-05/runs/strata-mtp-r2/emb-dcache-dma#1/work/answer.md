# Why stale data occurs on STM32H7 with DCache enabled

## Root cause

On the STM32H7 (Cortex-M7), AXI SRAM (0x2400_0000...) is mapped as **normal, cacheable** memory by default. The data cache (D-Cache) sits between the CPU and the bus/DMA:

- **TX (transmit):** The CPU writes the message into the TX buffer. Those writes may stay only in the CPU's D-Cache (dirty lines) and not yet be written back to AXI SRAM. The DMA reads the buffer *directly from AXI SRAM*, so it sees old contents — you transmit stale data.
- **RX (receive):** The DMA writes received bytes directly into AXI SRAM, but a copy of that buffer may already sit in the D-Cache (e.g. from a previous read or a memset). When the CPU then reads the buffer, it gets a **cache hit on the stale cached line** and never sees the DMA's update — you read stale data.

This is the classic cache/DMA coherency problem: the Cortex-M7's cache is **not coherent** with other bus masters (DMA, Ethernet, etc.), so software must maintain the caches explicitly around every DMA transfer.

Also note the cache line granularity: M7 cache lines are **32 bytes**, and CMSIS maintenance operates on 32-byte-aligned ranges, so the buffers must satisfy alignment/size requirements (see below).

## Fix: CMSIS cache maintenance calls

(Requires `#include "cmsis_gcc.h"`/`core_cm7.h`, i.e. CMSIS core headers for Cortex-M7.)

### 1. TX buffer — *clean* (write back dirty lines) **before** starting the TX DMA

```c
#include "stm32h7xx.h"
#include "cmsis_gcc.h"

#define DMA_TX_BUF_SIZE  256                       // must be a multiple of 32
__attribute__((aligned(32)))                       // 32-byte alignment requirement
uint8_t tx_buf[DMA_TX_BUF_SIZE];

void uart_tx_start(const uint8_t *msg, uint32_t len)
{
    uint32_t addr = (uint32_t)tx_buf;

    memcpy(tx_buf, msg, len);

    /* Ensure the DMA sees our writes: flush D-Cache to AXI SRAM.
       Clean & invalidate is safe (also drops any stale lines). */
    SCB_CleanInvalidateDCache_by_Addr((int32_t *)addr, DMA_TX_BUF_SIZE);

    HAL_UART_Transmit_DMA(&huart1, tx_buf, len);   /* starts TX DMA */
}
```

Use `SCB_CleanDCache_by_Addr()` if you want to write back but keep the lines valid; `SCB_CleanInvalidateDCache_by_Addr()` is the common, safest choice (it also covers the case where the buffer region is shared in ways that could leave stale lines after the transfer).

### 2. RX buffer — *invalidate* (discard stale lines) **after** the RX DMA completes

Do this in the DMA/UART completion callback (or after polling the DMA done flag), **before the CPU reads the buffer**:

```c
#define DMA_RX_BUF_SIZE  256                       // multiple of 32
__attribute__((aligned(32)))
uint8_t rx_buf[DMA_RX_BUF_SIZE];

void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart)
{
    /* The DMA wrote rx_buf directly in AXI SRAM; throw away any
       stale cached copies before the CPU reads it. */
    SCB_InvalidateDCache_by_Addr((int32_t *)rx_buf, DMA_RX_BUF_SIZE);

    process_rx_data(rx_buf, DMA_RX_BUF_SIZE);

    HAL_UART_Receive_DMA(&huart1, rx_buf, DMA_RX_BUF_SIZE);  /* restart */
}
```

Invalidating *without* cleaning is essential for RX: cleaning first would flush stale dirty lines over the freshly DMA-received data. (Alternatively, invalidate *before* starting the RX DMA if there's any chance the buffer still holds dirty lines, then again after completion — invalidating twice is harmless.)

## Buffer requirements

The CMSIS cache maintenance functions operate on whole 32-byte cache lines, so:

1. **Alignment:** buffers must be **32-byte aligned** — use `__attribute__((aligned(32)))` (or a 32-byte-aligned pool). If the buffer isn't aligned, the maintenance functions will operate on the enclosing aligned region, and rounding can silently skip or over-cover bytes.
2. **Size:** the length must be rounded up to a multiple of 32 bytes (`__align(x)` / `(x + 31) & ~31`). Make the buffer size itself a multiple of 32 so padding never touches neighbouring variables.
3. **No sharing of cache lines:** don't put other read/write variables (that the CPU or DMA use independently) in the same 32-byte cache lines as a DMA buffer, because invalidation/cleaning affects entire lines.
4. **One-way coherence:** remember the rule — *clean before the DMA reads* (TX, or CPU→peripheral), *invalidate after the DMA writes* (RX, or peripheral→CPU).

## Alternative: MPU non-cacheable region

A robust alternative used in production firmware is to configure the MPU (via `HAL_MPU_Disable()` / `MPU_Config()` before caches/MPU enable) to map the DMA buffer region as **non-cacheable** (shareable/device attributes in `MPU_Region_Init_t`). Then no explicit maintenance is needed at all — but you lose caching for any other data in that region.