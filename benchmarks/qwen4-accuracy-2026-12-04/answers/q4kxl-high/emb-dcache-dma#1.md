<thinking>
The user asks about STM32H7 Cortex-M7 with DCache on, DMA in AXI SRAM (D1 domain), stale RX data and old TX data. Need to explain: DCache is non-coherent with DMA on H7 (AXI master DMA doesn't snoop CPU cache; core is in write-back, write-allocate cache). Two problems:

1. TX: CPU writes buffer → data may sit in dirty cache lines, not written back to AXI SRAM. DMA reads stale RAM contents. Need clean (writeback+invalidate) the TX buffer before starting DMA.
2. RX: CPU reads buffer → lines cached. DMA writes into RAM (or invalidates), but CPU reads stale copy from cache. Need invalidate the RX buffer after DMA completes (and before reading). Also invalidate before starting DMA (after DMA writes, CPU might have stale lines from previous transfer) — actually the standard is: invalidate RX buffer before starting RX DMA (to drop any stale lines that might be re-written back later... actually invalidate before start is needed so that dirty lines aren't evicted after DMA and overwrite the DMA data — that's the more subtle one). Best practice: clean+invalidate both before start and invalidate after completion.

Also buffer alignment requirement: cache maintenance operates on whole 32-byte cache lines (DCACHE line = 32 bytes on Cortex-M7). Buffers must be aligned to 32 bytes (ideally 32-byte aligned, and length rounded up to multiple of 32) to avoid corrupting adjacent data — clean of an unaligned buffer would also write back dirty data of neighbours (harmless-ish) but invalidate could discard dirty data of neighbours (data loss) — that's the real hazard. So use `__ALIGNED(32)` / attribute((aligned(32))), pad buffers to multiple of cache line size, and don't put other variables in the same cache line (false sharing also with DMA writing partial lines). Also place buffers in a dedicated section, non-cacheable region alternative (MPU: mark region as Device/shareable or non-cacheable, write-through), or use MPU to disable caching for that SRAM region.

Exact CMSIS calls:

```c
SCB_CleanDCache_by_Addr((uint32_t *)txbuf, size);  // clean only needed
SCB_InvalidateDCache_by_Addr((uint32_t *)rxbuf, size);
```

Note: CMSIS functions require the address pointer as uint32_t* and size in bytes. CMSIS actually asserts alignment? In CMSIS, SCB_CleanDCache_by_Addr calls SCB_CleanDCache by computing... Let me recall: 

```c
__STATIC_INLINE void SCB_CleanDCache_by_Addr (uint32_t *addr, int32_t dsize)
{
  register uint32_t mva, line_end;
  __ASM volatile ("DMCS" : : ...);
}
```

Actually the implementation aligns down the start address to the cache line and rounds size up. Let me recall precisely:

```c
__STATIC_INLINE void SCB_CleanDCache_by_Addr (uint32_t * addr, int32_t dsize)
{
  __ASM volatile
  (
    "mov r0, %0, lsr #5            \n"
    "add r1, %0, %1, lsr #5        \n"
    "lsl r0, r0, #5                \n"
    "lsl r1, r1, #5                \n"
    "dmcs 0                        \n"
    ".wb                           \n"
    "dmcs 1                        \n"
  :: "r" (addr), "r" (dsize-1U) : "r0","r1");
}
```

So it rounds start down to 32-byte boundary and end up — meaning it operates on full lines regardless, which can touch neighbouring data. Hence the alignment requirement is critical: with invalidate on an unaligned buffer you can lose dirty data belonging to adjacent variables in the same line. Actually CMSIS by-addr functions do align outward, so unaligned use = potential corruption of neighbours.

Also note the DCBSW... Also mention `__DSB()` / barriers — CMSIS handles DSB internally (the ".wb" and DSB in DMCS). Also for HAL: HAL_UART_Transmit_DMA doesn't do cache maintenance automatically (unlike some other HALs / ETH). Note STM32H7 HAL has `HAL_DMAEx_...`? There's `SCB_CleanInvalidateDCache()`.

Also mention: for circular DMA RX (continuous), you must invalidate the buffer portion between receptions, and beware of the DMA writing into lines currently cached → data loss; standard approach: double-buffer/ping-pong with invalidate of the completed half after each half-complete interrupt; ensure CPU doesn't read the half while DMA is writing.

Also mention DCache line size 32 bytes for Cortex-M7 (STM32H7 has 32-byte lines, 16 KB DCache). Verify: yes, 32 bytes.

Also mention alternative: MPU region for DMA buffers as non-cacheable (Normal memory, shareable, or Device), or place buffers in SRAM4/D2 via a section, and use `__attribute__((section(".dma_buffers")))`.

Also mention: AHB SRAM vs AXI SRAM: On H7, DCache is coherent? No — the Cortex-M7 ACP (AXI Coherent Port) can snoop, but only if the DMA/AHB-SDMA is configured... Actually the ETH DMA and USB OTG HS have their own... The ACP allows the cache to be snooped by masters via ACP; but by default, DMA1/DMA2/BDMA are AHB masters through the multi-AHB bus matrix and are not coherent; ACP port is used for AHB-AP (debugger) and... Hmm. On STM32H7, the Cortex-M7 has an ACP slave port connected to the AHB matrix, allowing external AHB masters (e.g., DMA) to snoop the cache. But ST does not enable it generally? Let me think — In RM0455 (STM32H742/750), there's no mention of DMA snooping the cache; the memory management section explicitly says the caches are not coherent with DMA and recommends using MPU to make DMA buffers non-cacheable or performing cache maintenance. So indeed non-coherent by default. I should note that the ACP-based hardware coherency exists in principle but is not usable/enabled for the DMA on H7 (ST does not document/support it; and the DCache doesn't snoop DMA writes anyway — ACP is for external masters to snoop CPU writes, not for CPU to see DMA writes; you'd still need invalidate for RX). Actually even with ACP snooping enabled (which allows a master to trigger line evictions/writebacks on CPU writes), the CPU still holds stale lines for RX data — you'd need invalidate. So invalidate is always needed for RX. Good nuance but keep it brief. I might mention briefly that only the CPU→DMA direction could in principle be helped, and ST doesn't enable it, so do both.

Also, the "sometimes" nature: depends on whether lines happen to be evicted (evicted dirty lines get written back → works by luck), whether buffer was previously touched, whether it's in cache at all (if the buffer is small and untouched, it might not be cached → works). Explains intermittency. Also write-buffer / store buffer effects.

Also mention: DCache must be enabled; also the fact that Cortex-M7 D-cache is write-back write-allocate, no hardware coherency (no MESI), so no snoop.

Also the TX path detail: also need to clean before the DMA reads; and if using HAL_UART_Transmit_DMA in a loop re-using buffer, clean every time after CPU fills it. Also for TX, don't invalidate (would discard nothing dirty but could drop data? invalidate after cleaning is fine but unnecessary). Recommend `SCB_CleanDCache_by_Addr` for TX only — but if the CPU also reads the buffer afterwards... not needed.

Also mention ordering: after cleaning, the data is in RAM before DMA starts; DMA start register writes to peripheral are Device memory (non-cacheable) so no issue.

Also mention: if using HAL with `HAL_UART_Receive_DMA`, call `SCB_InvalidateDCache_by_Addr` after the complete callback (or after checking NDTR), and also invalidate before start to be safe.

Also mention the size rounding requirement: round size up to 32-byte multiple, and align the buffer start to 32 bytes; keep unrelated data out of those lines (use padding, or linker-placed section with 32-byte alignment).

Let me write code example:

```c
#define CACHELINE 32U

__ALIGNED(32) static uint8_t tx_buf[256];
__ALIGNED(32) static uint8_t rx_buf[256];

/* compile-time check */
static_assert((sizeof tx_buf % CACHELINE) == 0, "");

/* --- TX --- */
void uart_send(const uint8_t *data, uint16_t len)
{
    /* make sure the CPU's dirty lines reach AXI SRAM before DMA reads it */
    SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, len);   /* len rounded up to 32 */
    ...
    HAL_UART_Transmit_DMA(&huart1, tx_buf, len);
}
```

Better: show helper functions with alignment:

```c
static void dma_clean(void *addr, uint32_t size)
{
    uint32_t *a = ALIGN_DOWN((uint32_t)addr, CACHELINE);
    uint32_t  n = ALIGN_UP(((uint32_t)addr & (CACHELINE-1)) + size, CACHELINE);
    SCB_CleanDCache_by_Addr(a, (int32_t)n);
}
```

But since CMSIS already aligns outward, the helper is redundant — however it's good to make explicit that CMSIS aligns outward so buffer must be aligned so no neighbours are hit.

RX:

```c
/* before arming the DMA: drop any stale copies */
SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, RXBUFSZ);

HAL_UART_Receive_DMA(&huart1, rx_buf, RXBUFSZ);

/* in HAL_UART_RxCpltCallback, after DMA has fully released the buffer */
SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, rx_received);
process(rx_buf, rx_received);
```

For circular mode: invalidate the half you just consumed.

Also mention alternative: MPU non-cacheable region:

```c
MPU_Region_InitTypeDef mpu = {0};
mpu.Enable = MPU_REGION_ENABLE;
mpu.Number = MPU_REGION_NUMBER0;
mpu.BaseAddress = 0x24000000U;      /* D1 AXI SRAM */
mpu.Size = MPU_REGION_SIZE_32KB ...
mpu.Attributes = ... /* non-cacheable, normal memory */
```

In CMSIS for H7: `MPU->RBAR`, `MPU->RASR` with `MPU_RASR_TEX(0) | MPU_RASR_S | MPU_RASR_B | MPU_RASR_C(0)` — i.e., shareable normal non-cacheable. Or use `ARM_SQL...`. Simpler: mention `TEX=0, S=1, C=0, B=0` (Shareable Normal, non-cacheable) plus `MPU_HFNMIENA/DISDEF` bits as needed. Actually HAL: `HAL_MPU_Disable(); HAL_MPU_ConfigRegion(&mspi); HAL_MPU_Enable(MPU_PRIVILEGED_DEFAULT);`

Also mention DMA FIFO / direct mode not related.

Also mention: also for DMA reads of a buffer being written by CPU while DMA active → false sharing hazard; and note "one cache line per variable" or use separate aligned buffers.

Also mention memory barrier: SCB_CleanDCache_by_Addr includes DSB internally? Let's check CMSIS: 

```c
__STATIC_INLINE void SCB_CleanDCache_by_Addr (uint32_t *addr, int32_t dsize)
{
  register uint32_t mva;
  __ASM volatile
  (
    "mov  r0, %1            \n"
    "mov  r1, %2            \n"
    "subs r1, #1U           \n"
    "lsrs r0, r0, #5        \n"
    "lsrs r1, r1, #5        \n"
    "lsls r0, r0, #5        \n"
    "lsls r1, r1, #5        \n"
    "add  r1, r1, r0        \n"
    "dmbsy                  \n"
    "1:                     \n"
    "dmcs %0, [%1]          \n"  -- hmm not exactly
```

Real CMSIS 5 implementation:

```c
__STATIC_INLINE void SCB_CleanDCache_by_Addr (uint32_t * addr, int32_t dsize)
{
  __ASM volatile
  (
    "mov   r0, %0, lsr #5             \n"
    "add   r1, %0, %1, lsr #5         \n"
    "lsl   r0, r0, #5                 \n"
    "lsl   r1, r1, #5                 \n"
    "dmcs  0                          \n"
    ".wb                              \n"
    "dmcs  1                          \n"
    :: "r" (addr), "r" (dsize-1U) : "r0", "r1"
  );
}
```

Hmm, `dmcs` with the ".wb"? Actually DCIMSW/DCCSW are "Data cache clean by set/way". The `DMCS` instruction takes an address in a register? The DC* cache maintenance instructions by address: DCIMVAC, DCMVAC, DCMIVAC take a VA in Rd. The mnemonic in ARM asm is `DC CVA`, `DC IVAC`, `DC CVAC`... The `dmcs` might be a GNU-as alias. Anyway, CMSIS by-address functions do include DSB? The documentation says the caller should ensure ordering; typically add `__DSB()`/`__ISB()`. Actually many CMSIS versions include `dsb` in the InvalidateDCache_by_Addr? Let me not overclaim: I'll say CMSIS's by-addr operations don't guarantee the DSB ordering wrt subsequent DMA register writes on all revisions, so a `__DSB()` before starting DMA / before reading data is cheap insurance. Actually the DSB is important: clean operation completion. The ARM docs: "the DSBCPS/DCCMSW..." Hmm. I'll just recommend `__DSB()` after maintenance before writing the DMA start / reading DMA-written data — safe advice. Actually careful: for invalidate after DMA completion, you need the DMA to have finished (transfer complete interrupt guarantees DMA finished writing? The TCF flag indicates last byte transferred out of the FIFO... for UART DMA the last data has moved through; there's a known subtlety that after TCF the DMA may still be draining; but generally fine. Also for UART, wait for DMA complete then invalidate). I might mention that for UART, if DMA is in normal mode with FIFO, wait for the TCF/complete interrupt; in circular mode the invalidate of the just-consumed half is fine.

I'll also mention `SCB_CleanInvalidateDCache_by_Addr` as the "when in doubt" option, but note it can discard dirty data — for TX-only buffers use clean.

Let me also mention that the DMA on H7 for D2 SRAM (SRAM1/2/3) is via BDMA/DMA2 and same issue applies.

Structure the answer:

1. Root cause: DCache is a write-back, non-coherent cache; H7's DMA (and MDMA/BDMA) are bus masters that access AXI SRAM directly, bypassing/ not snooped by the Cortex-M7 L1 D-Cache. The core's view (cache) and RAM's view diverge.
   - TX: store hits leave data dirty in D-cache; AXI SRAM still holds old bytes. DMA reads RAM → transmits old data. Intermittent because it depends on whether the line happened to be evicted (write-back) already, buffer size, prior usage, compiler/optimization, whether it got allocated.
   - RX: CPU read the buffer earlier → line is present, Clean/Valid. DMA writes RAM; CPU reads → hit on stale Valid line → never sees new bytes.
   - Also: an invalidate on a dirty line DISCARDS the CPU's data (silent data loss) — this is the second failure mode you must avoid by aligning.
   - Note ACP/hardware coherency is not available/enabled for these DMA; treat as fully non-coherent.

2. The rules (which op, when):
   - Buffer written by CPU, read by DMA (TX): Clean (write back dirty lines to RAM) before starting DMA. No invalidate needed.
   - Buffer written by DMA, read by CPU (RX): Invalidate to drop stale copies — after the DMA is done, before the CPU touches the data; and ideally also invalidate before arming the DMA (so the CPU cannot have a Valid line that later gets... actually the reason to invalidate before start is: if the line is Clean/Valid, it's fine; if it's dirty, invalidating prevents the writeback later from clobbering the DMA-written data. Since after RX processing the CPU may have dirtied the line by zeroing/parsing? If CPU writes to the RX buffer it dirties; then DMA writes RAM; then a later eviction writes back the stale dirty line and destroys the received bytes. So yes: invalidate before arming.)
   - Order matters, and never have both sides touching a shared cache line (false sharing) at the same time.

3. Exact calls, with alignment:
   - Cache line = 32 bytes on Cortex-M7/H7.
   - CMSIS `_by_Addr` rounds start down and end up to line boundaries → operates on whole lines → buffers MUST be 32-byte aligned and length a multiple of 32, otherwise you clean/invalidate neighbours (invalidate ⇒ losing their dirty data).
   - Provide code.

4. Code example with helpers, HAL usage, circular DMA.

5. Alternatives: MPU non-cacheable region; linker section; or `__attribute__((section(".RAM_D1"), aligned(32)))`. Or disable DCache (not desirable).

6. Checklist / gotchas: also applies to ETH descriptor rings, USB, SDMMC, I2C; also Flash/option bytes; also `SCB_CleanDCache()` whole-cache is a blunt hammer; also DCache line size differences (M7=32B vs A-class 64B); also H7 has ITCM/DTCM/AXI SRAM.

Let me write concise but complete. Use headers and code blocks.

Details on HAL for H7: `HAL_UART_Transmit_DMA` does not do any cache maintenance. Correct. Some HALs (F7 examples) provide `SCB_CleanDCache_by_Addr` in samples.

Also note about `uint32_t*` cast of a uint8_t buffer — CMSIS signature takes `uint32_t *addr`; casting an aligned uint8_t buffer is fine.

Note: `dsize` is `int32_t`; for large sizes careful.

One more nuance: the CMSIS `SCB_CleanDCache_by_Addr` requires the address to be... Let me check the CMSIS docs statement: "SCB_CleanDCache_by_Addr — Clean data cache by address. Parameters: *addr: address of the data cache area; dsize: size of the data cache area (bytes)". And there's a note in some versions: "the size must be a multiple of 32 bytes"? The implementation rounds up so it's handled, but the docs for the by-addr functions in CMSIS say nothing about alignment; however ARM notes that the cache maintenance by VA operates on the aligned range. I'll state: CMSIS aligns outward, so full lines are touched; you must guarantee alignment so neighbouring data isn't affected.

Actually careful: If start is not aligned, CMSIS aligns down and cleans more — for clean that's harmless (just writes back neighbours' dirty data, which is semantically fine). For invalidate it's dangerous (drops neighbours' dirty data). So the strict requirement is mostly for invalidate; but for cleanliness align both. Good nuance to include.

