# Problem

`configASSERT()` may only be used for expressions that have **no side effects**. In release
builds (when `configASSERT` is not defined / defined as empty), the argument of
`configASSERT(...)` is not evaluated at all.

In the original code:

```c
configASSERT(xQueueSend(rx_queue, &value, 0) == pdPASS);
```

the *entire queue send* lives inside the assertion. So:

- **Debug build:** `xQueueSend()` runs, and a failure traps in `vAssertCalled()`.
- **Release build:** `configASSERT()` expands to nothing, the statement is deleted,
  and `producer_step()` silently does nothing — no data is ever sent to the queue.
  The behavior differs completely between builds (a classic "side effect in assert"
  bug; the compiler may even warn about an unused result).

# Fix

Perform the side effect unconditionally, store the result, and only pass the
side-effect-free comparison to the assertion:

```c
void producer_step(uint32_t value)
{
    BaseType_t sent = xQueueSend(rx_queue, &value, 0);
    configASSERT(sent == pdPASS);
}
```

Now the send happens in every build; in release builds only the check is
compiled out. (If the failure must be handled in release too, replace the
assert with explicit error handling, e.g. blocking with `portMAX_DELAY` or
reporting the error.)