# DMA + Cortex-M7 data cache coherency on STM32H7

## Why the data is stale

On the STM32H7 the Cortex-M7 core has a 16 KB **data cache (DCache)**, and by the standard
MPU configuration AXI SRAM (D1, `0x24000000`) is **cacheable** for the core.

The DMA controller (BDMA/MDMA) is an **AXI bus master that is not coherent with the M7's
L1 DCache**. It reads and writes RAM directly, over the interconnect, without snooping or
invalidating the core's cache lines. So the CPU and the DMA can each see a different copy of
the buffer:

- **Transmit (stale data goes out):** the CPU writes the TX buffer, but the writes sit in
  *dirty cache lines* and may not have been evicted to AXI SRAM yet. When the DMA is started
  it reads whatever old bytes are actually in RAM, so the UART transmits **old data**.
- **Receive (stale data read by CPU):** the DMA fills the RX buffer in AXI SRAM, but the CPU
  still has *pre-DMA cache lines* for that buffer (e.g. from a previous transfer or from a
  speculative read). Reads hit the stale cached copies instead of RAM, so the application
  sees **old data** even though the DMA has finished.

This is a classic cache/DMA coherency problem: the fix is explicit cache maintenance around
the DMA transfers, or making the DMA buffers non-cacheable.

## The CMSIS cache maintenance calls

CMSIS provides `SCB_CleanDCache_by_Addr()`, `SCB_InvalidateDCache_by_Addr()` and
`SCB_CleanInvalidateDCache_by_Addr()` (Cortex-M7). The maintenance operates on whole **32-byte
cache lines**: CMSIS rounds the start address *down* and the end address *up* to line
boundaries, so anything sharing a line with the buffer is also affected.

**Before starting the TX DMA** — write back (clean) the dirty lines so RAM contains the
latest data:

```c
SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, TX_BUF_SIZE);
```

(`SCB_CleanInvalidateDCache_by_Addr()` also works here; plain *clean* is the canonical
operation since the CPU doesn't need new data afterwards.)

**After the RX DMA completes** (transfer done, `NDTR == 0`, before the CPU reads the buffer)
— discard the stale lines so subsequent reads fetch the DMA-written data from RAM:

```c
SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, RX_BUF_SIZE);
```

**Requirement on the buffers:** they must be **32-byte (cache-line) aligned and their size
must be a multiple of 32 bytes**, and they must not share a cache line with any other
variable. If a buffer is not line-aligned, the maintenance routine will also clean/invalidate
the neighbouring line — an *invalidate* on a shared line would silently discard dirty writes
to other variables (data loss). Typical declaration:

```c
#define CACHE_LINE 32

__attribute__((aligned(CACHE_LINE))) uint8_t tx_buf[128];   /* size multiple of 32 */
__attribute__((aligned(CACHE_LINE))) uint8_t rx_buf[128];
```

## Putting it together

```c
/* Filler -> clean cache -> start TX DMA */
fill_tx_buffer(data, len);                       /* CPU writes into tx_buf   */
SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, TX_BUF_SIZE);
hdma_uart_tx_start(tx_buf, len);                 /* DMA now sees fresh data  */

/* RX DMA done -> invalidate cache -> CPU reads */
void uart_rx_complete_cb(void)
{
    while (!(DMA1_ISR_RX & RX_TC_FLAG));         /* wait for transfer complete */
    SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, RX_BUF_SIZE);
    process_rx_data(rx_buf, len);                /* reads fresh data from RAM  */
}
```

Notes:

- The CMSIS functions internally issue `DSB`/barriers, so ordering is guaranteed.
- Same pattern applies to any DMA master on the H7 (MDMA, BDMA, Ethernet, USB, SDMMC)
  sharing cacheable SRAM with the core.
- An **alternative** is to make the DMA buffers non-cacheable with the MPU (a dedicated
  region with ` MPUAttr` non-cacheable for both instruction and data), which removes the
  maintenance calls entirely at a small performance cost — this is what the STM32CubeH7 HAL
  does for peripherals like Ethernet.
- Disabling the DCache (`SCB_DisableDCache()`) also fixes it but sacrifices all caching
  performance and is not recommended.

## Summary

| Direction | Problem | Fix (CMSIS) |
|-----------|---------|-------------|
| TX | Dirty CPU writes not yet in RAM; DMA sends old bytes | `SCB_CleanDCache_by_Addr()` after filling the buffer, before enabling the DMA |
| RX | CPU has stale cached lines; DMA's RAM writes invisible | `SCB_InvalidateDCache_by_Addr()` after DMA completion, before the CPU reads the buffer |
| Both | Maintenance works per 32-byte cache line | Buffers must be 32-byte aligned, size a multiple of 32, and not share lines with other data |