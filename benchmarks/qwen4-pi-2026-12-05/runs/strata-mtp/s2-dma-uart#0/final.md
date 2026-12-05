Done. Delivered both files:

**`answer.c`** — a complete STM32F4 UART RX driver (USART1 / DMA2 Stream2, register-level CMSIS, no HAL):
- 256-byte circular DMA buffer (`rx_buf`), `CNDTR` reloaded automatically on wrap
- DMA HT/TC interrupts + USART IDLE interrupt as data-arrival notifications (ISRs only clear flags + optional callback — no copying, deliberately minimal)
- `uart_rx_available()` / `uart_rx_read()` lock-free SPSC API: consumer keeps a private `head` index; write position is read live from hardware; reads split the `memcpy` at the buffer wrap point
- Careful detail: the IDLE ISR must *not* read `UART->DR` (DMA owns DR; a SW read would steal a byte)

**`answer.md`** — explanation, summarized:
- **Write position**: `write_pos = (256 - CNDTR) & 255` — derived from hardware every call, never cached, so no producer-side state can race or be lost. Buffer size is a power of two so masking replaces modulo.
- **Wraparound**: `avail = (uint16_t)(write_pos - head)` — unsigned 16-bit subtraction handles the wrap implicitly; the consumer reads `write_pos` before `head` so it can only ever see stale-low (safe) counts, never over-counted bytes. Copies spanning the buffer end are split into two `memcpy`s, and `head` wraps via `& 255`.
- The SPSC invariant holds without locks: `head` has exactly one writer (main loop), `CNDTR` is a single atomic LDR on Cortex-M4.

Note: I couldn't compile-verify since this needs the STM32F4 CMSIS device headers (`stm32f4xx.h`), which aren't present in this folder; the code targets the standard F407 register layout (DMA2_Stream2, channel 4, USART1 on PA9/PA10, AF7).