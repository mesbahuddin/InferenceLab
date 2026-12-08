Done. Delivered two files in the working folder:

**`answer.c`** — complete STM32F4 UART RX driver (register-level CMSIS, no HAL):
- `uart_rx_init(baud, apb_clock)` — GPIO/AF, DMA stream 2 (circular, MINC, direct mode, HTIE+TCIE), USART with `IDLEIE`, NVIC.
- `RX_DMA_IRQHandler` / `USART1_IRQHandler` — clear flags, recover from DMA errors, ack IDLE (SR→DR read). They do **no data movement** — notification only.
- `uart_rx_available()` / `uart_rx_read(dst, max)` — lock-free SPSC consumer API.

**`answer.md`** — explanation covering:

1. **DMA write position**: never stored in software — derived from hardware on every use as `head = (256 − CNDTR) & 0xFF`. CNDTR counts down and auto-reloads on wrap, so this is always the hardware's current write index; the atomic 32-bit read makes it race-free.

2. **Wraparound**: producer (hardware) and consumer (`rx_tail`) share one modular 0–255 coordinate space; buffered count is `(head − tail) & 0xFF` (unsigned subtraction wraps across the boundary for free), and the copy wraps `tail` byte-by-byte. Empty-vs-full ambiguity is resolved the standard SPSC way by sacrificing one slot (usable capacity 255, so `head == tail` means empty).

3. **Main-loop safety**: single producer (DMA)/single consumer with disjoint ownership, snapshot-head-then-copy (new bytes stay for the next call), atomic 32-bit accesses, and correctness even if interrupts are missed since the consumer polls CNDTR directly. IDLE's role is latency for short frames; HT/TC bound the lag for continuous streams to half a buffer.