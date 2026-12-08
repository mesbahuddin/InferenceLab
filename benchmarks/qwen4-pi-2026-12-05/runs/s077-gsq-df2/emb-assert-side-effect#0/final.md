Done. Summary:

**The bug:** In release builds `configASSERT()` expands to nothing, so the whole expression `xQueueSend(rx_queue, &value, 0) == pdPASS` is compiled away — including the send itself. The producer silently stops sending data to the queue in release firmware, while debug builds work fine. Never put side effects inside asserts.

**The fix** (`answer.c`, compiles cleanly with the given arm-none-eabi-gcc command):

```c
void producer_step(uint32_t value)
{
    BaseType_t sent = xQueueSend(rx_queue, &value, 0);
    configASSERT(sent == pdPASS);
}
```

The send executes in every build; only the check is elided in release. If a full queue is an expected runtime condition rather than a logic error, the send result should be handled (retry / back-pressure) instead of asserting — noted in `answer.md`.