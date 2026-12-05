# STM32H7 + UART DMA: stale TX/RX data and the cache maintenance you must do

## 1. Why it happens: the Cortex‑M7 D‑cache is not coherent with the DMA

On STM32H7 (STM32H742/743/750/753, and the other H7 variants with the
Cortex‑M7):

* The CPU has a **16 KB L1 data cache** (plus a 16 KB instruction cache). It is
  enabled by `SCB_EnableDCache()` / `HAL_Init()` when `SCB->CCR` bit C is set.
* **AXI SRAM** (`D1` domain, `0x24000000 … 0x2407FFFF`, 1 MB) is a *normal,
  cacheable* memory. Accesses to it from the CPU go through the L1 D‑cache.
* **DMA1/DMA2 (and BDMA)** sit in the `D2`/`D3` domains and are masters on the
  *bus matrix / AHB*. Their transfers go **straight to AXI SRAM, bypassing the
  CPU's L1 cache entirely**.
* **There is no hardware coherency / snooping on the H7.** (This is unlike some
  other vendors' parts where the DMA is snooped by an L2 cache or a coherent
  interconnect.) Nothing tells the cache when a DMA moves data, and nothing
  invalidates or evicts cache lines on the CPU's behalf.

So the cache and RAM hold two independent copies of the buffer, and the copy
the DMA and the CPU each look at can differ. Both observed symptoms are the
classic two failure modes:

### TX sends *old* data — dirty cache lines never reach RAM

The CPU fills `tx_buf[]`. Those stores land in the D‑cache and the lines become
**dirty**; the write‑back to AXI SRAM happens lazily, only on eviction, on a
cache clean, or on cache disable. When the DMA is started it reads the *old*
contents of `tx_buf` in RAM, so the UART shifts out stale bytes (often the
previous message, or zeros on first use). It "sometimes" works because if the
buffer happened to be evicted, or if the linker/other code pushed the lines out,
RAM is up to date. Small buffers and repeated identical transfers hide the bug.

### RX gives *stale* data — stale clean lines are never invalidated

The CPU previously read `rx_buf[]` (or the buffer was read once and its lines
are still resident). The DMA then writes new bytes into AXI SRAM. The cache
still holds the **old, valid copy** of those lines, so the CPU's subsequent
reads are satisfied from the cache and it sees the *old* data. Larger or freshly
allocated buffers appear to work because nothing had them cached yet — hence the
intermittent, "it works until I print/debug the buffer" behaviour. Debugging
(making the CPU touch the buffer) can even make the bug appear or disappear,
which is the usual tell‑tale sign.

> Rule of thumb: **DMA‑visible memory is either not cached, or you do the
> coherency by hand.**

## 2. The exact CMSIS calls

Line‑sized cache maintenance by address is done with the CMSIS `SCB_*DCache_by_Addr`
helpers (`cmsis_armcc.h` / `cmsis_gcc.h`, core peripheral access, CP15/CP17
`DS` operations). Cache **line size on Cortex‑M7 = 32 bytes**
(`SCB->CT1` `DCACHELNSZ`; `DCACHE_LINE_SIZE` in the CMSIS/STM32 headers).

### 2.1 Before starting the TX DMA — **clean (flush) the TX buffer**

Push dirty lines out to AXI SRAM so the DMA reads what the CPU wrote.

```c
#include "cmsis_gcc.h"   /* __DSB, __ISB  (or cmsis_armcc.h) */

/* TX: flush CPU writes so they become visible to the DMA */
SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, (int32_t)tx_len);
__DSB();                       /* guarantee the DS ops complete before DMA starts */

HAL_UART_Transmit_DMA(&huart1, tx_buf, tx_len);
```

Use `SCB_CleanInvalidateDCache_by_Addr()` here **only if** `tx_buf` may also be
written by the DMA (half‑duplex ping‑pong). For a pure TX buffer, *clean* is
sufficient and *invalidate* would be dangerous (see §3.1).

Note: `HAL_UART_Transmit_DMA()` does **not** copy your buffer; it programs the
DMA from the address you pass, so cache maintenance is the caller's job.

### 2.2 After the RX DMA completes — **invalidate the RX buffer**

Throw away the stale copies so the CPU re‑fetches the DMA‑written bytes from
AXI SRAM.

```c
void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart)   /* or TC/HT/IDLE handler */
{
  /* RX: discard stale cache lines, then read the freshly DMA'd bytes */
  SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, (int32_t)rx_len);
  __DSB();

  uart_rx_parse(rx_buf, rx_len);
}
```

