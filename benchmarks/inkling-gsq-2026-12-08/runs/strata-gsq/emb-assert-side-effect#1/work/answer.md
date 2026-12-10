# What goes wrong

In release builds `configASSERT()` is defined as an empty macro, so the entire
`configASSERT(xQueueSend(rx_queue, &value, 0) == pdPASS);` statement is compiled
away — including the `xQueueSend()` call. As a result, `producer_step()` silently
does nothing in release builds: the value is never enqueued, and any failure of
the send is never reported (or, in debug builds, reported without the queue state
being checked in the way the author intended). Putting a side-effecting call inside
an assertion is wrong because the assertion may be compiled out.

# How to fix it

Do the side effect unconditionally, store the result, then assert on the result:

```c
void producer_step(uint32_t value)
{
    BaseType_t ok = xQueueSend(rx_queue, &value, 0);
    configASSERT(ok == pdPASS);
}
```

This performs the send in every build configuration and only uses `configASSERT()`
for its intended purpose — checking a result, not for side effects.
