# STM32H7 DMA + D-cache coherence

## 1. Why it happens

The Cortex-M7 L1 data cache sits between the CPU and AXI SRAM, but the DMA
controllers (DMA1/DMA2/MDMA) access SRAM **directly** and are not
cache-coherent — there is no snooping. The cache and the SRAM can therefore
hold different copies of the same memory.

- **TX sends old data:** AXI SRAM is configured write-back (write-allocate)
  by default. CPU writes to the TX buffer may sit dirty in the cache and not
  yet have been written back to SRAM, so the DMA reads stale SRAM contents.
- **RX shows stale data:** the DMA writes new bytes into SRAM, but the CPU
  reads cache lines that still hold an older copy of the buffer (cached by an
  earlier read, or brought in by speculative/prefetch fetches), so it sees old
  data. Worse, a dirty cache line covering the RX buffer can be evicted
  during/after the DMA and overwrite the DMA-received bytes.

## 2. TX: clean the cache before starting the DMA

```c
SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, TX_BUF_SIZE);
HAL_UART_Transmit_DMA(&huart1, tx_buf, len);
```

Cleaning writes dirty lines back to SRAM so the DMA sees the new data. The
CPU must **not write the buffer again** until the TX DMA completes (a new
write could re-dirty the line after the clean).

## 3. RX: invalidate after the DMA completes

```c
void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart)
{
    SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, RX_BUF_SIZE);
    /* now read rx_buf */
}
```

Invalidating discards the CPU's stale copies so the next read fetches the
DMA-written data from SRAM.

Also invalidate — or use `SCB_CleanInvalidateDCache_by_Addr` to be safe — the
RX buffer **before** starting the RX DMA, so any dirty line covering it can't
be evicted on top of the DMA data during reception. The CPU must not touch the
RX buffer while the DMA is running.

For **circular mode / UART_ReceiveToIdle**: invalidate in the half-complete
and complete callbacks (or on `HAL_UART_RxEventCallback`), over the region just
received — still keeping each region 32-byte aligned.

## 4. Buffer requirements

The Cortex-M7 cache line is **32 bytes**, and the `SCB_*DCache_by_Addr`
functions operate on whole 32-byte lines covering `[addr, addr+size)`. Buffers
must therefore:

- start on a **32-byte boundary**, and
- have a size that is a **multiple of 32 bytes**,

so maintenance never touches unrelated variables that share a line. Invalidating
a shared line would discard another variable's pending writes; cleaning could
write back over DMA data.

```c
#define RX_BUF_SIZE 64   /* multiple of 32 */
#define TX_BUF_SIZE 64
ALIGN_32BYTES(static uint8_t rx_buf[RX_BUF_SIZE]);
ALIGN_32BYTES(static uint8_t tx_buf[TX_BUF_SIZE]);
/* or: static uint8_t rx_buf[RX_BUF_SIZE] __attribute__((aligned(32))); */
```

Also, the buffers must live in memory the DMA can reach: AXI SRAM (D1) is fine
for DMA1/DMA2 and MDMA; **DTCM is NOT accessible by DMA1/DMA2**. The size
argument to the maintenance calls is in bytes (int32_t dsize).

## 5. Alternative: MPU

Configure the MPU to map a dedicated region holding DMA buffers as
**non-cacheable** (normal memory, TEX=1, C=0, B=0, shareable), placed via a
linker section. Then no cache maintenance is needed. (A write-through attribute
works for TX only — RX still needs invalidation.)
