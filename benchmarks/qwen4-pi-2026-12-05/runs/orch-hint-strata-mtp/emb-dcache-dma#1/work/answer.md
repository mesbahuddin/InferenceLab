# STM32H7 + UART DMA: stale TX / stale RX data (D-cache coherence)

## Root cause

The Cortex-M7 data cache and the DMA controllers are **not cache-coherent**. The CPU reads/writes through its L1 D-cache (backed by AXI SRAM at `0x2400xxxx`, which is mapped **cacheable** by the default MPU config), while the DMA master reads/writes **physical RAM directly, bypassing the cache entirely**.

- **TX sends old data:** The CPU fills the TX buffer in the D-cache. Dirty cache lines have not yet been written back (cleaned) to AXI SRAM, so RAM still holds the *previous* buffer contents. The DMA reads RAM and transmits stale bytes.
- **RX yields stale data:** The DMA writes received bytes straight into AXI SRAM, but the CPU then reads the buffer and its D-cache still holds *old* lines for that address range (from a previous transfer or speculative prefetch), so the CPU services the read from cache and never sees the DMA-written data.

Both symptoms are the same bug seen from the two directions: the CPU and the DMA have two divergent copies of the same memory.

## Cache maintenance with CMSIS

Relevant CMSIS-Core (v5, Cortex-M7) functions — declared in `core_cm7.h` (which pulls in the L1 cache helpers from `cachel1_armv7.h`), operating per-address on the L1 D-cache (32-byte lines):

```c
void SCB_CleanDCache_by_Addr (uint32_t *addr, int32_t dsize);
void SCB_InvalidateDCache_by_Addr (uint32_t *addr, int32_t dsize);
void SCB_CleanInvalidateDCache_by_Addr (uint32_t *addr, int32_t dsize);
```

### TX path — **clean before starting** the DMA

Clean (write back, keep valid) so RAM matches the CPU's view, then hand the buffer to DMA:

```c
/* Buffers: 32-byte aligned, size a multiple of 32, in a cacheable region */
static uint32_t txbuf[64] __attribute__((aligned(32)));   /* 256 bytes */
static uint32_t rxbuf[64] __attribute__((aligned(32)));

void start_tx(const uint8_t *data, uint32_t len)
{
    memcpy(txbuf, data, len);

    /* Push dirty lines of txbuf back to AXI SRAM before DMA reads RAM.
     * Cleaning only `len` bytes is fine as long as the range is rounded up
     * to whole 32-byte cache lines (here the whole buffer is aligned, so
     * cleaning it entirely is safe and simplest). */
    SCB_CleanDCache_by_Addr((uint32_t *)txbuf, (int32_t)sizeof(txbuf));

    HAL_UART_Transmit_DMA(&huart1, (const uint8_t *)txbuf, len);
}
```

### RX path — **clean+invalidate before starting, invalidate after completion**

Two maintenance operations are required:

1. **Before starting the RX DMA**, remove the buffer's dirty lines from the cache with `SCB_CleanInvalidateDCache_by_Addr` (clean writes back, then invalidate drops the line). If you only *invalidate* before the transfer, any *dirty* line covering the RX buffer stays in cache and can be **evicted (written back) during or after the DMA transfer**, overwriting the DMA-received data in RAM. A clean+invalidate guarantees nothing dirty about that range survives, so no later write-back can clobber the incoming bytes.
2. **After the DMA completes** (e.g. in the completion callback), **invalidate again**: while the DMA was writing, the CPU may have speculatively refetched lines covering the buffer (stale data from RAM), and those lines must be dropped so subsequent reads see the DMA-written data.

```c
/* Drop any dirty lines so a later eviction can't overwrite DMA data */
SCB_CleanInvalidateDCache_by_Addr((uint32_t *)rxbuf, (int32_t)sizeof(rxbuf));
HAL_UART_Receive_DMA(&huart1, (uint8_t *)rxbuf, sizeof(rxbuf));

void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart)
{
    if (huart->Instance == USART1) {
        /* Drop stale cached lines; next reads come from RAM (DMA-written) */
        SCB_InvalidateDCache_by_Addr((uint32_t *)rxbuf, (int32_t)sizeof(rxbuf));
        process_rx((uint8_t *)rxbuf);
    }
}
```

With circular DMA + half/complete callbacks, invalidate the just-filled half after each half/complete event.

## Buffer requirements

- **32-byte alignment and size rounded to a multiple of 32 bytes** (Cortex-M7 L1 line size). `dsize` and `addr` are treated in whole cache lines; use `__attribute__((aligned(32)))` and pad sizes up.
- **Buffers must not share a cache line with unrelated variables.** A *clean* of a shared line is harmless, but an *invalidate* (RX path) can **discard dirty data belonging to a neighbour variable** in the same line, silently corrupting it. Give each DMA buffer its own aligned region (or a dedicated linker section).
- **Placement:** anywhere the MPU maps cacheable is fine *if* you do the maintenance above (AXI SRAM `0x24000000` region 0 is cacheable by default). If you skip maintenance, the buffer must be in a **non-cacheable** region.

## RX-specific pitfalls

- **Timing:** the post-transfer invalidate must happen **after** DMA completion is guaranteed (TC/HT interrupt/callback), never concurrently — if the CPU speculatively refetches a line covering the buffer while the DMA is still writing it, a later write to that line plus its eventual eviction would corrupt the DMA's data in RAM.
- **Pre-transfer maintenance:** clean+invalidate the RX buffer *before* starting the DMA. Without the clean, dirty lines covering the buffer survive in cache and can be written back during or after the transfer, overwriting the DMA-received bytes in RAM.
- Use **invalidate, not clean**, on RX: cleaning would write the CPU's *old* dirty buffer contents back over the freshly DMA-received data.
- **Speculative/prefetch reads** by the CPU can repopulate cache lines over the RX buffer at any time; that's fine as long as the invalidate happens after the DMA finished (it discards whatever is cached). But reading the buffer before the invalidate shows stale data.
- Half-transfer vs. full-transfer ordering with circular buffers: maintain each half only when its DMA ownership ends.

## Alternative: MPU non-cacheable DMA region

Simpler and bug-proof: carve out a DMA buffer pool and map it as **Normal memory, non-cacheable** via the MPU: shareable is irrelevant here, and *Device* memory is not what you want for a DMA buffer — use Normal, non-cacheable, which in ARMv7-M attribute encoding means **`TEX=0b001, C=0, B=0`** (in HAL terms: `MPU_TEX_LEVEL1` with `MPU_ACCESS_NOT_CACHEABLE` and `MPU_ACCESS_NOT_BUFFERABLE`, e.g. `HAL_MPU_ConfigRegion()` with `HAL_MPU_REGION_SIZE_32KB`). Use a **dedicated MPU region number** for this pool (not necessarily region 0; higher region numbers take priority when regions overlap). The region **base address must be aligned to the region size** (power of two, at least 32 bytes), and place the buffers in a dedicated linker section covering exactly that range. No cache maintenance calls are needed in either direction; the cost is slightly slower CPU access to those buffers. This is the common approach for DMA-heavy designs; otherwise keep buffers cacheable and clean-on-TX / invalidate-on-RX as above.
