Done. Summary:

**What goes wrong:** In release builds `configASSERT()` expands to nothing, so the whole expression `xQueueSend(rx_queue, &value, 0) == pdPASS` — including the side-effecting send — is discarded. The producer silently never sends; the consumer just starves. Side effects must never live inside an assert argument.

**Fix** (`answer.c`, compiles clean with `-Wall -Wextra`): hoist the `xQueueSend` out of the assert, capture its return value, and handle failure with real `if` code (here: drop counter + debug-only assert):

```c
void producer_step(uint32_t value)
{
    BaseType_t rc = xQueueSend(rx_queue, &value, 0);
    if (rc != pdPASS) {
        g_dropped_items++;
        configASSERT(rc == pdPASS); /* debug-only */
    }
}
```

Also wrote `answer.md` with the full explanation. The failure-handling policy (count, retry, block, etc.) is project-specific — the corrected skeleton just makes the failure explicit and always compiled.