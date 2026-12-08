Done. Wrote the answer to `answer.md`.

**Summary of the task answer:**

- **Why stale:** The Cortex-M7 D-cache is not hardware-coherent with DMA. DMA reads/writes AXI SRAM directly, so dirty cache lines holding CPU-written TX data never reach SRAM (TX sends old data), and stale cache lines mask DMA-written RX data from the CPU (RX reads old data).
- **Fix — TX:** `SCB_CleanDCache_by_Addr()` (write back) before starting the TX DMA.
- **Fix — RX:** `SCB_InvalidateDCache_by_Addr()` after DMA completion, before the CPU reads the buffer.
- **Buffer requirement:** buffers must be 32-byte cache-line aligned with lengths a multiple of 32 bytes and must not share cache lines with other data, since the maintenance ops work on whole lines and would otherwise discard/resurrect neighboring variables' data.