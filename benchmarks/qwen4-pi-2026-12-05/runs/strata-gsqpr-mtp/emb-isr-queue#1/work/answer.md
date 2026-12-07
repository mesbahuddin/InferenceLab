# What is wrong with the original handler

## Bug 1: Blocking `xQueueSend()` inside an ISR
`xQueueSend(rx_queue, &byte, portMAX_DELAY)` is the task-context API. With
`portMAX_DELAY` it can block forever if the queue is full, deadlocking the
whole system (the ISR never returns, so the task that drains the queue can
never run). Inside an interrupt you must use the interrupt-safe API
`xQueueSendFromISR()`, which never blocks and instead drops the item if the
queue is full.

## Bug 2: `vTaskDelay(1)` inside an ISR
`vTaskDelay()` is illegal in interrupt context on FreeRTOS/Cortex-M. It
manipulates the delayed list and tries to trigger a scheduling decision for
the *interrupted task*, corrupting kernel state or asserting. An ISR should
not delay; work belongs in a task.

## Bug 3: No context-switch request after waking a task
If `xQueueSendFromISR()` unblocks a task with higher priority than the
interrupted context, a yield must be requested via
`portYIELD_FROM_ISR(xHigherPriorityTaskWoken)` so the scheduler switches at
ISR exit. Without it, the woken task waits until some unrelated tick.

## Bug 4: Only RXNE handled; other flags left uncleared
A receive interrupt also signals errors (PE/FE/NE/ORE) and, if IDLE
interrupts are enabled, SR_IDLE. Leaving ORE/IDLE set can retrigger the
interrupt immediately or wedge the receiver. The standard clear sequence
(read SR, then read DR) is performed.

## Corrected handler
See `answer.c`. It compiles cleanly for Cortex-M4 with
`-Wall -Wextra -std=gnu11`.