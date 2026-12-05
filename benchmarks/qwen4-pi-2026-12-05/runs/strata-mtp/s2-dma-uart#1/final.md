Done. Both deliverables are in the work folder:

**`answer.c`** — Complete register-level STM32F4 UART RX driver:
- USART1 (PA9/PA10 AF7, 115200 8N1) → DMA2 Stream2 Ch4, **circular mode**, 256-byte aligned buffer
- GPIO/clock/USART/DMA init written at register level (no HAL); includes minimal register defs so it compiles standalone or with CMSIS headers
- **IDLE-line ISR** publishes the tail of each burst; **DMA HT/TC ISRs** publish mid-burst (essential for continuous streams with no idle gaps)
- Lock-free SPSC API: `uart_rx_available()` / `uart_rx_read()`

**`answer.md`** — Explanation covering the two required points:

1. **DMA write position**: computed live as `phys = 256 − NDTR` (the counter counts down, then reloads in circular mode). Every new-data ISR samples NDTR directly rather than incrementally tracking which boundary fired — this can't drift even if interrupts coalesce.

2. **Wraparound**, handled at two levels:
   - *Buffer ring*: a free-running 32-bit **logical** index; slot = `index & 255`, so the DMA wrapping from byte 255→0 and a read spanning that boundary need no special case.
   - *Index wrap*: availability is the unsigned difference `g_wr − g_rd`, correct across 32-bit wraps with no full/empty ambiguity.

Safety: each index word has exactly one writer; the IDLE and DMA ISRs run at the **same NVIC priority** so they never preempt each other (preserving the single-writer property without locks), and the consumer snapshots `g_wr` once, copies, then advances `g_rd` — never blocked or disturbed by interrupts. The overflow contract (consumer must drain within one 256-byte lap ≈ 22 ms at 115200 baud) is documented.

Note: no C compiler is available in this environment, so the code was verified by review rather than compilation.