### 2.3 Also invalidate the RX buffer **before arming** the DMA (belt and braces)

If anything ever left those lines dirty (e.g. the buffer was cleared with
`memset`, or the same memory was a TX buffer in a previous half‑duplex frame), a
later **write‑back would overwrite bytes the DMA has already written**. Invalidate
up front so no stale dirty line can be evicted on top of DMA data:

```c
/* one-shot before starting a receive */
SCB_CleanInvalidateDCache_by_Addr((uint32_t *)rx_buf, (int32_t)RX_BUF_SIZE);
__HAL_UART_ENABLE_IT(&huart1, UART_IT_IDLE);   /* then your IDLE/TC handler */
```

For a **circular / double‑buffer RX**, invalidate the specific half (or the
`0..NDTR` region) in the HT/TC callback, *after* the DMA has moved past it,
never the half the DMA is currently writing.

### 2.4 Full worked example

```c
/* ---- DMA buffers: 32-byte aligned, padded, not shared with other data ---- */
#define CACHE_LINE            32U
#define TX_BUF_SIZE           256U
#define RX_BUF_SIZE           256U

/* Align *up* so the whole [base, base+size) range covers whole cache lines. */
#define ALIGN_UP(x, a)        (((x) + ((a) - 1U)) & ~((a) - 1U))
#define ALIGN_DOWN(x, a)      (((x)) & ~((a) - 1U))

__attribute__((aligned(CACHE_LINE)))
static uint8_t tx_buf[ALIGN_UP(TX_BUF_SIZE, CACHE_LINE)];

__attribute__((aligned(CACHE_LINE)))
static uint8_t rx_buf[ALIGN_UP(RX_BUF_SIZE, CACHE_LINE)];

/* ---------- helpers ---------- */
static void cache_clean(void *base, size_t len)
{
  uintptr_t start = ALIGN_DOWN((uintptr_t)base, CACHE_LINE);
  uintptr_t end   = ALIGN_UP((uintptr_t)base + len, CACHE_LINE);
  if (end > start) {
    __DSB();                                   /* order stores before the flush */
    SCB_CleanDCache_by_Addr((uint32_t *)start, (int32_t)(end - start));
    __DSB();                                   /* flush complete before DMA reads */
    __ISB();
  }
}

static void cache_invalidate(void *base, size_t len)
{
  uintptr_t start = ALIGN_DOWN((uintptr_t)base, CACHE_LINE);
  uintptr_t end   = ALIGN_UP((uintptr_t)base + len, CACHE_LINE);
  if (end > start) {
    __DSB();
    SCB_InvalidateDCache_by_Addr((uint32_t *)start, (int32_t)(end - start));
    __DSB();
  }
}

/* ---------- TX ---------- */
int uart_send(const uint8_t *data, uint16_t len)
{
  memcpy(tx_buf, data, len);                  /* CPU writes -> dirty lines   */
  cache_clean(tx_buf, len);                   /* (1) CLEAN: cache -> RAM     */
  return HAL_UART_Transmit_DMA(&huart1, tx_buf, len);   /* (2) DMA reads RAM */
}

/* ---------- RX, one-shot ---------- */
void uart_recv_start(void)
{
  cache_invalidate(rx_buf, RX_BUF_SIZE);      /* (1) drop stale lines first  */
  HAL_UART_Receive_DMA(&huart1, rx_buf, RX_BUF_SIZE);
}

void HAL_UART_RxCpltCallback(UART_HandleTypeDef *h)
{
  cache_invalidate(rx_buf, RX_BUF_SIZE);      /* (2) invalidate AFTER DMA done */
  process(rx_buf, RX_BUF_SIZE);               /* (3) now reads fetch fresh RAM */
  uart_recv_start();
}
```

Signatures (CMSIS 5, `core_cm7.h`), note the **`int32_t` byte size**:

```c
void SCB_CleanDCache_by_Addr          (volatile uint32_t *addrs, int32_t dsize);
void SCB_InvalidateDCache_by_Addr     (volatile uint32_t *addrs, int32_t dsize);
void SCB_CleanInvalidateDCache_by_Addr(volatile uint32_t *addrs, int32_t dsize);
void SCB_CleanInvalidateDCache        (void);   /* whole cache: use sparingly  */
void SCB_EnableDCache                 (void);
```

## 3. Requirements on the buffers (not optional — these are what makes it correct)

### 3.1 32‑byte (cache‑line) alignment of the buffer base address
All the `*_by_Addr` operations work on **whole 32‑byte lines**: a range request
is rounded out to the lines it overlaps. Consequences:

