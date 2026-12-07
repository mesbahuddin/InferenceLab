Done. Delivered both files in the working folder:

**`answer.c`** — complete STM32F4 UART RX driver (register-level, no HAL):
- USART1 RX → DMA2 Stream 2 (channel 4), **circular mode**, 256-byte power-of-two ring buffer
- HT / TC DMA interrupts + UART IDLE-line ISR for new-data events
- Lock-free SPSC API: `uart_rx_available()` and `uart_rx_read(dst, max)`
- Full init: GPIO AF7, DMA CCR/PAR/M0AR/NDTR, UART BRR/CR1/CR3, NVIC

**`answer.md`** — explanation. Key points on the question asked:

- **Write position**: never stored in software — derived from hardware: `wr_idx = (256 − NDTR) & 255`. NDTR decrements on every DMA-written byte and reloads at 256, so the producer's cursor is always readable from the register. Producer writes only NDTR; consumer writes only `rd_idx` — zero shared mutable state, hence lock-free and ISR-safe.
- **Wraparound**: power-of-two buffer → `& 255` mask maps position 0 and 256 identically, so indices never overflow; availability is `(wr − rd) & 255` via unsigned wrap. Reads crossing the buffer end are split into two contiguous copies (`[rd, 256)` then `[0, rest)`). NDTR is snapshotted once per availability check; since it only decreases, the snapshot can never lose bytes — worst case is a stale (safe) count.