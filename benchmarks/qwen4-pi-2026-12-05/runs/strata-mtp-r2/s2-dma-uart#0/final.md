Done. Delivered `answer.c` (548 lines) and `answer.md` (274 lines) in the task folder.

**What's in `answer.c`** — STM32F4 UART RX driver, CMSIS register-level (no HAL/SPL), default `USART1`/`DMA2_Stream2`/`Channel4`, all instance details behind `#define`s:

- 256-byte buffer, DMA in **circular** mode (`SxCR = CHSEL|MINC|CIRC|…|EN`, `FCR = DMDIS`)
- **IDLE** (USART ISR → low-latency "burst ended" callback), **HT** (@128 B) and **TC** (@256 B, the wrap) DMA interrupts for bounded latency, overrun accounting, and error recovery (direct-mode/transfer error → stream restart)
- `size_t uart_rx_available(void)` and `size_t uart_rx_read(uint8_t*, size_t)` — lock-free SPSC, no interrupts disabled
- Plus `uart_rx_flush()`, `uart_rx_overrun_count()`, `uart_rx_wait_and_read()`

**Write position / wraparound** (the requested explanation, detailed in `answer.md`): the write index is never maintained in software — it's derived live from hardware as `wr_pos = 256 - DMA_SxNDTR`, so it's exact even between interrupts. Indices are kept modulo 256 and availability is `(wr - rd) & 0xFF`, which handles wraparound in both directions with no branch. Reads are split into two `memcpy` segments at the buffer end, with the consumer index published only after the bytes are copied (release barrier). One slot is sacrificed (255 usable bytes) so empty vs. full can't alias.

**Verification I ran:**
- Cross-compiled clean with `arm-none-eabi-gcc -mcpu=cortex-m4 -Wall -Wextra -Wpedantic -Wconversion -Wshadow` (found a stub `stm32f4xx.h` since no device pack is installed).
- Cross-checked all hardcoded bit positions against ST's own `STM32F407.svd` — this caught that `CIRC` is bit **8** (not 18), `DMDIS` is bit **2** (not 24), the DMA flag groups aren't evenly spaced (bases 0/6/16/22), and that stream HT/TC enables live in `SxCR` bits 3–4.
- Simulated the ring against a modelled circular DMA over 30 000 bytes with several consumer policies (drain-all, byte-at-a-time, awkward 127/128/129/255/256/257 chunks) — this caught a **real bug**: after a wrap-straddling read I folded the index with `g_rd_pos &= MASK`, which moved it backwards; fixed to `(g_rd_pos + n2) & MASK`. All scenarios now reproduce the stream exactly.