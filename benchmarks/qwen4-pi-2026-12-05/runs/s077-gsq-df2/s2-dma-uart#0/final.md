Done. Both deliverables are written in the working folder:

**`answer.c`** — Complete register-level driver for STM32F4 (USART1 + DMA2 Stream 2, Ch 4):
- 256-byte circular DMA buffer, `DMAR` enabled so every byte goes straight to memory
- Write position derived from hardware: `write_pos = (256 - DMA2_Stream2->CNDTR) & 255` — an atomic snapshot, never shadowed in software
- `uart_rx_available()` / `uart_rx_read()` lock-free SPSC API with two-segment wraparound copy
- DMA HT/TC ISRs (every 128/256 bytes) and the UART IDLE ISR as new-data/frame-boundary notifications via event bits; ORE handling included
- Correct init order (DMA stream programmed before `UE` is set)

**`answer.md`** — Explanation covering:
- Why the write index comes from `CNDTR` (counts down until wrap in circular mode) instead of an ISR-tracked pointer, and why that's race-free (32-bit atomic register snapshot, DMA only writes ahead of consumer)
- Modular wraparound arithmetic (`(write - cons) & 255`), the 255-byte capacity caveat, and the two-segment memcpy
- IDLE/HT/TC interrupt roles and the SPSC safety argument (single producer = DMA hardware, single consumer = main loop, one atomic writer per index, no interrupt masking needed)

One caveat noted in both files: since this is for a specific MCU you'd compile against `stm32f4xx.h` (CMSIS) — the `DMA_SxCR_*` and `USART_CR*` bit macros come from there; I couldn't compile-verify here since no toolchain/arm headers are present in this folder.