Done. Wrote `answer.md` covering:

**Why stale data:** The M7 D-cache sits between the CPU and AXI SRAM, but DMA is a bus master that accesses physical memory directly, bypassing the cache.
- **RX:** DMA writes land in RAM, but the CPU may read stale cached lines and never see the new bytes.
- **TX:** CPU writes sit dirty in cache; DMA reads the old contents of AXI SRAM and transmits stale data.

**Buffer requirement:** Cache maintenance works on 32-byte cache lines, so buffers must be **32-byte aligned** with **sizes rounded up to 32-byte multiples** — otherwise partial-line clean/invalidate would clobber adjacent variables sharing the line.

**CMSIS calls:**
- Before TX DMA: `SCB_CleanDCache_by_Addr(tx_buf, size)` — flush dirty lines to RAM so DMA reads fresh data.
- After RX DMA completes (in the transfer-complete handler): `SCB_CleanInvalidateDCache_by_Addr(rx_buf, size)` — discard stale lines so the CPU reads what DMA wrote.