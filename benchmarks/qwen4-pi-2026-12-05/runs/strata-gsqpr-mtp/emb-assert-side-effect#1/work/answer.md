# What goes wrong

`configASSERT()` is only a debugging aid. In release builds `FREERTOS_CONFIGASSERT` is
off and the macro is defined away (expands to nothing, or to an empty `do {} while(0)`).
Preprocessor-wise, **everything inside its parentheses is discarded**.

`xQueueSend()` is not a pure test — it has the side effect of enqueueing `value`. So in
the original code:

```c
configASSERT(xQueueSend(rx_queue, &value, 0) == pdPASS);
```

- Debug build: the message is sent; if the queue is full, `vAssertCalled()` fires.
- Release build: the whole call vanishes. The producer silently enqueues nothing,
  data is lost, and the consumer starves — a classic "works in debug, broken in release" bug.

(The same trap applies to any side-effecting expression in `configASSERT`: hardware
register writes, counter updates, flag clears, etc.)

# How it should be written

Call the function first, keep the result in a variable, and assert on the *variable*:

```c
void producer_step(uint32_t value)
{
    BaseType_t ok = xQueueSend(rx_queue, &value, 0);
    configASSERT(ok == pdPASS);
}
```

Now the send always happens, regardless of build configuration; only the *check* is
compiled out in release.

For production robustness, also decide what should happen when the queue is full in a
release build (assert can't help there). Options: block with a bounded timeout, drop
with a counter/telemetry, or set a sticky error flag — depending on the system's error
policy. The corrected function in `answer.c` shows this with a placeholder hook.