Let me also mention: if the buffer is smaller than a cache line (e.g., 4 bytes), you still clean a full 32-byte line — so a 4-byte TX buffer must not share a line with other live variables, else you'd... clean is harmless. But invalidate on RX of a 4-byte buffer would wipe neighbours → pad to 32 bytes.

Also mention DSB requirement: after SCB_InvalidateDCache..., ARM requires DSB before the invalidating instructions complete? The instructions are broadcast; CMSIS inline asm includes... I'll add `__DSB()` calls and note it's cheap and makes the ordering explicit. Also mention that the DMA start (writing to a peripheral register) is Device memory, ordered by the bus, so the clean must be complete before the DMA can read — DSB ensures completion of the clean's bus transactions. Good.

Write the answer now. Include a full working snippet.

Also mention verifying with `SCB_CleanInvalidateDCache()` as debugging to confirm the diagnosis.

Length: moderately detailed, technical. Use code blocks.
</thinking>

## Why it happens

The Cortex‑M7 L1 D‑Cache on the H7 is a **write‑back, write‑allocate cache with no hardware coherency** to the bus masters. DMA1/DMA2/BDMA (and MDMA, ETH, SDMMC, USB…) are AXI/AHB masters that read and write **AXI SRAM directly through the bus matrix**; they do not snoop the core's cache, and the core does not snoop them. (The M7 has an ACP slave port that could in principle be snooped, but ST does not wire/enable it for these DMAs — assume *fully* non‑coherent.)

