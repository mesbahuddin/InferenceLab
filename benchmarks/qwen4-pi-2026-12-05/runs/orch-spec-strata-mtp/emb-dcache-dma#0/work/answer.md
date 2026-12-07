# STM32H7: DMA + D-Cache Coherency for UART Buffers

## 1. Root cause (two separate symptoms)

On the STM32H7 the Cortex-M7 data cache (D-Cache) sits **between the CPU and the bus**. The CPU works on cached copies of data, while the DMA controller is a separate bus master that reads/writes **only the actual SRAM**. The DMA has no ability to snoop or invalidate the core's cache — there is no hardware coherency between the M7 D-Cache and the DMA on this device.

- **TX sends old data:** The CPU fills the transmit buffer in memory, but dirty (modified) cache lines have not yet been written back to SRAM — they are still resident in the D-Cache. When the DMA starts, it reads SRAM directly and sees whatever older content was last stored there. Result: the UART transmits stale bytes.
- **RX reads stale data:** The DMA writes incoming bytes into SRAM, but the CPU later reads the same buffer and hits cache lines filled *before* the DMA ran. Result: the application processes stale bytes even though the DMA updated RAM correctly.

**Cache policy for the SRAM regions:** There is no MPU default of "Write-Back + Shareable" that ST installs for you — those attributes come from *your* MPU configuration. What actually happens depends on the MPU state:

- **MPU disabled (or no enabled region covering the address):** the Cortex-M7 falls back to the **Armv7-M default memory map**. In that map `0x2000_0000–0x3FFF_FFFF` (SRAM1–3, AXI SRAM, SRAM4) is **Normal memory**, read/write, and — per the implementation default — **cacheable**. On the M7 the D-Cache caches this region Write-Back / Write-and-Read-Allocate, which is exactly why the coherency bug appears even in a project that never calls `HAL_MPU_ConfigRegion()`.
- **"Shareable" on Cortex-M7 behaves unusually, and that matters:** the `Shareable` attribute has **no hardware-coherence meaning** on M7 — nothing snoops. But per the Cortex-M7 TRM, **Normal memory marked Shareable is NOT cached in the D-cache by default**. Setting the `SIWT` bit (bit 2) in the Cortex-M7 implementation-defined **CACR** register changes that: shareable Inner memory is then cached, but with a **write-through** policy. Implications for DMA buffers: a region mapped **Shareable with SIWT cleared (the default) is effectively D-cache-uncached**, so it needs no maintenance; even with **SIWT set (write-through), an RX invalidate is still required**, because the CPU can cache stale read lines that the DMA later overwrites in RAM.
- ITCM (0x0000_0000) and DTCM (0x2000_0000) are TCM, behind the CPU's TCM interfaces: never cached, and unreachable by DMA1/DMA2/BDMA — only the CPU and the MDMA can access them, via the Cortex-M7's AHBS slave port (see §5).

## 2. Exact CMSIS cache maintenance calls

### TX case — clean (write back) the buffer BEFORE starting DMA

```c
#include <stdint.h>
#include <string.h>
#include <stdalign.h>          /* provides 'alignas' in C11 (or use _Alignas(32)) */

/* one single definition, used by every snippet below:
   32-byte aligned (cache line) and a multiple of the line size */
#define RX_BUF_LEN 256u
alignas(32) static uint8_t tx_buf[256];
alignas(32) static uint8_t rx_buf[RX_BUF_LEN];

/* round a byte count up to a whole number of 32-byte cache lines */
#define CACHE_LINES(n) (((n) + 31u) & ~31u)

void uart_tx_start(const uint8_t *data, uint32_t len)
{
    memcpy(tx_buf, data, len);

    /* Clean the D-cache range covering [tx_buf, tx_buf+len) to PoC */
    SCB_CleanDCache_by_Addr((volatile int32_t *)tx_buf,
                            (int32_t)CACHE_LINES(len));
    __DSB();   /* make the clean complete before the DMA request is live */

    HAL_UART_Transmit_DMA(&huart1, tx_buf, len);
}
```

### The real CMSIS-Core(M) API (`core_cm7.h` → `cachel1_armv7.h`)

The by-address functions are named `*_by_Addr` — they work on **all** Armv7-M cores with an L1 D-Cache, the Cortex-M7 included (`SCB_CleanDCache_by_Addr` is *not* a legacy/non-M7 function). There are three of them:

```c
/* CMSIS 5.4.0 and later (volatile int32_t *addr) */
void SCB_CleanDCache_by_Addr         (volatile int32_t *addr, int32_t dsize);
void SCB_InvalidateDCache_by_Addr    (volatile int32_t *addr, int32_t dsize);
void SCB_CleanInvalidateDCache_by_Addr(volatile int32_t *addr, int32_t dsize);

/* earlier CMSIS 5.x (up to ~5.3) used the same names with uint32_t *addr:
   void SCB_CleanDCache_by_Addr(uint32_t *addr, int32_t dsize); ... */
```

