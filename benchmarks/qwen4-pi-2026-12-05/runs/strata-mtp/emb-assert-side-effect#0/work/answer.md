# Review: side effect inside `configASSERT()`

## What goes wrong

```c
void producer_step(uint32_t value)
{
    configASSERT(xQueueSend(rx_queue, &value, 0) == pdPASS);
}
```

In release builds FreeRTOS defines `configASSERT(x)` to nothing, so the
preprocessor deletes the whole expression — **including the `xQueueSend()`
call and its side effect**. Consequences:

- The value is never enqueued; the producer silently stops working in
  release builds while appearing to work fine in debug builds.
- The failure path (queue full, timeout 0) is not handled anywhere.
- Compilers can warn about the removed call / unused result, and static
  analysis flags it as a classic "assert with side effects" bug.

This is the cardinal rule of `configASSERT`: it may only *check* an
already-computed result. Any code with side effects (function calls that
do work, assignments, I/O) must live in normal code.

## Corrected version (see `answer.c`)

```c
void producer_step(uint32_t value)
{
    BaseType_t ok = xQueueSend(rx_queue, &value, 0);

    if (ok != pdPASS) {
        /* Queue was full: block until the slot frees up so the sample
         * is never lost. */
        (void)xQueueSend(rx_queue, &value, portMAX_DELAY);
    }
}
```

Key points:

1. `xQueueSend()` is called unconditionally in real code, so it runs in
   both debug and release builds.
2. The return value is checked with a normal `if`, and the failure case is
   handled explicitly instead of asserted.
3. Recovery strategy: here a zero timeout is retried with `portMAX_DELAY`
   so no sample is dropped. Depending on context, alternatives are:
   - return an error code to the caller (if the caller can decide);
   - count/log dropped samples;
   - simply use `xQueueSend(rx_queue, &value, portMAX_DELAY)` from the
     start if blocking is acceptable in this context.

(If this function ever runs from an ISR, use `xQueueSendFromISR()` plus
`portYIELD_FROM_ISR()` instead.)