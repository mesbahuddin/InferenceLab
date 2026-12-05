<thinking>
The user asks about STM32H7 Cortex-M7 with DCache on, DMA in AXI SRAM, stale received data and old transmitted data. Need to explain cache coherency issue: DMA and CPU both access same memory; D-cache is not coherent with DMA (no hardware coherency on Cortex-M7 / H7). Two directions:

1. TX: CPU writes buffer, data sits in dirty cache lines, not written back to AXI SRAM. DMA reads from AXI SRAM → transmits old/stale data. Fix: clean (write back + invalidate) the TX buffer before starting the DMA, i.e. SCB_CleanDCache_by_Addr / SCB_CleanInvalidateDCache_by_Addr on the buffer. Also must invalidate after? For TX, clean is enough; but many use SCB_CleanInvalidateDCache_by_Addr to be safe. Actually the canonical is clean for TX before starting DMA. Also important: after the DMA finished, if CPU writes again, fine.

2. RX: DMA writes into AXI SRAM, but CPU may have stale cache lines for that region; reading gives old cached data. Fix: invalidate the RX buffer's cache lines before/when the DMA writes — i.e., invalidate the receive buffer before starting DMA (so no stale lines), and invalidate again after the DMA completes (after DMA done, before CPU reads). Careful: invalidating discards dirty data — for RX buffer that's fine since CPU shouldn't have dirty data there; but must ensure the RX buffer lines are clean first or you lose nothing important. Also the classic approach: invalidate before starting DMA to avoid the CPU later re-populating stale lines while DMA in flight; after DMA completes, invalidate again (because CPU might have prefetched lines during transfer, or lines were cached before). Actually the standard safe pattern: clean+invalidate before starting DMA (to be safe about any dirty lines), then after DMA completes, invalidate.

Hmm. Let's be precise about the CMSIS functions:

- SCB_CleanInvalidateDCache_by_Addr(int32_t *addr, int32_t dsize) — clean and invalidate by address.
- SCB_CleanDCache_by_Addr(int32_t *addr, int32_t dsize) — clean.
- SCB_InvalidateDCache_by_Addr(int32_t *addr, int32_t dsize) — invalidate.

These operate on D-cache by address, align down to 32-byte line boundaries and round size up, so buffers must be aligned to 32 bytes and length a multiple of 32 bytes (otherwise neighboring variables sharing a cache line get collaterally cleaned/invalidated — which can corrupt data, e.g., invalidating a dirty line of an adjacent variable loses writes). So requirement: buffer start 32-byte aligned, size multiple of 32 bytes. Typically use `__attribute__((aligned(32)))` and a struct with padding, or define sizes rounded up to 32. Also note the "dsize" parameter semantics differ between CMSIS versions: in older CMSIS (CMSIS 4 / Core_A?), the size was in words... Actually historically SCB_CleanDCache_by_Addr takes dsize in bytes in CMSIS 5, but there was a known issue where the implementation rounds up to cache line. Let me just say: pass byte size, and note that the function rounds down the start address and up the end address to cache-line granularity, so the whole 32-byte blocks touched must be exclusively owned by the DMA buffer.

Also mention: on H7, the DCache is a Harvard-ish? No—M7 has separate I and D caches but unified? Cortex-M7 has separate instruction and data caches; the D-cache is VIPT... Actually M7 D-cache is 4-way, VIPT, 32-byte lines, up to 64KB. H7 has 16KB D-cache. Also mention MPU could be used to mark the DMA buffer region as non-cacheable (Normal memory, Outer/Inner non-cacheable, shareable) as alternative fix — but question specifically asks for cache maintenance calls.

Also should mention the AXI SRAM (D1 domain, 0x24000000) is cacheable by default; the DMA (DMA1/DMA2 in D1 domain, BDMA in D3) accesses via bus matrix and is not coherent. Note also that BDMA and DMA1/2 on H7 can access AXI SRAM; the DCache is per-core and no snoop.

