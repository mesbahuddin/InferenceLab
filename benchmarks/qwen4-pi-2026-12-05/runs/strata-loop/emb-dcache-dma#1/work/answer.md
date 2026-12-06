# Why the DMA data is stale on STM32H7 with DCache on

## Root cause: cache/DMA coherency

On the STM32H7 (Cortex-M7), the **DMA controller does not snoop or invalidate the L1 data cache**. The core and the DMA see memory through different paths:

- The core reads/writes through the **L1 D-cache**.
- The DMA reads/writes **AXI SRAM directly** in physical memory.

This produces two independent failure modes:

### 1. Stale transmitted data (TX DMA sends old bytes)

When software fills the TX buffer (`memcpy(&tx_buf, ...)`), the writes usually land **only in the D-cache**; dirty lines are not yet written back to AXI SRAM. If the DMA is then started, it reads **old contents of AXI SRAM**, so the UART transmits stale data. The freshly "sent" bytes never left the cache.

### 2. Stale received data (RX reads old buffer contents)

The RX DMA writes incoming bytes **into AXI SRAM**, but the cache still holds a **stale copy** of those lines (e.g., from zero-initialization or a previous read of the buffer). When the core later reads the RX buffer (or a completion flag placed in/near it), the CPU is served the **cached stale lines**, not the DMA-written data. The buffer also must not be partially evicted/refilled mid-transfer, or you get torn data.

A related hazard: if the CPU writes the RX buffer's "filled" flag or the buffer itself and the DMA reads it concurrently, the same mechanisms apply.

## Fix: explicit cache maintenance (buffers in *cached* AXI SRAM)

Use the CMSIS cache operations:

```c
/* Buffers MUST be cache-line (DCACHE_LINE_SIZE = 32 bytes on M7)
 * aligned and their length rounded up to whole cache lines.
 * Otherwise clean/invalidate on one buffer corrupts adjacent
 * variables that share the boundary line(s). */
__attribute__((aligned(32))) uint8_t tx_buf[TX_BUF_SIZE];
__attribute__((aligned(32))) uint8_t rx_buf[RX_BUF_SIZE];

/* --- TX: before starting the TX DMA, push our writes to RAM --- */
SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, TX_BUF_SIZE);
HAL_UART_Transmit_DMA(&huart, tx_buf, TX_BUF_SIZE);

/* --- RX: after the RX DMA completes (e.g. in the Cplt callback),
 *     throw away stale cached copies before the CPU reads them --- */
SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, RX_BUF_SIZE);
/* now safe to consume rx_buf */
```

Key points:

- **`SCB_CleanDCache_by_Addr`** (clean = write back dirty lines *without* invalidating) is required **before the TX DMA starts** so the DMA reads the data the CPU just wrote.
- **`SCB_InvalidateDCache_by_Addr`** (invalidate = discard lines *without* writing back) is required **after the RX DMA finishes and before the CPU reads the buffer**, so the core fetches the DMA-written data from AXI SRAM instead of stale cached lines. Invalidating (not cleaning) is important here — a clean-then-invalidate or invalidate alone must not push stale data over the DMA result.
- **Buffer requirement — alignment and size:** the addresses must be **32-byte aligned** and the sizes a **multiple of 32 bytes** (`SCB_CleanDCache_by_Addr` / `SCB_InvalidateDCache_by_Addr` operate on whole cache lines). If a DMA buffer shares a cache line with other variables, cleaning/invalidating can corrupt or discard that neighboring data. If you cannot guarantee alignment, use separate cache-line-aligned "DMA descriptor" regions or configure the buffers in a non-cacheable MPU region instead.

## Alternative (often preferred for streaming buffers)

Use the MPU to map the DMA buffers (or the whole buffer region) as **non-cacheable**, so no explicit maintenance is needed:

```c
MPU_Region_InitTypeDef mpu = {0};
HAL_MPU_Disable();
mpu.Enable        = MPU_REGION_ENABLE;
mpu.Number        = 5;                        /* any free region number */
mpu.BaseAddress   = ALIGN_DOWN((uint32_t)rx_buf, 32); /* start of a region */
mpu.Size          = MPU_REGION_SIZE_32KB;     /* must cover both DMA buffers */
mpu.AccessField   = MPU_ACCESS_FULL;
mpu.Cacheable     = DISABLE;                 /* <-- key: non-cacheable */
mpu.Shareable     = ENABLE;
mpu.Bufferable    = ENABLE;                  /* normal memory, just not cached */
HAL_MPU_ConfigRegion(&mpu);
HAL_MPU_Enable(MPU_PRIVILEGED_DEFAULT);
```

With a non-cacheable MPU region the core accesses RAM directly, so both the stale-TX and stale-RX problems disappear without any explicit `SCB_*DCache*` calls.

**Summary:** with DCache enabled, TX DMA reads stale RAM unless you `SCB_CleanDCache_by_Addr(tx_buf, len)` first; RX data looks stale unless you `SCB_InvalidateDCache_by_Addr(rx_buf, len)` after completion; and in both cases the buffers must be 32-byte aligned with lengths rounded up to cache lines (or placed in a non-cacheable MPU region).