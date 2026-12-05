<thinking>
The user asks about STM32H7 (Cortex-M7) with DCache on, DMA in AXI SRAM, stale RX data and old TX data. Need to explain why: the CPU D-cache and DMA have separate views of memory; the Cortex-M7's D-Cache is non-coherent with DMA (no ACE/ACE-Lite coherency on the H7's DMA; AXI master DMA accesses memory directly through bus matrix / multicore AHB-AXI bridge, bypassing the cache). Write-back cache: CPU writes TX buffer → dirty lines sit in cache, memory has old data → DMA transmits old bytes. Also the buffer may have been allocated in .bss/.data with zero-init and never read/written, so no cache line ever gets filled, but more relevant: on RX, CPU reads buffer → cache lines filled (possibly with stale contents prefetched, e.g. read-ahead / speculative linefill on reads of the whole buffer) and after DMA writes memory, CPU reads hit stale cache lines → stale data. Also on RX: if CPU previously read the buffer, lines are clean but contain old data; DMA writes to main memory but cache is not invalidated → stale.

Also mention partial-line issues: DMA writes into a cache line that is dirty in the cache → later evict/writeback would overwrite DMA data (data corruption). Also false sharing: cache line = 32 bytes on Cortex-M7 (line size 32 bytes for H7? Cortex-M7 cache line is 32 bytes = 8 words, 64 bits... Actually ARM Cortex-M7 ICache/DCache line size is 32 bytes (8 × 32-bit words)). STM32H7 DCache line size is 32 bytes. So buffers must be 32-byte aligned and size a multiple of 32 bytes, and adjacent variables (e.g. counters, flags in same line) share lines → false sharing. Also alignment to 32 bytes so clean/invalidate operations don't affect neighbors. Note SCB_CleanInvalidateDCache_by_Addr requires size rounded up; if buffer isn't 32-byte aligned the operation covers neighboring data → possible corruption of neighbors.

Also mention the requirement: buffers must be in AXI SRAM (D1 domain) or SRAM4/SRAM3 accessible by DMA1/2; DTCM (TCM) is NOT accessible by DMA on H7 — actually DMA1/DMA2 cannot access ITCM/DTCM... BDMA can? On H7, DMA1/DMA2 cannot access DTCM; they access via bus matrix. So buffers in DTCM would fail; must be in AXI SRAM (0x24000000) etc. Also MPU can mark buffers non-cacheable — better solution. Mention alternative: use MPU region configured as non-cacheable/device for DMA buffers, or place in DTCM won't work for DMA. Actually you could use MPU to mark the region as Non-cacheable for TX/RX buffers.