So the CPU's view of a buffer and RAM's view of the same buffer can diverge in two directions:

**TX (CPU → DMA): dirty lines never reach RAM.**
You `memcpy()` into `tx_buf`; the stores hit in the D‑Cache and leave the lines *Dirty*. AXI SRAM still contains whatever was there before. If the DMA is started now, it transmits the old bytes. It "sometimes works" because it depends on whether the line happened to be evicted (write‑back) already, on buffer size, on how recently the buffer was used, on optimizer/code layout — classic Heisenbug behaviour.

**RX (DMA → CPU): stale Valid lines are never refetched.**
If the CPU has previously read `rx_buf`, the line is present and *Valid*. The DMA overwrites RAM behind the cache's back. The next `rx_buf[i]` read is a cache **hit** and returns the old byte — the new data is invisible until the line is evicted by unrelated pressure.

**The third, nastier failure mode:** `invalidate` on a *Dirty* line **discards** the CPU's data silently. This is why the cache-line alignment rule below is not optional.

**Rule of thumb:**

| Direction | Operation | When |
|---|---|---|
| CPU writes, DMA reads (TX) | `Clean` | after filling the buffer, **before** arming the DMA |
| DMA writes, CPU reads (RX) | `Invalidate` | **before** arming the DMA (drop stale/dirty lines) **and** after completion, before reading |

