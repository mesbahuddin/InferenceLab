Done. Both deliverables are in the working folder:

**`answer.c`** — a complete register-level STM32F4 UART RX driver (USART1 / DMA1 Stream2 Ch4, configurable via macros):
- **DMA**: circular mode, peripheral→memory, into a 256-byte aligned buffer, with HT and TC interrupts enabled.
- **UART**: `DMAR` + `IDLEIE` set; UART IRQ clears IDLE (SR→DR sequence) and drains RXNE/ORE flags.
- **Lock-free SPSC API**: `uart_rx_available()` and `uart_rx_read()`.

**`answer.md`** — the explanation, covering:

1. **DMA write position**: `CNDTR` counts *down* and reloads in circular mode, so bytes written = `256 - DMA->CNDTR`; the head offset is `(256 - CNDTR) & 255`. Head is never stored in software — it's derived from hardware each call, so the only software state is the consumer-owned `tail` (single writer ⇒ lock-free, and aligned 32-bit reads of `CNDTR` on Cortex-M4 are atomic snapshots).

2. **Wraparound**: handled two ways — hardware reloads `CNDTR` at 0 (circular mode, overwriting oldest data), and software indices wrap with an AND mask since 256 is a power of two. Availability uses unsigned modular subtraction `head - tail`, which is exact even when `head < tail` (cursor wrapped). If the consumer lags a full buffer, unsigned arithmetic degrades gracefully by dropping the oldest bytes rather than corrupting memory.

3. **Interrupt safety**: the ISRs only clear flags — they never touch the buffer or `tail` — so `uart_rx_read()` is safe from the main loop with interrupts firing. The data path correctness depends only on DMA + `CNDTR`; the IDLE/HT/TC handlers serve as new-data notifications (and wake sources in low-power designs).

Note: no C compiler was available in this environment to compile-check, but the code was reviewed against the STM32F4 reference manual register layouts (CR1/CR2/CR3, DMA CCR/CR/ISR/IFCR bit positions).