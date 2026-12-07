I've finished checking the second round of fixes, and the driver is now done.

`answer.c` is a register-level CMSIS driver for an STM32F4: USART2 receives on PA3, and DMA1 Stream 5 fills a 256-byte buffer in circular mode. It handles the IDLE-line, half-transfer and transfer-complete interrupts, and provides `uart_rx_available()` and `uart_rx_read()` without locks. `answer.md` explains how the write position comes from the DMA's remaining-count register (NDTR) as 256 − NDTR, and how wraparound is handled with masked, free-running indices. It also covers why the read is safe while interrupts fire and the known limitations.

My review of the first version found three problems, and the junior fixed all of them:
- **Wrong setup order:** the DMA stream was switched on before its addresses and count were set, which the hardware ignores. It is now switched on last, and the UART receiver is enabled only after the DMA is ready.
- **Wrong register names:** it used `DMA1->Stream[5]` and `GPIOA->AFRL`, which don't exist in ST's real header, so it would not have compiled for the chip. They are now `DMA1_Stream5` and `GPIOA->AFR[0]`.
- **Missing barriers:** with no barrier, the compiler could keep stale copies of the buffer. `__DMB()` barriers now sit around the copy in `uart_rx_read()`.

The junior reports a host test passing: it builds the code against a fake register header with MSVC and simulates the DMA writing with wraparound, chunked reads and an overrun. I didn't run it myself, and nothing has been built for or run on real STM32 hardware.

Two limitations, both explained in `answer.md`:
- If more than 256 bytes arrive between reads, the oldest unread bytes are overwritten without any warning.
- Clearing the IDLE flag requires reading the data register, which in theory could take a byte before the DMA does.

The buffer also needs to be in ordinary SRAM, not the core-coupled memory (CCM), because the DMA can't reach CCM.