* If `rx_buf` starts mid‑line, the invalidate **discards the rest of that line
  too**. If a neighbouring variable shared that line and was dirty, you silently
  lose it (`clean_invalidate` writes back nothing for it), and the CPU keeps
  reading whatever the line re‑fetch returns. That's data corruption, not just
  stale data.
* If `tx_buf` starts mid‑line, the clean is harmless to the neighbour but the
  neighbour's dirty data in that line is *also* flushed — fine — however a
  partially covered line means the DMA may read bytes that were never intended
  to be sent, and the last partial line may not be flushed at all.

So: **align every DMA buffer to 32 bytes** (`__attribute__((aligned(32)))`,
`__ALIGNED(32)`, or a linker‑script `.dma_buffer (noinit)` section with
`. = align(32)`), and **pad the length up to a multiple of 32** so the range
covers whole lines.

### 3.2 No cache‑line sharing ("false sharing") with other variables
A DMA buffer must not share a cache line with variables that the CPU (or the DMA)
touches independently. Put DMA buffers in their own aligned section/object so each
buffer occupies an integral number of lines and never abuts anything else:

```c
/* GCC / IAR / Keil: dedicated, aligned, isolated section */
__attribute__((section(".dma_buffers"), aligned(32)))
static uint8_t rx_buf[256];
```

```ld
/* linker script */
.dma_buffers (NOLOAD) : {
  . = ALIGN(32);
  *(.dma_buffers)
  . = ALIGN(32);
} >RAM_D1
```

### 3.3 The buffer must be in DMA‑reachable, normal cacheable memory
AXI SRAM (`0x24000000`) is reachable by DMA1/DMA2 and is cacheable — that's the
case here. **DTCM (`0x20000000`) is *not* accessible by DMA1/2/3** (CPU‑only TCM),
so you cannot fix this by moving a buffer into DTCM *and* expecting the DMA to
work; but if the buffer *is* in DTCM and used only by the CPU, no maintenance is
needed at all (DTCM is not cached). SRAM1/2/3 (`0x20010000`…`0x30000000`) are
reachable by DMA and are also cacheable, so the same rules apply.

### 3.4 Ownership discipline: never maintain a range the DMA is actively using
* TX: clean **after the buffer is fully filled, before** enabling/arming the DMA.
* RX: invalidate **after** the DMA has finished (or after it has passed the
  region in circular mode), **before** the CPU reads it.
* Never `SCB_CleanInvalidateDCache_by_Addr()` over a region the DMA is writing:
  you would race with the transfer and can lose received bytes.
* Ordering matters: use `__DSB()` (the `DS` operations are not guaranteed
  complete when the helper returns) so the flush lands in RAM before the DMA
  descriptor/DMA enable is written.

### 3.5 Don't use whole‑cache operations as the fix
`SCB_CleanInvalidateDCache()` / `SCB_CleanDCache()` / `SCB_DisableDCache()` are
legal but throw away *all* dirty data application‑wide, cost the whole cache's
write‑back time in the UART path, and mask the real bug. Use the by‑address forms.

### 3.6 Alternatives worth knowing
* **MPU**: map the DMA buffer region as **Non‑cacheable** (Normal, outer/inner
  non‑cacheable, shareable) in `MPU->RNR/RBAR/RASR` before enabling the MPU.
  Then no maintenance calls are needed at all — at the cost of cacheable‑region
  bookkeeping and slower CPU access. This is the "no‑bugs" option for
  long‑lived DMA buffers.
* **DMA‑reachable non‑cached RAM**: some H7 parts allow remapping/attributing
  specific SRAM banks; same idea as the MPU.
* If you must keep the buffers cacheable (performance), stick to §2 + §3.

## 4. One‑line summary

The Cortex‑M7 D‑cache and the H7 DMA are **not coherent**: the DMA talks to AXI
SRAM behind the CPU's back. Therefore

```c
/* before TX DMA  */ SCB_CleanDCache_by_Addr((uint32_t*)tx_buf, len);  __DSB();
/* after  RX DMA  */ SCB_InvalidateDCache_by_Addr((uint32_t*)rx_buf, len); __DSB();
/* before arm RX  */ SCB_CleanInvalidateDCache_by_Addr((uint32_t*)rx_buf, size);
```

and the buffers must be **32‑byte aligned, padded to a whole number of cache
lines, isolated from other data in their cache lines, in DMA‑reachable memory,
and maintained only when the DMA is not touching that range** — or be placed in
an MPU‑marked non‑cacheable region instead.
