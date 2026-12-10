Done. Both deliverables are written and verified as far as a host environment allows.

## What I delivered

**`answer.c`** — a register-level STM32F4 USART RX driver (no HAL):
- Stream-mode DMA in **circular mode** into a 256-byte buffer, byte size, memory-increment, peripheral→memory
- **DMA half-transfer / transfer-complete** interrupts and the **USART IDLE** interrupt all call a shared `dma_sync_head()` that computes the DMA write position from `M0AR` and publishes the head
- **Lock-free SPSC API**: `uart_rx_available()` / `uart_rx_read()`, using absolute producer/consumer counters (`head_abs` written only by ISRs, `tail_abs` written only by the main loop) with C11 `_Atomic` release/acquire ordering
- **Full-stop/restart**: the DMA is halted when the window fills (`avail ≥ 248`) and restarted by `uart_rx_read()` once room frees — no unread data is ever overwritten, and the full/empty distinction never becomes ambiguous
- Compiles clean with `arm-none-eabi-gcc -std=c11 -Wall -Wextra`

**`answer.md`** — explains:
- **Write position**: `pos = (M0AR − rx_buf) & 0xFF`; each ISR accumulates `diff = (pos − last_pos) & 0xFF` into an absolute `head_abs` (valid because HT/TC fire at least every half buffer, so diff < 256)
- **Wraparound**: positions modular, counters absolute; `available = head_abs − tail_abs` with the invariant `avail < 256` enforced by the full-stop logic
- SPSC lock-free reasoning, interrupt-time detection, and device-specific notes (stream/IRQn/baud — must be verified per board)

## Verification done
- Host-side simulation of the driver's exact ring-buffer logic (absolute counters, modular positions, ISR every 128 bytes, random consumer reads, halt/restart) — 4M steps, invariant `avail < 256` held, no overwrite, no loss
- The first version (modular position head, no full-stop-safe absolute counter) was caught and fixed — it could not detect a full buffer once the DMA wrapped

Remaining manual steps (documented in `answer.c`): enable DMA/USART clocks, NVIC enables (`USART1_IRQn`, `DMA1_Stream5_IRQn` — rename handlers to your device's entry points), set `USART_BRR` (baud), and confirm the DMA stream/base for your specific TRM.