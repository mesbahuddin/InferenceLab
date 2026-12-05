<thinking>
The user asks about STM32H7 Cortex-M7 with DCache on, DMA to AXI SRAM. Need to explain why stale data: D-Cache vs DMA coherence issue — DMA accesses memory directly via bus (D-bus/AXI), bypassing the D-Cache. Cortex-M7 DCache is a Harvard-ish architecture with separate... Actually Cortex-M7 D-Cache is write-back, write-allocate typically. So:

- RX: DMA writes into RAM, but the CPU may have stale cached copies of those lines (from previous reads, or the buffer lines were in cache). CPU reads stale data from cache. Need to invalidate after DMA complete (SCB_CleanInvalidate... actually invalidate) before reading.
- TX: CPU writes data into buffer; with write-back cache, the data sits in cache, not yet in RAM. DMA reads RAM → sends old data. Need to clean (write back) the buffer before starting TX DMA. Also can avoid by marking buffer as non-cacheable via MPU.

Requirements: buffers must be aligned to 32-byte cache line boundaries (Cortex-M7 DCache line = 32 bytes) and their length must be a multiple of 32 bytes, otherwise clean/invalidate will affect neighboring data (the adjacent variable sharing a cache line may get corrupted/invalidated). Standard practice: align buffers with __ALIGNED(32) and round size up.

Also note: invalidate on RX after DMA complete — but careful: if you invalidate a line that is dirty in cache (CPU wrote to it), data loss. For RX buffers the CPU only reads, so invalidate is fine. But better practice: use SCB_CleanInvalidateDCache_by_Addr to be safe? Actually for RX it's typically Clean + Invalidate to avoid losing writes, but the standard is invalidate. Mention caution: don't invalidate a buffer that the CPU has dirty writes into; use clean-invalidate.

Exact CMSIS calls:

```c
#define CACHE_LINE_SIZE 32U

static inline void dma_tx_clean(void *addr, size_t n) {
    uint32_t *a = (uint32_t *)(((uint32_t)addr) & ~(CACHE_LINE_SIZE-1));
    size_t size = (((uint32_t)addr + n) + (CACHE_LINE_SIZE-1)) & ~(CACHE_LINE_SIZE-1) - (uint32_t)a;
    SCB_CleanDCache_by_Addr((uint32_t *)a, size);
}

static inline void dma_rx_invalidate(void *addr, size_t n) { ... SCB InvalidateDCache_by_Addr }
```

In CMSIS 5 (newer), SCB_CleanInvalidate_DCache, SCB_Clean_DCache, SCB_Invalidate_DCache take (void*, size_t)? Let's check: CMSIS-Core for Cortex-M7:

```c
#define SCB_CleanInvalidateDCache() SCB_CleanInvalidateDCache_by_Addr((uint32_t *)ARM_DSP_DATA_BASE, (int32_t)(ARM_DSP_CONFIG_TABLES_SIZE + ARM_FPU_TABLES_SIZE + ARM_FLASH_TABLES_SIZE))
void SCB_CleanDCache_by_addr (uint32_t *addr, int32_t dsize);
void SCB_CleanInvalidateDCache_by_addr (uint32_t *addr, int32_t dsize);
void SCB_InvalidateDCache_by_addr (uint32_t *addr, int32_t dsize);
```

Older CMSIS had SCB_CleanDCache_by_Addr with capital A. Newer CMSIS (5.4+?) uses lowercase: `SCB_Clean_DCache`, `SCB_Invalidate_DCache`, `SCB_CleanInvalidate_DCache` with signature (void *addr, uint32_t size). Actually in CMSIS 5 for ARMv7-M, there are `SCB_CleanInvalidate_DCache (void *dst, uint32_t dsize)` etc. Let me recall cmsis_core headers... In ARM CMSIS 5 `cmsis_armcc.h`? Hmm. For Cortex-M7 the functions declared in core_cm7.h:

```c
#if defined ( __CC_ARM )
#define __SCB_DCACHE_CLEAN_INVAL ...
```

Actually core_cm7.h defines:

```c
#define SCB_CleanDCache() ...
```
Hmm, I recall in core_cm7.h there's:

```c
#if ( ( __CM7_REV ) >= ... )
```

Let me just be accurate about the widely used forms: In STM32H7 HAL code (stm32h7xx_hal.c) they use:

