<thinking>
The user wants explanation of cache coherency on Cortex-M7 with DCache, AXI SRAM is cacheable by default (D3 domain, cacheable via MPU default map for SRAM region 0x24000000 AXI SRAM is cacheable). DMA is bus master, doesn't snoop cache.

TX: CPU writes buffer to DCache, dirty lines not flushed → DMA reads stale memory from RAM. Need SCB_CleanDCache_by_Addr (clean/invalidate write-back).

RX: DMA writes RAM, stale clean lines in cache → CPU reads stale data. Need SCB_INVALIDDCache_by_Addr (invalidate) after DMA complete / before reading. Note invalidate discards dirty lines — for RX buffer fine if not written by CPU.

Requirements: buffers must be 32-byte aligned and size rounded up to multiple of 32 (cache line size on M7 = 32 bytes), otherwise adjacent data in the same line is corrupted (clean by addr rounds down start and up end; invalidate of a partial line can evict dirty neighbors' data → data loss). Best: place buffers in dedicated, aligned, non-cacheable MPU region, or use non-cacheable region; also buffers shouldn't share cache lines with other variables.

Also note: SCB_CleanDCache_by_Addr on M7 with the "clean & invalidate" issue; also for RX you may want SCB_CleanDCache_by_Addr then invalidate to avoid discarding dirty data — actually standard practice: invalidate after DMA, but ensure the CPU hasn't got dirty lines for that buffer; safer to clean then invalidate.

Also mention HAL calls: HAL_UART_Transmit_DMA etc. Actually in newer HAL, there's no automatic cache handling for H7 (some HAL functions do cache maintenance if using DMA with __HAL... ). Mention DMA1/DMA2 in D3 domain vs BDMA; also memory barriers (__DSB, __ISB) / volatile.

Also mention: for double-buffered / circular mode, do maintenance per half/portion.

Give code example.

Let me write concise but complete answer with code.

Cache line = 32 bytes on Cortex-M7. SCB_CleanDCache_by_Addr aligns: it uses "clean by address" which starts from the line containing the address... Actually CMSIS implementation for M7 does align down the start and round up the end (for v7M clean/invalidate it processes by address with alignment handling — CMSIS SCB_CleanDCache_by_Addr cleans whole lines covering the range, meaning neighboring data within the boundary lines is also cleaned, that's harmless for clean, harmful for invalidate).

Note that CMSIS invalidate does the same range but discards dirty data in boundary lines → corruption of adjacent variables. Hence alignment requirement.

Also mention MPU default memory map: AXI SRAM 0x24000000 is normal, cacheable, write-back. DCache on H7 has 16KB, and D-Cache snooping? No hardware coherency between DMA and DCache on M7 (unlike some other vendors).

Write answer with sections: Why, What to call, Code, Alignment rules, alternatives, gotchas (circular DMA, half-transfer, DSB, volatile, buffers must not be in TCM? TCM is not cached so DMA can't reach it anyway — actually DMA can't access ITCM/DTCM, so must use AXI SRAM; fine).

Also mention that for RX you should invalidate before reading, and that you should clean first if the RX buffer might contain dirty lines (e.g., reused buffer) — cleaning then invalidating ensures no data loss.

Code:

```c
#define CACHE_LINE 32
#define ALIGN_UP(x,a) (((x)+(a)-1) & ~((a)-1))
#define ALIGN_DN(x,a) ((x) & ~((a)-1))

/* TX */
SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, tx_len);
__DSB();  /* ensure clean completes before DMA starts */
HAL_UART_Transmit_DMA(&huart1, tx_buf, tx_len);
```
Actually CMSIS clean function includes DSB? SCB_CleanDCache_by_Addr ends with... in CMSIS for CM7, functions do DSB/ISB at end? Let's say __DSB() explicit is safe. Note also need HAL to disable? Fine.

RX:
```c
HAL_UART_Receive_DMA(&huart1, rx_buf, rx_len);
...
/* in HalfCplt/Cplt callback, before touching data */
SCB_INVALIDDCache_by_Addr((uint32_t *)rx_buf, rx_len);
__DSB();
process(rx_buf);
```
Also for completion: SCB_CleanDCache_by_Addr then invalidate to be safe.

Mention that if DMA writes while CPU still processing previous half, do maintenance per half-buffer with correct sizes/alignment.

Alignment: make buffers 32-byte aligned via __ALIGNED(32) or attribute, and round up length. Or use linker section.

Alternative best practice: MPU region covering buffers as non-cacheable (Device/Normal non-cacheable) — then no maintenance needed but CPU access slower; or place buffers in DTCM and... but DMA can't reach DTCM, so must use AXI SRAM.

Also mention HAL: HAL_UART_Transmit_DMA doesn't do cache ops on H7; some newer STM32H7 HAL versions added cache handling only for some peripherals? I believe STM32H7 HAL does not do cache maintenance for UART DMA. Mention STM32CubeIDE templates and __HAL_ ... Actually there's `HAL_Init` no. Keep it as "no automatic maintenance".

Write it.
</thinking>

## Why it happens

On STM32H7 the Cortex‑M7 D‑Cache is the only copy of recently written data that the CPU keeps; the DMA controller is a separate bus master that talks straight to AXI SRAM and **does not snoop or invalidate the CPU cache**. In the default memory map, AXI SRAM (`0x24000000`, D3 domain) is *Normal, cacheable, write‑back*, so:

- **TX (CPU → UART):** you `memcpy()` into the TX buffer; those writes land in dirty cache lines and may not have been written back to AXI SRAM yet. The DMA reads RAM and ships an *older* version of the buffer (or a mix of new and old lines as the writeback races the DMA).
- **RX (UART → CPU):** the DMA fills AXI SRAM, but the CPU may still hold stale *clean* copies of those lines from a previous transfer, so reads hit the cache and return old bytes. Classic symptom is "the last N bytes are always garbage" or "the first bytes of frame 2 look like frame 1".

The Cortex‑M7 D‑Cache has **32‑byte lines**, and CMSIS maintenance functions operate on whole cache lines, which drives the alignment rule below.

## The calls

TX — write‑back (clean) the lines so RAM matches memory-visible data, then start the DMA:

```c
SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, tx_len);   /* clean = write back dirty lines */
__DSB();                                                /* make sure the writeback is done */
HAL_UART_Transmit_DMA(&huart1, tx_buf, tx_len);
```

RX — invalidate the lines after the DMA has finished (and **before** you read the buffer), so the CPU fetches from RAM:

```c
/* in HAL_UART_RxCpltCallback / half-cplt, before touching the data */
SCB_INVALIDDCache_by_Addr((uint32_t *)rx_buf, rx_len); /* drop stale clean lines */
__DSB();
process(rx_buf, rx_len);
```

If the RX buffer is reused and the CPU may have written dirty data into it since the last transfer, do `SCB_CleanDCache_by_Addr()` **then** `SCB_INVALIDDCache_by_Addr()` — otherwise a plain invalidate silently discards those dirty lines.

## Mandatory buffer requirements

1. **32‑byte alignment of the start address, and the length rounded up to a multiple of 32.** `SCB_*DCache_by_Addr()` rounds the range out to whole lines; with an unaligned buffer you clean/invalidate 32‑byte windows that overlap *neighbouring* variables. For invalidate that means their dirty data is thrown away → random corruption elsewhere. So:

```c
__ALIGNED(32) static uint8_t tx_buf[512];
__ALIGNED(32) static uint8_t rx_buf[512];
```
   and pass an aligned, rounded‑up length:
```c
#define ALIGN_UP(x,a)  (((x)+(a)-1) & ~((uint32_t)(a)-1))
uint32_t n = ALIGN_UP(tx_len, 32);
SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, n);
```
   Keep a pad/alignment guard so no other data shares those edge lines (a dedicated linker section for DMA buffers is the clean way).

2. **The buffer must be in a DMA‑reachable, cacheable region.** DTCM/ITCM are not cacheable (good) but the H7 DMA cannot access them at all, so AXI SRAM is the right choice — and it *must* get the maintenance calls.

3. **Circular / double‑buffered DMA:** maintenance must be per *half* or per *segment* that has completed, with the exact address and byte count of that segment (still 32‑byte aligned). Doing it on the whole buffer while the DMA is filling the other half will corrupt or read torn data.

4. Pointers/indices shared with the DMA ISR should be `volatile`; a `__DSB()` after each maintenance call guarantees the cache operations retire before the DMA is armed (the DMA enable is a device register write, and you don't want the writeback racing it).

## Simpler alternative

If you'd rather pay no maintenance cost, define an MPU region over the DMA buffers (or the whole AXI SRAM block you use) as **Normal, Non‑cacheable, Shareable**, e.g. in `MPU_Config()` before enabling the cache:

```c
MPU_Region_InitTypeDef m = {0};
m.Enable         = MPU_REGION_ENABLE;
m.Number         = 3;
m.BaseAddress    = DMA_BUFFER_BASE;      /* 32-byte aligned */
m.Size           = MPU_REGION_SIZE_4KB;
m.AccessPermission = MPU_REGION_FULL_ACCESS;
m.IsCacheable    = MPU_ACCESS_NOT_CACHEABLE;
m.IsBufferable   = MPU_ACCESS_NOT_BUFFERABLE;
m.IsShareable    = MPU_ACCESS_SHAREABLE;
m.ExecuteNeverExecute = MPU_REGION_NO_ACCESS; /* H7: XN field */
MPU_Init(&m);
```
Then all the `SCB_*DCache_by_Addr()` calls disappear. The trade‑off is slower CPU access to those buffers (every access goes to AXI SRAM), so the usual compromise is: buffers non‑cacheable if they're small and hot, otherwise cacheable buffers + explicit clean/invalidate with 32‑byte alignment.