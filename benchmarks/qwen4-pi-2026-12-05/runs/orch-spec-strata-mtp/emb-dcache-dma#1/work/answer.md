# UART + DMA + D-cache on STM32H7: stale TX / stale RX data

## 1. Root cause (two different failures, one mechanism)

The Cortex-M7 data cache is **write-back, write-allocate**, and the DMA controllers are **not coherent** with it: DMA reads and writes physical RAM directly, with no snoop of the CPU's cache. The CPU, meanwhile, keeps its copies of the buffers in the D-cache. The two symptoms are the two directions of this split-brain:

- **TX sends old data.** The CPU writes the transmit buffer with `memcpy`/loops. With a write-back cache, those writes mostly land in **dirty cache lines**, not in AXI SRAM yet. When you start `HAL_UART_Transmit_DMA`, the DMA engine reads the *RAM* contents, which are behind the cache — so the UART sends stale bytes. (It "sometimes" works only when the data happens to already be in RAM: either the dirty lines holding it have already been evicted, or the data was never cached at all — a write-back cache does **not** push lines to RAM just because it fills up.)
- **RX reads stale data.** The UART DMA writes received bytes into AXI SRAM behind the cache's back. If the CPU had those addresses cached (from a previous reception, or because it peeked at the buffer during DMA), a subsequent read is **satisfied from the stale cache line** and the freshly DMA-written bytes in RAM are never seen. Even if the software never touches the buffer, the Cortex-M7 can **speculatively prefetch/read cacheable Normal memory into the cache while the DMA is running** — so after an RX transfer a stale line may exist regardless of what the application did. This is why the invalidate **after** RX completion is mandatory, even when you also invalidated before starting.

In both cases the fix is explicit cache maintenance so RAM and cache agree at the moment the DMA starts/finishes.

## 2. CMSIS calls to add (core_cm7.h) and where they go

The relevant CMSIS-Core functions (core_cm7.h) are:

```c
__STATIC_INLINE void SCB_CleanDCache_by_Addr(volatile void *addr, int32_t size);
__STATIC_INLINE void SCB_InvalidateDCache_by_Addr(volatile void *addr, int32_t size);
__STATIC_INLINE void SCB_CleanInvalidateDCache_by_Addr(volatile void *addr, int32_t size);
```

- `addr` is a `volatile void *` (the buffer address, passed directly — no typed cast needed); `size` is `int32_t`, a signed 32-bit **byte count**. (Older CMSIS releases declared the address parameter as `uint32_t *` instead; the `(uint32_t *)` casts used in the examples below compile with both the old and the current signature, so they are harmless.)
- Both operate on whole cache lines: the start address is rounded **down** and the end address rounded **up** to 32-byte line boundaries.
- "Clean" writes dirty lines back to RAM (fixes TX). "Invalidate" discards cache lines without writeback, so the next read fetches the DMA-written RAM contents (fixes RX).

```c
#include "main.h"
#include "stm32h7xx_hal.h"
#include <string.h>

extern UART_HandleTypeDef huart1;

/* 32-byte aligned, size a multiple of the 32-byte cache line */
__attribute__((aligned(32))) uint8_t tx_buf[128];
__attribute__((aligned(32))) uint8_t rx_buf[128];

void uart_start_tx(const uint8_t *data, uint16_t len)
{
    /* copy payload into the shared buffer first */
    memcpy(tx_buf, data, len);

    /* CPU writes may still be dirty in D-cache -> push them to AXI SRAM
       BEFORE the DMA reads it */
    SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, sizeof(tx_buf));

    HAL_UART_Transmit_DMA(&huart1, tx_buf, len);   /* const uint8_t *pData, uint16_t Size */

    /* Constraint: the CPU must NOT modify tx_buf again until the TX DMA
       has finished (signalled by HAL_UART_TxCpltCallback). A clean before
       starting does not protect against later CPU writes getting written
       back into a line the DMA is still reading from. */
}

/* Called from HAL_UART_Receive_DMA() completion path */
void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart)
{
    if (huart->Instance == USART1) {
        /* DMA wrote into RAM behind the cache -> drop any stale lines
           (including lines the M7 may have speculatively fetched during
           the transfer) before the CPU reads the buffer */
        SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, sizeof(rx_buf));

        process_rx(rx_buf);

        /* restart with a fresh invalidate-before-start (see section 4) */
        SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, sizeof(rx_buf));
        HAL_UART_Receive_DMA(huart, rx_buf, sizeof(rx_buf));
    }
}
```

Notes:
- Use `SCB_CleanInvalidateDCache_by_Addr((uint32_t *)addr, size)` only if the buffer may contain dirty data you must keep — for a TX-only or RX-only buffer you don't need it.
- If `tx_buf`/`rx_buf` are only partially used, pass the used length; but keep the range line-aligned (see section 3).

## 3. Buffer alignment and size requirements

The Cortex-M7 data cache line is **32 bytes** (fixed by the architecture for this cache; define your own macro, e.g. `#define CACHE_LINE_SIZE 32U`, and document it).

Requirements:

- **Start address 32-byte aligned**, **size a multiple of 32 bytes**. Declare with:

```c
__attribute__((aligned(32))) uint8_t rx_buf[128];   /* GCC */
/* or C11: alignas(32) uint8_t rx_buf[128]; */
```

