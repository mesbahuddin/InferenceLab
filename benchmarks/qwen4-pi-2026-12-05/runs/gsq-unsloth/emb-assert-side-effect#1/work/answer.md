# What goes wrong

`configASSERT()` is a debug-only macro. In release builds it is defined as empty
(typically `#define configASSERT(x) ((void)0)`), so everything inside it is
compiled away.

In the original code the only statement with a side effect — the
`xQueueSend()` that actually pushes data onto the queue — lives inside
`configASSERT()`. Therefore in a release build:

- `producer_step()` becomes an empty function; nothing is ever sent to
  `rx_queue`.
- The failure is silent and only shows up as missing data downstream, which
  makes release builds behave completely differently from debug builds.

FreeRTOS documentation explicitly forbids putting side effects inside
`configASSERT()`: the assertion must test something already computed, or use
a function whose only effect is diagnostic.

# How it should be written

Perform the queue send unconditionally, store the result, and assert on the
stored result. The check can vanish in release builds without removing the
function's essential behaviour:

```c
void producer_step(uint32_t value)
{
    BaseType_t sent = xQueueSend(rx_queue, &value, 0);
    configASSERT(sent == pdPASS);
}
```

Note: a timeout of 0 means the send fails if the queue is full; whether that
is acceptable depends on the system (a bounded queue producer that must never
drop data might need `portMAX_DELAY` or explicit error handling instead of an
assert).