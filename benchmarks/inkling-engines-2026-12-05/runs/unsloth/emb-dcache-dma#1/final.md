Done. Wrote `answer.md`.

Summary of the answer:

**Why stale data occurs:** the Cortex-M7's D-Cache covers the AXI SRAM buffers, but the UART DMA reads/writes SRAM directly over AXI — it never snoops the CPU cache. So dirty TX lines remain in the CPU cache while the DMA sees stale SRAM (transmitted data is old), and after RX the CPU serves reads from stale cached lines instead of the bytes DMA just wrote (received data is stale).

**Fix:**
- TX: `SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, tx_len);` before starting the DMA (write-back of dirty lines).
- RX: `SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, rx_len);` after DMA completion (discard stale cached lines).

**Buffer requirements:** 32-byte cache-line aligned (Cortex-M7), size a multiple of 32 bytes, living in cacheable AXI SRAM, and untouched by the CPU between maintenance and transfer.