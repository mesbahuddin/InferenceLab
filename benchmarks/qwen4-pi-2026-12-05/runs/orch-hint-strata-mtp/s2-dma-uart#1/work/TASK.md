# Task

Write a UART receive driver in C for an STM32F4 (register-level or LL, no HAL) that:
- Uses DMA in circular mode into a 256-byte buffer
- Uses the UART IDLE-line interrupt plus DMA half-transfer and transfer-complete
  interrupts to detect new data
- Exposes a lock-free single-producer/single-consumer API:
    size_t uart_rx_available(void);
    size_t uart_rx_read(uint8_t *dst, size_t max);
- Is safe to call uart_rx_read() from the main loop while interrupts fire
Explain how you compute the DMA write position and how you handle wraparound.

## What to deliver

Write the complete C code to `answer.c` and your explanation to `answer.md`.
