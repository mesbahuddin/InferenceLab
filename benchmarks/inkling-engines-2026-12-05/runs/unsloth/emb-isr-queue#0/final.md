Done. The handler had three ISR-illegal problems and is fixed in `answer.c`:

- **`xQueueSend(..., portMAX_DELAY)`** inside the ISR → blocking with infinite timeout. Replaced with **`xQueueSendFromISR(rx_queue, &byte, &woken)`**.
- **`vTaskDelay(1)`** inside the ISR → illegal (task suspension from interrupt context). Removed.
- **Missing wake-up yield** → added **`portYIELD_FROM_ISR(woken)`** so the scheduler switches to the woken task after the ISR.

`answer.c` compiles cleanly (`-Wall -Wextra`) with the given arm-none-eabi-gcc. An explanation is in `answer.md`, which also notes that if `rx_queue` is full, `xQueueSendFromISR` fails and the byte is dropped (the handler must not block); use a larger queue or ring buffer if that's unacceptable.