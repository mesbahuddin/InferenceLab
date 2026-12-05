<thinking>
The user asks about STM32H7 Cortex-M7 with DCache on, DMA in AXI SRAM, stale data. Need to explain cache/DMA coherence: M7 DCache is non-coherent with DMA; buffers may live in cache, so DMA writes to RAM don't invalidate cache → stale reads; and CPU writes to TX buffer sit in dirty cache lines, RAM has old data → DMA sends old data. Need clean before TX start, invalidate after RX complete (and after DMA finishes, not just transfer count, or after DMA stop). Buffers must be cache-line aligned (32-byte lines on M7) and sizes multiple of 32, otherwise cleaning/invalidating adjacent lines can corrupt neighboring data — either place buffers in dedicated non-cacheable MPU region or align to 32 bytes.

CMSIS calls: SCB_CleanDCache_by_Addr((uint32_t*)buf, size) — note the CMSIS v5 API takes a pointer cast issue: in CMSIS 5, SCB_CleanDCache_by_Addr takes uint32_t *addr and int32_t dsize; the size must be a multiple of 32 and address aligned; many implementations expect the address rounded down. Actually STM32H7 HAL provides HAL_DFMT... Let's just give SCB_CleanDCache_by_Addr / SCB_InvalidateDCache_by_Addr.

Also mention: after RX DMA complete, invalidate must be done after DMA fully stopped/transfer complete interrupt; also invalidate before starting RX (to discard any dirty lines that would later write back over DMA data) — good practice: invalidate both before start and after complete. For TX: clean before start, and also for half-transfer/complete callbacks in circular mode.

Note alignment requirement: SCB_*_by_Addr operates on whole cache lines; if buffer not 32-byte aligned, the outer partial lines get cleaned/invalidated too → data loss/corruption of adjacent variables. Fix: __ALIGNED(32) attribute, or use an MPU region covering the buffers as non-cacheable (Device or Normal Non-cacheable), or size multiple of 32 padding.

Also mention the size argument in bytes (dsize in bytes), CMSIS 5.x signature: void SCB_CleanDCache_by_Addr (uint32_t *addr, int32_t dsize). Also there's SCB_CleanInvalidateDCache_by_Addr.

Also note HAL: HAL_MDMA... not needed. Note DCache prefetch/ write buffer considerations: also memory barriers __DSB()/__ISB(). Also mention that DMA into cacheable region and CPU reading — need invalidate before reading, and the DMA transfer-complete interrupt must be checked; in H7 the DMA complete interrupt is set when transfer done but there may be posted writes still in flight on the interconnect — small caveat: on H7 there's a known issue about DMA writes still being buffered; typically use the DMA TC interrupt plus ensuring FIFO flushed; HAL_FlushCPL... Actually there is a note that after DMA TCF you should also check FIFO. Minor.

Also note RX circular double-buffer: invalidate the not-yet-read half.

Let me write a concise but complete answer with code.

Include an alternative: place buffers in D2 SRAM (AHB SRAM) — doesn't help, DCache is still non-coherent for all memories. Only MPU non-cacheable region or DCache off solves.

Code example:

```c
#define CACHELINE 32
__attribute__((aligned(32))) static uint8_t txbuf[256];
__attribute__((aligned(32))) static uint8_t rxbuf[512];

/* TX start */
SCB_CleanDCache_by_Addr((uint32_t *)txbuf, sizeof(txbuf));
__DSB();
HAL_UART_Transmit_DMA(&huart, txbuf, sizeof(txbuf));
```

Note CMSIS expects pointer to uint32_t; in CMSIS 5.6+ signature is SCB_CleanDCache_by_Addr(uint32_t *addr, int32_t dsize). Cast.

RX:
```c
/* after DMA fully complete (TC callback / HAL_UART_Receive_DMA returned) */
SCB_InvalidateDCache_by_Addr((uint32_t *)rxbuf, sizeof(rxbuf));
process(rxbuf);
```
And before (re)starting RX: invalidate as well to drop dirty lines.

Note: CMSIS's InvalidateDCache_by_Addr rounds the start address down and the end up; so the buffer must be line-aligned and size multiple of 32 (or at least occupy whole lines with no shared partial line with other data).

Also mention M7 has separate I/D and the line size 32 bytes, and DCache write-allocate; also 64-byte for... M7 is 32-byte lines. H7 D-Cache line = 32 bytes. Yes.

Also mention: don't use clean-before-TX on the same buffer while RX DMA writing into it.

Also mention that the "stale" TX can also occur because the compiler/CPU writes remain in write buffer — __DSB after clean, actually clean does DSB/Clean&Invalidate operations with barrier; SCB_CleanDCache_by_Addr ends with dsb? The CMSIS implementation: loops dcbmva then "dsb 0" maybe? In CMSIS, SCB_CleanDCache_by_Addr does DSB at end? Let me recall: 

