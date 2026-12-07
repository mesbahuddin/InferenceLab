# Why stale data appears on STM32H7 (DCache enabled)

## The problem

On the STM32H7, the Cortex-M7 core sits on the L1 side of the bus matrix with its own
**data cache (DCache)** for AXI SRAM, while the DMA controllers (DMA1/DMA2, and BDMA)
are bus masters that read/write **AXI SRAM directly through the AHB→AXI bridge**. The
DMA has **no visibility into or coherency with the CPU's L1 data cache** — it is not a
cache-coherent master.

So two failure modes occur:

1. **TX sends old data (DMA reads stale memory).**
   The CPU writes the transmit buffer, but the dirty cache lines are still held in the
   L1 DCache and have not been written back to AXI SRAM. When the TX DMA starts, it
   reads the *old* contents of AXI SRAM, transmitting stale bytes.

2. **RX data is stale (CPU reads stale cache).**
   The RX DMA fills the receive buffer in AXI SRAM, but the CPU may still hold stale
   (clean) copies of those lines in the DCache from a previous access — e.g. the last
   buffer contents, or zero-filled lines. When the CPU reads the "received" buffer, it
   gets hits from the DCache instead of the freshly DMA'd data in AXI SRAM.

Note the direction of maintenance matters:

- TX: **clean** (write back dirty lines, keep them valid) before starting DMA, so memory
  matches what the CPU wrote.
- RX: **invalidate** (discard cache lines without writing back) after DMA completes, so
  the next CPU read fetches the DMA-written data from AXI SRAM. Invalidating after a
  *clean* is safe; cleaning after an *invalidate* would corrupt the DMA data.

## Buffer requirements

The cache maintenance operates on **cache lines (typically 32 bytes on the M7)**, so the
buffers must be:

- **Cache-line aligned** (start on a 32-byte boundary), and
- **Lengths rounded up to whole cache lines** for the maintenance calls (round start
  *down* and end *up* to line boundaries).

If a buffer is not aligned, cleaning/invalidating it also touches the neighboring
partial lines in the same cache line that may belong to other variables. Invalidating
those neighboring lines can discard dirty data of unrelated variables, and a DMA buffer
sharing a line with other data can be corrupted by cleaning operations on the other
data. The clean way is alignment/padding; alternatively, MPU regions can be configured
as non-cacheable for DMA buffers, at the cost of performance.

The maintenance calls also need the Data Cache enabled and, on the H7, DCache is
controlled via the MPU/CPU; the CMSIS `SCB_Clean*` / `SCB_Invalidate*` helpers handle
the ARMv7-M cache operations.

## Exact CMSIS calls

```c
/* Buffers must be cache-line aligned (32-byte) with lengths
 * rounded to cache-line granularity for these calls. */

/* --- Before starting the TX DMA: write back (clean) any dirty
 *    lines so AXI SRAM contains the latest data the CPU wrote. --- */
SCB_CleanDCache_by_Addr((uint32_t *)tx_buffer,
                        tx_buffer_size);   /* size rounded up to 32-byte multiple */

/* start TX DMA ... */
HAL_UART_Transmit_DMA(&huart, tx_buffer, tx_buffer_size);

/* --- After the RX DMA has completed (e.g. in the completion
 *    callback/TC/HT handling): discard stale cache lines so the
 *    CPU re-reads the DMA-written data from AXI SRAM. --- */
SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buffer,
                             rx_buffer_size);  /* size rounded up to 32-byte multiple */

/* now safe to read rx_buffer */
```

Key points:

- `SCB_CleanDCache_by_Addr(addr, size)` — TX, before the DMA starts (clean, don't
  invalidate, so the CPU's copies aren't lost unnecessarily; if a subsequent RX-style
  read of the same buffer were needed you'd invalidate after, but for TX-only a clean
  suffices).
- `SCB_InvalidateDCache_by_Addr(addr, size)` — RX, after the transfer is fully complete
  (wait for the DMA complete flag, otherwise you may discard lines while the DMA is
  still writing or read before the invalidate happens).
- Sizes must be whole numbers of cache lines; addresses should be cache-line aligned.
  On the M7 a cache line is 32 bytes, so round the buffer addresses to 32-byte
  boundaries and sizes up to multiples of 32.

A common safe pattern is to place TX and RX DMA buffers in a dedicated
cache-line-aligned section (e.g. via a linker attribute `__attribute__((aligned(32)))`
plus padding to a multiple of 32 bytes) or mark their address range non-cacheable
through the MPU if alignment is impractical.