Also mention pitfalls:
- The DMA must be complete before invalidating RX (don't invalidate while DMA writing → data loss / DMA writing to lines that then get written back? Actually invalidate discards; and DMA continues writing to SRAM, then CPU reading gets DMA data — fine — but if the CPU later writes back a stale clean? No, invalidate doesn't write back. The risk is CPU re-reading/populating lines during the transfer → stale again. So invalidate both before and after.)
- Also need to ensure the "after RX DMA completes" is after the DMA done interrupt / transfer complete event, and after disabling/halting DMA if needed.
- Also for double-buffering / circular mode: invalidate the half not currently being written; careful with line-sharing between the two halves — pad so each buffer is 32-byte aligned and multiples of 32.
- Also for TX: clean before starting DMA; if the buffer is re-used after DMA completes and CPU writes again, fine. But careful: if you clean TX buffer and then the DMA is running while CPU writes into it (streaming), the CPU writes could be evicted → corruption. So don't have CPU write to TX buffer while DMA reads it.
- Also mention the alternative: SCB_CleanInvalidateDCache_by_Addr for TX is safe and often used.
- Note also HAL functions: HAL_DeInit etc. Also `__HAL_DMA...`? The question asks for exact CMSIS calls.
- Also mention that if using interrupts, the invalidate should be done in the ISR or before reading, and also consider that the DMA may still be writing — use the transfer-complete callback and ensure FIFO/DMAMUX flushed (e.g., for UART DMA, wait for DMA done, not UART TC).
- Also mention "CleanInvalidateDCache_by_Addr requires the D-cache to be enabled; calls are no-ops if disabled" — actually in CMSIS, if SCB->CCR not set, functions... The CMSIS implementation for M7 checks? Let's just note cache must be enabled (SCB_EnableDCache) for these to matter.

Also: the DCache on M7 has a hardware "write-through/no-write-allocate"? By default Cortex-M7 D-cache is write-back, write-allocate? Actually Cortex-M7 D-cache default behavior: write-back and write-allocate? The M7 TRM: "The default cache policy is write-back, write and no write-allocate"? Let me recall. Cortex-M7 (r0p3) L1 D-cache: configurable per-region via MPU, but the global default for normal memory is write-back, write-allocate? Hmm. ARM TRM for Cortex-M7 states the cache supports write-through and write-back; the default policy for normal memory when MPU is disabled... Actually with MPU disabled, all memory is Normal, and the cache policy default is write-back with write-and-allocate? I think there's a known detail: Cortex-M7 D-cache default is write-back, write-allocate for normal memory. But some sources say "write-through, no write allocate" is the default for the M7's cache? Let me think about known STM32H7 behavior: On H7, if you write to a buffer with cache enabled and then read via DMA without cleaning, DMA sees stale data — that's the classic symptom, which implies write-back (dirty lines not written to RAM). So default is write-back. Yes — the classic H7 DMA/cache problem is exactly because of write-back caching. Good, so I'll say D-cache is write-back by default, so dirty lines linger.

Hmm, careful: Cortex-M7 TRM says default cacheable policy for normal memory: "Write-Back, Write and Write-Allocate"? I'll say write-back (write-allocate) to be safe but hedge: "write-back by default".

Also note: on M7 there's also the possibility that the buffer was previously read into cache (stale lines) → RX issue.

Let me also mention that SCB_CleanDCache_by_Addr etc. are in cmsis.h / core_cm7.h and take (int32_t *addr, int32_t dsize) where dsize is bytes; note that some older CMSIS versions had a bug where dsize was interpreted... I recall a known issue: in CMSIS 4 for Cortex-A? Not needed. But there is a well-known gotcha: `SCB_CleanDCache_by_Addr` rounds the address down to a 32-byte boundary and the size up, so passing a non-aligned buffer can clean/invalidate adjacent data. Also `SCB_InvalidateDCache_by_Addr` on a dirty line discards writes — dangerous.

Also mention: the "size" argument semantics — in CMSIS 5, `SCB_CleanDCache_by_Addr(int32_t *addr, int32_t dsize)` where dsize is in bytes. Fine.

Also mention alternative: place DMA buffers in a non-cacheable region via MPU (e.g., configure SRAM region as Device/Normal non-cacheable, or use D2 SRAM? no, still cacheable). Or use `__attribute__((section(".non_cacheable")))` with MPU setup. Also mention H7 has no hardware coherency (unlike some other vendors). Also mention the "MDMA" etc.

