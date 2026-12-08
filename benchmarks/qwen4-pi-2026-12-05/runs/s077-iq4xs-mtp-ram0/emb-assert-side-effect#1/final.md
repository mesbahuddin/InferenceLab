Done. Summary:

**The bug:** `configASSERT()` is a debug-only macro. In release builds it expands to nothing, which compiles away everything inside it — including the `xQueueSend()` call itself. So in a release build `producer_step()` silently becomes an empty function: the value is never enqueued, with no runtime indication. Side effects must never live inside `configASSERT()`.

**Fix** (`answer.c`, compiles cleanly with `arm-none-eabi-gcc -Wall -Wextra`):

```c
void producer_step(uint32_t value)
{
    BaseType_t ok = xQueueSend(rx_queue, &value, 0);
    configASSERT(ok == pdPASS);   /* debug-only check; send already happened */
    (void)ok;                     /* silences unused-variable warning when configASSERT is empty */
}
```

The send now executes unconditionally; the assert only *checks* the result in debug builds, and `(void)ok;` keeps the release build warning-free. Explanation is in `answer.md`.