Never let the CPU and the DMA share a 32‑byte cache line at the same time (false sharing).

## The alignment requirement (mandatory)

On Cortex‑M7 the D‑cache line is **32 bytes**. CMSIS's `SCB_CleanDCache_by_Addr()` / `SCB_InvalidateDCache_by_Addr()` operate on the *whole lines* covered by the range: they round the start address **down** and the end address **up** to 32‑byte boundaries.

Therefore:

* Buffer start **32‑byte aligned**.
* Buffer length **rounded up to a multiple of 32**.
* Nothing else — no other variable, no other struct field — may live in those lines, and CPU-written data in those lines must not be live.

Otherwise your invalidate throws away a neighbour's dirty data. (Cleaning an unaligned neighbour is only wasteful; invalidating it is data loss.)

## The exact calls

```c
#include "stm32h7xx_hal.h"

#define CACHELINE   32U                              /* Cortex-M7 D-cache line */
#define ALIGN_DN(x,a) ((x) & ~((a)-1U))
#define ALIGN_UP(x,a)  ALIGN_DN((x)+(a)-1U,(a))

/* 32-byte aligned, size a multiple of 32, alone in their cache lines */
__ALIGNED(CACHELINE) static uint8_t tx_buf[ALIGN_UP(256, CACHELINE)];
__ALIGNED(CACHELINE) static uint8_t rx_buf[ALIGN_UP(256, CACHELINE)];
_Static_assert((sizeof tx_buf % CACHELINE) == 0 && (sizeof rx_buf % CACHELINE) == 0,
               "DMA buffers must be cache-line sized and aligned");

/* ---------- TX: CPU writes, DMA reads ---------- */
static void dma_buf_clean(void *addr, uint32_t size)
{
    uint32_t a = ALIGN_DN((uint32_t)addr, CACHELINE);
    int32_t  n = (int32_t)(ALIGN_UP(((uint32_t)addr & (CACHELINE-1U)) + size, CACHELINE));
    SCB_CleanDCache_by_Addr((uint32_t *)a, n);   /* write back dirty lines   */
    __DSB();                                     /* completion before DMA    */
}

/* ---------- RX: DMA writes, CPU reads ---------- */
static void dma_buf_invalidate(void *addr, uint32_t size)
{
    uint32_t a = ALIGN_DN((uint32_t)addr, CACHELINE);
    int32_t  n = (int32_t)(ALIGN_UP(((uint32_t)addr & (CACHELINE-1U)) + size, CACHELINE));
    __DSB();
    SCB_InvalidateDCache_by_Addr((uint32_t *)a, n); /* drop stale copies     */
    __DSB();
}

void uart_send(const uint8_t *data, uint16_t len)
{
    memcpy(tx_buf, data, len);              /* 1. fill buffer               */
    dma_buf_clean(tx_buf, len);             /* 2. Clean  -> RAM has new data */
    HAL_UART_Transmit_DMA(&huart1, tx_buf, len);  /* 3. arm DMA             */
}

void uart_rx_start(uint16_t len)
{
    dma_buf_invalidate(rx_buf, len);        /* 4. Invalidate BEFORE arming  */
    HAL_UART_Receive_DMA(&huart1, rx_buf, len);
}

void HAL_UART_RxCpltCallback(UART_HandleTypeDef *h)
{
    dma_buf_invalidate(rx_buf, rx_len);     /* 5. Invalidate AFTER DMA done */
    __DSB();
    process(rx_buf, rx_len);                /* 6. only now read the data    */
    uart_rx_start(rx_len);
}
```

