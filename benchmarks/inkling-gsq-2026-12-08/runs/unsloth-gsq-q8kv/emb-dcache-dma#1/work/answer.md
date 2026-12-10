# Cache maintenance for DMA TX/RX on STM32H7

## Why the data is stale / out of date

The Cortex-M7 on the STM32H7 has a write-back data cache, and AXI SRAM is a
memory region that the DMA controller accesses directly. The DMA does **not**
snoop the CPU's cache and does **not** invalidate or flush cache lines itself.
All reads/writes by the DMA go to AXI SRAM, while all CPU reads/writes of those
addresses may go through (or bypass, depending on the MPU/cacheability) the
cache. The two agents therefore see different copies of the buffer:

### TX side — transmitted data is old

The CPU writes bytes into the TX buffer in AXI SRAM. Those writes sit dirty in
the D-cache; the actual SRAM bytes are unchanged until a line is evicted or
explicitly cleaned. When the UART TX DMA starts, the DMA engine reads the buffer
from AXI SRAM — it therefore transmits the **previous** contents, not the data
the CPU just wrote.

Fix: clean (flush) the dirty cache lines for the buffer to SRAM **before**
starting the TX DMA.

### RX side — received data is stale

The RX DMA writes received bytes into the buffer in AXI SRAM. The CPU's cache
still holds (old, possibly dirty) lines for those addresses from earlier use of
the buffer. When the RX completes and the CPU reads the buffer, it hits the
cache and sees **stale bytes** instead of the freshly DMA-written data. (Worse,
if such a line were dirty, the eviction/write-back later could overwrite the
fresh DMA data with stale garbage.)

Fix: invalidate the cache lines for the buffer **after** the RX DMA completes,
so subsequent CPU reads are fetched from AXI SRAM where the DMA wrote the data.

## Exact CMSIS calls

Before starting the TX DMA (clean dirty lines so the DMA sees fresh data):

```c
#include "core_cm7.h"   // CMSIS device header provides CMSIS intrinsics

static uint8_t tx_buf[TX_BUF_SIZE] __attribute__((aligned(32)));
// ... fill tx_buf with the data to send ...

SCB_CleanDCache_by_Addr((uint32_t)tx_buf, TX_BUF_SIZE);
// (the call includes the required DSB; DMA start follows after it)
// ... start the TX DMA ...
```

After the RX DMA completes (invalidate stale lines so the CPU re-reads from SRAM):

```c
static uint8_t rx_buf[RX_BUF_SIZE] __attribute__((aligned(32)));
// ... RX DMA done (IRQ / DMA state check) ...

SCB_InvalidateDCache_by_Addr((uint32_t)rx_buf, RX_BUF_SIZE);
// ... read rx_buf ...
```

The range variant `SCB_InvalidateDCache_by_Range(start, end)` is equivalent for the RX path.

Note that `SCB_CleanDCache_by_Addr` / `SCB_InvalidateDCache_by_Addr` round the
covered range out to whole 32-byte cache lines, so pass the **full buffer** size
(not just the bytes received). Cleaning (TX) must not be confused with
invalidation — invalidation would discard the CPU's dirty TX writes, which is
the opposite of what TX needs. For RX, the invalidate must not be replaced with
a clean.

## Requirement on the buffers

- **Cache-line aligned**: base address aligned to the Cortex-M7 D-cache line
  size (32 bytes) — e.g. `static uint8_t ... __attribute__((aligned(32)))`.
- **Cache-line sized**: the buffer length must be a multiple of 32 bytes
  (round up to the next 32-byte boundary). Maintenance calls operate on whole
  lines; flushing/invalidating a range that spans a line shared with unrelated
  data would wrongly discard neighboring dirty data.
- **In DMA-accessible memory**: the buffers must reside in AXI SRAM (or
  another memory region the DMA may address), so the DMA can reach them at all.
- Optionally, mark the buffer region non-cacheable via the MPU so no cache
  maintenance is needed on the CPU path — a valid alternative, but not a
  substitute for the DMA side, which must still see the data in SRAM.
