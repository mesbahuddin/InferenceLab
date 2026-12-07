Done. Both deliverables are in the folder:

**`answer.c`** — complete register-level STM32F4 UART RX driver (compiles clean with `arm-none-eabi-gcc -Wall -Wextra -Werror -mcpu=cortex-m4`):
- USART1 (PA10/AF7) → **DMA1 Stream 2, Channel 4** in **circular** mode into a 256-byte aligned buffer
- **HT + TC DMA interrupts** and the **USART IDLE interrupt** (note: IDLEIE is in CR1 on F4, not CR3 — I verified all register layouts against the official `stm32f407xx.h` CMSIS header, which I fetched since only the SVD was on disk)
- Lock-free SPSC API: `uart_rx_available()` / `uart_rx_read()` with one-writer-per-index discipline (`s_tail` written only in ISRs, `s_head` only by the consumer)

**`answer.md`** — explanation covering:

1. **DMA write position**: always derivable from hardware as `write_pos = BUFSZ - NDTR` (NDTR counts down). The ISRs read it and cache it in a software shadow `s_tail`; hardware remains the source of truth, so missed/extra interrupt edges can't corrupt the count.

2. **Wraparound**: 256 is a power of two, so indices mask with `& 0xFF` (the TC case where `256 - NDTR = 256` folds to 0), and the byte count is the single modular subtraction `(tail - head) & 0xFF` — correct across any number of wraps with no branches and no full/empty state. Reads that straddle the wrap are split into at most two contiguous copies.

3. **ISR safety**: aligned 32-bit volatile accesses are atomic on Cortex-M4 and ISRs preempt rather than run concurrently with the main loop; the read API snapshots tail, copies only from `[head, tail)`, and commits the head after — so no locks, no critical sections.

The documented limitation (classic circular-buffer aliasing if the consumer starves >255 byte-times, plus the standard wide-counter hardening) is noted in both files.