Notes:

* **TX needs `Clean` only.** `SCB_CleanInvalidateDCache_by_Addr()` on TX is unnecessary and, if a line is dirty for a reason you still care about, risky.
* **RX needs `Invalidate` on both sides.** Invalidating *before* arming is what protects you when the CPU ever writes into `rx_buf` (e.g. zeroing/parsing in place): a Dirty line would otherwise be written back *after* the DMA filled RAM and would silently overwrite received bytes.
* `__DSB()` is not free of doubt on every CMSIS revision — the by‑address ops do not guarantee their bus transactions are complete — so keep the barrier between the maintenance op and (a) the DMA start-register write for TX, (b) the first read of DMA-written data for RX.
* `HAL_UART_Transmit_DMA`/`HAL_UART_Receive_DMA` on H7 do **no** cache maintenance for you. Same applies to SPI/I2C, SDMMC, ETH descriptors, USB.
* **Circular / ping-pong DMA:** invalidate only the half you have just consumed (its byte range), after the HT/TC interrupt, and never touch the half the DMA is currently filling. Don't invalidate the whole buffer while the other half is in flight.
* For a quick "is this really the bug?" check, temporarily call `SCB_CleanInvalidateDCache()` (whole cache) around the transfer, or disable the D‑Cache with `SCB_DisableDCache()`; if the symptoms vanish, the diagnosis is confirmed.

