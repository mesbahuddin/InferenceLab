Done. Delivered in `F:/InferenceLab/benchmarks/qwen4-pi-2026-12-05/runs/unsloth/s2-dma-uart#1/work`:

**`answer.c`** — register-level STM32F4 UART RX driver (no HAL):
- USART2 + DMA1 Stream 2 Ch 4, 256-byte buffer in circular mode (`DMA_SxCR_CIRC`, `CNDTR` reloads on TC)
- HT + TC DMA interrupts and USART `IDLEIE` interrupt all publish the producer head index
- Lock-free SPSC API: `uart_rx_available()` / `uart_rx_read()` using monotonic `uint32_t` counters (`g_wr_head` producer-owned, `g_rd_tail` consumer-owned), with DMA barrier instructions and overrun resync

**`answer.md`** — explanation covering:
- **DMA write position:** derived as `RXBUF_SIZE - DMA_STREAM->CNDTR` (bytes-remaining → bytes-written), snapshotted into `g_wr_head` on every HT/TC/IDLE ISR
- **Wraparound:** monotonic counters + power-of-two mask (`& 255`), two-run copy for reads straddling the buffer end, unsigned wrap-safe `head - tail` arithmetic, `__DMB()` ordering, and overrun detection (`avail > 256` → drop oldest, keep newest)