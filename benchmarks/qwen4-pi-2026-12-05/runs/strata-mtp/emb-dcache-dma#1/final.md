Done. Wrote `answer.md` (272 lines, 8 fenced code blocks).

**Summary of the answer:**

**Why it happens** — On STM32H7 the Cortex‑M7's 16 KB L1 D‑cache is **not coherent** with DMA: DMA1/DMA2 are bus‑matrix masters that read/write AXI SRAM (`0x24000000`, normal cacheable memory) *behind* the CPU's back, and there's no snooping. So:
- **TX sends old data** — the CPU's fills leave *dirty* lines in cache; write‑back is lazy, so the DMA reads stale RAM.
- **RX is stale** — the DMA writes RAM, but *old valid* lines are still cached, so CPU reads are satisfied from cache.

**Exact CMSIS calls** (`int32_t` byte size, 32‑byte lines on M7):
```c
SCB_CleanDCache_by_Addr((uint32_t*)tx_buf, len);        __DSB();  /* before TX DMA */
SCB_InvalidateDCache_by_Addr((uint32_t*)rx_buf, len);   __DSB();  /* after RX DMA  */
SCB_CleanInvalidateDCache_by_Addr((uint32_t*)rx_buf, size);       /* before arming RX */
```
plus a helper that aligns the range down/up and brackets the DS ops with `__DSB()`/`__ISB()`.

**Buffer requirements** — the part that actually makes it correct: 32‑byte alignment of the base, length padded to whole cache lines (unaligned `invalidate` destroys neighbours in the same line), no false sharing with other variables (dedicated aligned section + linker script), memory must be DMA‑reachable (DTCM is CPU‑only, not reachable by DMA1/2/3), and strict ownership — never maintain a range the DMA is actively using. Also notes why whole‑cache ops are the wrong fix, and the MPU non‑cacheable‑region alternative.