```c
SCB_CleanInvalidateDCache_by_Addr((uint32_t *)addr, size);
SCB_CleanDCache_by_Addr(...)
SCB_InvalidateDCache_by_Addr(...)
```

Newer CMSIS 5.9 has both: `SCB_Clean_DCache(void*, uint32_t)`? I think CMSIS 5 introduced `SCB_Clean_DCache` etc. for ARMv8-M and also for M7 in newer versions. To be safe, mention both naming variants (by_Addr vs new lowercase names) and note the size parameter is in bytes and must be a multiple of 32.

Also mention alternatives: MPU region marked non-cacheable / device for DMA buffers (best long-term), or use BDMA... no. Also mention that AXI SRAM (D2 domain, 0x24000000) is cacheable by default; SRAM1/2/3 in D2 also cacheable; DTCM (0x20000000) is not cached by DCache — putting DMA buffers in DTCM avoids the problem entirely, but note DMA1/DMA2 can't... actually DMA can access DTCM? On H7, DMA1/DMA2 are in D3 core domain? Let me recall: DTCM is accessible by CPU only via ITCM/AXI... Actually on STM32H7, DTCM (0x20000000) is NOT accessible by DMA1/DMA2 masters (they're connected to AXI/AHB matrix; DTCM is only reachable by the CPU through the TCM interface? Hmm). Actually on STM32H745/43, BDMA can access... Let me be careful: Reference manual: "The memory protection unit ... " Known fact: DMA1 and DMA2 cannot access ITCM and DTCM. Actually the Cortex-M7 TCM is connected to the CPU's AXI slave ports, so only the CPU can access TCM. DMA cannot access DTCM on STM32H7. BDMA... I believe BDMA also cannot reach DTCM. Hmm, but STM32H7 DMA can access DTCM? Let me think: There is a known note in RM0433 about memory map: "DTCM Ram ... The DMA can not access this memory" — I'm fairly confident that on STM32H7, DMA1/DMA2 cannot access DTCM. Actually I recall that the H7 DMA can access DTCM through the AHB bus matrix... The Cortex-M7's DTCM is directly connected to the processor's 64-bit AHB-Lite master? No—the TCM interfaces are tightly coupled, not on the bus matrix. So DMA cannot access TCM. However, ST app notes say to use MDMA/BDMA... I'll hedge: mention DTCM as an option "if the DMA master in question can reach it (on H7 DMA1/DMA2 cannot access DTCM; use AXI SRAM + maintenance, or check your device's connectivity)". Hmm — safer to say "consider a non-cacheable MPU region rather than moving to DTCM; note that on H7 the TCM is only reachable by the CPU, so DMA can't use it." I think that's right. Let me double-check: I recall reading STM32H7 RM: "DMA1 ... The DMA is not able to access the CPU's TCM memory". Also ST AN4840? I'm reasonably confident. I'll phrase cautiously.

Also mention that the "invalidate after DMA complete" should be done when DMA has finished (TC/HT complete, and ensure DMA has fully released the bus — wait for the DMA flag, ideally disable the stream or check CNDTR=0). Also note ordering with __DSB()/__ISB() — the CMSIS functions include barriers? SCB_CleanDCache_by_Addr is a loop over MCR c7 operations plus DSB at the end? CMSIS implementation:

```c
__STATIC_INLINE void SCB_CleanDCache_by_Addr(uint32_t *addr, int32_t dsize)
{
  __ASM volatile (
    "mov r1, %0 \n"
    "lsrs r1, r1, #5 \n" /* shift right by 5 to divide by 32 */
    "adds r1, #1 \n"
    "lsls r1, r1, #5 \n" /* make it 32-byte size */
    "adds r1, %1 \n"
    "mov r0, %1 \n"
    "lsrs r0, r0, #5 \n"
    "lsls r0, r0, #5 \n"
    "DCCMV R0, R1 \n"
    "DMB \n"
    ::: "r0", "r1", "memory");
}
```
So it includes DMB and "memory" clobber. Good — I can mention that it rounds to 32-byte lines and issues DSB/DMB internally (DCSMV/DCIMV ops then DMB).

Also note that the cache line size is 32 bytes on Cortex-M7 (configurable? DCache line size is 32 bytes fixed on Cortex-M7). Yes, 32 bytes.

Also for RX with half/complete callbacks in circular mode: invalidate the corresponding half buffer, not the whole thing, and be careful about circular DMA where the CPU might have stale lines... Also with circular buffers, the invalidate must happen after DMA completed that region; and the producer/consumer indices must be volatile.

