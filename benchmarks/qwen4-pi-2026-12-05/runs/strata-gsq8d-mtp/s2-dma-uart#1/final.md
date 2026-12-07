Done. Deliverables in the working folder:

**`answer.c`** — Complete register-level driver:
- USART1 (PA9/PA10, AF7) + DMA2 Stream 5 Channel 4 configured from scratch: GPIO, clocks, BRR, DMA CCR with `CIRC | MINC | TCIE | HTIE`, USART `IDLEIE`
- 256-byte buffer; DMA write position derived from `NDTR` (`widx = (256 - NDTR) & 0xFF`) — no software write-index variable, so the queue is truly lock-free
- `uart_rx_available()` and `uart_rx_read(dst, max)` with modular index math (`& 0xFF`) and two-segment copy for wraparound
- ISRs only notify (HT → drain warning, TC → wrap/wake, IDLE → catch short trailing bursts); RXNE deliberately not enabled so it can't fight the DMA

**`answer.md`** — Explanation covering:
- **Write-position computation**: the DMA's `NDTR` down-counter is the single atomic source of truth; write index is recomputed on demand rather than cached
- **Wraparound**: power-of-two masking makes `(widx - ridx) & 0xFF` correct for both normal and wrapped states; reads that straddle the buffer end are split into two segments; circular mode auto-reloads NDTR on TC with no re-arming
- **Why main-loop calls are safe**: producer (DMA) only moves forward atomically via hardware, consumer cursor has a single writer, notification flags are an optimization since availability is always recomputed from `NDTR`

Note: the code targets standard STM32F4 CMSIS register names (`stm32f4xx.h`); it can't be compile-verified here without ST headers, but the register fields/IRQ numbers (DMA2_Stream5_IRQn, USART1 channel 4 = DMA2 Stream 5) match the F4 reference manual.