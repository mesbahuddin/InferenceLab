# DMA + DCache on STM32H7: stale TX / RX data

## Root cause

The Cortex-M7 data cache sits between the core and the AXI/AHB bus, but the DMA
controller is a **bus master**: it reads/writes AXI SRAM **directly in RAM**,
completely bypassing the DCache. The CPU, however, works through its cache.

- **TX sends old data**: the CPU writes the TX buffer, but dirty lines sit in
  the DCache and are not yet in RAM. When the TX DMA starts, it reads the stale
  contents of SRAM, so the UART transmits old bytes.
  → Fix: **clean** (flush) the buffer so DCache → RAM before starting DMA.
- **RX receives stale data**: the RX DMA writes fresh data into SRAM, but the
  CPU later reads the buffer and the DCache still holds old lines from a previous
  read, so it returns stale bytes.
  → Fix: **invalidate** the buffer after DMA completion (or before reading it),
  discarding old cached lines so the CPU fetches the new RAM contents.
  (Invalidating a still-dirty region would *lose* CPU writes — another reason the
  buffer must be exclusively owned by one side.)

## CMSIS calls

Use the CM7 cache maintenance functions declared in CMSIS `core_cm7.h` (pulled in
by the device header), and keep buffers **32-byte aligned and a multiple of 32 bytes** (cache line size),
because maintenance operates on whole cache lines: cleaning/invalidating a partial
line affects neighboring data in the same line, and an unaligned/oversized buffer
can corrupt adjacent variables.

```c
#include "stm32h7xx_hal.h"

#define CACHE_LINE 32U
#define ALIGN32 __attribute__((aligned(CACHE_LINE)))
#define ROUNDED_SIZE32(sz) (((sz) + CACHE_LINE - 1U) & ~(CACHE_LINE - 1U))

ALIGN32 uint8_t tx_buf[ROUNDED_SIZE32(256)];
ALIGN32 uint8_t rx_buf[ROUNDED_SIZE32(256)];

/* Before starting TX DMA: flush CPU writes to RAM, then start DMA */
SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, sizeof(tx_buf));
HAL_UART_Transmit_DMA(&huart1, tx_buf, sizeof(tx_buf));

/* After RX DMA completes (e.g. in the Cplt callback or HAL_UARTEx_RecvToIdle): */
void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart)
{
    SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, sizeof(rx_buf));
    process(rx_buf, sizeof(rx_buf));   // now reads fresh data from RAM
}
```

(You may equally use `SCB_CleanInvalidateDCache_by_Addr` where convenient;
clean+invalidate before RX start also works — see pitfalls.)

## Buffer requirements

- **Size**: round up to a multiple of 32 bytes — maintenance works per cache line.
- **Alignment**: start address 32-byte aligned — declaration via
  `__attribute__((aligned(32)))` (GCC) / `__ALIGNED(32)` (IAR/Keil), and pass the
  *aligned* size. Otherwise the operation spills into adjacent cache lines that
  belong to other variables, corrupting dirty data (clean) or discarding it
  (invalidate).

## Alternatives and pitfalls

- **MPU non-cacheable region**: configure the MPU (via HAL/`MPU_Region_Init_t`)
  to map the DMA buffers (or the whole SRAM region) as non-cacheable/shareable.
  No maintenance calls needed, but all accesses become unbuffered (slower).
- **RX pitfall — clean+invalidate before starting, not just after**: the real
  hazard is DIRTY lines. If the RX buffer has dirty lines in the DCache when the
  DMA starts, the cache may evict (write back) them during or after the transfer,
  overwriting the freshly DMA-written data in RAM with stale CPU copies — and the
  CPU must not write to the buffer while DMA owns it for the same reason. Safe
  pattern: `SCB_CleanInvalidateDCache_by_Addr(rx_buf, size)` (or just invalidate)
  **before** starting the RX DMA (or disable buffering / use the MPU), in addition
  to invalidating after completion. Also, circular-DMA double-buffering requires
  invalidating the half you are *about to read* after each half-transfer.
- Don't forget the same issue applies to any shared memory (Ethernet descriptors,
  etc.). These functions operate on whole 32-byte lines covering
  [addr, addr+size), so a misaligned buffer drags neighbouring data into the
  maintenance range.