Parameter semantics (identical in both versions):

- `addr` — **address** of the first byte to maintain (cast of the buffer pointer; hence the `volatile int32_t *` / `uint32_t *` cast). It should be **32-byte aligned**.
- `dsize` — **signed number of bytes**, not cache lines, not words. A negative value is meaningless; `dsize` should be a multiple of 32 so that only whole lines of your buffer are touched. Passing a line count instead of a byte count leaves most of the buffer uncleaned.

**Whole-cache variants also exist** — `SCB_CleanDCache()`, `SCB_InvalidateDCache()`, `SCB_CleanInvalidateDCache()` — but they are *not* what you want here: they cost far more (full cache traversal), and `SCB_InvalidateDCache()`/`SCB_CleanInvalidateDCache()` discard dirty lines belonging to unrelated globals. Use the by-address forms.

### RX case — invalidate the buffer AFTER DMA completes (before the CPU reads it)

```c
void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart)
{
    /* DMA has written rx_buf in SRAM; drop any stale cached copies */
    SCB_InvalidateDCache_by_Addr((volatile int32_t *)rx_buf,
                                 (int32_t)RX_BUF_LEN);
    __DSB();   /* invalidation must be observable before we read */

    process_received(rx_buf, RX_BUF_LEN);
}
```

## 3. Buffer requirements (alignment and size)

The cache operates in **lines of 32 bytes** on Cortex-M7, and the by-address maintenance routines round the *start* down and the *end* up to line boundaries.

- **Alignment:** buffers must be **32-byte aligned** — `alignas(32)` (C11, needs `<stdalign.h>`) or `__attribute__((aligned(32)))`.
- **Size:** the maintained range should be a **multiple of 32 bytes** (pad otherwise). Otherwise the tail shares a cache line with data *outside* the intended range.
- **What goes wrong if violated (especially RX):** an *invalidate* of a partially covered line also discards dirty lines of **neighbouring variables sharing that line**; they are evicted **without write-back**, so those variables revert to old RAM content — silent corruption of unrelated data. For TX a clean of unaligned data is less destructive but may flush extra bytes.
- **Declared correctly** (single definition, see §2): `alignas(32) static uint8_t rx_buf[RX_BUF_LEN];` with `RX_BUF_LEN` a multiple of 32. If you truly need an odd size, over-allocate to the next 32-byte boundary and round the *maintenance size* up, never using the padding logically.

## 4. RX subtleties: maintenance before the transfer, and circular mode

- **Before starting RX DMA — required, not optional, if the buffer may hold dirty lines.** Two distinct hazards:
  1. *Dirty lines being evicted during the transfer.* If the RX buffer contains dirty lines (the CPU wrote to it, or it was a shared/previous TX buffer), a later eviction or a cache-pressure write-back can put stale CPU content over bytes the DMA is writing. So **clean+invalidate the buffer before arming RX DMA**: `SCB_CleanInvalidateDCache_by_Addr(...)`. Cleaning first is what protects the neighbours (their dirty data is preserved); invalidating then guarantees no line of that range is resident when the DMA takes ownership.
  2. *Stale lines at read time.* The invalidate **after** completion is still required even though you invalidated before: during the transfer the M7 may **speculatively read or prefetch** the buffer (e.g. a stray pointer, a debug/watch view, a loop scanning the array) and refill valid-but-stale lines into the D-Cache. Therefore **the CPU must not touch the buffer while the DMA owns it**, and you must invalidate once more after the transfer completes, before reading.
- **Never *clean* an RX buffer the DMA owns** — a clean writes dirty lines back to memory **immediately**, so any stale CPU content still in those lines is overwritten straight onto the bytes the DMA has already written there. (Cleaning only *before* the DMA takes ownership, paired with an invalidate, is the safe pattern.)
- **Circular mode:** `HAL_UART_Receive_DMA(&huart1, rx_buf, RX_BUF_LEN)` has **no circular parameter** — circular mode is a property of the DMA stream, set in its init struct (or via `HAL_DMA_Start_IT` on a pre-configured handle):

```c
huart1.hdmarx->Init.Mode          = DMA_CIRCULAR;   /* or DMA_NORMAL */
huart1.hdmarx->Init.Direction     = DMA_PERIPH_TO_MEMORY;
huart1.hdmarx->Init.PeriphInc     = DMA_PINC_DISABLE;
huart1.hdmarx->Init.MemInc        = DMA_MINC_ENABLE;
huart1.hdmarx->Init.PeriphDataAlignment = DMA_PDATAALIGN_BYTE;
huart1.hdmarx->Init.MemDataAlignment   = DMA_MDATAALIGN_BYTE;
HAL_UART_Receive_DMA(&huart1, rx_buf, RX_BUF_LEN);
```

  The DMA then wraps continuously and fires `RxHalfCplt` / `RxCplt`. Maintain one half at a time, in its own callback (these two callbacks replace the whole-buffer one of §2), and leave the other half alone:

