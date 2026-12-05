# Why stale data appears: D-cache vs. DMA incoherence

## The problem

The Cortex-M7 on the STM32H7 has a **Harvard-style memory setup for the CPU**: a
separate L1 data cache (D-cache) and instruction cache, sitting between the core and
the bus matrix. The DMA controllers (and USART peripherals) are **bus masters that
access AXI SRAM directly through the bus matrix — they never snoop or invalidate the
CPU's D-cache**.

This creates two failure modes:

1. **TX sends old data.** The CPU writes the transmit buffer, but the modified cache
   lines sit in the D-cache ("dirty") and have not been written back to AXI SRAM.
   The DMA reads the *stale* contents of AXI SRAM, so the UART transmits outdated
   bytes.

2. **RX yields stale data.** The CPU previously read the receive buffer, leaving
   *clean* lines in the D-cache. The DMA fills the new data into AXI SRAM, but the
   CPU later reads the buffer and its reads are satisfied by those cached (old)
   lines instead of the freshly DMA-written SRAM.

Note that the buffers must live in **AXI SRAM (D2 domain, 0x2400_0000)**, which is
reachable by both the CPU and DMA. Buffers in ITCM/DTCM are not cacheable and don't
have this problem (DTCM is also the preferred place for DMA buffers precisely because
it bypasses the cache).

## The fix: explicit cache maintenance

The buffers must satisfy two **requirements**:

- **32-byte alignment** of the buffer start address (the M7 cache line is 32 bytes:
  4-way set associative, 64 sets, 32-byte lines).
- **Size rounded up to a multiple of 32 bytes**, so maintenance operations on the
  address range don't touch neighboring cache lines belonging to other data. If the
  buffer itself isn't 32-byte aligned, either pad it or invalidate/clean the rounded
  outer range and discard the partial edge bytes.

The exact CMSIS calls (from `cmsis_gcc.h` / core_cm7.h):

```c
/* Buffers in AXI SRAM, e.g. __attribute__((aligned(32))) */
__attribute__((aligned(32))) uint8_t tx_buf[TX_BUF_SIZE];
__attribute__((aligned(32))) uint8_t rx_buf[RX_BUF_SIZE];

/* Sizes rounded up to whole cache lines */
#define TX_BUF_BYTES  ((TX_BUF_SIZE  + 31U) & ~31U)
#define RX_BUF_BYTES  ((RX_BUF_SIZE  + 31U) & ~31U)

/* --- Before starting the TX DMA: push CPU's writes out to SRAM --- */
SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, TX_BUF_BYTES);
HAL_UART_Transmit_DMA(&huart1, tx_buf, TX_BUF_SIZE);

/* --- After the RX DMA completes (e.g. from the completion callback) --- */
SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, RX_BUF_BYTES);
/* Now safe to read rx_buf contents */
```

### Why each operation

- **TX: `SCB_CleanDCache_by_Addr`** writes back ("cleans") all dirty cache lines in
  the range to AXI SRAM but keeps them valid in cache. This makes the DMA-visible
  copy in SRAM current.

- **RX: `SCB_InvalidateDCache_by_Addr`** discards any cached copies of the lines so
  that subsequent CPU reads fetch the DMA-written data from AXI SRAM. It must be
  called only *after* the DMA has finished (e.g. in the transfer-complete callback or
  after polling the DMA flag); invalidating while the DMA is writing would throw away
  in-flight updates or cause them to be lost.

### Alternative for TX buffers that the CPU refills often

If the TX buffer is rewritten by the CPU while DMA may be reading it, a
**clean-and-invalidate** is safer, and is what many examples use for both directions:

```c
SCB_CleanInvalidateDCache_by_Addr((uint32_t *)tx_buf, TX_BUF_BYTES);
```

This must be used with care for RX: invalidating a *dirty* range flushes it to RAM,
which would **overwrite DMA-written data** — never clean/invalidate the RX buffer
after the DMA wrote it; only invalidate.

### Summary table

| Direction | When | Call |
|---|---|---|
| TX (CPU → DMA) | After filling buffer, before `HAL_UART_Transmit_DMA` | `SCB_CleanDCache_by_Addr` (or `SCB_CleanInvalidateDCache_by_Addr`) |
| RX (DMA → CPU) | After DMA-complete, before reading buffer | `SCB_InvalidateDCache_by_Addr` |

Buffer requirements: place in AXI SRAM, 32-byte align the start address, and operate
on the size rounded up to 32 bytes so no adjacent unrelated cache lines are affected.