Done. Task completed:

**The bug:** `xQueueSend()` was called *only inside* `configASSERT()`. In release builds `configASSERT(x)` expands to nothing, so the whole expression — including the side effect — is compiled away. `producer_step()` becomes a silent no-op: nothing is ever sent to the queue, and the consumer starves with no crash or error to hint at the cause.

**The fix** (`answer.c`, compiles cleanly for cortex-m4):

```c
void producer_step(uint32_t value)
{
    BaseType_t sent = xQueueSend(rx_queue, &value, 0);
    configASSERT(sent == pdPASS);
}
```

The send always executes; the assert only checks the result. `answer.md` explains this, plus a note that if a zero-wait send can legitimately fail (full queue), production code should handle the failure rather than assert.