Also mention: for the RX side, another subtlety — the CPU might speculatively prefetch/read the RX buffer region during DMA, repopulating stale lines; so invalidate after completion is mandatory; invalidating before start prevents stale lines from being present. Also consider using `__DSB()`/barriers? The CMSIS functions include DSB/ISB? SCB_CleanInvalidateDCache_by_Addr ends with DSB? Let me recall implementation: it does the MCR loops then `__DSB()`? In CMSIS core_cm7.h, the function `SCB_CleanDCache_by_Addr` ends with... I believe there is `__DSB(); __ISB();`? Hmm. Actually in CMSIS 5 core_cm7.h:

```c
__STATIC_INLINE void SCB_CleanDCache_by_Addr (int32_t *addr, int32_t dsize)
{
  register  int32_t end;
  register  int32_t line;
  register  int32_t op;

  /* Load DCSCR */
  __ASM volatile ("MRC p15, 0, %0, c7, c10, 1" : "=r" (op));

  /* If DCSCR is non-zero data cache is enabled */
  if (op) {
    ...
    __ASM volatile ("DSB" ::: "memory");
    __ASM volatile ("ISB" ::: "memory");
  }
}
```

Something like that. I'll mention adding `__DSB()` isn't strictly needed since CMSIS does it, but for safety when ordering against DMA register writes, a `__DSB()` before writing the DMA start register can help ensure the cache clean completes before the DMA engine reads memory. Actually the DSB in CMSIS ensures completion of the cache maintenance ops before subsequent instructions. Good practice: `SCB_CleanDCache_by_Addr(...); __DSB();` then start DMA. I'll mention it as a belt-and-braces note.

Let me structure the answer:

1. Root cause: no hardware cache coherency between D-cache and DMA on Cortex-M7/H7. D-cache is write-back; DMA snoops nothing. Two failure modes:
   - TX: dirty lines in D-cache for TX buffer; DMA reads AXI SRAM which still holds old contents → transmits stale/old bytes. Also if the TX buffer region was never touched, SRAM has power-on/garbage.
   - RX: DMA writes AXI SRAM directly; the D-cache may hold stale lines for that region (from a previous read of the buffer, or from prefetch during the transfer) → CPU reads old data ("stale"). Also the classic "first byte(s) missing" or "second call returns previous data".
   - Also note it's not a DMA bug nor an ordering bug; it's purely the cache. And note that it's intermittent because it depends on whether the lines happen to be resident/dirty.
   - Note AXI SRAM (0x2400_0000, D1) is cached; also note that the Cortex-M7's cache is per-core and the DMA1/DMA2/BDMA masters have no snoop path. (Unlike e.g. some SoCs with ACE/IO coherency.)

2. Requirements on buffers:
   - 32-byte aligned start, size a multiple of 32 bytes (cache line = 32 B on M7). Otherwise the maintenance ops round out to line granularity and touch neighboring variables → collateral invalidation can silently discard dirty data of an adjacent variable (RX buffer) or leave it clean... Actually cleaning a neighbor is harmless; invalidating a neighbor loses its writes. So: pad buffers.
   - Each buffer must own its cache lines exclusively: don't share a 32-B line between a TX buffer and an RX buffer, or between the two halves of a circular/double-buffered RX buffer.
   - Don't let the CPU write the TX buffer while the TX DMA is reading it (clean/invalidate then hands off ownership).
   - Do maintenance at the right times: clean TX before arming DMA; invalidate RX before arming (optional but recommended) and after completion (mandatory) before the CPU reads.
   - Ensure D-cache is enabled consistently and the buffers are in a cacheable region; if you use MPU non-cacheable attributes, skip maintenance.
   - If using HAL, put buffers in a dedicated section, e.g. `.dmabuffer` with alignment, and don't let the linker put other variables there.

3. Exact CMSIS calls:

TX:
```c
/* buffer must be 32-byte aligned, length rounded up to 32 bytes */
SCB_CleanDCache_by_Addr((int32_t *)tx_buf, TX_BUF_SIZE);   /* write back dirty lines */
__DSB();                                                     /* ensure clean completed */
HAL_UART_Transmit_DMA(&huart1, tx_buf, TX_BUF_SIZE);
```
Optionally SCB_CleanInvalidateDCache_by_Addr for TX (harmless, and protects if buffer is later re-filled by CPU—actually invalidate after clean is fine and makes subsequent CPU reads see RAM). I'd recommend CleanInvalidate for TX too, since it also removes stale lines so that later CPU reads of the buffer get the DMA'd/actual content. Hmm—for TX, cleaning is sufficient and safest. Many use CleanInvalidate. I'll present Clean as primary and note CleanInvalidate is acceptable/often used.

