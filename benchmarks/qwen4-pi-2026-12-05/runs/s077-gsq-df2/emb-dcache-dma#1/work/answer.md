# STM32H7 + DMA + D-Cache: stale data problem

## Why the data goes stale

On the Cortex-M7 the **data cache (D-cache) sits between the CPU and the bus fabric**. DMA is a *bus master* that reads/writes **AXI SRAM directly in physical memory**, completely bypassing the CPU's cache. The two views then diverge:

- **TX stale data (transmitted data is old):** When the CPU fills the TX buffer with `memcpy`/plain stores, the dirty data often stays in D-cache write-back lines and has not been written back to AXI SRAM yet. The DMA engine then reads AXI SRAM and transmits **whatever old bytes are in RAM**, not the new bytes sitting in the cache. So the UART sends stale data.

- **RX stale data (received data is old):** When the DMA writes incoming bytes into the RX buffer in AXI SRAM, it updates **RAM only**. If the CPU has previously touched that buffer, **stale cache lines** still hold the old contents. When the CPU later reads the buffer (e.g., in the receive-complete handler), it gets served from those stale cache lines instead of the freshly DMA-written RAM — the application sees old data.

## The fix: CMSIS cache maintenance calls

```c
#include "cmsis_os.h"   /* CMSIS core header (core_cm7.h) */

#define CACHE_LINE 32   /* Cortex-M7 D-cache line size = 32 bytes */

extern uint8_t tx_buf[TX_SIZE] __attribute__((aligned(CACHE_LINE)));
extern uint8_t rx_buf[RX_SIZE] __attribute__((aligned(CACHE_LINE)));

/* ---- Before starting the TX DMA ---- */
/* Clean (flush) dirty cache lines so the new data lands in AXI SRAM
   where the DMA master can read it. */
SCB_CleanInvalidateDCache_by_Addr((uint32_t *)tx_buf, TX_SIZE);

/* start TX DMA / UART here */

/* ---- After the RX DMA has completed ---- */
/* Invalidate (discard) stale cache lines so the next CPU read fetches
   the fresh data that DMA wrote into RAM. Do this only once the DMA
   transfer is truly finished (transfer-complete interrupt / flag),
   otherwise you can throw away lines mid-update or re-create stale ones. */
SCB_DCacheInvalidateRange((uint32_t *)rx_buf, RX_SIZE);
/* (older CMSIS naming: SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, RX_SIZE);) */
```

Notes on the calls:

- **TX path:** `SCB_CleanInvalidateDCache_by_Addr` (or plain `SCB_CleanDCache_by_Addr`) writes back any dirty lines. Using Clean+Invalidate is the safe choice because you don't know whether the CPU will legitimately read the TX buffer afterwards, and invalidate guards against dirty lines you don't own.
- **RX path:** **Invalidate only** — you must *not* clean here, because cleaning would write the stale cache contents back over the data DMA just placed in RAM. (If the RX buffer was never touched by the CPU, invalidate is technically unnecessary, but invalidating is harmless and covers the "buffer reused" case.)
- Never leave both problems open at once on the *same* buffer with a clean done while DMA is mid-transfer; ordering matters (TX: clean → start DMA; RX: DMA done → invalidate → read).

## Buffer requirements

Both maintenance functions operate on whole 32-byte cache lines, so:

1. **32-byte alignment of the start address** — the buffers must be aligned to the cache line size, e.g.:
   ```c
   uint8_t tx_buf[TX_SIZE] __attribute__((aligned(32)));
   uint8_t rx_buf[RX_SIZE] __attribute__((aligned(32)));
   ```
2. **Size rounded up to a multiple of 32 bytes** (the CMSIS functions round internally, but padding the buffers avoids surprises).
3. **No other data in the same cache lines** — if a variable the CPU cares about shares a cache line with the DMA buffer, cleaning/invalidate can corrupt or discard it (especially invalidate on a dirty line). Either dedicate whole cache lines to DMA buffers, or place non-DMA data in a separate cache-line-aligned region (e.g., via `MPU` or linker sections).
4. **Completion ordering for RX:** invalidate only after the DMA transfer-complete event; for TX, clean only before the DMA starts. If you poll status while DMA is running, don't invalidate the RX buffer lines during the transfer.
5. If buffers are in a section marked non-cacheable (e.g., an `MPU` region or `__attribute__((section(".DMA_buffer")))` with a non-cacheable MPU descriptor), no maintenance calls are needed at all — that's the alternative to doing cache maintenance per transfer.