Additional subtleties worth mentioning:
- Also need to invalidate for RX because of speculative reads / prefetch: the CPU may have prefetched lines around the buffer.
- If the RX buffer is in the same cache line as another variable, invalidation discards the dirty line's content → data loss on that other variable. Hence align+pad.
- Alternatively use MPU to map the DMA buffers to a Non-cacheable region (normal memory, non-cacheable, shareable? For single core, Non-cacheable Normal, Outer/Inner Non-cacheable), placed in a separate MPU region, e.g., 0x24000000 for a region of AXI SRAM. Must set MPU before enabling (SCB->SCTLR? Actually need to disable MPU, program, enable, and ISB), and buffers must not overlap cacheable region.
- Mention `HAL_MX_DMA_Nurse`? no.
- Also, the compiler may reorder; use volatile or the DMB in the CMSIS call handles it. Also need to ensure the data is actually written to the buffer before the clean — clean is a "memory" clobber barrier in CMSIS so fine, but if you use __DCCMV directly you need __DSB.

Also mention `SCB_CleanInvalidateDCache_by_Addr` after RX as safer alternative? Actually the common recommendation: after receiving, `SCB_InvalidateDCache_by_Addr` before parsing. If the CPU also writes into the RX buffer (not typical), use CleanInvalidate.

Let me also mention: For the TX path, an alternative to cleaning is that the DMA reads stale data; clean ensures write-back. Also for TX buffers you don't need invalidate (unless something reads them via DMA... no).

Also mention: after DMA completes for TX, if you want to re-use the buffer, nothing.

Also note about STM32CubeH7 HAL: `HAL_UARTEx_ReceiveToIdle_DMA`, etc. and there's the well-known `SCB_CleanInvalidateDCache_by_Addr` in H7 HAL for the... not needed.

Also mention the "MDMAOS"/ "DMA FIFO / direct mode" not relevant.

Let me also mention: `__attribute__((aligned(32)))` and size rounding helper; and note that DCache line = 32 bytes ⇒ both address and length must be 32-byte aligned/multiple or use `SCB_..._by_Addr` which rounds outward but then you must guarantee neighbors aren't dirty (for clean it's harmless: writes back data; for invalidate it can lose neighbor dirty data).

Now write answer with code:

```c
#include "cmsis.h"

#define DCACHE_LINE 32U

/* round up to a whole number of cache lines, align start down */
static inline void *align_down(void *p) { return (void*)((uintptr_t)p & ~(uintptr_t)(DCACHE_LINE-1)); }
static inline size_t align_size(const void *p, size_t n)
{
  uintptr_t start = (uintptr_t)p & ~(uintptr_t)(DCACHE_LINE-1);
  uintptr_t end   = ((uintptr_t)p + n + DCACHE_LINE-1) & ~(uintptr_t)(DCACHE_LINE-1);
  return end - start;
}
```

TX: before starting DMA:
```c
SCB_CleanDCache_by_Addr((uint32_t *)align_down(txbuf), (int32_t)align_size(txbuf, txlen));
__DSB();  // belt & braces, CMSIS already ends with DMB
HAL_UART_Transmit_DMA(&huart1, txbuf, txlen);  // or set UART TXDMAEN etc.
```

RX: on complete/HT/TC callback (after checking DMA done):
```c
SCB_InvalidateDCache_by_Addr((uint32_t *)align_down(rxbuf+offset), (int32_t)align_size(rxbuf+offset, n));
process(rxbuf+offset, n);
```

Also mention `SCB_CleanInvalidateDCache_by_Addr` as safe variant.

Also note: In CMSIS ≥5.4/6 names may be `SCB_Clean_DCache(&buf, size)`? Hmm, I should present both. Let me check cmsis core_cm7.h actual content (CMSIS 5):

core_cm7.h has:
```c
#if defined ( __CC_ARM   )
...
```
I recall these definitions in core_cm7.h:

```c
#define SCB_CleanDCache()  ...
```
Hmm. Actually I strongly recall `SCB_CleanDCache_by_Addr` and `SCB_CleanInvalidateDCache_by_Addr` exist in core_cm7.h for ST's usage, and CMSIS 6 renamed things to `SCB_CleanInvalidate_DCache`? In CMSIS 5 (Device/Templates?), there are new functions for Cortex-M85 etc. Let me hedge: "names differ slightly between CMSIS versions: `SCB_CleanDCache_by_Addr`/`SCB_InvalidateDCache_by_Addr` (CMSIS 5, core_cm7.h) vs `SCB_Clean_DCache`/`SCB_Invalidate_DCache` in newer CMSIS; check your cmsis_core version."

