<thinking>
The user asks about STM32H7 Cortex-M7 D-Cache coherency with DMA. Need to explain why stale data occurs (DMA writes to AXI SRAM directly via bus, CPU cache holds stale copies; DMA reads stale cached data from RAM if CPU wrote to buffer but cache not cleaned — the writes sit in D-Cache write-back and not flushed to RAM; also RX: DMA fills RAM, CPU reads from cache which holds old data → stale). Provide CMSIS calls: SCB_CleanDCache_by_Addr for TX buffer before starting TX DMA; SCB_InvalidateDCache_by_Addr for RX buffer after DMA complete (before CPU reads). Also mention that invalidate-before-start is good practice to discard dirty lines. Buffers must be aligned to 32-byte cache line boundaries and sizes rounded up to multiples of 32 bytes, because the CMSIS functions operate on whole cache lines; otherwise neighboring data in the same line could be lost (cleaning a line with partial dirty data is fine but invalidating a line that contains other live data being modified by CPU would discard it). Use __ALIGNED(32) or place buffers in a non-cacheable MPU region instead. Also mention HAL functions HAL_DCACHE_Enable / HAL_InvalCache etc. Also mention alignment macro and rounding: 

```c
#define ALIGN_UP(x,a) ... 
#define CACHE_LINE 32
static uint8_t tx_buf[...] __attribute__((aligned(32)));
```

Note: SCB_CleanDCache_by_Addr(void *addr, int32_t dsize). Also note M7 cache line = 32 bytes, 4-way, and STM32H7 D-cache is 16 KB.

Also mention: for RX, after DMA completes (e.g., in the half/complete callback) invalidate; but careful: with circular DMA you invalidate around the region you read. Also mention that for RX you must also invalidate before starting DMA (to make sure no dirty lines get written back over DMA data later — a dirty line could be evicted after DMA filled memory, overwriting fresh data). Also mention memory barriers: DSB after cache ops; CMSIS functions include DSB internally? SCB_CleanDCache_by_Addr does DSB at the end? Let's recall CMSIS implementation: `SCB_CleanDCache_by_Addr` loops doing DCIMVAC and then `__DSB()`. Actually CMSIS: 

```c
__STATIC_INLINE void SCB_CleanDCache_by_Addr (uint32_t *addr, int32_t dsize)
{
  ... loop over DCIMVAC ...
  /* Ensure completion of the memory accesses. */
  __DSB();
}
```
Yes, in CMSIS 5 SCB_CleanDCache_by_Addr and InvalidateDCache_by_Addr end with __DSB(). Good, mention that.

Also mention volatile for variables shared, and the "dsize" must be positive int32. Also note HAL: HAL_MaxRamSizeToCache? Not needed. Also mention `SCB_CleanInvalidateDCache_by_Addr` for shared bidirectional buffers.

Also mention: DMA1/DMA2 in STM32H7 can access D1 domain memories; AXI SRAM (D1) is fine for DMA. But note: H7 has DCache which is not coherent with DMA at all — no hardware coherency (unlike some other vendors). Also mention BDMA can't access DTCM.

Also the subtlety: Cortex-M7 D-cache with write-through vs write-back; STM32H7 uses write-back and write-allocate by default.

Also mention: for RX stale — CPU reads from cache stale lines; invalidate. But also the DMA descriptor / circular buffer index variables need volatile.

Also mention alternative: MPU region configured as non-cacheable (Device or Normal Non-cacheable) for DMA buffers — avoids all maintenance. On H7, MPU region for D1 AXI SRAM at 0x24000000, size 512KB... Actually STM32H7 has MPU regions; you can set up an MPU region covering the DMA buffers with ARM_DOMAIN_... Let's mention `MPU_REGION_NON_CACHEABLE` / HAL MPU attributes.

Also mention alignment requirement: SCB_CleanDCache_by_Addr expects address; if addr not aligned, the loop starts at the aligned-down address? Let's recall implementation:

