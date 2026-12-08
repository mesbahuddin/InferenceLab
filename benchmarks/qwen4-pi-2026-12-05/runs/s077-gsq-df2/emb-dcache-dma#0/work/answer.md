# STM32H7: DMA + DCache coherency in AXI SRAM

## Why stale data appears

The Cortex-M7 has a **separate data cache (D-Cache)** that sits between the core and the bus fabric (AXI/AHB). The DMA controller, however, is a **bus master**: it reads/writes AXI SRAM **directly in physical memory**, completely bypassing the core's D-Cache. There is no hardware coherency between the M7's D-Cache and the DMA (unlike, say, a coherent interconnect), so the cache and memory can disagree:

### TX (memory → peripheral): DMA transmits *old* data

- The CPU writes the transmit buffer. Those writes go into the **D-Cache** (write-back cache by default), and the cache lines are **dirty** — the updated bytes have not been flushed to AXI SRAM yet.
- The DMA then reads the buffer straight from AXI SRAM and gets the **stale** contents from before the CPU's writes (or whatever was last evicted to RAM).
- Fix: before starting the TX DMA, **clean (write-back + invalidate)** the cache range covering the buffer so RAM holds the current data.

### RX (peripheral → memory): CPU reads *stale* received data

- The DMA writes incoming bytes directly into AXI SRAM.
- The CPU's D-Cache may already hold **clean-but-outdated copies** of that same buffer (e.g. from a previous receive round). When the CPU reads the buffer, it hits those stale cache lines and never sees the DMA's new data in RAM.
- Fix: after the RX DMA completes, **invalidate** the cache range covering the buffer so the next CPU read fetches fresh data from RAM. (Clean *before* invalidating is also safe and avoids writing back garbage over DMA-written data; in practice invalidate is the required operation, but `SCB_CleanInvalidateDCache_by_Addr` is commonly used for both directions.)

## Buffer requirements

For any of this to be correct, the DMA buffers must satisfy:

1. **Cache-line alignment**: clean/invalidate operate on whole 32-byte cache lines. If the buffer start is not 32-byte aligned, or the length is not rounded up to a multiple of 32 bytes, maintenance on the covering lines will also hit **adjacent data** — which can corrupt neighbouring variables (cleaning evicts them, invalidating discards their dirty data).
   - Declare buffers **32-byte aligned** (e.g. `__attribute__((aligned(32)))`), and either make their size a multiple of 32 bytes or round the maintenance length **up** to a multiple of 32 bytes and ensure nothing else important shares those edge lines.
2. **Place buffers in a region covered by the cache** (AXI SRAM at 0x24000000 is cached when the cache is on). Putting DMA buffers in a non-cacheable region (via an MPU region) avoids the problem entirely — the alternative fix.
3. Buffers used concurrently by CPU and DMA should be handled with the clean/invalidate sequence around each transfer (or double-buffering), so the CPU never holds dirty lines for a buffer the DMA is writing.

## CMSIS calls

Use the CMSIS core functions (they take a pointer and a **byte count**, and handle alignment/rounding internally):

```c
// Buffers: 32-byte aligned, size rounded up to 32-byte multiples
__attribute__((aligned(32))) uint8_t tx_buf[TX_BUF_SIZE]; // TX_BUF_SIZE % 32 == 0
__attribute__((aligned(32))) uint8_t rx_buf[RX_BUF_SIZE]; // RX_BUF_SIZE % 32 == 0

// --- Before starting the TX DMA (flush CPU writes to RAM) ---
SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, TX_BUF_SIZE);
// (equivalently: SCB_CleanInvalidateDCache_by_Addr(...) — safer if lines might
//  hold stale data too)
start_tx_dma(tx_buf, TX_BUF_SIZE);

// --- After the RX DMA completes (discard stale cached copies) ---
SCB_CleanInvalidateDCache_by_Addr((uint32_t *)rx_buf, RX_BUF_SIZE);
// or, minimally: SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, RX_BUF_SIZE);
process_received_data(rx_buf, nbytes);
```

Notes:

- `SCB_CleanDCache_by_Addr` / `SCB_InvalidateDCache_by_Addr` / `SCB_CleanInvalidateDCache_by_Addr` operate on cache **lines**; each call internally aligns the start down and the end up to 32-byte boundaries, which is exactly why the buffer-alignment requirements above matter.
- For partial transfers you must pass a byte length; round it up to 32 bytes yourself if the buffer isn't padded:
  ```c
  SCB_CleanDCache_by_Addr((uint32_t *)tx_buf,
                          (nbytes + 31) & ~31u);
  ```
- These are Cortex-M7 core cache operations; ensure the D-Cache is actually enabled (`SCB_EnableDCache()`) — if it's off the maintenance calls are harmless no-ops but nothing is stale either.
- Alternative/complementary approach: define an MPU region marked non-cacheable (shareable/device) covering the DMA buffers so no maintenance is needed at all.