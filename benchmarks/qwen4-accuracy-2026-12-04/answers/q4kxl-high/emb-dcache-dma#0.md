<thinking>
The user asks about STM32H7 Cortex-M7 with DCache on, DMA in AXI SRAM, stale RX data and old TX data. Explain cause: DCache is not coherent with DMA (no ACE/ coherence on H7). CPU writes TX buffer → dirty lines in DCache, DMA reads from RAM → old data. DMA writes RX buffer into RAM, CPU reads → stale clean lines from cache still resident, cache hit returns old data.

Give exact CMSIS calls:
- Before starting TX DMA: `SCB_CleanDCache_by_Addr((uint32_t *)buf, size);` — must ensure the buffer region is cache-line aligned; SCB_CleanDCache_by_Addr requires address aligned down to 32-byte boundary and size rounded up to 32 bytes, otherwise it cleans neighboring data (which is harmless for clean but for invalidate would corrupt). Actually CMSIS `SCB_CleanDCache_by_Addr` rounds down start to line boundary and rounds up end; it only cleans, so extra cleaning of neighbors is harmless. But `SCB_CleanInvalidateDCache_by_Addr` would discard dirty data in neighbor lines belonging to other variables — data loss. So best practice: place buffers in a dedicated section aligned to 32 bytes and size multiple of 32 bytes (DCACHE line size on M7 is 32 bytes). Also avoid DMA buffer sharing a cache line with other variables.

For RX after DMA complete: `SCB_InvalidateDCache_by_Addr((uint32_t *)buf, size);`

Details on RX: must invalidate after DMA completes (check NDTR / transfer complete interrupt / wait for DMA done). If you invalidate while DMA still writing, you may re-populate cache with old data and then the DMA writes get overwritten when lines evicted. For circular DMA double-buffer ping-pong, invalidate the just-filled half.

Also note: for circular RX, invalidate per half-buffer; also consider the race: CPU may read data before invalidate. Also mention `__ALIGNED` / `__attribute__((aligned(32)))`, section attribute, linker, `ARM_LIB_STACK` etc.

Also mention alternative: place DMA buffers in non-cacheable region by MPU configuration (MPU region in AXI SRAM with shareable, non-cacheable attribute) so no maintenance needed; or use TCM (DTCM) which is not cached — actually DMA1/DMA2 cannot access ITCM but can access DTCM? On STM32H7, DMA1/DMA2 can access DTCM via... Actually the Cortex-M7's DTCM is not accessible by DMA on H7 — DMA1/DMA2 requests go through AHB bus matrix; DTCM is CPU-private TCM, not accessible by DMA. Correct: DMA cannot access DTCM on STM32H7. So buffers must be in AXI SRAM or SRAM1-3 with MPU non-cacheable region.

Also mention: SCB_CleanDCache_by_Addr must be called with cache enabled; also `SCB_CleanDCache()` all. Also note about the `SCB_DisableDCache` for critical.

Also mention size argument: CMSIS function signature: 
```c
__STATIC_INLINE void SCB_CleanDCache_by_Addr(volatile void *addr, int32_t dsize)
```
dsize is int32_t and it does `addr = (uint32_t)addr & ~0x1F; end = ((uint32_t)addr + dsize + 0x1F) & ~0x1F;` Actually implementation:
```c
register uint32_t op; __ASM volatile ("mrc p15, 0, %0, c7, c0, 0" : "=r" (op)); // CTR
op &= (uint32_t)__DSB_LOCT__ ... 
```
Actually:
```c
__STATIC_INLINE void SCB_CleanDCache_by_Addr (volatile void *addr, int32_t dsize)
{
  register uintptr_t mair;
  __ASM volatile ("mrc p15, 0, %0, c10, c2, 0" : "=r" (mair));
  register int32_t end = (((((uint32_t) addr) + dsize) & ~(dcache_line_size -1U)) - ((uint32_t)addr & (dcache_line_size -1U)));
  ...
```
Roughly. The point: size is rounded, so alignment matters for clean/invalidate correctness. Emphasize: if buffers not 32-byte aligned, invalidate could throw away dirty data of adjacent variables (silent corruption), and clean could miss part of the buffer if the buffer spans beyond rounded region... actually clean rounds both ends outward so it covers the whole buffer. Invalidate rounds outward too, so it invalidates neighbor lines too → discards dirty neighbor data → corruption of other variables. So requirement: align.