## Better long-term fixes

1. **Make the DMA buffers non-cacheable with the MPU** (removes the whole class of bug, at some performance cost):

```c
MPU_Region_InitTypeDef r = {0};
HAL_MPU_Disable();
r.Enable         = MPU_REGION_ENABLE;
r.Number         = 0;
r.BaseAddress    = 0x24000000U;      /* D1 AXI SRAM, or a sub-region of it */
r.Size           = MPU_REGION_SIZE_64KB;
r.SubRegionDisable = 0;
r.TypeExtField   = MPU_TEX_LEVEL0;
r.AccessPermission = MPU_REGION_FULL_ACCESS;
r.DisableExec    = MPU_INSTRUCTION_ACCESS_ENABLE;
r.IsShareable    = MPU_ACCESS_SHAREABLE;   /* TEX=0, S=1, C=0, B=0 */
r.IsCacheable    = MPU_ACCESS_NOT_CACHEABLE;
r.IsBufferable   = MPU_ACCESS_NOT_BUFFERABLE;
HAL_MPU_ConfigRegion(&r);
HAL_MPU_Enable(MPU_PRIVILEGED_DEFAULT);
```
(Place the buffers in their own 32 KB–aligned region; keep the rest of AXI SRAM cacheable.)

2. **Keep cache maintenance, but isolate the buffers** in a dedicated linker section with `__attribute__((aligned(32)))` and 32‑byte padding, so the alignment rule can never be violated by a neighbouring variable. This is what you must do anyway if you keep the cache on and want maximum throughput.
3. Put small, latency-critical, non-DMA buffers in **DTCM** (never seen by DMA), and only DMA-visible buffers in AXI SRAM.