```c
__STATIC_INLINE void SCB_CleanDCache_by_Addr (uint32_t *addr, int32_t dsize)
{
  ...
  __DSB(); ... 
```
Actually CMSIS 5 implementation:
```c
  register uint32_t end;
  register uint32_t line;
  ...
  line = addr & ~0x1F;
  end = ((uint32_t)addr+dsize) & ~0x1F;
  do { __DCCIMVAC ... }
```
Hmm for clean it's __DCCMVAC. Then there's a "dsb" I think. I'll just add __DSB() defensively.

Also mention HAL has SCB_CleanInvalidateDCache_by_Addr for RX after completion in case CPU had touched it.

Write the answer with headings, keep it tight.

One more: for RX, "after the RX DMA completes" — must wait until DMA has fully finished, i.e., TCF event and FIFO drained; for UART DMA, HAL_UART_Receive_DMA TCF callback; invalidate exactly the region DMA wrote. Also in circular mode you must invalidate before processing only, and never clean.

Also mention the alternative: MPU region with TEX/Shareable Normal Non-cacheable — best for DMA descriptors/buffers.

Note also STM32H7 has DCache non-coherent with BDMA? BDMA is in D3 — also not coherent. Fine.

Length: moderate, code blocks.
</thinking>

## Why it happens

The Cortex‑M7 D‑Cache on the H7 is **not coherent with any DMA master** (MDMA/USART DMA live behind the AHB/AXI interconnect and snoop nothing). So:

* **TX sends old data** – your CPU writes into `txbuf`, the lines stay dirty in the D‑Cache (write‑back, write‑allocate). Main/AXI SRAM still holds the previous contents. The DMA reads RAM, not the cache → it transmits whatever was there last time (often zeros or a previous frame).
* **RX reads stale data** – the DMA writes the received bytes into SRAM, but the D‑Cache still holds the old line for that address. Your `memcpy`/parser reads from the cache → old bytes. Worse, when those dirty lines are later evicted, the cache **writes the stale data back over** the freshly received bytes.

Neither `volatile` nor barriers fix this; only cache maintenance (or making the buffers non‑cacheable) does.

## The two calls, and where they go

CMSIS 5 signatures (`dsize` in **bytes**, address cast through `uint32_t *`):

```c
void SCB_CleanDCache_by_Addr          (uint32_t *addr, int32_t dsize); /* C->RAM only */
void SCB_InvalidateDCache_by_Addr     (uint32_t *addr, int32_t dsize); /* RAM->CPU     */
void SCB_CleanInvalidateDCache_by_Addr(uint32_t *addr, int32_t dsize); /* both         */
```

Buffers must be **32‑byte (cache‑line) aligned and the size a multiple of 32 bytes**, otherwise the outer partial lines get cleaned/invalidated too and you silently corrupt/lose the neighbouring variables. Use `__attribute__((aligned(32)))` plus padded size.

```c
#define CL 32U
#define TXSZ 256U            /* multiple of 32 */
#define RXSZ 512U

__attribute__((aligned(CL))) static uint8_t txbuf[TXSZ];
__attribute__((aligned(CL))) static uint8_t rxbuf[RXSZ];

/* ---------- TX ---------- */
SCB_CleanDCache_by_Addr((uint32_t *)txbuf, TXSZ);   /* flush dirty lines to RAM  */
__DSB();                                           /* make sure the clean is done */
HAL_UART_Transmit_DMA(&huart1, txbuf, TXSZ);

/* ---------- RX (re)start ---------- */
SCB_InvalidateDCache_by_Addr((uint32_t *)rxbuf, RXSZ);  /* drop old dirty lines   */
HAL_UART_Receive_DMA(&huart1, rxbuf, RXSZ);

/* ---------- RX complete (UART TC callback, i.e. DMA finished) ---------- */
void HAL_UART_RxCpltCallback(UART_HandleTypeDef *h)
{
    SCB_InvalidateDCache_by_Addr((uint32_t *)rxbuf, RXSZ);  /* discard cached copy */
    parse(rxbuf, RXSZ);
}
```

Notes:
* Use `SCB_CleanInvalidateDCache_by_Addr` on the RX buffer if the CPU has ever written to it (e.g. memset/re‑arm), so no write‑back can clobber DMA data.
* In circular mode, invalidate **only** the half you are about to consume, and only after the half‑transfer/transfer event; never *clean* an RX buffer.
* Invalidate after the transfer is genuinely complete (TCF, DMA FIFO flushed / `__DSB()`), not at NDTR‑based polling of a stale flag.
* Never leave the maintenance region overlapping the DMA descriptor / UART registers — put those in a non‑cacheable MPU region.

## Cleaner long‑term fix

Map the DMA buffers (and descriptors) with the MPU as **Normal memory, Outer/Inner Non‑cacheable** (or shareable device), e.g. a 32‑byte‑granule region aligned to 32 KB covering AXI SRAM sub‑ranges used for DMA. Then no maintenance calls are needed at all and you avoid the alignment/partial‑line trap entirely; keep code, stack and other data cacheable. (Turning the D‑Cache off also works but costs far more performance.)