RX:
```c
/* before arming */
SCB_InvalidateDCache_by_Addr((int32_t *)rx_buf, RX_BUF_SIZE);   /* drop any stale lines */
HAL_UART_Receive_DMA(&huart1, rx_buf, RX_BUF_SIZE);

/* in the RxCplt callback / after DMA done, BEFORE reading rx_buf */
SCB_InvalidateDCache_by_Addr((int32_t *)rx_buf, RX_BUF_SIZE);
process(rx_buf, n);
```
Note: invalidate (not clean) on RX — never clean the RX buffer, or you'd write stale CPU-side contents over what the DMA just put in RAM. That's a key point: `SCB_CleanDCache_by_Addr` on the RX buffer before DMA would corrupt the incoming data (write-back of stale lines). And `SCB_CleanInvalidateDCache_by_Addr` on RX before start is also dangerous for the same reason if the buffer contains dirty CPU-written data — it would push stale data to RAM. So for RX: invalidate only, and only when you know the buffer holds nothing the CPU needs. Hmm, but in double-buffer/circular mode with a buffer that the CPU previously filled? Typically not.

Wait, careful: there's a subtlety — invalidating a dirty line on RX discards CPU writes. If the RX buffer is only ever written by DMA, there are no CPU writes to lose, so invalidate is safe. But if the CPU has dirty lines there (e.g., it once wrote to it), you lose them — which is fine/desired for a pure RX buffer.

Also mention that if using `SCB_InvalidateDCache_by_Addr` before arming: it's needed because stale lines could be re-populated... Actually the sequence: CPU reads rx_buf (stale lines cached) → DMA writes RAM → CPU reads rx_buf, hits stale cache lines → gets old data. So invalidating before arming isn't strictly needed if you invalidate after completion. The essential one is after completion. But invalidating before start is a common belt-and-braces (and helps if CPU reads/prefetches during transfer? prefetch doesn't populate D-cache lines... M7 D-cache does have a prefetch? Cortex-M7 has an instruction prefetch and the D-cache... I believe M7's D-cache does not do demand prefetch beyond the line, but speculative reads can occur due to the out-of-order engine / write buffer. Anyway, invalidate after completion is the mandatory one.) I'll say: after-completion invalidate is mandatory; pre-arm invalidate is recommended hygiene (and required if the CPU might touch the buffer during the transfer, e.g., in a streaming/idle-line scheme where you check the buffer).

Also note the HAL/LL nuance: for UART with DMA in circular mode + IDLE interrupt, you invalidate the region(s) you're about to consume, in the ISR, after checking the DMANDTR to know how many bytes were written; and you must not invalidate the part the DMA is currently filling.

Also mention alternative fix (better for streaming): MPU-mark the DMA buffer region Non-cacheable (Normal memory, Inner+Outer Non-cacheable, or shareable + non-cacheable), e.g.:

```c
MPU_Region_InitTypeDef m = {0};
m.Enable = MPU_REGION_ENABLE;
m.Number = MPU_REGION_NUMBER0;
m.BaseAddress = 0x24000000u;  /* or a slice of AXI SRAM */
m.Size = MPU_REGION_SIZE_64KB;
m.AccessField = MPU_ACCESS_...;
m.Attributes = MPU_REGION_ATTRIBUTES? 
```
Hmm, HAL's MPU_Region_InitTypeDef has fields: Enable, Number, BaseAddress, Size, SubRegionDisable, AccessField, TypeExtField, IsShareable, IsCacheable, IsBufferable. For non-cacheable: TypeExtField = MPU_TEX_LEVEL1? Common config: TEX=1, IsCacheable=DISABLE, IsBufferable=DISABLE, IsShareable=DISABLE → Normal, non-cacheable, non-bufferable? Hmm, TEX=1, C=0, B=0 gives Normal memory? Let's recall MAIR: For Normal memory, TEX=0b000 with... Standard mapping: TEX=1, C=0, B=0 → Normal, Outer/Inner Non-cacheable, no write buffer? Actually TEX=100b (0x4) with S=0 gives "Normal memory, outer and inner non-cacheable"? Let me recall ARMv7-M MPU attribute encoding:

