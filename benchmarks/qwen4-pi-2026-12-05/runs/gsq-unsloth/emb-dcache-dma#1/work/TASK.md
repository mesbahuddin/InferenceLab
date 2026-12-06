# Task

On an STM32H7 (Cortex-M7 with the data cache on), a UART uses DMA to transmit from and receive into buffers in AXI SRAM. Received data is sometimes stale and transmitted data sometimes old. Explain why and give the exact CMSIS cache maintenance calls you would add before starting the TX DMA and after the RX DMA completes, including any requirement on the buffers.

## What to deliver

Write your answer to `answer.md` (Markdown; put any code in fenced ```c blocks).
