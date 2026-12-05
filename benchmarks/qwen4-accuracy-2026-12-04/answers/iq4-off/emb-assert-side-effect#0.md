## The Problem

In release builds, `configASSERT` is defined as a **no-op macro** (typically `#define configASSERT(x)`). The C preprocessor **completely removes** the expression inside it — meaning `xQueueSend()` is **never called**. The producer silently stops producing in release builds, while appearing to work perfectly in debug builds.

## The Fix

Separate the side-effecting call from the assertion check:

```c
void producer_step(uint32_t value)
{
    BaseType_t xResult = xQueueSend(rx_queue, &value, 0);
    configASSERT(xResult == pdPASS);
}
```

**Why this works:** `xQueueSend()` is now an ordinary function call that is always compiled and executed. Only the `configASSERT` wrapper around the *comparison* disappears in release builds — which is the correct behavior, since the assertion is a developer-time sanity check, not the logic itself.

**General rule:** Never place a function call (or any expression with side effects) *inside* `configASSERT()`. The argument must be a pure expression that is safe to discard.