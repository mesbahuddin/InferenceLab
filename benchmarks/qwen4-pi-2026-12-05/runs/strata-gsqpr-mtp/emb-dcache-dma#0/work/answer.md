# Why stale data appears (STM32H7 + D-cache + DMA)

The Cortex-M7 core has an L1 data cache (D-cache), but the DMA controller is **not** behind that cache. The DMA reads/writes AXI SRAM through the interconnect/bus matrix directly, completely bypassing the CPU's L1 cache. There is **no hardware cache coherency** between the M7's D-cache and DMA on the STM32H7.

This produces two symmetric failure modes:

- **TX (transmit):** the CPU writes the bytes to send into `tx_buf`, but those writes often stay only in the **cache** (write-back D-cache) and are not yet pushed to AXI SRAM. When the TX DMA starts, it reads the **old contents of SRAM**, so the UART sends stale data.
- **RX (receive):** the RX DMA writes the incoming bytes into `rx_buf` in SRAM, but the CPU may still have the **old cache line** for that address cached. When the CPU reads `rx_buf`, it hits the stale cache line instead of fetching the fresh data DMA just wrote, so received data appears stale.

The fix is manual cache maintenance around the DMA transfers: **clean** the cache so the CPU's dirty TX lines are written back to SRAM before the TX DMA reads them, and **invalidate** the cache so the CPU drops stale RX lines and re-reads from SRAM after the RX DMA has written them.

## Exact CMSIS calls

The D-cache line on the Cortex-M7 is **32 bytes**, and the CMSIS SCB routines operate on whole cache lines, so addresses and sizes must be 32-byte aligned / rounded.

### Before starting the TX DMA (write-back the dirty TX buffer)

```c
// Ensure CPU's dirty cache lines for the TX buffer are written back to AXI SRAM,
// so the DMA reads the newest data.
SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, tx_len);
// then start/configure the TX DMA
```

### After the RX DMA completes (discard stale RX cache lines)

```c
// Called from the RX transfer-complete handler (or after polling the DMA done bit).
// Drop the stale cache lines so the CPU re-reads the freshly DMA-written data from SRAM.
SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, rx_len);
// now read rx_buf safely
```

Note on the RX order: invalidate **after** the DMA finishes and **before** the CPU reads the buffer. Invalidating while the DMA is still writing can lose data and races with the transfer; do it only once the transfer-complete flag/interrupt confirms the DMA is done.

## Buffer requirement: 32-byte alignment and size

Because the CMSIS cache-maintenance functions work on **entire 32-byte cache lines**, the buffer's start address must be 32-byte aligned and its length must be a multiple of 32. If it isn't:

- **Clean** would also flush neighbouring bytes that share the edge cache line (generally harmless but wasteful), and
- **Invalidate** can **discard dirty cache data of an adjacent variable that shares the line**, corrupting unrelated data.

So declare the DMA buffers aligned and sized to the cache line:

```c
// 32-byte aligned buffers; size rounded up to a multiple of 32 bytes.
__attribute__((aligned(32))) uint8_t tx_buf[TX_BUF_LEN_ROUNDED];
__attribute__((aligned(32))) uint8_t rx_buf[RX_BUF_LEN_ROUNDED];

// e.g. round the length up:
#define ROUND_UP_32(x) (((x) + 31u) & ~31u)
```

(Use `_Alignas(32)` for C11 if the compiler attribute isn't available.)

## Cleaner alternative: make the DMA buffers non-cacheable with the MPU

Instead of hand-maintaining the cache around every transfer, you can configure an **MPU region** covering the DMA buffers as **non-cacheable** (e.g. `ARM_MPU_REGION_ATTR_NON_CACHEABLE`, or a Device/Strongly-ordered mapping). Then both TX and RX data always live in SRAM and the cache is never a source of staleness, so no `SCB_Clean/InvalidateDCache_by_Addr` calls are needed. This is the more robust approach for fixed DMA buffers, but the explicit CMSIS calls above are the direct fix for cacheable buffers.