```c
__STATIC_INLINE void SCB_CleanDCache_by_Addr (uint32_t *addr, int32_t dsize)
{
  register uintptr_t op1;

/* OpenM7 cmo functions has following error:
   "List was empty" */
#if defined(__ARMCC_VERSION) && (__ARMCC_VERSION >= 6010050)
  __asm function op1 {}
  __asm { OP1 }
#endif
  if (dsize > 0)
  {
    register uintptr_t end_addr = ((uintptr_t)addr+dsize) & ~(CMO_DC_LINE_SIZE - 1U);

    op1 = (uintptr_t)addr & ~(CMO_DC_LINE_SIZE - 1U);
    do {
        __dsb(0xF & op1);
        __isb(0xF & op1);
    } while ((__asm(OP1)) < end_addr);
    __dsb(0xF);
    __isb(0xF);
  }
}
```

So yes it rounds down the start address to a line boundary and stops at the line boundary above end. So unaligned start will include the whole first line — cleaning is harmless-ish for clean (writes back dirty data, which is correct data anyway since CPU wrote it... actually if the line contains other data that CPU wrote, cleaning writes it back, that's fine). But for Invalidate it's dangerous: discarding a dirty line containing other CPU-modified data loses those writes. Hence the requirement: align buffers to 32 bytes and round sizes up to 32.

Also note that in newer CMSIS, SCB_InvalidateDCache_by_Addr has same behavior.

Also mention "dsize" type int32_t, and address type uint32_t* — pass cast.

Provide code example:

TX:
```c
SCB_CleanInvalidateDCache_by_Addr((uint32_t *)tx_buf, tx_len); // optional, drop stale lines
SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, tx_len);
__DSB();
HAL_UART_Transmit_DMA(&huart, tx_buf, tx_len);
```

RX:
```c
SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, rx_len); // discard stale dirty lines before DMA starts
HAL_UART_Receive_DMA(&huart, rx_buf, rx_len);
...
on completion:
SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, rx_len);
// then read
```

Also note: for TX, cleaning must happen after filling the buffer and before enabling DMA; the DSB ensures the write-backs are visible before the DMA descriptor/EN bit. Also need to make sure the UART DMA register writes... MMIO are device memory, unaffected.

Also mention that the DMA FIFO / transfer complete interrupt: the interrupt is separate; but the data invalidation must be after DMA has finished writing (TC). Also with double-buffer/circular mode use HAL_UARTEx_ReceiveToIdle_DMA and invalidate the region between NDTR-derived indices.

Also mention buffers must not share a cache line with other variables that the CPU keeps writing (stack, other globals) — that's the "requirement on the buffers." Also that DMA buffer must not be in DTCM if using DMA1/2 on some devices — actually DMA1/DMA2 can access DTCM? On STM32H7, DMA1/DMA2 are in D1 domain? Let's check: STM32H742: DMA1 and DMA2 are on AHB... Actually in STM32H7, DMA1 and DMA2 are connected to AHB bus matrix of D1? I recall DMA1/DMA2 can access ITCM/DTCM? Hmm. The reference manual: "DMA1 and DMA2 ... can address all memories ... The BDMA controller can only access ... it cannot access DTCM"? Let me recall: On STM32H7, BDMA cannot access AXI SRAM? Actually the AN4023/AN4624 application note "Making STM32H7 CMSIS-compliant" and AN4840? The relevant note: "DMA1/DMA2 cannot access ITCM RAM"; BDMA cannot access AXI SRAM? Let me think.

STM32H743 memory map: 
- ITCM RAM 0x0000_0000 (128K)
- DTCM RAM 0x2000_0000 (128K)
- AXI SRAM 0x2400_0000 (512K)
- SRAM1/2/3 0x2001_xxxx... wait no.

Actually H743: SRAM1 (128K) at 0x2001_C000? Hmm. Let's recall STM32H743 memory map:
- 0x00000000 ITCM 128K
- 0x08000000 FLASH
- 0x20000000 DTCM 128K? No — H743: DTCM at 0x2000_0000, then AXI SRAM at 0x2400_0000, SRAM1 at 0x3000_0000 (D2), SRAM2 at 0x3000_8000, SRAM3/SRAM4 at 0x3002_0000, BKPSRAM 0x3800_0000, BDMA? 

Hmm, in H742/H743 there's D2 SRAM at 0x3000_0000 region. In H750/H7A3 there's SRAM at 0x2001_C000? Let me not go too deep. Key facts: DMA1/DMA2 in H7 are in D3? No... In STM32H7, DMA1 and DMA2 are attached to AHB of D1 domain? Actually: "DMA1 and DMA2 belong to the D3 domain"? Hmm. I recall the H7 has DMA1, DMA2, BDMA. BDMA is in D3 domain and can only access D3 memories (SRAM4, backups) plus via bus matrix... The known limitation: BDMA cannot access DTCM and ITCM? And DMA1/DMA2 cannot access ITCM/DTCM? Hmm.

Let me recall RM0433: "DMA1 and DMA2 are 8-stream... They are connected to the AHB bus matrix... The DMA1 and DMA2 can access all data memories except ITCM." Hmm, I think there's a statement: "The DMA is able to access all memories through the bus matrix, except ITCM RAM." Actually I recall: BDMA can access SRAM4, BKPSRAM, and all D3... and BDMA "cannot access AXI SRAM"? No, BDMA can access AXI SRAM I believe. Hmm.

Better to be safe and just say: keep DMA buffers in AXI SRAM (0x24000000) as the question states, and note that DTCM (0x20000000) is not reachable by DMA1/DMA2/BDMA on H7 (DTCM is CPU-local TCM, only accessible by the CPU / not by DMA). I believe that's right — DTCM is tightly coupled and only accessible by Cortex-M7 ITCM/DTCM ports... Actually the H7's DTCM is connected to the 64-bit AXI... Hmm, in RM0433 there's a figure showing DTCM connected to the Cortex-M7 system bus via TCM interface, and also there's a path from the bus matrix? I recall DMA cannot access DTCM. There's a known note: "The DTCM cannot be accessed by DMA." Hmm, actually I'm fairly sure RM0433 states DTCM is accessible only by CPU (and MDMA? no). Many app notes recommend using AXI SRAM for DMA buffers, and mention that if you must use DTCM for speed, DMA can't reach it. I'll phrase carefully: "AXI SRAM is the right place for DMA buffers; note DMA cannot use the CPU TCMs" — I'll hedge slightly by saying DMA1/DMA2/BDMA do not have access to ITCM/DTCM on H7 (this is commonly stated). Actually I do recall that on H7, DMA1/DMA2 CAN access DTCM? Hmm. There is a table in RM0433 "DMA1/DMA2/BDMA master request" ... I'll keep it as a soft note or omit. Better to include a brief note but flag it as device-dependent, or just skip. I'll mention it lightly: "(note the TCMs are not DMA-able on H7 — that's why buffers live in AXI SRAM)". I think that's accurate enough. Actually to be safe I could say "on H7 the DMA controllers cannot reach the CPU's TCM RAMs". I'm fairly confident. Keep it as a parenthetical.

