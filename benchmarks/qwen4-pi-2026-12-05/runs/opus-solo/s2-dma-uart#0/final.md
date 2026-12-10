I've written the driver to `answer.c` and the explanation to `answer.md`. It compiles with no warnings using `arm-none-eabi-gcc -mcpu=cortex-m4 -Wall -Wextra -pedantic`. However, there were no STM32 CMSIS headers on this machine, so I compiled against a minimal stub header I wrote. It has not been built against the real headers or run on hardware.

**Setup:** USART2 receive on PA3, feeding DMA1 Stream 5 Channel 4 in circular mode into a 256-byte buffer. It uses registers directly, with no HAL or LL. `uart_rx_init(pclk1_hz, baud)` sets it up, and the `RX_*` macros let you move it to another UART or DMA stream.

**How the write position is found:** the DMA's remaining-count register (`NDTR`) counts down from 256, so the next slot the DMA will write is `(256 - NDTR) & 255`. On every IDLE, half-transfer or transfer-complete interrupt, the handler adds how far the DMA has moved since last time to `rx_head`, a 32-bit byte count that never resets. It works out the movement from `NDTR` each time, so it doesn't matter which interrupt fired, or if one was late or two came together. The half- and full-transfer interrupts make sure this happens at least every 128 bytes, which keeps the calculation correct. The IDLE interrupt reports short messages without waiting for those points.

**How wraparound is handled:** the producer and consumer each keep a byte count that only goes up. Unread bytes are always `head - tail`, which stays correct when the 32-bit counts roll over. The ring position is `count & 255`, so a read that crosses the end of the buffer is done as two `memcpy` calls.

**Safe reads from the main loop:**
- **No locks:** `rx_head` is the only variable both sides touch. Only the interrupts write it, and it's a single 32-bit word, so each access is atomic. The read position belongs to the main loop alone, and the main loop never disables interrupts.
- **Overrun check:** the DMA can't be paused, so `uart_rx_read()` copies first and then checks the DMA's live position. If the DMA has overwritten any of the bytes it just copied, it throws them away, counts an overrun and resyncs. Corrupted data is never returned.
- **Read order:** to get the live position safely, it must read `rx_head` before `NDTR`. The explanation in `answer.md` covers why.

**Things to know:**
- **Capacity:** the buffer holds at most 255 unread bytes, not 256. One byte is kept as a safety margin for a byte the DMA has stored but not yet counted.
- **Interrupt latency:** interrupts must not be blocked for 128 byte-times or more, which is about 11 ms at 115200 baud.
- **Buffer location:** the buffer must not be in CCM RAM, because the DMA can't reach it.
- **Errors:** UART line errors are counted. A DMA transfer error restarts the stream and shows up to the reader as an overrun.