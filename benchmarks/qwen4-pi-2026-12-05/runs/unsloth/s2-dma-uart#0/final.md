Delivered both files in the working folder:

**`answer.c`** — register-level STM32F4 UART RX driver (no HAL/LL):
- 256-byte DMA target, `DMA2_Stream2` circular, memory-increment, 8-bit, `HTIE|TCIE`, `NDTR=256`; USART1 with `IDLEIE`.
- Lock-free SPSC API: `uart_rx_available()`, `uart_rx_read()` (plus `uart_rx_lost()` diagnostic).
- Two absolute `uint32_t` cursors, each with a single writer (`rx_wr_total` = ISRs only, `rx_rd_total` = consumer only) → no mutex/critical section needed.
- One DMA vector handler dispatching HT/TC/TE via `DMA2->LISR`, plus the USART IDLE handler; all three call the same `rx_publish()`.
- Full init: GPIO AF7 on PA9/PA10, BRR, DMA stream config while disabled, NVIC setup.

**`answer.md`** — explanation. Key points:
- **DMA write position**: derived directly from the hardware down-counter, `pos = 256 - CNDTR` (atomic aligned halfword read), then folded into a monotonic absolute counter via a masked modular delta `adv = (pos - last_pos) & 255`. This is exact and self-correcting at HT/TC/IDLE boundary races, and unambiguous because two publishes are always < 256 bytes apart (HT/TC fire every 128 bytes).
- **Wraparound**: index wrap handled by `head = rx_rd_total & 255` with a two-piece memcpy (`first = 256 - head`); buffer wrap handled by the absolute counters — `0` = empty, `256` = exactly full (no sentinel byte, no head==tail ambiguity), and any value > 256 means the consumer lagged a full buffer, so it resynchronises to the newest 256 bytes and counts the loss (detected on both producer and consumer side).