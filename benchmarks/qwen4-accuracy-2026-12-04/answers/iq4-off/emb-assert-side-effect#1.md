## The Problem

`configASSERT()` expands to nothing in release builds, so **the entire expression—including the side-effecting `xQueueSend()` call—is removed**. In release, `producer_step()` becomes a no-op that silently does nothing.

## The Fix

Separate the side effect from the assertion check:

```c
void producer_step(uint32_t value)
{
    BaseType_t xResult = xQueueSend(rx_queue, &value, 0);
    configASSERT(xResult == pdPASS);
}
```

**Why this works:**

| Build type | What happens |
|---|---|
| **Debug** (`configASSERT` active) | `xQueueSend` executes, result is checked, and if the queue is full the assertion halts the system. |
| **Release** (`configASSERT` empty) | `xQueueSend` still executes (the call is outside the macro), and the comparison is simply discarded. |

The key rule: **never put a function call with side effects inside `configASSERT()`**, because the macro is designed to disappear entirely in production builds.