Also mention alternative HAL: `HAL_MDMA_Start`... not relevant.

Also mention there's `LL_` no.

I should also mention the ordering requirement for RX invalidate: don't invalidate while DMA is still writing; and for circular mode, invalidate only the region the consumer will read; also, if the buffer region is partially consumed, invalidate the just-filled part.

Also caution: For RX, invalidating a region containing data the CPU has written since (never) — fine.

Another subtlety: after invalidating, if the CPU had prefetched beyond, fine.

Also mention "clean before DMA start must happen after the buffer content is written but the compiler/HW writes must be visible — DSB". And that HAL_UART_Transmit_DMA sets DMAEN which triggers the request; the clean must precede that.

Also mention the "stale TX" reason includes write-back cache with write-allocate: first write to a line causes a line fill from RAM (fetching old data), writes stay dirty in cache until eviction; DMA sees RAM contents = old data. Also note: if the buffer lines were evicted naturally sometimes works, sometimes not → intermittent behavior.

Also mention: for RX, DCache may hold the buffer lines from a previous iteration (speculative prefetch or earlier read), so CPU reads stale; also invalidate is required even if the CPU never wrote — because those lines can be present from prior use, and prefetching can pull lines in as soon as DMA starts writing (the CPU's speculative fetch doesn't cause coherency).

Also note the H7 has an "MDMA/BDMA" and also the "D-bus" ... not needed.

Also: also there's the ETHERNET... not needed.

