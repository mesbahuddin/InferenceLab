<thinking>
The user asks about STM32H7 Cortex-M7 with DCache on, DMA to AXI SRAM. Need to explain why stale data: DCache is memory-mapped between Cortex-M7 and AXI, so no hardware coherence. CPU writes go to DCache; DMA reads from AXI SRAM directly → DMA sends stale data. Conversely, DMA writes into AXI SRAM, CPU reads stale cached copies. Also mention MPU regions, non-cacheable, buffer alignment requirements, SCB_CleanInvalidateDCache_by_Addr / SCB_CleanDCache_by_Addr / SCB_InvalidateDCache_by_Addr. Also mention line size 32 bytes, alignment via __align(32) or attribute, and sizes rounded up. Also mention that invalidate before DMA start for RX? Actually best practice: after RX DMA completes, invalidate. Some do clean+invalidate before starting to avoid partial writes from speculatively fetched lines being flushed back later. Important nuance: if the CPU has dirty lines covering the buffer and you invalidate, you lose nothing (it's a receive buffer), but if you clean+invalidate on RX buffer, dirty data gets written back potentially after DMA started writing → race. So safest: for RX buffer, invalidate after DMA done; and also ensure that any prior dirty data has been cleaned/invalidated before starting DMA to avoid later writeback corrupting received data. Standard STM32CubeMX HAL does:

HAL_UART_Transmit: SCB_CleanDCache_by_Addr before, and for receive: SCB_InvalidateDCache_by_Addr after (and often also a clean/invalidate before starting).

Also note: DMA1/DMA2 on H7 can access DCache via DMA? Actually on STM32H7, DMA1 and DMA2 are connected to AHB which... The DCache snooping: The Cortex-M7 D-Cache has no hardware snooping of AXI masters. However there's a subtlety: on STM32H7, the DMA1/DMA2 have a "dmamux" and the FMC/SDMMC/ETH have their own. Actually there's a note: DMA1 and DMA2 accesses to DCCM? Not important. Some STM32H7 devices: BDMA also. There's also the note that MDMA can be used. The general answer: no coherence.

Also mention MPU alternative: mark buffers region as non-cacheable (Device or Normal non-cacheable shareable) — cleaner for streaming but loses speed; or use Semihosting... Provide code example with alignment macros and rounding.

Also mention: Cortex-M7 cache line = 32 bytes (8 words). Alignment to 32 bytes required by CMSIS functions; they internally align down for clean (actually SCB_CleanDCache_by_Addr aligns address down and length up? Let's recall: CMSIS's implementation of SCB_CleanDCache_by_Addr uses `__DSB`, `__ISB` and operates on addresses; the docs say "addr must be 32-bit aligned"? Let's recall actual CMSIS code:

```c
__STATIC_INLINE void SCB_CleanDCache_by_Addr (uint32_t *addr, int32_t dsize)
{
  uintptr_t op1, op2;
  int32_t i;

  op1 = ((uintptr_t)addr) & 0x1FFFFFFFU;   /* OR: 29-bit address  */
  op2 = ((op1 & 0x1FU) != 0U) ? ((int32_t)(dsize + op1)) : ((int32_t)dsize); /* add for unaligned look, in case of more than one location is being cleaned */
  for (i = ((int32_t)(op1) & (~0x1FU)); i < op2; i += 0x20U)
  {
    __ASM volatile ("mcr p15, 0, %0, c7, c10, 2" : : "r" (addr+i) : "memory");
    ...
  }
}
```

Hmm, actually it does clean starting at aligned-down address. The important part: it's efficient/safe if the buffer is aligned and size multiple of 32. The documented requirement in ST app note AN4838? The STM32H7 cube HAL code:

```c
/* Clean the DCache in the data associated to Buffer */
SCB_CleanDCache_by_Addr((uint32_t *)pData, Size);
```
with `pData` aligned: HAL_UART_Transmit_DMA does not do it; but examples like `AN4838`? Actually ST's `stm32h7xx_hal_dma.c` ... Let me recall HAL_UART_Transmit_DMA:

```c
  /* Enable UART DMA TX */
  ...
```
Hmm, in newer HAL there's:
```c
#if (CACHE_LEVEL_DCACHE == 1)
  /* Clean the DCache in the data associated to Buffer */
  SCB_CleanDCache_by_Addr((uint32_t *)pData, Size);
#endif
```
Not always. Let's not claim HAL does it; just note to do it yourself.

Key answer content:

1. Why: Cortex-M7 D-Cache sits between the CPU core (AXI master port A / AHB) and the bus; DMA is a separate bus master accessing AXI SRAM directly. No hardware coherency (no snooping, no MPS on M7). Writes from CPU land in cache lines, dirty lines linger until eviction; DMA reads old SRAM content → transmitted data old. Incoming DMA writes to SRAM; if that address range is cached (and lines were previously fetched, e.g., memset, or previous read), CPU reads stale copy from cache → stale received data. Also partial-line aliasing: if buffer isn't 32-byte aligned, one cache line can contain both the buffer and other variables → cleaning writes back unrelated data (harmless) but invalidating discards dirty data of neighboring variables → corruption. Hence alignment requirement.

Also note: DMA can't see data still in cache even if you "flush" only partially — must clean the whole touched range rounded to line boundaries.

Also note: "stale" for TX can also be caused by DMA reading while cache line is dirty; also if you use memcpy into the buffer just before starting TX, the data is in the cache.

2. Where: AXI SRAM (D1 domain, 0x24000000) is cacheable by default ( MPU configured as normal memory) — yes. Also note DTCM (0x20000000) is NOT accessible by DMA1/DMA2/MDMA at all (only via AHB-BUS? Actually DMA can't access DTCM — DTCM is connected to the core via ITCM/DTCM interfaces, not visible to DMA). So buffers must be in AXI SRAM/SRAM1/2/3, and those are cacheable. Also note: SRAM4/SRAM3 (D3) accessible via BDMA. Mention: some designs disable cache; here it's on.

3. Calls:

TX (CPU writes, DMA reads): clean (write back dirty lines) before enabling DMA. Optionally invalidate afterwards if CPU won't touch, but clean alone is enough; invalidate after clean to be safe is common to avoid a later dirty line write-back racing with... nothing, since it's TX only (read-only by DMA) so clean is sufficient. Use SCB_CleanDCache_by_Addr.

RX (DMA writes, CPU reads): invalidate after DMA complete, before CPU reads. Additionally, to be fully safe, invalidate (or clean+invalidate) the RX buffer *before* starting the DMA so any dirty lines that get evicted during the transfer don't overwrite the received bytes. If the RX buffer previously held dirty data, evictions during transfer could clobber received data → so do clean+invalidate before start and invalidate after completion. Many ST examples just invalidate before start.

4. Buffer requirements: 32-byte alignment (start of the buffer aligned to cache line, i.e., `__attribute__((aligned(32)))` or `ALIGN(32)` in CubeMX), and size rounded up to multiple of 32 bytes; keep the buffer exclusively in its own cache lines (no other variables sharing a line) — otherwise cleaning/invalidate affects neighbors. Use `SCB_CleanInvalidateDCache_by_Addr` where a bidirectional buffer.

5. Code example:

```c
#define CACHE_LINE 32U

static uint8_t tx_buf[512] __attribute__((aligned(32)));
static uint8_t rx_buf[512] __attribute__((aligned(32)));
__attribute__((aligned(32))) static uint8_t scratch[600];

/* round size up to cache line multiple */
#define ALIGN_UP(x,a) (((x)+((a)-1U)) & ~((a)-1U))

void uart_tx_start(const uint8_t *data, uint32_t len)
{
  /* make CPU writes visible to the DMA master in AXI SRAM */
  SCB_CleanDCache_by_Addr((uint32_t *)((uintptr_t)data & ~(uintptr_t)(CACHE_LINE-1U)),
                          ALIGN_UP(len + ((uintptr_t)data & (CACHE_LINE-1U)), CACHE_LINE));
  ...
  HAL_UART_Transmit_DMA(&huart1, (uint8_t*)data, len);
}
```

Hmm, careful with the align computation. Simpler: require buffers aligned and len multiple of 32, or do the general rounding. I'll present a helper.

Also mention `__DSB()`/barriers: CMSIS functions end with `__DSB(); __ISB();` — but ensure ordering: the clean must complete before enabling the DMA channel; CMSIS's `SCB_CleanDCache_by_Addr` includes DSB. Also for RX after completion, invalidate is fine; use DMA complete callback/IDLE callback.

Also mention MPUs: DCache works with MPU; if MPU not enabled, default memory map applies — for STM32H7 with MPU disabled, all of SRAM is Normal, cacheable (actually with MPU disabled, the default is... For ARMv7-M with MPU disabled, all memory is Normal memory, cacheable? Implementation-specific; ST docs state that when the MPU is off, the whole 4GB map is treated as Normal, strongly-ordered? Let me recall: ARM TRM: "When the MPU is disabled, the memory map is: all memory is Normal memory" — Cortex-M7 TRM says with MPU disabled, all regions are Normal memory, shareable? Actually the default background memory attributes: region attributes default to Normal, Inner/Outer Write-Back, Read-Alloc and Write-Allocate cacheable, shareable. I believe ST's AN4838/UM states that with MPU disabled, DCache is still active and all memory is cacheable. Also note: MPU must be enabled for DCache to be enabled? For Cortex-M7, the D-Cache can be enabled only when MPU is enabled? Actually SCB_CCR? Hmm: On Cortex-M7, "the caches can be enabled independently of the MPU" — but ST recommends enabling MPU with regions. Actually ARM TRM: "The L1 caches... If the MPU is disabled, memory access attributes are from the default memory map." Cache can be enabled without MPU. I'll note that ST examples configure MPU regions with TEX=1, shareable, and caching enabled; but the default map already makes AXI SRAM cacheable. Keep it brief and accurate: mention MPU can be used to make buffers non-cacheable as an alternative.

Also mention the alternative: non-cacheable MPU region for DMA buffers (no cache maintenance needed, slight perf cost, and region must be aligned per MPU granularity 32B and region size rules). Or place RX buffer in DTCM if the CPU uses it? DMA can't access DTCM, so no.

Also mention pitfalls: 
- `SCB_CleanDCache_by_Addr` takes `int32_t` size → >2GB issue; use int32.
- Don't invalidate a TX buffer you still need (you'd lose CPU data).
- Also for HAL, `HAL_UART_Receive_IT`/circular DMA: invalidate in the callback before parsing; and if you re-arm with circular DMA, invalidate at each half/complete callback.
- Also mention `__HAL_DMA_...` and that DMA must be fully stopped/quiescent (or the specific descriptor done) before invalidating.
- Also note that with DMA circular mode and a partially-filled cache line, the invalidate will discard nothing important but you may re-read same byte twice; standard practice.
- Mention STM32H7 DMA1/DMA2 have "direct" access; there's no snoop control like in some other SoCs. Note STM32H7 has no ACE/MSI.

Also, mention the specific case of RX staleness even when the buffer wasn't written by CPU: the CPU may speculatively prefetch the line while the DMA is writing (read-allocate), then after DMA done, CPU reads its stale prefetched copy → need invalidate after DMA completes, not before only. That's a nice nuance explaining "sometimes stale".

Also mention race conditions: cleaning a partially-written buffer while DMA writes (for RX) causes corruption.

Let me also include the actual raw assembly alternative: `__ASM volatile ("mrnc c7, c14, 1")` etc. Not needed.

Also mention: for TX you should also consider that the DMA may still be reading when you re-use the buffer — use TX complete callback before next clean.

Let's write the answer with sections:

1. Root cause
2. Which memories
3. Exact calls (TX, RX, bidirectional), with code
4. Buffer requirements (32B alignment, size rounding, no sharing lines, section placement)
5. Ordering/barriers and common pitfalls
6. Alternative: non-cacheable MPU region

Let me write helper functions.

```c
#define DCACHE_LINE 32U

static inline void clean_dcache_range(const void *base, uint32_t size)
{
  uintptr_t start = (uintptr_t)base & ~(uintptr_t)(DCACHE_LINE - 1U);
  uintptr_t end   = (uintptr_t)base + size;
  end = (end + DCACHE_LINE - 1U) & ~(uintptr_t)(DCACHE_LINE - 1U);
  SCB_CleanDCache_by_Addr((uint32_t *)start, (int32_t)(end - start));
  __DSB();
}
```

Note SCB_CleanDCache_by_Addr already does DSB/ISB internally in CMSIS (it does `__DSB(); __ISB();` at the end? Let's check CMSIS cmsis_gcc/cmsis_armcc for SCB_CleanDCache_by_Addr:

```c
__STATIC_FORCEINLINE void SCB_CleanDCache_by_Addr (uint32_t *addr, int32_t dsize)
{
  uintptr_t op1, op2;
  int32_t i;

  op1 = (((uintptr_t)addr) & 0x1FFFFFFFU);
  op2 = ((op1 & 0x1FU) != 0U) ? ((int32_t)(dsize + op1)) : dsize;
  for (i = ((int32_t)(op1) & (~0x1FU)); i < op2; i += 0x20U)
  {
    __ASM volatile ("mcr	p15, 0, %0, c7, c10, 2" : : "r" (addr+i) : "memory");
  }
  /* ensure completion of DCache clean */
  __DSB();
  __ISB();
}
```
Yes, ends with DSB/ISB. Good — so I can say the CMSIS function ends with DSB/ISB, so ordering w.r.t. enabling DMA is guaranteed as long as you call it before the DMA enable registers are written and the compiler doesn't reorder (volatile asm with memory clobber handles that).

Note the CMSIS clean implementation: it cleans from aligned-down address up to dsize+op1 — effectively covering the whole range. Fine.

Important note about the invalidation before start of RX: If the RX buffer has dirty lines (e.g., zero-initialized by startup and never cleaned, or the CPU wrote a pattern), and you start DMA, then later an eviction of those dirty lines writes them back over DMA-written data → corruption. So clean+invalidate (or invalidate after cleaning) before starting is the safe approach. HAL/ST examples commonly do `SCB_CleanInvalidateDCache_by_Addr` before starting RX. I'll recommend: invalidate (or clean+invalidate) the RX region before arming DMA AND invalidate after DMA completion.

Also note for circular mode you must invalidate before the CPU reads in the callback; a common pattern is invalidate the whole buffer at callback time (simple, slight risk of dropping a byte that arrived after the invalidate but before parsing — actually invalidating whole buffer then parsing the non-DMA-written region is fine; the danger is the DMA writing into a line that the CPU is currently reading, but invalidation only discards cache copies, so worst case you read a slightly newer/older byte).

Also mention the IDLE-line-reception issue and half/complete callbacks.

Mention also that on H7, DCache maintenance for regions in DTCM is invalid — DTCM not cached (actually DTCM is not cached, it's TCM, directly connected; no cache maintenance needed but DMA can't reach it). Good to mention: if you can, keep the DMA buffers in AXI SRAM and non-cached via MPU, or use DTCM only for CPU.

Also the note: some H7 devices' DMA1/DMA2 can only reach AXI SRAM/SRAM1-3 etc. And BDMA → SRAM4. Fine.

Length: fairly detailed but organized. Use code blocks and bullet lists. Include a table maybe for the four cases. I'll keep it tight but complete.

One more nuance: "data cache on" also means instruction... no.

Also mention `SCB_EnableDCache()`, and that if the compiler/IDE places buffers via `__attribute__((section(".RAM_D1")))`.

Also mention potential subtlety: cleaning a TX buffer whose lines are shared with other CPU-written variables is fine (clean only writes back), invalidating is the dangerous one. So TX: clean is safe even for shared lines (as long as you don't invalidate). RX: invalidate is the dangerous one for neighbors → hence alignment/exclusivity requirement.

Write final answer.
</thinking>

## 1. Why it happens

The Cortex‑M7 D‑Cache sits **between the CPU core and the bus**. DMA1/DMA2/MDMA/BDMA are *separate bus masters* that talk to AXI SRAM through the interconnect, and the M7 has **no cache‑coherency hardware** (no snoop port, no ACE/MSI, no hardware coherency fabric like on an A‑series part). So there are two independent copies of the same bytes:

| Direction | CPU writes → DMA reads | DMA writes → CPU reads |
|---|---|---|
| What the CPU sees | fresh data, possibly still **dirty in cache**, not yet written back | stale copy from cache if the line was fetched earlier |
| What DMA sees | **stale** contents of AXI SRAM | fresh data |

* **TX stale:** you `memcpy()` the frame into `tx_buf`, the bytes stay in dirty cache lines; the DMA reads the old SRAM contents → you transmit the previous message / zeros / garbage.
* **RX stale:** even if the CPU never wrote the RX buffer, it may **speculatively read‑allocate** the line (or the buffer was memset/zero‑init/printed before). While the DMA is filling SRAM behind the cache's back, the CPU's copy is never updated; after the DMA finishes, the CPU reads its own stale line. That is why it is "sometimes" stale — it depends on whether the line happened to be resident.

Note also the *inverse* corruption case: if you invalidate/clean a buffer whose lines are **shared with other variables**, the write‑back or the discard damages those neighbours. Hence the alignment rules below.

## 2. Which memories are affected

* **AXI SRAM (D1, 0x2400_0000, 512 KB), SRAM1/2/3, BKPSRAM** — reachable by DMA and **cacheable** (Normal memory in the default memory map, and in ST's MPU configuration) → *all* of the above applies.
* **DTCM (0x2000_0000)** — not cached, but **not accessible by DMA at all** on H7. So you cannot "fix" this by putting DMA buffers in DTCM.
* **SRAM4 / BDMA‑only regions (D3)** — same cache rules, different DMA.

## 3. The exact CMSIS calls

### TX: CPU writes, DMA reads → **clean** (write back) before arming the DMA

```c
SCB_CleanDCache_by_Addr((uint32_t *)buf, size);   /* write-back dirty lines only */
HAL_UART_Transmit_DMA(&huart1, buf, size);        /* or write DMATXDR / set EN */
```

Clean only, never invalidate a TX buffer you still own: invalidating would throw away dirty CPU data. Clean alone is sufficient and safe even if the lines are shared (write‑back cannot lose data).

### RX: DMA writes, CPU reads → **invalidate** after the DMA is done, before the CPU touches the data

```c
/* --- on DMA transfer-complete / IDLE / half-complete callback --- */
SCB_InvalidateDCache_by_Addr((uint32_t *)buf, size);  /* discard stale lines */
process(buf, size);                                   /* now reads real SRAM */
```

### Recommended: also invalidate/clean the RX region **before** arming the DMA

If the RX buffer still holds **dirty** lines (it was memset, or holds the previous packet), those lines can be evicted *during* the transfer and written back on top of the bytes the DMA is writing → silent corruption. So:

```c
SCB_CleanInvalidateDCache_by_Addr((uint32_t *)rx_buf, sizeof rx_buf); /* once, at init */
...
HAL_UART_Receive_DMA(&huart1, rx_buf, sizeof rx_buf);
```

### Bidirectional / shared TX‑RX staging buffer

```c
SCB_CleanInvalidateDCache_by_Addr((uint32_t *)buf, size);
```

Use `SCB_CleanInvalidateDCache_by_Addr()` for any buffer that is *both* produced and consumed.

### Practical helper (line‑safe rounding)

```c
#define DCACHE_LINE 32U   /* Cortex-M7 L1 D-cache line = 8 x 32-bit words */

#define DC_ALIGN_UP(x)  (((x) + DCACHE_LINE - 1U) & ~(uintptr_t)(DCACHE_LINE - 1U))

static inline void dcache_clean(const void *base, uint32_t len)
{
  uintptr_t s = (uintptr_t)base & ~(uintptr_t)(DCACHE_LINE - 1U);
  uintptr_t e = DC_ALIGN_UP((uintptr_t)base + len);
  SCB_CleanDCache_by_Addr((uint32_t *)s, (int32_t)(e - s));
}

static inline void dcache_inval(const void *base, uint32_t len)
{
  uintptr_t s = (uintptr_t)base & ~(uintptr_t)(DCACHE_LINE - 1U);
  uintptr_t e = DC_ALIGN_UP((uintptr_t)base + len);
  SCB_InvalidateDCache_by_Addr((uint32_t *)s, (int32_t)(e - s));
}

void uart_send(const uint8_t *p, uint32_t n)
{
  dcache_clean(p, n);                       /* ends with DSB/ISB internally */
  HAL_UART_Transmit_DMA(&huart1, (uint8_t *)p, n);
}
```

Ordering is fine because CMSIS' maintenance functions are volatile inline asm with a `"memory"` clobber and terminate with `__DSB(); __ISB();` — the write‑backs are complete before the DMA enable bit is set.

## 4. Buffer requirements (this is not optional)

1. **32‑byte (cache‑line) aligned** start address: `__attribute__((aligned(32)))`, or CubeMX `/*align(32)*/`, or a dedicated section placed on a 32‑byte boundary.
2. **Size a multiple of 32 bytes** (pad the buffers, e.g. `uint8_t rx_buf[512]`, not `[500]`), or round the length up as in the helper above.
3. **The buffer must own its cache lines exclusively** — no other variable may share the first or last line. Otherwise invalidating it discards dirty data of the neighbour (and cleaning it writes back neighbour data behind a DMA's back). Padding to a full line + alignment achieves this.
4. **Only touch the buffer after the DMA is quiescent** (transfer‑complete / TC‑IFC / IDLE flags cleared, channel disabled or at least not writing that region) when invalidating.
5. `SCB_*_by_Addr()` take `int32_t` sizes — don't pass >2 GB lengths; use `uint32_t`/`int32_t` explicitly.
6. In **circular DMA** mode, invalidate in every half/complete/IDLE callback *before* parsing that part of the buffer (invalidate‑then‑parse may read one byte that is a byte older/newer than the DMA state — harmless for a ring parser that tracks write/read indices).

## 5. Cleaner alternative (and why you might prefer it)

For streaming buffers, skip cache maintenance entirely by declaring the region **Non‑cacheable** in the MPU and pointing the buffers there:

```c
ARM_MPU_Region_t r;
MPU_ConfigRegion(&r);
r.Enable          = 1U;
r.Number          = 3U;
r.SizeKB          = 256U;                 /* or 32/64/… MPU granularity */
r.StartAddress    = (uint32_t)&dma_buffers;   /* 32-byte aligned, size = power of 2 */
r.ExecuteNever    = 1U;
r.Shareable       = 1U;                   /* Normal, Outer+Inner Shareable */
r.Access          = MPU_RAM_ACCESS;       /* Full access, no caching */
HAL_MPU_ConfigRegion(&r);
```

(TEX=0, B=1, S=1, C=0, IR/B=01 → Normal, non‑cacheable, shareable.) Then buffers in that region need **no** clean/invalidate, at the cost of some throughput. Many H7 projects use a hybrid: code/data cacheable for speed, one non‑cacheable "DMA pool" section for all DMA buffers. Never mark a region Device/Strongly‑Ordered for DMA buffers — it breaks speculative/burst behaviour for no benefit.