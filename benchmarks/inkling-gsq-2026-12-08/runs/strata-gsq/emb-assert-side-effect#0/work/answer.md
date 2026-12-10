# What goes wrong

In release builds `configASSERT(x)` is defined as empty, so the expression passed to it is discarded entirely.

```c
configASSERT(xQueueSend(rx_queue, &value, 0) == pdPASS);
```

Because the whole expression is thrown away, `xQueueSend(...)` is never called: no value is ever sent to the queue. Even in debug builds the assert only checks a boolean; it gives no way to handle the failure.

# How to write it

Never put a side-effecting call inside `configASSERT()`. Evaluate the call, keep the result, and check it explicitly so the send always happens and the failure is observable in every build:

```c
BaseType_t status = xQueueSend(rx_queue, &value, 0);
if (status != pdPASS)
{
    /* handle the failure in release builds too */
}
```

`configASSERT(status == pdPASS)` is still usable in debug builds, but it must come after the send as a check of the captured result, not wrap the send. Note this corrected function does not fail silently in release: when the result is `pdPASS`, the queue send still happens; when it fails, the failure is reported (here via the only error sink available, `vAssertCalled`). In a real production build you would replace that with a drop counter, an error log, or a retry policy.

See `answer.c` for the corrected `producer_step()`.