Let me also mention the requirement that buffers be in a cacheable region (AXI SRAM is cacheable by default in H7 after reset with MPU disabled — actually with MPU disabled the whole memory map is treated as normal memory, cacheable? On Cortex-M7, when MPU is disabled, all memory is... the default memory map applies; AXI SRAM is Normal memory, and with caches enabled and MPU off, all of memory is treated as cacheable? For Cortex-M7, when the MPU is disabled, the default memory map for SRAM is Normal, cacheable? Hmm — Cortex-M7 default memory map: 0x20000000-0x3FFFFFFF is Normal memory... but TCM regions... For ARMv7-M with MPU disabled, memory is treated as "normal, non-shareable"; whether it's cached depends on the implementation. In practice on H7 with MPU disabled, DCache caches SRAM. ST recommends enabling MPU and defining a non-cacheable region for DMA buffers. I'll just say "treat as cacheable (either MPU disabled → default Normal cacheable, or your MPU region marks it cacheable)".

Actually important: with MPU enabled, regions default to... In STM32CubeH7, `MPU_Disable()` and the MPU_Config in system stub; by default HAL_MPU_Disable → whole memory Normal cacheable. Fine.

Let me structure:

1. Why: no HW coherency between Cortex-M7 D-Cache and DMA (AXI masters). DCache is write-back/write-allocate; DMA bypasses it via AXI/AIN. Explain TX stale (dirty lines in cache), RX stale (clean lines / prefetched lines in cache, CPU reads cache not RAM). Intermittent because it depends on whether lines happen to be resident/dirty.

2. The three operations and where they go.

3. Alignment requirement: 32-byte lines; align buffer down, round length up; buffers must not share a line with other data (use `__attribute__((aligned(32)))` + size rounded to multiple of 32, or padding struct). Mention that invalidate of a shared dirty line destroys neighbor data — hence clean+invalidate for safety, or strict alignment.

4. Exact calls + code.

5. Circular/buffer-half handling, ordering with DMA completion flags.

6. Better alternative: MPU non-cacheable region (with code snippet), or place buffers in a region declared Device/Non-cacheable; then no maintenance calls needed and DMA can be started any time. Note the trade-off (CPU access slower).

7. Gotchas: also for the "UART + DMA" with IDLE-line callbacks; also the same applies to SPI/I2C/ETH/SDMMC; note DTCM not reachable by DMA1/2 (so you can't just move buffers there); note Cortex-M7 has separate instruction cache—not relevant.

Also mention: after TX DMA completes, if the buffer is later re-filled by CPU and re-transmitted, clean again each time.

Also mention that for RX one might use `SCB_CleanInvalidateDCache_by_Addr` when the RX buffer region overlaps the TX buffer or when CPU writes there.

I'll write the answer with concise headings and code blocks. Reasonable length, technical.

One more nuance: The invalidate must be after DMA has fully finished writing — for UART, wait for the TC/IDLE flag and ideally that the DMA stream is disabled or CNDTR reached; the DMA writes go through AXI and may still be in flight/buffered (write buffer). Actually with UART DMA in normal mode, when the TC event fires the last byte has been written by DMA to memory... The DMA's last write might still be posted in the interconnect? Typically by the time the TC interrupt is taken the writes have completed (the interrupt comes from the DMA which issued the writes; ordering guarantees from the DMA controller are usually adequate; ST's own code does the invalidate in the callback). Mention waiting for the DMA "global complete" or disabling the stream for absolute safety in edge cases.

Also worth noting: __DSB() after invalidation not needed (CMSIS does DMB), but harmless.

Write it.
</thinking>

## Why it happens

The Cortex‑M7 D‑Cache is **not coherent** with anything else on the bus. DMA1/DMA2/BDMA/MDMA are separate AXI/AHB bus masters: they read and write AXI SRAM (`0x2400_0000`) **directly, bypassing the D‑Cache entirely** (no snoop, no hardware coherence on Cortex‑M7; the H7 has no ACE/coherent port).

So you have two copies of the truth — the cache and RAM — and they diverge:

**TX (stale data on the wire):** the CPU writes the payload into the buffer. The D‑Cache is write‑back / write‑allocate, so the new bytes sit *dirty in the cache*; RAM still holds the old content until the line is evicted. When `HAL_UART_Transmit_DMA()` enables `DMAT`, the UART's DMA request reads **RAM**, i.e. the previous contents. Depending on whether those lines happen to be resident/dirty/already evicted, it works or it doesn't → "sometimes old".

**RX (stale data read by the CPU):** the DMA writes into RAM, but the CPU's next read may hit a **stale clean copy** in the D‑Cache — left over from a previous use of the buffer, or pulled in by the M7's line fetch/prefetch of the surrounding lines. The CPU never sees what the DMA wrote → "sometimes stale".

Both are fixed by explicit software cache maintenance (or by removing the buffers from the cacheable domain — see the last section).

## The two operations you need

| Direction | Problem | Call | When |
|---|---|---|---|
| CPU → DMA (TX) | dirty lines not yet in RAM | `SCB_CleanDCache_by_Addr()` (DCIMV / clean+keep) | after filling the buffer, **before** the DMA stream/`DMAT` bit is enabled |
| DMA → CPU (RX) | stale clean lines in cache | `SCB_InvalidateDCache_by_Addr()` (DCIMVAC‑style invalidate) | **after** the DMA has finished writing that region (TC / half‑transfer / IDLE callback) |

If the CPU may also have written into the region you're about to invalidate (e.g. RX and TX buffers share a cache line, or you re‑use one buffer for both), use `SCB_CleanInvalidateDCache_by_Addr()` instead of a pure invalidate — a pure invalidate **throws away dirty data**, including data belonging to a neighbouring variable in the same line.

## Buffer alignment requirement (not optional in practice)

Cortex‑M7 D‑Cache line size is **32 bytes**. The maintenance ops work on whole lines, so:

* the buffer **start address must be 32‑byte aligned**, and
* the **length must be a multiple of 32 bytes** (round it up), and
* the buffer must **not share a line with any other variable** — otherwise you clean/invalidate someone else's data.

That means `__attribute__((aligned(32)))` plus padding the length up to a multiple of 32 (or a padded struct), and never putting two independent DMA buffers back‑to‑back without a 32‑byte gap. CMSIS's `SCB_*_by_Addr()` does round the address down and the size up internally, but it cannot protect a neighbour that shares the boundary line — alignment is what protects you.

## Exact code

```c
#include "cmsis.h"

#define CACHE_LINE 32U
/* CMSIS 5 (core_cm7.h): SCB_CleanDCache_by_Addr / SCB_InvalidateDCache_by_Addr
   Some newer CMSIS revisions spell them SCB_Clean_DCache / SCB_Invalidate_DCache
   (void *addr, uint32_t size). Use whatever your cmsis_core provides.            */

static inline uint32_t align_down32(uintptr_t a) { return (uint32_t)(a & ~(uintptr_t)(CACHE_LINE-1)); }

/* round up to whole cache lines, from the aligned-down start */
static inline int32_t align_size32(uintptr_t a, uint32_t n)
{
  uint32_t start = align_down32(a);
  uint32_t end   = align_down32(a + n + CACHE_LINE - 1U) + CACHE_LINE;
  return (int32_t)(end - start);
}

/* ---- buffers: aligned and padded ---------------------------------------- */
__attribute__((aligned(CACHE_LINE))) static uint8_t txbuf[512 + CACHE_LINE];
__attribute__((aligned(CACHE_LINE))) static uint8_t rxbuf[512 + CACHE_LINE];

/* ---- TX: clean before the DMA is started -------------------------------- */
static void uart_send(const uint8_t *data, uint32_t len)
{
  memcpy(txbuf, data, len);                       /* CPU writes -> dirty lines */

  SCB_CleanDCache_by_Addr((uint32_t *)align_down32((uintptr_t)txbuf),
                          align_size32((uintptr_t)txbuf, len));
  __DSB();            /* CMSIS ends with DMB + "memory" clobber; DSB makes the
                         ordering vs. the peripheral enable explicit            */

  HAL_UART_Transmit_DMA(&huart1, txbuf, len);     /* sets DMAT only now        */
}

/* ---- RX: invalidate after the DMA has written the region ---------------- */
void HAL_UARTEx_RxEventCallback(UART_HandleTypeDef *h, uint16_t size)
{
  if (h == &huart1) {
    SCB_InvalidateDCache_by_Addr((uint32_t *)align_down32((uintptr_t)rxbuf),
                                 align_size32((uintptr_t)rxbuf, size));
    __DSB();
    parse(rxbuf, size);                 /* only now read the buffer          */

    HAL_UARTEx_ReceiveToIdle_DMA(&huart1, rxbuf, sizeof rxbuf);  /* circular */
  }
}
```

Notes on ordering and mode:

* **Clean must precede enabling the DMA** (`DMAT`/`CEN`/DMAR request). Cleaning after `HAL_UART_Transmit_DMA()` returns is too late for the first bytes.
* **Invalidate must follow actual completion of that region**, not "interrupt received" in a loose sense. In circular mode invalidate only the half/chunk you are about to consume, at half‑transfer and transfer‑complete events, and keep the read/write indices `volatile`. For absolute safety on the last transfer you can wait for the DMA stream's global‑complete/`CNDTR==0` (or disable the stream) before invalidating, so no posted write is still in flight.
* In half/complete callbacks on a **circular** RX buffer, remember the two halves share boundary lines — again use 32‑byte‑aligned halves (`sizeof buf / 2` a multiple of 32).
* Same rules apply to SPI/I²C/SDMMC/ETH QBS, and to the MDMA if you use it.

## Better long‑term fix: take the buffers out of the cache

Instead of maintenance on every transfer, declare the DMA buffer region **Normal, non‑cacheable** with the MPU, so CPU and DMA always see the same memory:

```c
 MPU_Region_InitTypeDef m = {0};
 HAL_MPU_Disable();
 m.Enable            = MPU_REGION_ENABLE;
 m.Number            = 0;
 m.BaseAddress       = 0x24000000;          /* AXI SRAM, or a dedicated slice */
 m.Size              = MPU_REGION_SIZE_64KB;
 m.AccessPermission  = MPU_REGION_FULL_ACCESS;
 m.IsShareable       = MPU_ACCESS_NOT_SHAREABLE;
 m.TypeDef           = MPU_REGION_TYPE_NORMAL;
 m.Cacheable         = MPU_REGION_NO_CACHE;   /* <- the point */
 m.ExecuteNeverExecute= MPU_REGION_NO_ACCESS;
 m.Hirt              = MPU_REGION_PRIV_RO_URO;
 HAL_MPU_ConfigRegion(&m);
 __DSB(); __ISB();
 HAL_MPU_Enable(MPU_PRIVILEGED_DEFAULT);
```

Then place all DMA buffers in that window and drop all maintenance calls (cost: CPU access to that region is unbuffered/slower). Note you cannot simply "move DMA buffers to DTCM (`0x2000_0000`) to avoid the cache" — the TCM is tightly coupled to the CPU and is not reachable by the H7's DMA1/DMA2/BDMA; check your device's connectivity matrix if you want that route.

Also note: with the MPU **disabled**, SRAM is treated as normal cacheable memory on the M7, so the stale‑data behaviour appears even if you never call `HAL_MPU_ConfigRegion()` — that's the default state most bare‑metal H7 projects run in.