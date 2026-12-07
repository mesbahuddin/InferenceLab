# STM32H7 + DMA + D-cache: stale TX/RX data and the fix

## Why it happens

On the STM32H7, the Cortex-M7 core has a 32 KB L1 **D-cache** that is
**write-back, write-allocate by default** for normal cached memory such as
AXI SRAM. The cache sits between the CPU and memory, and the DMA controller
accesses AXI SRAM **directly over the bus — it is not cache-coherent** (there
is no snooping of the CPU cache).

- **TX (CPU -> peripheral via DMA):** the CPU fills the transmit buffer, but
  with write-back caching the data may sit only in **dirty cache lines** and
  not yet be written to SRAM. When you start TX DMA, the DMA reads the *old*
  contents of SRAM, so **old/stale bytes are transmitted**.
- **RX (peripheral -> memory via DMA):** the DMA writes fresh data into AXI
  SRAM, but the CPU may still hold **stale cached lines** for that address
  range (from earlier reads, or from speculative/prefetch reads). When the
  application then reads the buffer, it gets the **stale cached values**, not
  the DMA-written data.
- **Bonus hazard:** if the RX buffer had **dirty lines** when RX DMA started
  (e.g. it was written by the CPU earlier), those dirty lines can be evicted
  *during* the transfer and **overwrite data the DMA just wrote** to SRAM.

## TX fix: clean the cache before starting DMA

After filling the buffer and **before** starting the transfer, write dirty
lines back to SRAM (clean), so DMA sees the new data:

```c
SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, sizeof(tx_buf));
HAL_UART_Transmit_DMA(&huart1, tx_buf, len);
```

## RX fix: invalidate after DMA completes

In the RX completion callback (`HAL_UART_RxCpltCallback` /
`HAL_UARTEx_RxEventCallback`), and **before the CPU reads the buffer**,
invalidate the lines so the CPU fetches the DMA-written data from SRAM:

```c
void HAL_UARTEx_RxEventCallback(UART_HandleTypeDef *huart, uint16_t Size)
{
    if (huart->Instance == USART1) {
        SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, sizeof(rx_buf));
        /* now safe to read rx_buf */
    }
}
```

Additionally:

- **Invalidate (or `SCB_CleanInvalidateDCache_by_Addr`) before starting RX
  DMA too**, so no dirty line for that region is ever evicted on top of the
  DMA-written data during the transfer.
- The CPU **must not touch the RX buffer while DMA is in progress** — even a
  speculative read can repopulate stale lines. That is why invalidating
  *after* completion is mandatory, not optional.

## Buffer requirements (critical)

The Cortex-M7 cache line is **32 bytes**. The `SCB_*DCache_by_Addr` functions
operate on **whole cache lines**, so:

- Buffers must be **32-byte aligned**, and
- The size passed (and the buffer) should be a **multiple of 32 bytes**.

If not: invalidating an RX buffer would **discard unrelated variables that
share the cache line** (silent data corruption), and cleaning a neighbor line
could write stale data back over DMA-written bytes.

```c
#define RX_BUF_SIZE 64  /* multiple of 32 */
ALIGN_32BYTES(static uint8_t rx_buf[RX_BUF_SIZE]);
ALIGN_32BYTES(static uint8_t tx_buf[64]);
/* or: static uint8_t rx_buf[RX_BUF_SIZE] __attribute__((aligned(32))); */
```

Other requirements:

- Buffers must be in **DMA-accessible memory**: AXI SRAM (D1 domain, 0x24000000) is fine for
  DMA1/DMA2; **DTCM is not reachable by DMA1/DMA2** (use MDMA or place
  buffers elsewhere).
- The size argument is in **bytes** (`int32_t dsize`), and the **address must
  be 32-byte aligned** for correct behavior.
- If the length is variable, **round it up to a multiple of 32** for the
  maintenance calls (whole lines), then process only `len` bytes.

## Alternatives

- Configure the **MPU** to map the buffer region **non-cacheable** (or
  Device/shareable); this removes the need for maintenance entirely. A
  **write-through** region fixes TX staleness but **not RX** (stale lines can
  still exist), so non-cacheable is the robust MPU choice.
- Place the buffers in a **non-cacheable section** (e.g. `SRAM4`/`D3` region
  marked non-cacheable, or a linker section with MPU attributes).
- The `SCB_*DCache_by_Addr` CMSIS functions issue the required **`__DSB()`**
  internally; you don't need extra barriers around them.

## Complete short example

```c
#include "main.h"
#include <string.h>

#define BUF_LEN 64  /* multiple of 32 bytes */

ALIGN_32BYTES(static uint8_t rx_buf[BUF_LEN]);
ALIGN_32BYTES(static uint8_t tx_buf[BUF_LEN]);

void start_communication(void)
{
    /* --- RX: drop any stale/dirty lines before arming DMA --- */
    SCB_CleanInvalidateDCache_by_Addr((uint32_t *)rx_buf, BUF_LEN);
    HAL_UARTEx_ReceiveToIdle_DMA(&huart1, rx_buf, BUF_LEN);
    __HAL_DMA_DISABLE_IT(huart1.hdmarx, DMA_IT_HT); /* half-complete IRQ */

    /* --- TX: clean so SRAM holds the new data, then start --- */
    memcpy(tx_buf, "hello", 6);
    SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, BUF_LEN);
    HAL_UART_Transmit_DMA(&huart1, tx_buf, 6);
}

void HAL_UARTEx_RxEventCallback(UART_HandleTypeDef *huart, uint16_t Size)
{
    if (huart->Instance == USART1) {
        /* invalidate AFTER DMA wrote memory, BEFORE CPU reads */
        SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, BUF_LEN);
        process(rx_buf, Size);

        /* re-arm; clean/invalidate again first */
        SCB_CleanInvalidateDCache_by_Addr((uint32_t *)rx_buf, BUF_LEN);
        HAL_UARTEx_ReceiveToIdle_DMA(huart, rx_buf, BUF_LEN);
        __HAL_DMA_DISABLE_IT(huart->hdmarx, DMA_IT_HT);
    }
}
```

Key rule of thumb: **clean before the DMA reads (TX), invalidate after the
DMA writes (RX)** — and invalidate before RX starts too — with 32-byte
aligned, 32-byte-sized buffers in DMA-accessible SRAM.