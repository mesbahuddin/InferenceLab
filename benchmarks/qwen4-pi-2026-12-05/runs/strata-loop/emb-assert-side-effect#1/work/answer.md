# What goes wrong

`configASSERT()` is a debugging aid. In release builds projects typically
define it away:

```c
#define configASSERT(x)   /* empty in release */
```

In the original code, the **only** place `xQueueSend()` is called is inside
the assert expression:

```c
configASSERT(xQueueSend(rx_queue, &value, 0) == pdPASS);
```

When `configASSERT(x)` expands to nothing, the preprocessor discards the
whole argument — side effects included. So in a release build:

- `xQueueSend()` is never executed at all;
- `producer_step()` silently does nothing;
- `rx_queue` never receives data, and the consumer hangs/starves;
- there is no crash and no error message — a silent, hard-to-debug failure.

This is the classic "assert with side effects" bug (same class as putting
`i++` inside an `assert()`).

# Correct way

Perform the operation unconditionally, store the result, then assert on the
result:

```c
void producer_step(uint32_t value)
{
    BaseType_t sent = xQueueSend(rx_queue, &value, 0);
    configASSERT(sent == pdPASS);
}
```

Now the send always happens, and the assert only *checks* the outcome (and
only costs anything in debug builds). If the queue send with zero wait time
can legitimately fail in production (full queue), the robust design would
not assert at all but handle the error — e.g., retry, block with a timeout,
or drop with a counter — reserving `configASSERT()` for conditions that
truly "can never happen" in correct software.