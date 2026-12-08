Done. Both deliverables are in the folder:

## `answer.c` — the driver

**Architecture** (register-level, CMSIS names only, no HAL):
- **DMA2 Stream 5, channel 4** (USART1_RX per RM0390 request map) fills a **256-byte circular buffer** in peripheral→memory, byte-wide mode with `CIRC | MINC | HTIE | TCIE | EN`.
- **Three interrupt sources** all funnel into one idempotent `dma_rx_drain()`:
  - DMA **half-transfer** and **transfer-complete** (every 128 bytes),
  - UART **IDLE** interrupt (delivers short bursts <128 B with low latency; cleared via the read-SR-then-DR sequence, skipping the DR read if `RXNE` is set so DMA never loses a byte).
- The ISR drains the DMA buffer into a **512-byte software SPSC ring**; `uart_rx_available()` / `uart_rx_read()` operate only on that ring, so the app can never race the circular DMA overwrite. If the app falls >512 B behind, **new bytes are dropped and counted** (never corrupting queued data).

**Lock-free SPSC safety**: single producer (ISRs) writes `ring_wr`, single consumer (main loop) writes `ring_rd`; both are monotonic 32-bit counters — atomic on Cortex-M4, disjoint ownership, `__DSB()` before publishing each index so data is always visible before the counter update. ISR pre-emption of the consumer is safe because each side's snapshot of the other's counter is only ever conservative.

## `answer.md` — the explanation

Covers the required points:
- **DMA write position**: `pos = 256 − CNDTR` (DMA counts down; TC reloads CNDTR to 256, so position wraps to 0 naturally).
- **Wraparound**: logical-position arithmetic `n = pos > old ? pos−old : 256−old+pos`, plus two-chunk copies (split at the buffer end) for both the DMA buffer and the masked power-of-two software ring.
- Memory-ordering, overflow policy, and interrupt rationale.

**Verification**: I compile-checked `answer.c` (clean with `-Wall -Wextra -Werror`) against stubbed CMSIS registers, then ran a simulated-hardware test that fires real HT/TC/IDLE IRQs: small-burst-via-IDLE, 300 B across the DMA wrap, overflow policy (88 bytes dropped, oldest 512 intact and contiguous), and 4096 B interleaved produce/consume across many wraps with zero loss — all passed. (Two bugs found this way were fixed: DMA stream IRQ flags read from `DMA2->ISR`, and a `CNDTR` typo.)