```c
void HAL_UART_RxHalfCpltCallback(UART_HandleTypeDef *h) {
    SCB_InvalidateDCache_by_Addr((volatile int32_t *)rx_buf,
                                 (int32_t)(RX_BUF_LEN / 2u));
    process_received(rx_buf, RX_BUF_LEN / 2u);
}
void HAL_UART_RxCpltCallback(UART_HandleTypeDef *h) {
    uint8_t *p = &rx_buf[RX_BUF_LEN / 2u];
    SCB_InvalidateDCache_by_Addr((volatile int32_t *)p,
                                 (int32_t)(RX_BUF_LEN / 2u));
    process_received(p, RX_BUF_LEN / 2u);
}
```

  Each half must itself be 32-byte aligned (make `RX_BUF_LEN` a multiple of 64 and keep the split at the midpoint), otherwise you invalidate a shared boundary line.

## 5. Alternatives to per-transfer cache maintenance

- **MPU non-cacheable region:** map the DMA buffer region (or a dedicated page of AXI SRAM) as **Normal, Inner/Outer non-cacheable** (MPU attributes TEX=0b001, C=0, B=0; in HAL, `MPU_ACCESS_NOT_CACHEABLE`). Then no maintenance calls are needed — this is the most robust fix; put all DMA buffers there. Note the Cortex-M7 quirk from §1: a **Shareable** region is not D-cache-cached by default (SIWT cleared), which also avoids the problem; even with SIWT set (write-through) you would still need the RX invalidate.
- **Use DMA-reachable memory:** on STM32H74x/75x, **DMA1/DMA2 and BDMA cannot reach DTCM/ITCM** — but the **MDMA can**: it accesses the TCMs through the Cortex-M7's AHBS slave port. Reachability:
  - **DMA1/DMA2** (AHB masters, D2 domain): AXI SRAM (0x2400_0000), SRAM1/2/3, **and the D3-domain SRAM4 and backup SRAM** (reached via the D2-to-D3 AHB bus in the bus matrix) — **not** DTCM/ITCM.
  - **MDMA** (D1, 64-bit burst mover): AXI SRAM, SRAM1/2/3, SRAM4 — **and ITCM/DTCM**, via the Cortex-M7 AHBS slave port.
  - **BDMA** (small, 8-channel, D3 low-power domain): **D3 memories only — SRAM4 and backup SRAM**; not SRAM1/2/3, not the AXI SRAM, and not DTCM.
  Note that **SRAM4 is reachable by DMA1/DMA2, MDMA and BDMA alike**, making it a natural common place to share buffers across DMA masters. So DMA1/DMA2 buffers live in AXI SRAM, SRAM1–3 or SRAM4/backup SRAM, BDMA buffers in SRAM4 (or backup SRAM); prefer a **non-cacheable MPU region** of AXI SRAM (or of D2/D3 SRAM). DTCM is for speed-critical CPU data (and MDMA transfers only).
- **Which DMA serves which UART:** ordinary USARTs (USART1/2/3, USART6) are served by **DMA1/DMA2** through the GDMA/DMAMUX; **LPUART1**, being in the D3 low-power domain, is served by **BDMA** — so an LPUART1/BDMA transfer's buffer **must be placed in SRAM4** (or backup SRAM), since BDMA cannot reach AXI SRAM or SRAM1/2/3.
- **Hardware coherency note:** unlike some other vendors' parts, the STM32H7 M7 has **no DMA-coherent interconnect**, so software maintenance (or an MPU non-cacheable region) is mandatory.

## 6. Summary

| Case | When | CMSIS call | Reason |
|------|------|-----------|--------|
| TX | before `HAL_UART_Transmit_DMA` | `SCB_CleanDCache_by_Addr(addr, size_bytes)` | Flush dirty lines to RAM so the DMA reads fresh data |
| RX | before arming the DMA (**required** whenever the buffer may hold dirty lines; only skippable if you can prove it has no resident/dirty lines) | `SCB_CleanInvalidateDCache_by_Addr(addr, size_bytes)` | Clean preserves neighbours' dirty data; invalidate leaves the range unresident so DMA writes are not overwritten by write-back |
| RX | after the DMA completes / per half in circular mode | `SCB_InvalidateDCache_by_Addr(addr, size_bytes)` | The M7 may speculatively refill stale lines during the transfer; drop them so the CPU reads DMA-written data. The CPU must not touch the buffer while the DMA owns it |

Sizes: **32-byte aligned buffers, byte-count multiples of 32**, `dsize` in **signed bytes**. Best long-term fix: MPU-mark the buffer region non-cacheable.
