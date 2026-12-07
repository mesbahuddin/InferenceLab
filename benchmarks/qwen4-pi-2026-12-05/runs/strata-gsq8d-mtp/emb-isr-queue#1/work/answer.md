# What is wrong with the original handler

## Bug 1 — blocking queue send inside an ISR

```c
xQueueSend(rx_queue, &byte, portMAX_DELAY);
```

`xQueueSend()` is the task-level, *blocking* API. It may put the calling
context to sleep and wait on a queue semaphore. You can never block in an
interrupt context: FreeRTOS traps this with `configASSERT` (and the
assert would fire because it is called from the ISR). The correct API is
`xQueueSendFromISR()`, which copies the item into the queue non-blockingly
and reports whether it unblocked a waiting task via the `woken` out-parameter.

Using `portMAX_DELAY` here is doubly wrong: an ISR has no timeout semantics
at all. If the queue ever fills up, the handler would spin forever holding
the CPU and never return, freezing the whole system. With the FromISR
variant, a full queue simply means the byte is dropped (which is the right
policy for an overrun in a receive ISR — the consumer is falling behind).

## Bug 2 — `vTaskDelay(1)` inside an ISR

```c
vTaskDelay(1);
```

`vTaskDelay()` suspends the *current task* for N ticks. Called from an ISR
there is no task context to suspend — on a real port this corrupts the
scheduler state / triggers an assert and crashes. There is no legitimate
reason to delay inside a UART RX handler anyway. It must simply be deleted.

## Bug 3 — no deferred context switch

If `xQueueSendFromISR()` wakes a task with priority higher than the
interrupted one (e.g. a high-priority task blocked on `rx_queue`), the
scheduler must switch to it as soon as the ISR finishes. On Cortex-M this is
done by setting thePendSV request inside the ISR via
`portYIELD_FROM_ISR(xHigherPriorityTaskWoken)` (or `portEND_SWITCHING_ISR`).
The original handler never does this, so the woken task would not run until
some later unrelated interrupt caused a switch.

## What was already correct

- The flag test/clear sequence is fine: checking `SR & RXNE` and then reading
  `DR` clears RXNE by hardware. (Reading DR unconditionally or handling ORE
  would be extra hardening, not a bug in the given code.)

## Corrected handler

See `answer.c`. Key points:

1. `xQueueSendFromISR()` with a `BaseType_t *woken` out-parameter.
2. `vTaskDelay()` removed — never call blocking APIs from an ISR.
3. `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)` to perform a deferred
   context switch when a higher-priority task was unblocked.
4. Queue-full is handled by dropping the byte rather than blocking forever.