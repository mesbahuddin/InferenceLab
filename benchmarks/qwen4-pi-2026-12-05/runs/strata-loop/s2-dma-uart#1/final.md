Done. Both deliverables are in the working folder:

**`answer.c`** — complete STM32F4 UART RX driver (register-level CMSIS, no HAL/LL):
- 256-byte circular DMA buffer on DMA2 Stream2 Ch4 → `USART1->DR`
- HT (fires at write pos 128) and TC (fires at wrap to 0) DMA interrupts **plus** UART IDLE interrupt for low-latency short messages
- Lock-free SPSC API: `uart_rx_available()` / `uart_rx_read()` using free-running 32-bit producer/consumer counters; ISR is the sole writer of the buffer + producer counter, main loop the sole writer of the consumer index
- Full `uart_rx_init()` (clocks, GPIO PA9/PA10 AF7, USART 8N1, DMA circular config, NVIC)

**`answer.md`** — explanation covering:

1. **DMA write position**: computed as `pos = RX_BUF_SIZE - NDTR`, read fresh from the stream's `NDTR` register on every interrupt — hardware is the single source of truth, so the driver can't drift.
2. **Wraparound**: handled at two levels —
   - *Producer (ISR)*: converts each offset into a masked forward delta `(pos - last_pos) & 0xFF` and accumulates into a free-running 32-bit total, so HT/TC deltas are exactly 128 and IDLE deltas are < 256; the total never aliases.
   - *Consumer*: masks the read index with `0xFF` (valid because 256 is a power of two) so physical wrapping is invisible, and `avail = prod - cons` uses unsigned wraparound arithmetic — also eliminating the classic full-vs-empty ambiguity of raw head/tail pointers.
3. **Interrupt safety**: single-copy-atomic 32-bit snapshot of `prod` before copying, consumer never reads past the snapshot, so an ISR preempting a read only writes bytes not yet claimed — no locks, no interrupt disables needed.