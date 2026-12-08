Done. Both deliverables are in the folder:

**`answer.c`** — Complete register-level STM32F4 driver:
- USART1/PA10 → DMA2 Stream2 Ch4, **circular mode**, 256-byte aligned buffer, 8-bit minc, HT+TC interrupts enabled
- `DMA2_Stream2_IRQHandler` (HT/TC) and `USART1_IRQHandler` (IDLE, cleared via SR+DR read) each just publish the DMA position into `rx_tail`
- `uart_rx_available()` / `uart_rx_read()` as a SPSC lock-free ring API — consumer-only `rx_rd`, ISR-only `rx_tail`, single 32-bit volatile word per variable, no critical sections

**`answer.md`** — Explanation covering:

1. **DMA write position**: `write_pos = RX_BUF_SIZE - NDTR` (CNDTR counts *down*, so remaining bytes subtracted from size gives bytes written). Since the stream is never restarted, this is monotonic mod 256. ISRs snapshot it into `rx_tail` so the consumer never touches `NDTR` directly.

2. **Wraparound handling**: Both sides keep monotonic 32-bit counters; the actual offset is `counter & 0xFF`. Availability is `(uint32_t)(wr - rd)` — unsigned subtraction handles counter rollover automatically (the classic kfifo trick). The copy loop masks each index, so reads cross the buffer end seamlessly. Overflow (consumer stalled > 256 bytes) saturates availability at 255: data loss is detectable but memory stays safe.

3. **Why three interrupts**: HT/TC catch bulk arrivals and wraps; IDLE flushes short packets that never hit a DMA boundary — without it, a 5-byte message would be invisible to the consumer.

Note: I couldn't compile-verify since STM32F4 CMSIS headers aren't present in this folder; the code assumes `stm32f4xx.h` (USART1 + DMA2 Stream2 Channel4 as documented in the header comment).