## What goes wrong

In release builds `configASSERT(x)` is defined as an empty macro (or `((void)0)`). It is a
*statement* macro with the whole test as its argument, so:

```c
configASSERT(xQueueSend(rx_queue, &value, 0) == pdPASS);
```

expands to nothing at all in release — the text `xQueueSend(...)` is swallowed by the macro
argument and **never evaluated**. The value is silently lost in release builds, and worse,
the failure is invisible in debug too if the assert were ever made a no-op. `configASSERT`
is for checking invariants at debug time, not for performing the work.

## How it should be written

Do the send unconditionally and check its return value yourself:

```c
void producer_step(uint32_t value)
{
    BaseType_t status = xQueueSend(rx_queue, &value, 0);
    configASSERT(status == pdPASS);      /* debug-only invariant */
    if (status != pdPASS)
    {
        /* explicit release-mode handling: log/count/trap, don't silently drop */
    }
}
```

The `if` must contain real handling (e.g. overrun counter, log, trap) that works in release
builds; `configASSERT` must never be the only thing referencing the result.
