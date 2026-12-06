Done. No compiler is available in this environment (and the code targets ARM CMSIS headers anyway), so I verified the logic by review instead.

## Deliverables

**`answer.c`** — Complete register-level STM32F4 UART RX driver:
- 256-byte DMA circular buffer (`rx_buf`), USART1_RX → DMA2 Stream2/Channel4
- DMA configured with `CCR_CIRC | MINC | DIR | HTIE | TCIE` — circular mode, so the DMA never stops
- Handlers for DMA stream IRQ (HT/TC/TE) and UART IRQ (IDLE + error clearing)
- Lock-free SPSC API:
  - `uart_rx_available()` — derives the write position live from `DMA->NDTR`
  - `uart_rx_read(dst, max)` — chunked copy with masking-based wraparound, overflow resync

**`answer.md`** — Explanation covering:
- **Write position:** `wr_pos = RXBUF_SIZE - NDTR`. Since NDTR counts down and reloads at each wrap, this is computed on-the-fly from hardware — a single source of truth with no shadow copy that could race.
- **Wraparound:** (1) power-of-two size means physical index = `pos & 255`; the read loop copies up to the physical buffer end and masks back to 0, so reads straddling the end need no special case. (2) `rd_pos` is a virtual, unbounded 32-bit cursor, so `avail = wr - rd` is a wrap-safe unsigned subtraction; if the consumer lags a full lap the difference under-wraps > 256, which is detected and resynced.
- **Why lock-free:** one writer per variable (hardware writes NDTR, consumer writes rd_pos only), DMA only appends ahead of the reader, Cortex-M4 stores are atomic, and a `dmb` defensively orders the copies before the cursor advances.