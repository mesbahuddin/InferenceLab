Done. `answer.md` contains the explanation and the required calls:

- **Root cause:** DMA doesn't snoop the Cortex‑M7 D‑cache; TX writes sit dirty in cache so the DMA reads stale memory, and RX data written by DMA isn't visible to the CPU if stale/dirty lines remain cached.
- **TX:** `SCB_CleanDCache_by_Addr((uint32_t *)tx_buf, size)` before the DMA starts (clean, never invalidate — invalidating would discard dirty CPU data).
- **RX:** `SCB_InvalidateDCache_by_Addr((uint32_t *)rx_buf, size)` after the DMA completes.
- **Buffer requirement:** 32‑byte (cache‑line) aligned, size rounded up to a multiple of 32, with no other live data sharing the first/last line.