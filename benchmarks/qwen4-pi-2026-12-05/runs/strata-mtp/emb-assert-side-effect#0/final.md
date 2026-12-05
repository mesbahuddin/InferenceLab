Done. Summary:

**The bug:** In release builds `configASSERT()` expands to nothing, so the entire expression — including the `xQueueSend()` call and its side effect — is compiled away. The producer silently enqueues nothing, works only in debug builds, and never handles the "queue full" failure.

**The fix** (`answer.c`, verified with the ARM cross-compiler at `-Wall -Wextra`):

```c
void producer_step(uint32_t value)
{
    BaseType_t ok = xQueueSend(rx_queue, &value, 0);

    if (ok != pdPASS) {
        /* Queue full: block until the slot frees up, sample never lost. */
        (void)xQueueSend(rx_queue, &value, portMAX_DELAY);
    }
}
```

Principle: never put side-effecting code inside `configASSERT()` — the operation must be real code, and the failure path must be an explicit, handled branch (retry/block, return an error, or count drops), not an assert. Explanation is in `answer.md`.