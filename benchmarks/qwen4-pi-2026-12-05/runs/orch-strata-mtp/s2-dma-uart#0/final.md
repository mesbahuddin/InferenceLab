I've written the driver to `answer.c` and the explanation to `answer.md`. It receives on USART2 (pin PA3) through DMA1 Stream 5 into a 256-byte circular buffer, picks up new data on the half-transfer, transfer-complete and IDLE interrupts, and implements `uart_rx_available`/`uart_rx_read` as a lock-free single-producer/single-consumer ring. The DMA write position is `256 − NDTR`, with a momentary NDTR of 0 treated as position 0. Wraparound is handled with a modulo-256 position delta, free-running 32-bit head/tail counters and a copy split in two where it crosses the end of the buffer.

**Testing:** It hasn't been run on real hardware. I used a stand-in for the STM32 header plus a simulated DMA, and all 43 test checks pass with no warnings under gcc. It also compiles cleanly with `arm-none-eabi-gcc` for Cortex-M4, but against the same stand-in header, not ST's real one. The local model's first version had bugs that its first stand-in header hid: it used made-up register flag names at the wrong bit positions, never enabled the DMA interrupts, and ignored a transfer-complete that arrived without a half-transfer. I sent it back, it fixed all three, and the tests now check the actual register settings.

**Limits:**
- With circular DMA, data lost to overflow can only be detected, not prevented. If the main loop falls more than 256 bytes behind, `uart_rx_read` drops the backlog, counts an overrun and returns 0.
- The second overrun check, which runs after the copy, is best-effort.
- The DMA and USART interrupts must stay at the same priority (set to 5 in init) so neither can interrupt the other.

The test files are in the `test/` folder.