Timing: For TX: clean (writeback) the buffer after filling it, before enabling DMA/setting CNDTR, and ensure the DMA start occurs after the clean completes (SCB_CleanInvalidateDCache_by_Addr / SCB_CleanDCache_by_Addr is synchronous-ish; on M7 there's a barrier instruction DSB; CMSIS macro includes `__DSB`? Let's recall CMSIS implementation:

```c
__STATIC_INLINE void SCB_CleanDCache_by_Addr (uint32_t *addr, int32_t dsize)
{
  register uint32_t mvar0, mvar1, mvar2;
  register uint32_t opval0, opval1;
  __ASM VOL (
    ...
    "dsb \n"
    ...
  );
}
```
Actually CMSIS's SCB_CleanDCache_by_Addr uses DCIMVAC / DCCIMVAC ops in a loop with alignment handling. The CMSIS 5 macros: SCB_CleanDCache_by_Addr, SCB_SyncDCache (or SCB_CleanDCache), SCB_InvalidateDCache_by_Addr. Note newer CMSIS renamed: SCB_CleanDCache_by_Addr → still present; SCB_CleanInvalidateDCache_by_Addr present; SCB_InvalidateDCache_by_Addr present. Also legacy names SCB_CleanDCache() whole cache, SCB_InvalidateDCache(), SCB_CleanInvalidateDCache(). Also SCB_MaintenanceDCache? Hmm. Also note SCB_CleanDCache_by_Addr in older versions had bug with dsize; must pass size in bytes.

Also note: "after the RX DMA completes" — invalidate before reading the data (so any stale prefetched lines are discarded) and also invalidate after DMA complete before reading. Best practice: invalidate after DMA complete (in the ISR on TC/HT half-transfer), and for a double-buffer/circular mode invalidate the completed half. Also invalidate before starting RX (to avoid later writeback of stale lines overwriting DMA data) — the question asks specifically for TX before start and RX after completion, but I should mention the invalidate-before-start for RX too as important.

Also memory barrier concerns: after DMA-complete ISR reads, need volatile pointers, and the invalidate ops include DSB. Also for the TX path: clean before setting DMA enable; and the DMA might be started before... Use `SCB_CleanDCache_by_Addr((uint32_t*)buf, len)` then `__DSB()` (implied) then start DMA. Also if using HAL_UART_Transmit_DMA, you should clean before HAL call; also HAL_UART_Transmit_DMA doesn't do cache maintenance (well, some newer HAL/LL versions... Actually STM32H7 HAL does not do cache maintenance automatically; ST provides examples with SCB_CleanInvalidateDCache_by_Addr).

Also mention: line size 32 bytes on Cortex-M7 → align buffers to 32 bytes (or 32-byte multiple) and round size up. Use `__ALIGNED(32)` and a helper macro to round up.

Also mention the "dirty line eviction later corrupts RX data" issue: If RX buffer lines are dirty (e.g. because CPU wrote into them, or because invalidate wasn't done and lines got filled with data then something wrote), an eviction will write stale data back over DMA-written memory. Hence for RX use Clean+Invalidate (SCB_CleanInvalidateDCache_by_Addr) if the buffer might be dirty — actually invalidate alone discards dirty data which is what you want for pure RX; but if the buffer was previously used for TX and is dirty with old data, invalidate discards it — fine. But careful: invalidate on a dirty line discards the writeback — that's fine for RX-only buffer, but the ST docs recommend CleanInvalidate for safety in shared cases. Hmm: For RX buffer, if it's dirty with stale CPU-written data, invalidate drops it → good. But ST's examples use SCB_CleanInvalidateDCache_by_Addr for both directions in bidirectional setups. I'll explain: for RX-only, Invalidate suffices logically, but Clean+Invalidate is safer and is what ST examples use; the danger is only if the buffer is shared/dirty and you must preserve data.

Also note the half-transfer/complete ISR in circular mode: invalidate the completed half before consuming it.

Also note: DCache line size: STM32H7 D-Cache line = 32 bytes (8 x 32-bit). ICache line = 32 bytes too? Cortex-M7 I-Cache line size is 32 bytes as well. Anyway.

Also mention alternative robust approach: MPU region non-cacheable for DMA buffers (recommended for small/high-rate), or place buffers in DTCM for CPU + not DMA... no, DMA can't reach DTCM on H7 (DMA1/2 can't; BDMA can't either — DTCM is CPU-private TCM, only accessible by CPU via I-Code/Bus... Actually on STM32H7, DTCM is not accessible by any DMA). Yes.

Also mention: SRAM1/2/3 (AHB SRAM) accessible via... on H743, DMA1/DMA2 connect to AHB via AHB-AXI? SRAM1/2/3 in D2 domain are accessible by DMA1/2 through bus matrix. Fine.

Also mention H7 dual-core: if using M4 as bus master too, similar issues.

Let me also mention the exact CMSIS names and prototypes:

```c
void SCB_CleanDCache_by_Addr (uint32_t *addr, int32_t dsize);
void SCB_InvalidateDCache_by_Addr (uint32_t *addr, int32_t dsize);
void SCB_CleanInvalidateDCache_by_Addr (uint32_t *addr, int32_t dsize);
```
Note dsize is in bytes, and CMSIS internally rounds down address to line boundary and rounds size up... Let me recall the actual implementation in cmsis_cm7.h (ARM CMSIS 5):

```c
#define SCB_CleanDCache_by_Addr  ...
__STATIC_INLINE void SCB_CleanDCache_by_Addr (uint32_t *addr, int32_t dsize)
{
  register uint32_t mvar0  VMR_EQ UI(0);
  ...
  __ASM VOL (
  "mov r2, %0, lsr #0x5 \n" /* index = addr >> 5 */
  ...
```
Hmm, the actual implementation from CMSIS (Device/ARM/ARMCM7/Include/cmsis_gcc? no, it's in cmsis_cm7.h):

```c
__STATIC_INLINE void SCB_CleanDCache_by_Addr (uint32_t *addr, int32_t dsize)
{
  register uint32_t mvar0, mvar1, mvar2;
  register uint32_t opval0, opval1;
  register uint32_t *ptr = addr;
  __ASM VOL (
    "movs r2, #0x04                    \n"
    "lsl  r2, r2, %0              \n"  /* ... */
    ...
```

I don't remember exactly; but importantly the implementation assumes the address is aligned to 32 bytes? The CMSIS documentation says: "The address must be aligned to 32-bit boundary" and "dsize is number of bytes". Actually the known caveat: the CMSIS by_Addr functions round the start address down to a cache-line boundary and round the size up, so passing an unaligned buffer can affect neighboring variables — ST app note AN4838/AN4023? The relevant ST document is "AN4839"? Let's recall: ST application note for H7 cache: "AN5315"? Hmm. There's "Making sure the cache coherency with DMA" — ST wiki. I'd better avoid citing specific AN numbers unless confident. I recall AN4023 is "STM32F7 series... "? There's AN4023 "STM32F4 cache"? Hmm. There's AN4480? Let me not cite AN numbers; or mention "ST's cache/DMA coherency application note and the H7 reference manual (RM0433 §"DMA cache coherency")" generally. Actually I'm fairly confident there's ST application note AN4023 "STM32F7 series... " hmm no. There's "AN4838: Getting started with STM32H7"? No that's... Let me avoid.

I can mention RM0433 (H743/453) and UM for cache; also ST wiki "STM32H7 Cache and DMA". Keep it generic.

Also important detail: the DSB after cache maintenance and before enabling DMA — the CMSIS inline asm includes DSB at the end? In CMSIS the CleanDCache_by_Addr loop ends with "dsb"? I believe there is a "dsb" at the end of the clean/invalidate functions in newer CMSIS (they were fixed to add DSB/ISB). To be safe, recommend explicit `__DSB(); __ISB();` before starting DMA. That's good practice anyway.

Also mention that for TX, you must clean AFTER filling the buffer and BEFORE the DMA request/enable; if you fill the buffer inside the same function that calls HAL_UART_Transmit_DMA, clean just before.

For the RX "after the DMA completes": invalidate in the DMA TC interrupt (or before reading the buffer) — but strictly, the invalidation should be done before the first CPU read of the DMA-written region, and importantly ALSO the invalidate-before-start prevents writeback corruption. The question asks "after the RX DMA completes", so answer: in the UART/DMA TC callback, `SCB_InvalidateDCache_by_Addr()` on the just-filled region before parsing it. Note for circular/double buffer: invalidate the half that just filled, and also (defensively) invalidate the whole RX buffer once before starting the DMA.

Buffer requirements:
1. Must be in a DMA-accessible RAM (AXI SRAM D1 0x24000000–0x2407FFFF, or SRAM1/2/3, backup SRAM) — NOT DTCM (0x20000000) which DMA cannot reach, and not ITCM. On H7, DMA1/2 can access AXI SRAM, SRAM1/2/3, BKPSRAM; BDMA limited. Note also that AXI SRAM is cached by default (normal memory, WB, RW-Allocate) so the problem exists.
2. 32-byte alignment (D-cache line size on Cortex-M7 = 32 bytes = 8×32-bit): `__ALIGNED(32)` / `alignas(32)`, or `__attribute__((aligned(32)))`.
3. Size a multiple of 32 bytes; round the maintenance size up: e.g. `((len + 31) & ~31)`. If not, the operation spills into neighbors → for Clean that's harmless (just writeback), for Invalidate it can DISCARD dirty data of neighboring variables → corruption. Hence align/pad.
4. Never share a cache line between a DMA buffer and other frequently-written variables (false sharing / line-mates): pad buffers so no other data lives in the first/last 32-byte lines; also keep TX and RX buffers on separate lines. Also CPU-side counters/flags in the same line as the buffer will be corrupted by invalidation.
5. Declare the pointers volatile (or use volatile-qualified access) and make sure length is fetched after DMA-complete; consider double buffering / ownership flags.
6. Consider MPU non-cacheable region alternative (then no maintenance needed, at cost of performance) — with MPU region ≥ ... note region must be aligned to its size; 32KB region for D-cache etc.

Also mention: If TX buffer content is generated by DMA (e.g., ADC) then different direction. And the memory barrier ordering: `__DSB()` after cleaning, before writing DMA registers; and the DMA register writes are device memory so ordering is generally handled, but DSB is recommended.

Also mention: HAL_UART_Transmit_DMA with UART DMA — also need to make sure the peripheral FIFO/... not relevant.

Another subtlety: For TX, if the UART DMA is started and the CPU then writes into the same buffer again (e.g., ring), you'd corrupt. And the "old data" symptom can also be caused by the compiler caching the buffer contents or by not cleaning at all.

Also mention potential issue: writing to the buffer via `memcpy`/`sprintf` leaves dirty lines; if the line is evicted before DMA... no, eviction writes back, so it's fine. The problem is purely that memory isn't updated.

One more subtlety worth mentioning: some ST examples show that even with cache maintenance, using `SCB_CleanInvalidateDCache_by_Addr` for TX is what ST recommends when buffers might have been read (clean-only is enough and slightly faster, but invalidate also protects against a later writeback of stale lines — actually if you clean only, lines remain clean, so later eviction writes back the same data you just cleaned → harmless. So clean is safe for TX. But if the TX buffer is also going to be reused for RX... use CleanInvalidate.)

Also mention the "line fill on read" issue for RX specifically: reading the RX buffer before the DMA fills it (e.g., zeroing it with memset then reading, or a previous transfer's data) causes clean lines with stale contents to be installed; after DMA, CPU reads hit those stale lines → "stale data". Also hardware prefetch? Cortex-M7 has no data prefetcher per se, but the CPU may speculatively... For AXI slaves, reads are not speculative for Device/normal? Actually the M7 can issue linefills of 8 words (32B), so reading one byte pulls in 31 extra bytes — that's the key "over-read" issue: any read touch of the buffer installs the whole 32-byte line, so a partially-used buffer region may hold garbage from before.

Let me structure the answer:

1. Root cause: M7 D-cache is PIPT but non-coherent (no hardware coherency / no ACE snooping to the DMA masters on H7; the DMA1/DMA2 are AXI/AHB bus masters that snoop nothing). Two copies of truth.
   - TX path: CPU writes → dirty lines in D-cache → main RAM still old → DMA reads RAM → sends stale bytes. Symptom: old data on the wire, or first N bytes stale.
   - RX path: DMA writes RAM → CPU reads → hit stale clean line (from previous read/zeroing, and because a single read pulls a whole 32-byte line) → sees old bytes. Also inverse corruption: if the RX buffer has dirty lines when the DMA writes, a later eviction writes stale data back over the freshly received bytes → data appears to "change"/corrupt.
   - Also with cache enabled, only 16KB (H743 DCache is 16KB) so evictions are frequent → intermittent, size/timing dependent, sometimes works (explains "sometimes").
2. Rules: direction of maintenance relative to CPU vs DMA.
   - TX: Clean (writeback+keep) after CPU fills, before DMA start.
   - RX: Invalidate (discard, no writeback) after DMA done, before CPU reads; and invalidate before DMA start to kill stale dirty lines.
3. Exact calls with code.

Provide code:

```c
#include "cmsis.h"  /* SCB_CleanDCache_by_Addr() etc. are __STATIC_INLINE in cmsis_cm7.h */

#define CACHELINE 32U
#define ALIGN_UP(x,a) (((x)+((a)-1U)) & ~((a)-1U))
#define CACHE_ALIGN(sz)  __attribute__((aligned(CACHELINE)))

/* AXI SRAM: 0x24000000 .. 0x2407FFFF (D1) - reachable by DMA1/2 */
__attribute__((aligned(32))) static uint8_t tx_buf[512 + 31];
__attribute__((aligned(32))) static uint8_t rx_buf[512 + 31];
```

TX:

```c
void uart_send(const uint8_t *data, uint16_t len)
{
    memcpy(tx_buf, data, len);

    /* 1) push CPU's dirty lines out to AXI SRAM so the DMA master sees them */
    SCB_CleanDCache_by_Addr((uint32_t *)ALIGN_DOWN32(tx_buf), ALIGN_UP(len,32));
    /* or simply SCB_CleanInvalidateDCache_by_Addr(...) */
    __DSB();            /* make sure the write-backs are complete/observed */
    __ISB();

    /* 2) only now hand the buffer to the DMA */
    HAL_UART_Transmit_DMA(&huart1, tx_buf, len);
}
```

Careful: if I align down the start address I might include previous line with other data; for Clean that's harmless. Simpler: require the buffer to be 32-byte aligned and pass its address directly. I'll show the aligned-buffer version primarily and note the alignment requirement is what makes this safe.

RX:

```c
/* before starting a receive, kill any stale (possibly dirty) lines */
SCB_CleanInvalidateDCache_by_Addr((uint32_t *)rx_buf, ALIGN_UP(rx_len, 32));
__DSB();
HAL_UART_Receive_DMA(&huart1, rx_buf, rx_len);   /* or start idle-line/DMA circular */

void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart)   /* DMA complete */
{
    /* 1) throw away the CPU's stale copies of the received bytes */
    SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, ALIGN_UP(rx_len, 32));
    __DSB();

    /* 2) now the CPU reads RAM, not the cache */
    process(rx_buf, rx_len);
}
```

Note about CMSIS signature: takes `uint32_t *addr, int32_t dsize` (bytes). Also note legacy names `SCB_CleanDCache()`, `SCB_InvalidateDCache()` (whole cache — blunt, expensive but always correct); and newer CMSIS has `SCB_MaintenanceDCache`? Hmm, I think in CMSIS 5.9 there are also `SCB_CleanDCache_by_Addr` and the ARM-recommended `__ALIGNED`. I'll mention whole-cache variants as fallback.

Also mention: In CMSIS the by_Addr functions expect dsize in bytes; the implementation rounds the address down to a 32-byte line and the size up to a line multiple, so an unaligned/odd-sized buffer will also maintain neighbour lines → must pad/align.

Also mention alternative: MPU non-cacheable region.

Also mention: verify DCache line size = 32 bytes on H7 (RM0433 says cache line = 32 bytes? Cortex-M7 r0p3 has 32-byte lines; STM32H7 datasheet/RM states "cache line size: 32 bytes"? I'm fairly confident: STM32H7 cache line is 32 bytes. Actually hmm — I recall STM32H7 documentation stating the D-cache line is 32 bytes; some ST examples use 32. Also the CMSIS macros use `>> 5` shifts, consistent with 32-byte lines. Yes, 32 bytes.)

Also mention H7's cache is 16 KB, write-back, write-and-allocate? Cortex-M7 D-cache configurable, ST uses write-back read&write allocate. Fine.

Also mention: If using double-buffer/circular RX with HT/TC half-complete callbacks, invalidate each half just before consuming it, and never invalidate a half the DMA is currently writing.

Also mention: don't put the DMA buffer's neighbours (semaphores, flags, counters) in the same lines; if you must invalidate, the neighbor dirty data is silently lost.

Also note: for BDMA/DMA1/2 buffers in D2 SRAM the same applies (SRAM is cached).

Also a subtle H7 point: DMA can't access DTCM/ITCM; if you put buffers in DTCM to "solve" it, DMA will fault/hang. So you must use AXI SRAM (or SRAM1-3, BKPSRAM) and do cache maintenance or MPU-mark them non-cacheable. Note MPU region for non-cacheable should cover whole 32KB-aligned region; typical: define a 32-byte-aligned buffer of at least 32 bytes... Actually MPU regions can be as small as 32 bytes on ARMv7-M? Minimum region size is 32 bytes for ARMv7-M (implementation-defined, STM32H7 supports 32-byte minimum? For Cortex-M7, the smallest MPU region is 32 bytes). I'll say region size/alignment must match (power of two, aligned).

Also mention the ordering issue with HAL: HAL_UART_Transmit_DMA may return while DMA still busy; also the DMA FIFO / memory burst... not needed.

Another gotcha: If you enable DCache after data has been placed in RAM by the bootloader/debugger, the cache may hold stale lines; also when using breakpoints/debuggers. Minor.

Also: For UART with DMA in circular mode, TX "old data" can also happen when re-filling the same buffer while DMA reads it — mention ownership.

I'll write a well-organized answer with headers, code, and a checklist. Include the note about `SCB_CleanDCache_by_Addr` requiring CMSIS ≥ 5 / core header cmsis_cm7.h, and that these are inline functions operating via coprocessor instructions (DCIMVAC/DCCIMVAC/DCIMVAC). Also note that these functions must be called with the D-cache enabled (SCB_EnableDCache) and that the operations require the cache to be enabled else they're no-ops? They'd still be fine.

Let me include the exact instruction names: DCCIMVAC (clean cache line by MVA to PoC? Actually: DCIMVAC = data cache invalidate line by MVA to PoC? Let me get right:
- DCIMVAC: Data Cache Invalidate line by address to PoC? No.
ARMv7-A/P:
- DCIMVAC: Data cache invalidate line by address to PoC — hmm, the actual definitions: DCIMVAC "Data Cache line invalidate" (by MVA, to PoC? no, to PoU? ) Let me recall:
  - DCCIMVAC: Data Cache Clean and Invalidate by MVA (to PoC)
  - DCCMVAC: Data Cache Clean by MVA (to PoC)
  - DCIMVAC: Data Cache Invalidate by MVA (to PoC)
  - DCIC: Data Cache invalidate all, to PoU
  - DCCSW / DCISW etc.
  "PoC" = point of coherency? Actually for these, "to PoU" for IC; the CM7 TRM says DCCIMVAC/DCCMVAC/DCIMVAC operate "to the point of unification/Coherency". I'll just name them loosely: DCCMVAC (clean), DCIMVAC (invalidate), DCCIMVAC (clean+invalidate). That's fine and accurate enough. CMSIS's SCB_CleanInvalidateDCache_by_Addr uses DCCIMVAC, and SCB_CleanDCache_by_Addr uses DCCMVAC? Hmm — actually in CMSIS, `SCB_CleanDCache_by_Addr` uses "DCCIMVAC"? Let me think. In CMSIS 5 cmsis_cm7.h:

```c
__STATIC_INLINE void SCB_CleanDCache_by_Addr (uint32_t *addr, int32_t dsize)
{
  ...
  "dccimvac r1, [r0] \n" ??? 
```
I believe SCB_CleanDCache_by_Addr uses DCCIMVAC as well in some versions (because implementing clean-only correctly is trickier), and SCB_InvalidateDCache_by_Addr uses DCIMVAC. Hmm. Actually I recall:
- SCB_CleanDCache_by_Addr → uses `DCCIMVAC`? In CMSIS 5.x there was a change: "SCB_CleanDCache_by_Addr" previously used DCCMVAC... I'm not certain. I'll mention the instruction names as "typically DCCMVAC/DCCIMVAC/DCIMVAC" without asserting exact mapping per function, or say "(clean = DCCMVAC/DCCIMVAC, invalidate = DCIMVAC, clean+invalidate = DCCIMVAC)". Safer: mention them as the underlying ops generally. I'll keep it light.

I'll also mention the important detail that CMSIS's by-addr helpers require the *size* argument in bytes and that they internally handle alignment by rounding to cache lines — hence the alignment/padding requirement.

Length: moderately detailed but organized. Use code blocks. Let's write.

Also worth adding a short "why intermittent" explanation and "how to prove it" (disable DCache → symptom disappears; or read RAM directly via debugger memory view / disable cache while halted).

One more: STM32H7 HAL: there are helper functions in some packages? e.g., `HAL_DMA` doesn't do cache ops. Also ST's `stm32h7xx_hal_cache.c`? There's `HAL_ICACHE_Enable`, `HAL_DCACHE_Enable`. Not maintenance per-address. OK.

Also mention: on dual-core H7 (H745/H755), M7 and M4 don't snoop each other either; plus IPC.

Write the answer.
</thinking>

## Why it happens

The Cortex‑M7 D‑cache on the STM32H7 is **not coherent with the DMA**. There is no ACE/snoop path between DMA1/DMA2 (or BDMA) and the CPU's cache — the DMA is just another AXI/AHB bus master that reads and writes *main memory*. AXI SRAM is mapped as Normal, Write‑Back, Read/Write‑Allocate memory, so both the CPU and the DMA believe they own their own private copy:

**TX (stale bytes on the wire)**
`memcpy(tx_buf, ...)` / `sprintf()` leaves **dirty cache lines**; the dirty data has not been written back to AXI SRAM yet. When you enable the UART DMA, the DMA reads AXI SRAM, which still holds the previous content (often zeros from `.bss`, or the previous packet). The CPU "sees" the new data because it hits its own cache. Only when a line is evicted (or the cache is cleaned) does the real memory get updated — which is why the symptom is intermittent and depends on buffer size, traffic, and how full the 16 KB cache happens to be.

**RX (stale bytes in your buffer)**
Two distinct failure modes:

1. The DMA writes RAM, but the CPU already has **clean lines** for those addresses from an earlier read (zero‑initialisation, previous packet, or just reading one byte — a linefill pulls in the whole **32‑byte** line). After the transfer the CPU reads the *cached* stale bytes, never the freshly DMA'd ones.
2. Worse: if the RX buffer has **dirty** lines when the DMA writes them, a later eviction writes the old bytes *back over* the received data. The DMA data silently disappears and the corruption propagates.

Because a cache line is 32 bytes on Cortex‑M7, partial‑line sharing makes this even worse (neighbouring variables get clobbered by invalidate, or RX and TX data live in the same line).

---

## The exact calls

Cache maintenance is always named relative to the **CPU ↔ memory** direction:

| Path | When | Operation | Effect |
|---|---|---|---|
| TX | after CPU fills buffer, **before** DMA start | **Clean** (`DCCMVAC`) | write dirty lines back, keep them valid |
| RX | **before** DMA start | **Clean+Invalidate** | kill stale dirty lines so they can't be written back over DMA data |
| RX | after DMA complete, **before** CPU reads | **Invalidate** (`DCIMVAC`) | discard stale clean lines so CPU re-fetches RAM |

CMSIS prototypes (`cmsis_cm7.h`, size argument is **in bytes**):

```c
void SCB_CleanDCache_by_Addr          (uint32_t *addr, int32_t dsize);
void SCB_InvalidateDCache_by_Addr     (uint32_t *addr, int32_t dsize);
void SCB_CleanInvalidateDCache_by_Addr(uint32_t *addr, int32_t dsize);
```

### Buffer declaration — this is mandatory, not cosmetic

```c
#define CL            32U                                  /* Cortex-M7 D-cache line = 32 B */
#define UP(x)         (((x) + (CL-1U)) & ~(CL-1U))
#define DN(x)         (((x)) & ~(CL-1U))

/* AXI SRAM (D1, 0x24000000-0x2407FFFF) - reachable by DMA1/2.
   NOT DTCM (0x2000_0000): the DMA masters cannot reach TCM at all. */
__attribute__((aligned(32))) static uint8_t tx_buf[512 + 32];  /* + pad line */
__attribute__((aligned(32))) static uint8_t rx_buf[512 + 32];
```

### TX

```c
void uart_send(const uint8_t *src, uint16_t len)
{
    memcpy(tx_buf, src, len);

    /* push CPU's dirty lines out to AXI SRAM so the DMA master sees them */
    SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, (int32_t)UP(len));
    __DSB();          /* write-backs retired/observed before the DMA is started */
    __ISB();

    HAL_UART_Transmit_DMA(&huart1, tx_buf, len);   /* only now hand over */
}
```

(`SCB_CleanInvalidateDCache_by_Addr()` also works and is what ST's examples use when a buffer is used in both directions.)

### RX

```c
/* --- once, before arming the receiver --- */
SCB_CleanInvalidateDCache_by_Addr((uint32_t *)rx_buf, (int32_t)UP(rx_len));
__DSB();
HAL_UART_Receive_DMA(&huart1, rx_buf, rx_len);      /* or start circular mode */

/* --- in the DMA complete (or half-complete) callback, BEFORE touching data --- */
void HAL_UART_RxCpltCallback(UART_HandleTypeDef *h)
{
    SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, (int32_t)UP(rx_len));
    __DSB();

    parse_frame(rx_buf, rx_len);        /* now reads real RAM, not stale cache */
}
```

For **circular / ping‑pong** RX, invalidate only the half that just completed (offset `0..len/2` or `len/2..len` in the HT/TC callbacks), and never invalidate the half the DMA is currently writing.

If you don't want to reason about addresses at all, the blunt-but-correct fallback is the whole‑cache form: `SCB_CleanDCache()`, `SCB_InvalidateDCache()`, `SCB_CleanInvalidateDCache()` (from `SCB_EnableDCache()`'s header) — expensive, and it must not be done while a DMA is writing memory you still need.

---

## Buffer requirements you must honour

1. **Location:** AXI SRAM (`0x2400_0000`, D1), or SRAM1/2/3 / backup SRAM as the peripheral allows. **DTCM/ITCM is off‑limits to DMA1/DMA2/BDMA** — putting buffers there to "escape" the cache gives you a bus fault/hang instead.
2. **32‑byte alignment** of every DMA buffer start address. The CMSIS by‑address helpers round the address *down* and the size *up* to cache‑line boundaries, so an unaligned buffer means you also maintain (and for invalidate, **discard**) the neighbour's dirty data.
3. **Round the maintained size up to a multiple of 32** (`UP(len)`), and pad the array so that rounding up doesn't run past the end of the object.
4. **No line‑sharing:** nothing else the CPU writes frequently (flags, counters, sequence numbers, RTOS objects) may live in the first or last 32‑byte line of a DMA buffer. Keep TX and RX buffers in different lines, with padding.
5. **Ownership:** don't re‑fill a TX buffer until the DMA‑complete/interrupt says the DMA is done, otherwise you race with the controller reading it.
6. **`volatile`** on the length/flag variables used for handshake (and read the received length *after* the invalidate), plus `__DSB()` before enabling DMA so the maintenance ops complete first.

## Better long‑term option

If throughput allows, use the **MPU to map the DMA buffers as Non‑cacheable** (Normal, Outer/Inner Non‑cacheable, e.g. a 32 KB region covering a dedicated RAM block, region size = alignment). Then no cache maintenance is needed anywhere and the whole class of bug disappears; you pay only on accesses to that block. This is the usual recommendation for modest‑rate peripherals (UART, I²C, small SPI); keep explicit clean/invalidate for bulk DMA (SPI DMA, LTDC, ETH) where you want cache speed.

**Quick confirmation of the diagnosis:** disable the D‑Cache (`SCB_DisableDCache()`) — if the stale‑data symptoms vanish, it is exactly this coherency problem, not a UART/DMA bug.