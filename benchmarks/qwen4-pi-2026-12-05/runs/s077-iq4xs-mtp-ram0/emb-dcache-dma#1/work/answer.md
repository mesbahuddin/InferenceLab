# STM32H7 DMA + DCache staleness (Cortex-M7)

## Why data goes stale

The Cortex-M7 has a **Harvard-style memory system**: separate instruction and data
caches, both backed by the same physical AXI SRAM. The CPU's data cache sits *between*
the core and AXI SRAM, so after the CPU writes a TX buffer or reads an RX buffer, the
most recent data may live only in the **cache (dirty lines)**, while AXI SRAM still
holds the old contents.

DMA, however, is a bus master that reads/writes **AXI SRAM directly**, bypassing the
CPU cache entirely:

- **TX stale:** CPU fills the TX buffer in cache; dirty lines are not yet written back.
  DMA reads AXI SRAM and transmits the *old* buffer contents.
- **RX stale:** CPU reads the RX buffer after DMA filled it, but the cache still serves
  its *old* lines from a previous read (or a speculative prefetch), so the CPU never
  sees the freshly DMA-written data.

Note that the M7's cache is **not** hardware-coherent with DMA (unlike e.g. HSE's BQA
for some peripherals), so explicit software cache maintenance is mandatory.

## Required buffer property

The buffers must be **cache-line aligned and sized to a whole number of 32-byte cache
lines** (M7 D-cache line = 32 bytes; also 32-byte align the DMA start addresses and
lengths). This is required because:

- `SCB_CleanInvalidateDCache_by_Addr` operates on whole lines. If the buffer starts
  mid-line, invalidating cleans/discards the *neighbouring* dirty data of other
  variables that share the first line, and cleaning the tail can discard or keep
  partial state of adjacent variables.
- The clean/invalidate must not touch cache lines belonging to other data, otherwise
  unrelated dirty data can be silently lost (invalidated) or stale data resurrected.

Practically: place buffers in a dedicated section (e.g. `.dma_buffer` in AXI SRAM),
align them with `__attribute__((aligned(32)))`, and round lengths up to 32-byte
multiples for maintenance.

## CMSIS calls

Before starting the **TX** DMA (clean so AXI SRAM holds the fresh CPU-written data):

```c
/* tx_buf / rx_buf: __attribute__((aligned(32))), length rounded up to 32 bytes */
SCB_CleanInvalidateDCache_by_Addr((uint32_t *)tx_buf, TX_LEN_ALIGNED);
/* or, semantically cleaner for TX-only: */
SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, TX_LEN_ALIGNED);

HAL_UART_Transmit_DMA(&huart1, tx_buf, TX_LEN);
```

After the **RX** DMA completes (wait for the transfer-complete flag/ISR first, then
invalidate so subsequent CPU reads fetch the DMA-written data from AXI SRAM):

```c
/* called from the UART RX-complete (Half/Complete) callback or after polling the flag */
SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, RX_LEN_ALIGNED);

process(rx_buf, RX_LEN);   /* now reads fresh data from AXI SRAM */
```

Complete pattern (typical circular-RX / one-shot-TX usage):

```c
/* ---- startup ---- */
SCB_EnableDCache();   /* after this point, all DMA buffers need maintenance */

/* ---- TX ---- */
memcpy(tx_buf, payload, len);
SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, ALIGN32(len));  /* push CPU data to SRAM */
HAL_UART_Transmit_DMA(&huart, tx_buf, len);

/* ---- RX (in DMA complete ISR / callback) ---- */
SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, ALIGN32(len)); /* drop stale cache lines */
consume(rx_buf, len);
```

## Summary table

| Direction | When | Call | Purpose |
|-----------|------|------|---------|
| TX | CPU writes buffer, **before** DMA start | `SCB_CleanDCache_by_Addr` (or `SCB_CleanInvalidateDCache_by_Addr`) | Write back dirty lines so DMA reads fresh data from AXI SRAM |
| RX | DMA complete, **before** CPU reads buffer | `SCB_InvalidateDCache_by_Addr` | Discard stale cached lines so CPU reads DMA-written data from AXI SRAM |

Buffer requirement: 32-byte (cache-line) aligned start address, length multiple of 32
bytes, and buffers must not share cache lines with other CPU-modified data.