Also mention the "clean before TX" and also for TX, if the DMA transfer is long and CPU writes into buffer... not relevant.

Also mention: for TX DMA, you must clean, not invalidate. For RX, invalidate after completion (or clean+invalidate before starting RX to avoid... actually invalidate before starting RX is good practice to avoid dirty lines being written back over DMA data later — eviction after DMA wrote would overwrite. Yes: if there's a dirty line overlapping the RX buffer from previous CPU writes, and later eviction writes it back to RAM after DMA wrote data, it clobbers. So best: clean+invalidate (or invalidate) the RX buffer before starting the DMA, then invalidate again after completion. Mention.)

Also mention memory barriers: `__DSB()` / `__DMB()` around, CMSIS cache functions include DSB internally? SCB_CleanDCache_by_Addr does `__DSB()` at start? Let me recall CMSIS 5 implementation:

```c
__STATIC_INLINE void SCB_CleanDCache_by_Addr (volatile void *addr, int32_t dsize)
{
  register uintptr_t op;
  __ASM volatile ("mrc p15, 0, %0, c7, c0, 0" : "=r" (op));  /* Read CLIDR */
  ...
}
```
Actually the CMSIS 5 code:

```c
__STATIC_INLINE void SCB_CleanDCache_by_Addr (volatile void *addr, int32_t dsize)
{
  register uint32_t op;
  register int32_t cnt;

  __ASM
  ("
  ...
  ");
}
```
I shouldn't over-specify. I'll just say the CMSIS functions handle the loop over cache lines; add `__DSB()`/`__ISB()` if doing manual assembly. Actually in CMSIS, SCB_CleanDCache_by_Addr ends with `__DSB()`. Hmm. Let me not claim; I'll mention that if you hand-roll you need DSB before/after and that CMSIS wrappers include the necessary barriers (I believe SCB_Maintenance instructions... ). Safer: "The CMSIS by-addr helpers iterate over lines and issue DSB; if you write your own loop you must add __DSB() at the end."

Also mention HAL functions: `HAL_DMA_Start` etc., and where to put hooks: after filling TX buffer before `HAL_UART_Transmit_DMA`, and in `HAL_UART_RxCpltCallback` (or after checking `__HAL_UART_GETITFlag`/DMA NDTR==0) before parsing.

Also the ordering issue: DMA TCOMP for UART: for RX, the DMA transfer complete means DMA finished writing to memory; but need to consider AXI write buffering — DMA writes complete before TC on AHB-AXI bridge? Generally after the DMA TC interrupt, writes are visible; a `__DSB()` after receiving TC is prudent. Actually there's a known issue: DMA writes may still be in the bus/AXI when the CPU invalidates cache — the invalidate would then be followed by the write landing in RAM, which is fine (RAM has new data, cache line invalid → CPU reads from RAM → correct). The dangerous case is stale dirty lines being written back. Hmm, the more subtle race: CPU reads data, causing line to be filled from RAM before DMA's write lands → subsequent invalidate then gets correct data. Fine. The real risk is if you invalidate while the DMA is still running: CPU then re-reads and caches old data, and later the DMA writes RAM but cache holds stale clean line → stale reads. Hence: invalidate only after TC.

Also note: For UART with DMA in circular mode with idle detection etc.

Also mention buffer must not be in a cache line shared with other data → put in own section:

```c
__attribute__((section(".dma_buffer"), aligned(32))) uint8_t tx_buf[TX_BUF_SIZE];
```
and linker script place `.dma_buffer` (or use `__attribute__((section(".non_cacheable")))`). Or with GCC: 

```c
#define DMA_ALIGN __attribute__((aligned(32)))
#define DMA_SECTION __attribute__((section(".DMA_BUFFER")))
```

Also mention sizes must be multiples of 32.

Also mention that `SCB_InvalidateDCache_by_Addr` on data that the CPU has dirty will lose it — so never invalidate the TX buffer.

Alternative approach: MPU region for DMA buffers with `ARM MPU` non-cacheable, shareable — then no maintenance calls needed at all, and DMA buffers can live in AXI SRAM. Show the MPU setup:

```c
MPU_Region_InitTypeDef mpu = {0};
mpu.Enable = MPU_REGION_ENABLE;
mpu.Number = MPU_REGION_NUMBER2;
mpu.BaseAddress = 0x24000000UL; // AXI SRAM
mpu.Size = MPU_REGION_SIZE_128KB; // must be power of two, region sized
mpu.SubRegionDisable = 0;
mpu.TypeExtField = MPU_TEX_LEVEL1;
mpu.AccessPermission = MPU_REGION_FULL_ACCESS;
mpu.DisableExec = MPU_INSTRUCTION_ACCESS_ENABLE;
mpu.IsShareable = MPU_ACCESS_SHAREABLE;
mpu.Cacheable = MPU_ACCESS_NOT_CACHEABLE;
mpu.Bufferable = MPU_ACCESS_NOT_BUFFERABLE;
HAL_MPU_ConfigRegion(&mpu);
```
And the region must not overlap other used memory.

Let me also explain the mechanism precisely: Cortex-M7 D-Cache is a Harvard-structure? No — M7 has separate instruction cache and data cache (VIVT/Harvard? M7's caches are physically indexed? Actually Cortex-M7 caches are VIPT? They are Harvard: separate I-cache and D-cache, both ... ) The point: no hardware coherency, no snoop, DMA is a bus master writing directly to AXI SRAM bypassing the D-Cache. Also note the AHB-AXI bridge (BDMA?) — DMA accesses memory via the bus matrix, not through the CPU's cache.

Also mention the write-back policy: dirty lines linger; eviction later can clobber DMA-written RX data ("the reverse direction race").

Also mention that on H7 there's no MCAN-style hardware coherency; also MDMA-MAX (only on H7S/H7R? STM32H7 has BDMA which also is non-coherent).

Let me structure the answer:

1. Root cause: non-coherent D-cache, memory map (DMA can't reach ITCM/DTCM; AXI SRAM is cacheable by default via default memory map — actually default memory map for 0x24000000 AXI SRAM: on H7, the default MPU map... The AXI SRAM at 0x24000000 is in region "SRAM1"? Let me recall: STM32H7 default memory map: 0x20000000-0x2001FFFF (ITCM) device? Actually:
 - 0x00000000 ITCM
 - 0x20000000 ... 
 Default memory map in ARMv7-M: region attributes: 0x20000000-0x3FFFFFFF Normal, memory, cacheable? The default is Normal, shareable?, not specified cache → implementation default. On Cortex-M7 with caches enabled and MPU disabled, the whole 4GB is Normal memory, and cacheability is controlled by... With MPU disabled, Cortex-M7 behaves as if all regions are Normal, Inner/Outer Write-Back, Read-Write Allocate (i.e., cacheable) — actually ARM says with MPU disabled the memory is treated as Normal, and the implementation default applies; for M7, everything is cacheable except the System space (0x40000000-0x5FFFFFFF peripheral, 0xE0000000) which is Device. And TCM 0x00000000/0x1000000? ITCM at 0x00000000 and DTCM at 0x20000000 are "TCM" regions, not cached. So yes, AXI SRAM is cached by default. Good.

2. TX: CPU writes → dirty in D-cache → not visible to DMA → DMA reads old RAM → old bytes on wire.
3. RX: DMA writes RAM → D-cache still holds clean stale lines → CPU reads hit cache → stale bytes. Also dirty-line eviction can overwrite DMA data (reverse corruption).

4. Requirements on buffers: 32-byte (D-cache line) alignment and size multiple of 32 bytes; dedicated section; never share a line with CPU-written/other variables; ideally one region for all DMA buffers. Also buffers in AXI SRAM (or SRAM1/2/3 via D1/AHB) not DTCM.

5. Calls:
TX:
```c
SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, TX_BUF_SIZE);
__DSB(); // if not already
HAL_UART_Transmit_DMA(&huart1, tx_buf, len);
```
Note: clean the length you actually send; but rounding may extend — fine for clean. Best to clean the whole aligned buffer.

RX:
```c
// after TC / NDTR==0
SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, RX_BUF_SIZE);
__DSB(); __ISB()? 
```
Actually no need for ISB; invalidate completes with DSB. I'll say `__DSB()` optional.

Also before starting RX (once, after buffer init): `SCB_CleanInvalidateDCache_by_Addr(rx_buf, size)` to guarantee no dirty lines linger. Mention.

Circular/ping-pong: invalidate only the half that completed (use half-transfer callback), and note the CPU must not read the half being refilled; use `HAL_UARTEx_ReceiveToIdle_DMA` with overrun handling.

Also mention: don't invalidate while transfer active; don't use SCB_InvalidateDCache_by_Addr on TX buffer; don't use `SCB_CleanDCache()` (whole cache) in ISR if avoidable (perf), though it's safe.

6. Alternative: MPU non-cacheable region — cleaner, no maintenance calls, slight perf cost.

7. Debug tips: symptom "works with cache off", test by `SCB_DisableDCache()`.

Also mention `SCB_CleanInvalidateDCache_by_Addr` requirement: the CMSIS function requires that the address is aligned down; CMSIS's implementation: 

CMSIS 5.9 `SCB_CleanInvalidateDCache_by_Addr`:
```c
__STATIC_INLINE void SCB_CleanInvalidateDCache_by_Addr (volatile void *addr, int32_t dsize)
{
  register int32_t end;
  register uint32_t op;
  asm volatile ("mrc p15, 0, %0, c7, c0, 0" : "=r" (op)); /* Read CLIDR */
  ... 
}
```
Hmm actually the CMSIS implementation:

```c
__STATIC_INLINE void SCB_CleanDCache_by_Addr (volatile void *addr, int32_t dsize)
{
  register uintptr_t op;
  register int32_t cnt;

  __ASM volatile
  (
   "mov  r1, %0          \n"  /* Get start address  */
   ...
  );
}
```
Not important. I'll note that the CMSIS helpers round the address down to the cache-line boundary and the size up, and that ST's AN4839 / the "Cache management" docs warn that for invalidate this can discard dirty neighbouring data, hence the alignment rule. Actually I recall the CMSIS docs for these functions explicitly state: "The functions... the address must be aligned... " Let me phrase carefully: "The helpers align the start address down and the size up to 32-byte boundaries internally; therefore any dirty data in the lines that partially enclose the buffer will also be written back (harmless) or discarded (harmful for invalidate)."

I'll include a small helper macro and a full example with a linker section. Also mention STM32H7 has 32-byte cache lines (CTR: Dcsizeid → 32 bytes). Yes, Cortex-M7 D-cache line = 32 bytes (typical config on STM32H7).

Also mention: the `SCB_CleanDCache_by_Addr` takes `int32_t dsize` and size limit ~2GB.

Also mention: for UART, RX stale data often also caused by not invalidating in the callback; and "sometimes stale" is the signature of cache-line timing.

Let me also add: if using `HAL_UART_Receive_DMA` with a fixed buffer, invalidate after each completion or per half.

Another subtlety: for TX, if the buffer is reused/overwritten by CPU while DMA still reading — need to wait.

Also: DMA FIFO/direct mode irrelevant.

Also mention: it's worth noting MDMA-ospi / BDMA same issue.

Now also the "exact CMSIS calls" — the answer should give:
- `SCB_CleanDCache_by_Addr((uint32_t *)buf, size);` before TX DMA start.
- `SCB_InvalidateDCache_by_Addr((uint32_t *)buf, size);` after RX DMA complete (TC interrupt / NDTR==0).
- Optionally `SCB_CleanInvalidateDCache_by_Addr` before RX start.

Also `SCB_EnableDCache()` order and `HAL_MPU_Disable` during config.

Let me write it nicely with headers, code, and a checklist. Reasonable length — thorough but not bloated. Use markdown.

One more: mention that the invalidate after RX must be done on the exact region DMA wrote; with UART DMA in circular mode you may not know exactly — so use half/complete callbacks with known offsets.

Also: `__DSB()` after DMA start? Not needed.

Also worth noting: the CPU reading RX buffer immediately in the TC ISR — since the DMA TC interrupt fires from the DMA controller, its final writes may still be in flight in the AXI/AHB path. Doing `SCB_InvalidateDCache_by_Addr` then reading is fine because invalidate ensures reads go to RAM; but if a write is still in flight, the read could get old data. Practically the DMA TC is issued after the last write is accepted into the interconnect and ordering guarantees make it visible; ST's own examples do exactly this. To be safe, some add a `__DSB()` in the ISR before invalidating. I'll mention briefly as a defensive note but not overstate.

Let me write the answer.

Structure:
- Why (root cause) — 3 short paragraphs / bullets: no coherency; default cacheable; TX direction; RX direction; plus the reverse-clobber race.
- Buffer requirements (alignment, size, section, no sharing, memory choice).
- The exact calls (code).
- Where in the code / lifecycle diagram.
- Circular buffer handling.
- Cleaner alternative: MPU non-cacheable region.
- Common mistakes checklist.

Include code for aligned section both GCC and IAR maybe. And a `dma_buf` macro.

Note: STM32H7 D-cache line size 32 bytes; use `SCB_CDSIZE`? CMSIS provides `SCB_GetDCacheLine`? There's `((SCB->CTRVAL & SCB_CTR_DCSIZE_Msk) + 4U)`? Hmm, CMSIS has `SCB_CDSIZE`? Not standard. I'll just use 32 with a comment.

Write it.
</thinking>

## Why it happens

**The Cortex‑M7 data cache is not coherent with anything on the bus.** The D‑cache sits between the core and the AHB/AXI bus matrix; the DMA controller is another bus master that reads and writes RAM *directly*, with no snoop line into the cache and no hardware coherence protocol on STM32H7 (unlike, say, a Zynq/MPSoC or the coherent DPUs on some other parts). The two agents therefore have two independent copies of the same bytes.

On STM32H7, AXI SRAM (`0x24000000`) is in the default memory map as Normal, write‑back, read/write‑allocate memory, so with the D‑cache enabled it **is cached**. That gives you exactly the two symptoms you describe:

* **TX sends old data.** `memcpy`/`sprintf` fills `tx_buf`; the stores land in the D‑cache and the lines are *dirty*. RAM still holds the previous contents. `HAL_UART_Transmit_DMA()` then programs the DMA to read RAM → the UART shifts out whatever was in RAM last time (zeros on first run, previous message afterwards). The stale bytes only "leak out" when the line happens to be evicted — hence "sometimes".

* **RX reads stale data.** The DMA writes fresh bytes into RAM, but `rx_buf` lines are already resident in the D‑cache as *clean* lines from the last read. The CPU's next read hits the cache and returns the old contents. It looks correct only when those lines were evicted in the meantime.

* **The reverse race (worth knowing about).** If a *dirty* line overlaps an RX buffer, a later eviction writes that stale line back over the bytes the DMA just deposited — silent corruption that appears milliseconds later and is very hard to trace. This is why an invalidate *before* starting the RX DMA is also good practice.

Note also: DMA on H7 cannot reach DTCM/ITCM (they are core‑private TCMs), so you cannot fix this by "moving the buffers to TCM" — they must stay in AXI SRAM / SRAM1‑3 / BKPSRAM, which means you must deal with the cache.

## Hard requirements on the buffers

The CMSIS by‑address maintenance helpers round the start address **down** and the size **up** to cache‑line boundaries. The line size on Cortex‑M7/STM32H7 is **32 bytes**. So:

1. The buffer start must be **32‑byte aligned** and the length must be a **multiple of 32 bytes** — otherwise an `Invalidate` will discard dirty data belonging to the neighbouring variables that share the first/last line. This is the classic "my unrelated globals randomly corrupt each other" bug.
2. **Never share a cache line** between a DMA buffer and any other variable (even a `bool` flag or a `uint8_t` counter). Put DMA buffers in their own section.
3. Preferably put *all* DMA buffers in one contiguous, aligned region so one MPU/cacheable/non‑cacheable decision covers them.

```c
/* GCC */
#define DMA_BUF_ALIGNED  __attribute__((aligned(32)), section(".dma_buffers"))
#define DMA_BUF_ALIGN32(n) (((n) + 31U) & ~31U)

DMA_BUF_ALIGNED uint8_t uart_rx_buf[DMA_BUF_ALIGN32(256)];
DMA_BUF_ALIGNED uint8_t uart_tx_buf[DMA_BUF_ALIGN32(256)];
```

(IAR: `@ location(".dma_buffers")` + `__aligned(32)`; keep `.dma_buffers` in AXI SRAM in the linker script, or place it via `__attribute__((section(...)))` and a `.dma_buffers` output section.)

## The exact calls

TX — **clean** (write back) before handing the buffer to the DMA:

```c
SCB_CleanDCache_by_Addr((uint32_t *)uart_tx_buf, DMA_BUF_ALIGN32(sizeof(uart_tx_buf)));
/* optional but cheap and explicit */
__DSB();

HAL_UART_Transmit_DMA(&huart1, uart_tx_buf, len);
```

RX — **invalidate** (throw away the stale clean lines) *after* the transfer is finished, before the CPU touches the data:

```c
void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart)   /* or your DMA TC ISR */
{
    SCB_InvalidateDCache_by_Addr((uint32_t *)uart_rx_buf, DMA_BUF_ALIGN32(sizeof(uart_rx_buf)));
    __DSB();
    process_frame(uart_rx_buf, received_len);
}
```

And, once, right after the RX buffer is initialised (and after any CPU write to it), to kill lingering dirty lines:

```c
SCB_CleanInvalidateDCache_by_Addr((uint32_t *)uart_rx_buf, DMA_BUF_ALIGN32(sizeof(uart_rx_buf)));
HAL_UART_Receive_DMA(&huart1, uart_rx_buf, sizeof(uart_rx_buf));
```

Rules of thumb:

* **TX → `Clean` only.** Never `Invalidate` a TX buffer: you would discard the data you just wrote.
* **RX → `Invalidate` only after the DMA is done** (TC interrupt, or `__HAL_UART_GETFLAG` / `HDMA->NDTR == 0`). Invalidating while the DMA is still running lets the CPU refill the lines from stale RAM, and the cache will then serve old data forever after.
* Clean the whole aligned buffer, not just `len` — the helpers round up anyway, and it keeps the intent obvious.
* Whole‑cache `SCB_CleanDCache()` / `SCB_InvalidateDCache()` also work and are alignment‑immune, but they are heavy; fine for debugging, not for a 1 MHz interrupt path.

## Circular / ping‑pong RX

With `HAL_UARTEx_ReceiveToIdle_DMA()` or a circular DMA you must invalidate only the half that has just been filled, and never the half currently being written:

```c
void HAL_UARTEx_RxEventCallback(UART_HandleTypeDef *h, uint16_t Size)
{
    uint32_t off = (Size < half) ? 0 : half;
    SCB_InvalidateDCache_by_Addr((uint32_t *)&rx_buf[off], DMA_BUF_ALIGN32(half));
    ...
}
```
(`half` must itself be a multiple of 32 so the two halves don't share a line.)

## The cleaner long‑term fix: make the region non‑cacheable

If you don't want maintenance calls scattered through the code, carve the DMA buffers into their own MPU region in AXI SRAM marked non‑cacheable/shareable. The MPU must be reprogrammed with caches off (ST's `HAL_MPU_ConfigRegion` does the `DisableDCache`/`EnableDCache` dance for you), regions must be power‑of‑two sized and aligned, and the non‑cacheable region must not overlap memory you want cached:

```c
MPU_Region_InitTypeDef r = {0};
r.Enable            = MPU_REGION_ENABLE;
r.Number            = MPU_REGION_NUMBER5;
r.BaseAddress       = 0x24000000UL;             /* start of the DMA buffer region */
r.Size              = MPU_REGION_SIZE_64KB;     /* must cover ONLY the DMA buffers */
r.SubRegionDisable  = 0;
r.TypeExtField      = MPU_TEX_LEVEL1;
r.AccessPermission  = MPU_REGION_FULL_ACCESS;
r.DisableExec       = MPU_INSTRUCTION_ACCESS_ENABLE;
r.IsShareable       = MPU_ACCESS_SHAREABLE;
r.Cacheable         = MPU_ACCESS_NOT_CACHEABLE;
r.Bufferable        = MPU_ACCESS_NOT_BUFFERABLE;
HAL_MPU_ConfigRegion(&r);
```
Then no `SCB_*` calls are needed at all — at the cost of slower CPU access to that region.

## Quick checklist / confirmation

* Symptom confirmation: comment out `SCB_EnableDCache()` in `SystemInit()`/`MPU_Config()`. If both bugs vanish, it is cache maintenance, not your DMA/UART code.
* Every `HAL_UART_Transmit_DMA()` is preceded by a `SCB_CleanDCache_by_Addr()` on the *exact aligned range*.
* Every read of a DMA‑written buffer is preceded by a `SCB_InvalidateDCache_by_Addr()` on that range, after transfer completion.
* All buffers 32‑byte aligned, sizes multiples of 32, in a dedicated section, no line sharing with other variables.
* Same treatment applies to SPI, I²C, SAI, ADC MDMA, BDMA/MDMA‑OSPI — anything on H7 that is DMA‑mastered and not cache‑coherent.