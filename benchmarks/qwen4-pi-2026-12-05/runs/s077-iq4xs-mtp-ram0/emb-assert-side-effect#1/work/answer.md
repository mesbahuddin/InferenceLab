# What goes wrong

`configASSERT(x)` is purely a debugging aid. In release builds it is
typically defined as empty, so **everything inside `configASSERT(...)` is
compiled away — including the side effect**.

In the original code:

```c
void producer_step(uint32_t value)
{
    configASSERT(xQueueSend(rx_queue, &value, 0) == pdPASS);
}
```

the *only* thing the function does is the `xQueueSend()` call, and that
call lives inside the assert. In a release build with `configASSERT(x)`
expanded to nothing, `producer_step()` becomes an empty function: the
value is silently never queued. No error, no warning (aside from a possible
unused-parameter warning), just broken behavior in production while
everything works on the debug build.

Rule: **never put side effects inside `configASSERT()`**. Assertions should
only *check* state, not *create* it.

# Corrected version

Perform the send unconditionally, store the result, and assert on the
result:

```c
void producer_step(uint32_t value)
{
    BaseType_t ok = xQueueSend(rx_queue, &value, 0);
    configASSERT(ok == pdPASS);   /* debug-only check; send already happened */
    (void)ok;                     /* silences unused-variable warning when configASSERT is empty */
}
```

With this form:

- Debug build: a full queue still triggers `vAssertCalled()` as intended.
- Release build: `configASSERT` disappears, but the `xQueueSend()` call
  remains, so the queue actually receives the value. The `(void)ok;`
  cast keeps the build warning-free when the assert compiles away.

For production robustness you may additionally handle failure explicitly
(e.g. drop, retry, or record an overflow counter) instead of relying only
on the debug assert.