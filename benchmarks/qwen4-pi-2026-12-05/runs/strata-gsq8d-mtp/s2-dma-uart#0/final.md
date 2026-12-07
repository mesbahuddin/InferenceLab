Done. Delivered:

**`answer.c`** — complete register-level driver for USART1 RX on STM32F4:
- DMA1 Stream5 (Channel 4), circular mode, 256-byte aligned buffer
- Enabled DMA HT/TC interrupts and USART IDLE interrupt (ISRs only clear flags — no shared state)
- `uart_rx_available()` / `uart_rx_read()` implemented as a lock-free SPSC API
- `uart_rx_init()` sets clocks, AF pins, USART baud/CR, DMA stream, and NVIC

**`answer.md`** — explanation:
- **Write position**: never stored in software; derived from hardware as `write_pos = (256 − DMA1_Stream5->NDTR) & 255`. NDTR counts bytes remaining, so this gives the current write index at any instant.
- **Lock-free**: the producer is the DMA hardware itself (single 32-bit atomic NDTR load); the consumer keeps a private `rd_pos`; ISRs do no bookkeeping, so there's nothing to race with.
- **Wraparound**: `avail = (write_pos − rd_pos) & 255` handles the modulo; `uart_rx_read()` copies in up to two segments (to buffer end, then from index 0).
- Caveats: consumer must drain within 256 bytes or data is silently overwritten; buffer full-ambiguity note (max 255 usable slots).