- Why it matters: `SCB_*DCache_by_Addr` rounds the range **outward** to whole lines. If `rx_buf` shares a 32-byte line with other variables (or is unaligned), then `SCB_InvalidateDCache_by_Addr` will also invalidate that neighbor's line. If the neighbor line is **dirty** (e.g., another variable the CPU just wrote), its unwritten updates are **silently discarded** — you corrupt unrelated data. This is the classic reason RX buffers must own their cache lines exclusively (put other globals in a separate aligned section, or pad buffers to a multiple of 32 bytes).

## 4. RX-specific subtleties

- **Invalidate *before* starting RX too.** If the buffer (or its lines) was ever written by the CPU, dirty lines may exist. While DMA is streaming received bytes into RAM, those dirty lines can be **evicted and written back over the DMA-written data**. So the robust sequence is: invalidate (or clean+invalidate) before `HAL_UART_Receive_DMA`, and invalidate again after completion — exactly as shown above.
- **The after-completion invalidate is mandatory, not redundant.** Even if software never reads the buffer, the Cortex-M7 may **speculatively fetch cacheable Normal memory into the D-cache while the DMA is running** (e.g. the CPU is executing code or touching data on the same line). Those speculative fills create stale lines, so the invalidate after RX completion is required even when you also invalidated before starting.
- **Don't touch the buffer while DMA is in flight.** A CPU read during DMA pulls (possibly stale) data into the cache; a CPU write can be evicted later over DMA data. Only access the buffer in the complete callback (single-shot) or on the portion known complete (circular).
- **Circular / IDLE-line reception:** with `HAL_UART_Receive_DMA` in circular mode plus IDLE-line interrupt, or `HAL_UART_RxHalfCpltCallback`/`HAL_UART_RxCpltCallback` half/full notifications, invalidate **only the newly received portion**. Know the DMA position via the HAL DMA counter macro `__HAL_DMA_GET_COUNTER(huart->hdmarx)` (remaining bytes; bytes written = size − remaining), or better, use **`HAL_UARTEx_ReceiveToIdle_DMA()`** (the UART extended/UARTEx API): it works in circular mode and, on each IDLE event, calls **`HAL_UARTEx_RxEventCallback(UART_HandleTypeDef *huart, uint16_t Size)`**, where `Size` is the number of bytes received so far in the buffer. Because maintenance granularity is a cache line, round the portion's start down and end up to 32-byte boundaries — which is safe only if the buffer is 32-byte aligned and its length is a multiple of 32; otherwise a partially-received last line overlaps producer/consumer data in the same line.

## 5. Alternatives to per-transfer maintenance

- **MPU non-cacheable region:** configure a region covering the DMA buffers as **Normal, non-cacheable** memory using the real `MPU_Region_InitTypeDef` fields: `TypeExtField = MPU_TEX_LEVEL1`, `IsCacheable = MPU_ACCESS_NOT_CACHEABLE`, `IsBufferable = MPU_ACCESS_NOT_BUFFERABLE` (TEX=1, C=0, B=0 encodes Normal non-cacheable; note that TEX=0, C=0, B=0 is Strongly-ordered memory and TEX=0, C=0, B=1 is Device memory, not Normal), plus `Enable = MPU_REGION_ENABLE`, a `Number` such as `MPU_REGION_NUMBER0`, `BaseAddress`, `Size`, `AccessPermission`, `DisableExec`, `IsShareable`, and `AutoEnable`; then call `HAL_MPU_ConfigRegion()` inside `HAL_MPU_Disable()/HAL_MPU_Enable()`. The region **size must be a power of two and at least 32 bytes** (`MPU_REGION_SIZE_32B` is the smallest), and the **base address must be aligned to the region size** — so allocate a buffer at least 32 bytes, aligned to that size. No maintenance calls needed at all; slightly slower CPU access to those buffers. Best fix if you can afford an MPU region.
- **DTCM:** the CPU's tightly-coupled data RAM is not cached, so buffers there need no maintenance — **but the general-purpose DMA1/DMA2 (and BDMA) on STM32H7 cannot access DTCM**; they only reach AXI SRAM, SRAM1–4 and backup SRAM. DTCM is reachable by the CPU and by the MDMA, but **not** by the general-purpose DMA1/DMA2 that a UART normally uses. So this option does not apply to plain UART DMA.
- **Write-through:** Cortex-M7 has no write-through mode bit in its system control block. Write-through can be selected either **per region via the MPU memory attributes** (e.g. TEX=0, C=1, B=0 in `MPU_Region_InitTypeDef`: `MPU_TEX_LEVEL0`, `IsCacheable = MPU_ACCESS_CACHEABLE`, `IsBufferable = MPU_ACCESS_NOT_BUFFERABLE`) or **globally via the force write-through bit (FORCEWT, bit 2) of the SCB cache control register (CACR)**: `SCB->CACR |= SCB_CACR_FORCEWT_Msk;` in core_cm7.h. Either way it removes the TX-side staleness (writes go to RAM immediately) but not the RX issues (the cache can still hold stale lines for reads), and it costs performance, so it is rarely the chosen route.

**Recommendation:** keep buffers in AXI SRAM, 32-byte aligned with 32-byte-multiple sizes, dedicated cache lines; `SCB_CleanDCache_by_Addr` before TX DMA start, `SCB_InvalidateDCache_by_Addr` before RX start and after RX completion (or just give the buffers a non-cacheable MPU region).
