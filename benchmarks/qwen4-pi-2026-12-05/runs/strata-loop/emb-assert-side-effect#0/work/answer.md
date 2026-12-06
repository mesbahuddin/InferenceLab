# Answer

## What goes wrong

In release builds FreeRTOS defines `configASSERT(x)` as empty, i.e. the macro
expands to nothing and its argument is discarded. Because the queue send is
written *inside* the assertion:

```c
configASSERT(xQueueSend(rx_queue, &value, 0) == pdPASS);
```

the whole statement — including the call to `xQueueSend()` — is compiled away
in release builds. The function silently becomes a no-op: no data is ever
sent to `rx_queue`, and there is no compile error to warn you. This is the
classic "asserts with side effects" bug: assertions must only *check* state,
never *change* it, because debug and release builds must execute identical
functional code.

## Corrected code (`answer.c`)

```c
void producer_step(uint32_t value)
{
    BaseType_t sent = xQueueSend(rx_queue, &value, 0);
    configASSERT(sent == pdPASS);
}
```

The side effect (`xQueueSend`) runs in both debug and release builds; only
the error check is stripped in release. Note the argument `0` (no blocking):
if blocking were intended, `portMAX_DELAY` would be used — but a non-blocking
send can still fail if the queue is full, which is exactly what the assert
should catch in debug builds. (In production code you may also want an
explicit error policy instead of relying on asserts alone, e.g. retry, drop
with a counter, or block with a timeout.)