Also mention: cache maintenance ops on addresses in D2/D3 SRAM work fine (they operate on the unified cache, VA-based).

Also mention: don't call invalidate on a buffer while DMA might still be writing (race). And note that for TX with a buffer that the CPU re-fills while DMA reads (double buffer), you need to ping-pong with separate, 32-byte-aligned regions.

Also mention the "requirement on the buffers": 
1. 32-byte aligned start address.
2. Length rounded up to a multiple of 32 bytes (so the maintenance doesn't touch lines beyond, and so the whole buffer is covered).
3. No other data (especially CPU-written data) sharing a cache line with the DMA buffer — pad the buffer.
4. Buffers should not be on the stack if the stack region may be reused? Not necessary.
5. The length passed should ideally be the rounded-up length; also pass at least the transfer length.
6. Must be in a memory region covered by the cache (AXI SRAM is cacheable).

Also: the "clean" for TX must occur after the CPU writes and before enabling DMA; and there must be a DSB (CMSIS does it) plus for UART DMA the enabling of DMA stream ensures ordering.

Additionally mention: for RX, invalidate *before* starting (to evict any dirty line so a later writeback doesn't clobber DMA data) AND after completion. Also mention `SCB_CleanInvalidateDCache_by_Addr` as an alternative that does both.

Also mention HAL equivalents: `HAL_MDMA_Start` ... not relevant. Mention `__HAL_DMA_ENABLE`? Not needed.

Also note: the H7 HAL has `HAL_DCACHE_Enable()`, and there are `HAL_RamCache...`? Not needed.

Also mention potential need to disable cache during startup? Not needed.

Also mention: "stale RX" can also be caused by reading the buffer before the DMA has actually finished (NDTR check) — but focus on cache.

Let me also add the alternative: non-cacheable MPU region config, and that with a non-cacheable region you drop all maintenance calls. Also mention that making the region "Normal, Non-cacheable, Shareable" (or Device) is the robust approach; also mention `MPUCTRL` and that the MPU region must not overlap the cacheable region.

Also mention the pitfall of write-back cache + partial-line invalidate → data loss, and the classic "memcpy garbage" bug.

Let me also mention the "half transfer/complete callback" with `HAL_UARTEx_ReceiveToIdle_DMA(&huart, buf, sizeof buf)` and computing the region from `huart_dma->ReceiveXferCount` to invalidate only what's needed; but simplest is to invalidate the whole buffer.

Now structure the answer:

1. Why: M7 D-cache is a write-back, non-coherent cache; DMA is a bus master with no snoop. Two failure modes:
   - TX: CPU writes payload → lines dirty in cache, payload still old in AXI SRAM → DMA transmits old bytes (often zeros or previous content).
   - RX: DMA writes AXI SRAM → cache lines for that range may hold stale data (or dirty data) → CPU reads stale. Also later eviction of a dirty line overwrites fresh DMA data.
   - Also compiler/CPU speculation & the cache's line granularity: 32 bytes.
2. Fix rules: Clean before DMA reads memory (TX), Invalidate after DMA writes memory before CPU reads (RX). Invalidate before starting TX/RX too.
3. Exact calls with code.
4. Buffer requirements.
5. Alternative: MPU non-cacheable region.
6. Extra gotchas: volatile, DMA FIFO mode for UART (DMA in normal mode with FIFO can hang? — UART DMAMUX FIFO direct mode), DSB, don't invalidate while DMA running, circular buffers.

Note about UART DMA FIFO: STM32H7 UART DMA in circular mode with FIFO enabled can leave data in FIFO — mention briefly as separate cause of stale/short reads? The question says "Received data is sometimes stale and transmitted data sometimes old" — that's clearly cache. I'll add a short note about other causes but focus.

Let me write the code carefully.

```c
#include "stm32h7xx_hal.h"

#define CACHE_LINE 32U

/* Round a size up to a whole number of cache lines */
#define SIZE_CACHE_ALIGNED(s) (((s) + CACHE_LINE - 1U) & ~(CACHE_LINE - 1U))
#define PTR_CACHE_ALIGNED(p)  ((uint32_t *)(((uintptr_t)(p) + CACHE_LINE - 1U) & ~(uintptr_t)(CACHE_LINE - 1U)))
```

Buffers:
```c
/* 32-byte aligned, padded so nothing else lives in the edge lines */
static uint8_t tx_buf[SIZE_CACHE_ALIGNED(1024)] __attribute__((aligned(CACHE_LINE)));
static uint8_t rx_buf[SIZE_CACHE_ALIGNED(1024)] __attribute__((aligned(CACHE_LINE)));
```
Careful: if the buffer size is already a multiple of 32 and aligned, padding not needed except to guard against linker packing — being aligned(32) plus size multiple of 32 guarantees no neighbor shares a line, as long as the next object also starts... Actually if buffer is 1024 bytes aligned to 32 and next object starts right after at offset 1024 which is a multiple of 32, then the next object starts on a new line. Good. So aligned + size multiple of 32 is sufficient. Good — mention that.

TX:
```c
void uart_send(const uint8_t *data, uint16_t len)
{
    memcpy(tx_buf, data, len);   /* fill in cache */

    /* 1. throw away any stale/dirty lines for the buffer's address range */
    SCB_CleanInvalidateDCache_by_Addr((uint32_t *)tx_buf, SIZE_CACHE_ALIGNED(len));
    /* or, minimally: */
    SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, SIZE_CACHE_ALIGNED(len));

    /* CMSIS already ends with DSB, but be explicit if you write your own */
    __DSB();

    HAL_UART_Transmit_DMA(&huart1, tx_buf, len);
}
```
Hmm — CleanInvalidate before filling is the right order; after memcpy it's Clean. Let me restructure: invalidate right after the previous DMA finished / before filling the buffer, then clean after filling. I'll present:

```c
/* before touching the buffer */
SCB_InvalidateDCache_by_Addr((uint32_t*)tx_buf, tx_buf_sz);
memcpy(...);
SCB_CleanDCache_by_Addr((uint32_t*)tx_buf, SIZE_CACHE_ALIGNED(len));
__DSB();
HAL_UART_Transmit_DMA(...);
```

RX:
```c
/* start */
SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, RX_BUF_SZ);  /* drop dirty lines */
HAL_UARTEx_ReceiveToIdle_DMA(&huart1, rx_buf, RX_BUF_SZ);
__HAL_DMA_DISABLE_IT(&huart1.hdmarx, DMA_IT_HT); /* optional */

/* completion / idle callback */
void HAL_UARTEx_RxEventCallback(UART_HandleTypeDef *h, uint16_t Size)
{
    SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, RX_BUF_SZ); /* or just the [0,Size) range */
    __DSB();  /* CMSIS does this */
    process(rx_buf, Size);
}
```

Note: `SCB_InvalidateDCache_by_Addr` signature: `void SCB_InvalidateDCache_by_Addr (uint32_t *addr, int32_t dsize)`. And clean: same. Also `SCB_CleanInvalidateDCache_by_Addr`. Yes.

Note about int32_t dsize: for buffers > 2GB irrelevant.

Also note the DSB/ISB inside CMSIS functions: In CMSIS 5 (Device/Include/ARM/cmsis_armcc.h etc.), SCB_CleanDCache_by_Addr does `__DSB()` and `__ISB()` at start of each loop iteration and at end. Fine.

Alternative custom implementation with DCIMVAC/DCIVAC via inline asm — maybe show one to demonstrate DSB requirement. Keep concise-ish but thorough.

Also mention that if you use `SCB_CleanDCache_by_Addr` with a size that isn't a multiple of the line size, the last partial line gets cleaned too — harmless. The problem is only invalidate. And unaligned start gets rounded down → the first partial line is invalidated → could discard dirty data belonging to a neighbour. Hence alignment requirement.

Also: mention "the maintenance ops are VA-based and work on the unified D-cache; they do not require the region to be cacheable, and they're safe on non-cacheable memory."

Also mention: on STM32H7, the D-cache is 16 KB, 4-way, 32-byte lines, write-back/write-allocate by default (CCTR). If you set write-through it reduces but doesn't eliminate the RX problem (stale lines can still exist from prior reads), so maintenance is still required. Good nuance: write-through fixes TX staleness but not RX staleness. So keep maintenance.

Also mention: interrupts/other cores — H742 single core (M7 only; H745/755 dual). Not relevant.

Also mention "MPU region must be set up before enabling the cache, and regions must be 32-byte aligned too, min size 32 bytes."

Let me also mention that a common extra gotcha: the DMA/UART peripheral registers are in Device memory so no maintenance needed, but the DMA *buffers* in AXI SRAM (0x2400_0000–0x2407_FFFF) are Normal cacheable by default.

I'll also add a short checklist. Use headers, code blocks, tables maybe. Keep it well-organized but not overly long. Aim for a solid technical answer.

One more: "Received data is sometimes stale" — also because after invalidate you must not have the CPU writing to rx_buf. And also with circular DMA, invalidate only the region you're about to consume, and be careful with the wrap region.

Write final answer.

Also include the note that HAL_UART_Transmit_DMA's internal `__HAL_LOCK` etc. don't matter.

Also, mention that the clean must happen *after* the last CPU write to the buffer and *before* `HAL_UART_Transmit_DMA` (which enables the DMA stream); and that the `__DSB()` guarantees the DCIMVAC write-backs complete before the DMA request is armed — otherwise the DMA may start reading before the write-back drains (rare but possible with buffers/ write buffers).

Also note the linker/section approach: put DMA buffers in a dedicated section `.dma_buffer` and align with `__attribute__((aligned(32)))` plus linker `ALIGN(32)`.

Alright, write it.
</thinking>

## Why it happens

The Cortex‑M7 D‑cache in the STM32H7 is a **16 KB, 4‑way, write‑back, write‑allocate, physically‑tagged cache with 32‑byte lines, and it is *not* coherent with anything else on the bus.** The DMA is a separate bus master that reads/writes AXI SRAM (0x2400_0000 … 0x2407_FFFF) directly, and there is no snoop line from the CPU cache to the DMA (or vice versa). AXI SRAM is mapped **Normal, cacheable** by default, so the CPU caches those lines.

That produces exactly the two symptoms you see:

**TX (DMA transmits old data)**
The CPU fills `tx_buf`. The stores land in *dirty* lines in the D‑cache; AXI SRAM still holds the previous contents (often zeros or a previous frame). When `HAL_UART_Transmit_DMA()` arms the DMA, it reads AXI SRAM → old bytes go out on the wire. The dirty lines are only written back later, when they are evicted — which is why it is intermittent and load‑dependent.

**RX (CPU reads stale data)**
DMA writes fresh bytes into AXI SRAM, but the CPU's cache still holds the *old* lines for those addresses (from a previous read of the same buffer). Reads hit the cache and return garbage. Worse: if a line for that range was **dirty** when the DMA started, its later eviction silently *overwrites* the freshly received bytes with old data.

Note that switching the cache to write‑through only hides the TX half of the problem — stale clean lines still break RX — so cache maintenance is required either way.

## The rules

| Direction | DMA does | Cache op | When |
|---|---|---|---|
| Memory → peripheral (TX) | **reads** RAM | **Clean** (write back dirty lines to RAM) | after the last CPU write, before arming the DMA |
| Peripheral → memory (RX) | **writes** RAM | **Invalidate** (discard cached copies) | after the transfer is complete, before the CPU reads; and again *before* arming, to kill dirty lines |

`SCB_CleanInvalidateDCache_by_Addr()` is a convenient "do both" if you are unsure of the ordering.

## Exact CMSIS calls

Signatures (CMSIS 5, `cmsis_armcc.h` / `cmsis_gcc.h`):

```c
void SCB_CleanDCache_by_Addr        (uint32_t *addr, int32_t dsize);
void SCB_InvalidateDCache_by_Addr   (uint32_t *addr, int32_t dsize);
void SCB_CleanInvalidateDCache_by_Addr(uint32_t *addr, int32_t dsize);
```

All three are VA‑based DCIMVAC/DCIVAC loops and **end with `__DSB()` (and `__ISB()`), so ordering is guaranteed** — an explicit `__DSB()` is optional but harmless.

### Buffer preparation

```c
#define CACHE_LINE   32U
#define CACHE_ALIGN_UP(s)  (((s) + CACHE_LINE - 1U) & ~(CACHE_LINE - 1U))

/* Aligned start + size a multiple of 32 => no other variable shares an edge line */
static uint8_t tx_buf[CACHE_ALIGN_UP(1024)] __attribute__((aligned(CACHE_LINE)));
static uint8_t rx_buf[CACHE_ALIGN_UP(1024)] __attribute__((aligned(CACHE_LINE)));
```

(Or put them in a `.dma_buffers` section with `ALIGN(32)` in the linker script. On H7 the buffers must live in a DMA‑reachable RAM — AXI SRAM here — not in the CPU TCMs.)

### TX path

```c
static void uart_send(const uint8_t *data, uint16_t len)
{
    /* 1. Discard any stale/dirty lines covering the buffer BEFORE the CPU writes it */
    SCB_InvalidateDCache_by_Addr((uint32_t *)tx_buf, CACHE_ALIGN_UP(sizeof(tx_buf)));

    /* 2. Fill in cache */
    memcpy(tx_buf, data, len);

    /* 3. Push the payload down to AXI SRAM so the DMA sees it */
    SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, CACHE_ALIGN_UP(len));
    __DSB();                      /* belt-and-braces; CMSIS already does this */

    /* 4. Only now arm the DMA */
    HAL_UART_Transmit_DMA(&huart1, tx_buf, len);
}
```

For a ping‑pong / double‑buffer scheme, give each half its own 32‑byte‑aligned region and clean only the half being re‑filled — never a region the DMA is currently reading.

### RX path

```c
void uart_rx_start(void)
{
    /* Kill dirty lines first, otherwise a later write-back destroys DMA data */
    SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, CACHE_ALIGN_UP(sizeof(rx_buf)));

    HAL_UARTEx_ReceiveToIdle_DMA(&huart1, rx_buf, sizeof(rx_buf));
    __HAL_DMA_DISABLE_IT(&huart1.hdmarx, DMA_IT_HT);   /* optional: no half TC */
}

void HAL_UARTEx_RxEventCallback(UART_HandleTypeDef *h, uint16_t Size)
{
    /* 1. Drop the CPU's copies of the lines the DMA just filled */
    SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, CACHE_ALIGN_UP(Size));
    __DSB();

    /* 2. Only now is it safe to read the buffer */
    process(rx_buf, Size);
}
```

Points that matter here:

* **Invalidate only after the DMA is really done** (TC / IDLE / error callback). Invalidating while the DMA is mid‑transfer races with it and you lose bytes.
* In **circular mode**, invalidate just the region you are about to consume, computed from `huart1.hdmarx->M0AR` / `NDTR` (or the `Size` handed to the callback), and handle the wrap‑around case — invalidating a range the DMA is still writing to will make you lose data.
* Don't invalidate a buffer the CPU is also writing to; RX buffers must be write‑only from the CPU's perspective.

## Mandatory requirements on the buffers

These are not optional — the CMSIS maintenance functions work on **whole 32‑byte cache lines**:

1. **Start address 32‑byte aligned.** The implementation rounds the start address *down* to a line boundary. If `tx_buf` sits at, say, 0x2400000D, the first (partial) line is included — cleaning that is merely wasteful, but **invalidating** it discards dirty data belonging to whatever neighbour lives there (silently corrupting an unrelated variable, a classic "random globals get zeroed" bug).
2. **Length rounded up to a multiple of 32 bytes** (`CACHE_ALIGN_UP(len)`), so the whole buffer is covered and no trailing partial line is missed.
3. **Nothing else in the same cache line.** Buffer size must be a multiple of 32 *and* the address 32‑byte aligned; then the next object also starts on a line boundary. Otherwise pad the buffer.
4. **RX buffers are never written by the CPU** and TX buffers are never read by the CPU while the DMA owns them.
5. Buffers must be in cacheable DMA‑capable RAM (AXI SRAM qualifies). Maintenance ops are safe on non‑cacheable memory too, they just become no‑ops semantically.

## The cleaner long‑term fix: make the DMA region non‑cacheable

If you'd rather not sprinkle maintenance calls (or can't guarantee alignment everywhere), carve out an MPU region for the DMA buffers as **Normal, Non‑cacheable, Shareable** (or Device) and delete all cache calls:

```c
MPU_Region_InitTypeDef mpu = {0};
HAL_MPU_Disable();
MPU_InitStruct = &mpu;
mpu.Enable                = MPU_REGION_ENABLE;
mpu.Number                = 0;
mpu.BaseAddress           = 0x24000000u;          /* AXI SRAM, or a sub-region */
mpu.Size                  = MPU_REGION_SIZE_512KB;/* power-of-two, >= 32 B */
mpu.AccessPermission      = MPU_REGION_FULL_ACCESS;
mpu.IsShareable           = MPU_ACCESS_SHAREABLE;
mpu.IsCacheable           = MPU_ACCESS_NOT_CACHEABLE;   /* <-- key */
mpu.IsBufferable          = MPU_ACCESS_BUFFERABLE;
mpu.DisableMb             = MPU_REGION_NO_MBUF;   /* keep ordering strict */
mpu.HintrDisable          = MPU_REGION_PRIV_RW;   /* or whatever privilege you want */
HAL_MPU_ConfigRegion(mpu);
HAL_MPU_Enable(MPU PRIV_CTRL);   /* enable cache only after MPU is programmed */
```

The region must itself be aligned to its size and set up **before** `SCB_EnableDCache()`. Put your TX/RX buffers (and any other DMA targets: SPI/I2C/ADC/ETH descriptors and payload areas) in that region.

## Other things that look like "stale data" but aren't cache

Before you chase ghosts, rule these out:

* Reading the buffer before the TC interrupt / using `NDTR` incorrectly.
* UART **DMA in FIFO (direct) mode** in circular configuration — the last bytes can be stuck in the UART FIFO; use FIFO‑disabled + DMAMUX for byte‑wise UART DMA, or read the FIFO on the last event.
* Missing `volatile` on the index/flag variables shared with the ISR.
* Compiler reordering across the "DMA started" point — the `__DSB()` in the CMSIS calls covers the cache ops, but keep your own shared‑state flags `volatile`.