Done. Compiles cleanly with `-Wall -Wextra` for the Cortex-M4 target.

## What was wrong with the handler

1. **Blocking queue send in an ISR** — `xQueueSend(..., portMAX_DELAY)` is a task-level call; it must not be used from an interrupt. In an ISR it would try to block forever. Fix: `xQueueSendFromISR()`.
2. **`vTaskDelay(1)` in an ISR** — illegal; an ISR can never delay. That line should simply be removed.
3. **No context switch** — if waking a queued task unblocks a higher-priority task, the ISR must request a yield via `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)`. The original never does.

## Corrected handler (`answer.c`)

```c
#include "board.h"

void USART2_IRQHandler(void)
{
    uint32_t sr = USART2->SR;

    if (sr & USART_SR_RXNE) {
        uint8_t byte = (uint8_t)USART2->DR;   /* Reading DR clears RXNE */

        BaseType_t xHigherPriorityTaskWoken = pdFALSE;
        BaseType_t status = xQueueSendFromISR(rx_queue, &byte,
                                              &xHigherPriorityTaskWoken);
        configASSERT(status == pdPASS);

        portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
    }

    if (sr & USART_SR_ORE) {
        (void)USART2->DR;  /* SR-then-DR read sequence clears overrun */
    }
}
```

Explanation is in `answer.md`; the handler is verified to compile with the given ARM GCC command.