TEX | C | B | Shareable | Memory type
000 0 0 ... Normal, Inner/Outer Non-cacheable? Hmm. The table (ARMv7-M ARM, B3.5.2?):
- TEX=000, C=0, B=0: Normal memory, shareable=0 → "Normal, Inner/Outer Write-Through? " Hmm.

Known table:
TEX=0b000:
  C=0,B=0 → Normal memory, Inner and Outer Write-Back? no...
Let me recall the actual ARMv7-M table (Table B3-9 "MAIR attributes"?) Hmm, this is getting deep. The common STM32H7 recipe found in app notes (AN4838? no; it's "STM32H7 cacheability" — actually AN4646? The relevant is "DM00298098"? ) Common code:

```c
static void MPU_Config(void)
{
  MPU_Region_InitTypeDef MPU_InitStruct;
  HAL_MPU_Disable();
  MPU_InitStruct.Enable           = MPU_REGION_ENABLE;
  MPU_InitStruct.Number           = MPU_REGION_NUMBER0;
  MPU_InitStruct.BaseAddress      = 0x24000000;
  MPU_InitStruct.Size             = MPU_REGION_SIZE_512KB;
  MPU_InitStruct.SubRegionDisable = 0x00;
  MPU_InitStruct.TypeExtField     = MPU_TEX_LEVEL1;
  MPU_InitStruct.AccessPermission = MPU_REGION_FULL_ACCESS;
  MPU_InitStruct.DisableExec      = MPU_INSTRUCTION_ACCESS_ENABLE;
  MPU_InitStruct.IsShareable      = MPU_ACCESS_SHAREABLE;
  MPU_InitStruct.IsCacheable      = MPU_ACCESS_NOT_CACHEABLE;
  MPU_InitStruct.IsBufferable     = MPU_ACCESS_NOT_BUFFERABLE;
  HAL_MPU_ConfigRegion(&MPU_InitStruct);
  HAL_MPU_Enable(MPU_PRIVILEGED_DEFAULT);
}
```
Yes, that's the classic snippet (TEX_LEVEL1, shareable, not cacheable, not bufferable) used for DMA buffers on H7. I can mention it briefly as the alternative, but the question asks specifically for cache maintenance calls. I'll mention it as an aside with the note that it's often the better long-term fix for streaming, and note the alignment/size requirement disappears.

I should also mention the "size" argument gotcha in CMSIS: `SCB_CleanDCache_by_Addr` etc. take the size in bytes and internally align; also note that some CMSIS versions' `SCB_InvalidateDCache_by_Addr` had a `dsize` in bytes. And note `SCB_CleanInvalidateDCache_by_Addr` exists in CMSIS 5 (core_cm7.h) — available since CMSIS 4? It's present in CMSIS 5. Fine.

Also mention: if buffers are in CCM/DTCM (0x1000_0000 / 0x2000_0000 ITCM) — note DTCM is not accessible by DMA on H7! Important: DMA1/2 cannot access ITCM/DTCM on H7 (they're core-local, TCM not on the bus for masters... actually DMA can't access TCM). So buffers must be in AXI SRAM/AHB SRAM. Might mention as an aside but not essential. Could mention that a common "fix" of putting buffers in SRAM4 (0x3000_0000, D3, accessible only via... ) hmm. Skip or brief.

Also mention that the same applies to other peripherals with DMA and to ETH etc.

Let me also address: "Received data is sometimes stale and transmitted data sometimes old" — explain the two directions clearly, plus why "sometimes": depends on whether the relevant cache lines happen to be resident and dirty/clean at the moment; and on whether the compiler/CPU happened to touch the buffer.

I should also mention that HAL_UART_Transmit_DMA doesn't do any cache maintenance, and that `HAL_UART_Receive_DMA` in newer HAL versions... no, HAL doesn't. (Some vendors' HAL for other series do.) Also note that the `HAL_UARTEx_ReceiveToIdle_DMA` has the same issue.

Also there's a subtlety: HAL_UART_Transmit_DMA with UART in 8-bit mode; the DMA reads bytes. Fine.

Another subtlety: after TX DMA completes, if you want to immediately reuse/re-fill the buffer, no maintenance needed. But if the TX DMA is aborted/stopped mid-transfer and the buffer is re-read by CPU, no issue.

One more: the RX invalidate must happen after the DMA has fully finished writing (including the last byte in the FIFO/F3), i.e., use the DMA transfer complete (TC) interrupt, not just the UART IDLE. And for circular mode, use the half/complete callbacks with proper NDTR computation, and invalidate only the completed region — but since cache lines are 32 B, you must round to line boundaries and ensure the buffer's line ownership is clean.

Let me write out code with a concrete example including the alignment/padding requirement.

```c
#include "cmsis_compiler.h" /* or core_cm7.h via stm32h7xx.h */

#define CACHE_LINE 32u

#define RX_BUF_SZ 256u   /* must be a multiple of 32 */
#define TX_BUF_SZ 256u

__ALIGNED(32) static uint8_t rx_buf[RX_BUF_SZ];
__ALIGNED(32) static uint8_t tx_buf[TX_BUF_SZ];

/* compile-time guard */
_Static_assert((RX_BUF_SZ % CACHE_LINE) == 0, "RX buffer not cache-line sized");
_Static_assert((TX_BUF_SZ % CACHE_LINE) == 0, "TX buffer not cache-line sized");
```

Note `__ALIGNED(32)` is the CMSIS macro (`__ALIGNED(x)` → `__attribute__((aligned(x)))`). Also can use `__attribute__((aligned(32)))`.

TX path:
```c
static void uart_send(const uint8_t *data, uint16_t len)
{
    memcpy(tx_buf, data, len);
    /* 1. push any dirty lines out to AXI SRAM so the DMA master sees them */
    SCB_CleanDCache_by_Addr((int32_t *)tx_buf, TX_BUF_SZ);   /* or len rounded up to 32 */
    __DSB();                                                 /* maintenance completed */
    /* 2. hand the buffer to the DMA */
    HAL_UART_Transmit_DMA(&huart1, tx_buf, len);
}
```
Note: pass the full buffer size (rounded up) rather than `len`, because the line containing the last byte may extend beyond `len` — passing len rounds up anyway inside CMSIS (it aligns end address up), so equivalent. Actually CMSIS aligns: start aligned down, end = start + size aligned up. So passing len is fine and it will include the partial line. But it's cleaner to pass the padded size. I'll note that CMSIS rounds out to line boundaries so passing `len` also cleans the trailing partial line — which is exactly why neighbors must not share lines.

Hmm: careful. If len is not a multiple of 32 and the buffer is 32-aligned, then rounding up touches only within the buffer if the buffer size is a multiple of 32 and len <= size. Good. If len > size... bug. Fine.

RX path:
```c
void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart)
{
    if (huart->Instance == USART1) {
        /* 1. throw away any stale copies the M7 may hold */
        SCB_InvalidateDCache_by_Addr((int32_t *)rx_buf, RX_BUF_SZ);
        __DSB();  /* not required; CMSIS already ends with DSB/ISB */
        /* 2. now it is safe to read */
        handle(rx_buf, RX_BUF_SZ);
        /* 3. re-arm */
        HAL_UART_Receive_DMA(&huart1, rx_buf, RX_BUF_SZ);
    }
}
```
And before the first arming:
```c
SCB_InvalidateDCache_by_Addr((int32_t *)rx_buf, RX_BUF_SZ);
HAL_UART_Receive_DMA(&huart1, rx_buf, RX_BUF_SZ);
```

Also mention: never `SCB_CleanDCache_by_Addr` on an RX buffer while DMA owns it — you'd write stale bytes back over the received data (a subtle, rarer bug).

Also mention `SCB_CleanInvalidateDCache_by_Addr` for TX if you also want the CPU to subsequently read back what's in RAM; and it's the safe choice when you're unsure.

Also mention the "requirement on buffers": 32-byte alignment and size multiple of 32, exclusive line ownership, and put them in a dedicated section if you want to guarantee no neighbors:

```c
__attribute__((aligned(32), section(".dma_buffers"))) 
```
Not strictly needed if you pad, but nice.

Also mention: the D-cache maintenance ops by MVA require the D-cache enabled and are no-ops/undefined if... They check DCSCR? The CMSIS implementation checks if the cache is enabled. Fine.

Also mention that if you use `SCB_EnableDCache()` before DMA init, all good.

Also mention the "sometimes" nature and the debug trick: disable the D-cache (SCB_DisableDCache()) to confirm the diagnosis.

I'll also note the H7 specific: AXI SRAM at 0x24000000..0x2407FFFF is in D1 and is cached by the M7 D-cache; DMA1/DMA2 (D1) and BDMA access it through the bus matrix with no snoop into the M7's D-cache. Also note that DMA cannot see the CPU's write buffer, hence DSB.

Let me also mention: on H7 there is also the "DCMI/ETH" etc. Not needed.

One more consideration: "Received data is sometimes stale" could also be caused by not invalidating and the CPU reading the buffer while DMA in flight (race) — but the question frames it as cache. I'll focus on cache but note the ordering point (invalidate after completion, not during).

I'll write the answer with headings, concise but complete. Include a summary table maybe. Length: medium-long, technical. Use code blocks.

Let me make sure about the exact CMSIS function signatures and names in CMSIS 5 core_cm7.h:

- `void SCB_CleanDCache_by_Addr (int32_t *addr, int32_t dsize);`
- `void SCB_CleanInvalidateDCache_by_Addr (int32_t *addr, int32_t dsize);`
- `void SCB_InvalidateDCache_by_Addr (int32_t *addr, int32_t dsize);`
- `void SCB_EnableDCache(void);`, `SCB_DisableDCache(void)`, `SCB_CleanDCache(void)`, `SCB_InvalidateDCache(void)`.
- Also `SCB_EnableICache()`.

Yes. And `__DSB()`, `__ISB()` from cmsis_compiler.h.

Also there's `SCB_CleanInvalidateDCache_by_Addr` requires CMSIS >= 4? It exists in CMSIS 5. Note: In older CMSIS (e.g. some STM32H7 early CMSIS), `SCB_CleanInvalidateDCache_by_Addr` was missing; workaround `SCB_CleanDCache_by_Addr` + `SCB_InvalidateDCache_by_Addr`. I could mention that briefly. Probably unnecessary but a short note is fine.

Write it.

Also note: the size parameter is `int32_t` in bytes; if your buffer is >2GB irrelevant. Fine.

I'll include a short note about "why the maintenance ops are by address, not by buffer object" and about the M7 line size = 32 bytes (D-cache), I-cache line = 32 bytes too.

Final structure:

1. Why it happens (no coherency; two failure modes; why intermittent; note AXI SRAM is cacheable, DMA1/2/BDMA have no snoop; HAL does nothing).
2. The rules for DMA buffers on H7 (alignment, size, line ownership, ownership handoff, timing).
3. Exact code: declarations + TX + RX (pre-arm and post-completion), plus circular/IDLE variant note.
4. What NOT to do (clean on RX; invalidate while DMA writing; invalidate a shared line; invalidate before the DMA TC interrupt).
5. Optional: MPU non-cacheable alternative; sanity check by disabling cache.

Keep it tight.
</thinking>

## Why it happens

On STM32H7 the Cortex‑M7 L1 D‑cache is **write‑back** and there is **no hardware coherency** between the core and any DMA master (DMA1, DMA2, BDMA, MDMA, ETH…). AXI SRAM (`0x2400_0000…0x2407_FFFF`, D1 domain) is mapped as *Normal, cacheable* memory, so:

* **TX direction (stale/old bytes sent):** the CPU fills `tx_buf`, the stores land in dirty D‑cache lines and are *not* pushed to AXI SRAM. The DMA engine reads AXI SRAM over the bus matrix, so it transmits whatever was in RAM before — old frame contents, or power‑on garbage if the buffer was never written.
* **RX direction (stale bytes received):** the DMA writes AXI SRAM directly, but the M7 may still hold clean/stale lines for that address range (from a previous read of the buffer, or from reads/prefetches during the transfer). The CPU load hits the cache and returns the *old* contents instead of the newly DMA'd bytes.

It is intermittent because it depends purely on whether the relevant 32‑byte lines happen to be resident and clean/dirty at that instant — not on the UART, the DMA, or ordering. Note that `HAL_UART_Transmit_DMA()` / `HAL_UART_Receive_DMA()` perform **no** cache maintenance at all.

Two secondary points: the D‑cache line on M7 is **32 bytes**, and the maintenance instructions operate by *address* with the start aligned **down** and the end aligned **up** to a line boundary — so any neighbour sharing those lines is collaterally affected.

## Rules the buffers must obey

1. Start address **32‑byte aligned**; length a **multiple of 32 bytes** (pad it). Otherwise the clean/invalidate touches adjacent variables.
2. Each DMA buffer must **own its cache lines exclusively** — never share a 32‑B line between an RX and TX buffer, or between the two halves of a circular/double‑buffered RX buffer.
3. **Ownership hand‑off:** don't let the CPU write `tx_buf` while the TX DMA is reading it, and don't let the CPU read the RX buffer while the DMA is filling it.
4. Do the maintenance at the right moment relative to the DMA *transfer‑complete* event (not the UART TC/IDLE flag alone), and make sure the clean has completed before arming the DMA (`DSB`).

## Exact CMSIS calls

```c
#include "stm32h7xx.h"          /* pulls in core_cm7.h / cmsis_compiler.h */

#define CACHE_LINE 32u
#define RX_SZ 256u              /* must be % 32 == 0 */
#define TX_SZ 256u              /* must be % 32 == 0 */

_Static_assert(RX_SZ % CACHE_LINE == 0 && TX_SZ % CACHE_LINE == 0,
               "DMA buffers must be cache-line sized");

__ALIGNED(32) static uint8_t rx_buf[RX_SZ];
__ALIGNED(32) static uint8_t tx_buf[TX_SZ];
```

**Transmit — CLEAN before arming the DMA:**

```c
static void uart_send(const uint8_t *data, uint16_t len)
{
    memcpy(tx_buf, data, len);

    /* push dirty lines back to AXI SRAM so the DMA master sees them */
    SCB_CleanDCache_by_Addr((int32_t *)tx_buf, TX_SZ);   /* or len, CMSIS rounds up */
    __DSB();                                            /* maintenance retired */

    HAL_UART_Transmit_DMA(&huart1, tx_buf, len);
}
```

`SCB_CleanInvalidateDCache_by_Addr()` is also acceptable for TX (and is what many codebases use blindly); `Clean` is the minimal, sufficient operation.

**Receive — INVALIDATE, and again after the transfer completes, before reading:**

```c
void uart_rx_start(void)
{
    /* drop any stale copies the core may hold */
    SCB_InvalidateDCache_by_Addr((int32_t *)rx_buf, RX_SZ);
    __DSB();
    HAL_UART_Receive_DMA(&huart1, rx_buf, RX_SZ);
}

void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart)   /* DMA TC, not UART TC */
{
    if (huart->Instance == USART1) {
        SCB_InvalidateDCache_by_Addr((int32_t *)rx_buf, RX_SZ);  /* mandatory */
        __DSB();
        uart_process(rx_buf, RX_SZ);                             /* now safe to read */
        HAL_UART_Receive_DMA(&huart1, rx_buf, RX_SZ);
    }
}
```

For circular / `HAL_UARTEx_ReceiveToIdle_DMA()` mode, compute the consumed region from `__HAL_DMA_GET_COUNTER()` and invalidate only the completed portion — which is only legal because each half is 32‑B aligned and a multiple of 32 bytes (rule 2).

## What not to do

* **Never `SCB_CleanDCache_by_Addr()` (or `Clean…`) on an RX buffer** while the DMA owns it — you write the CPU's stale copy back over the received data. That's a rarer but nastier bug.
* **Never invalidate while the DMA is still writing** the same lines: you lose bytes and can race the write‑back.
* Don't invalidate a shared line: `Invalidate` **discards** dirty data, so a neighbour variable packed into the same 32‑B block silently loses its writes.
* Older CMSIS revisions lack `SCB_CleanInvalidateDCache_by_Addr`; use `SCB_CleanDCache_by_Addr()` + `SCB_InvalidateDCache_by_Addr()` there.

## Alternatives / sanity check

* Long‑term, the cleaner fix for streaming DMA is to make the buffer region **non‑cacheable with the MPU** (one region over a slice of AXI SRAM: `TEX_LEVEL1`, `IsShareable = ENABLE`, `IsCacheable = DISABLE`, `IsBufferable = DISABLE`), then all the by‑address calls disappear. Cost: you lose caching for everything else in that region.
* Quick diagnosis: call `SCB_DisableDCache()` (and `SCB_DisableICache()`) at startup — if the symptoms vanish, it is exactly this coherency problem.
* Note DMA1/DMA2/BDMA on H7 cannot reach ITCM/DTCM, so the buffers must stay in AXI/AHB SRAM; you can't fix this by moving them into TCM.