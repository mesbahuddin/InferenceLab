Done. `answer.c` and `answer.md` are written and the code compiles cleanly with `arm-none-eabi-gcc` (`-Wall -Wextra`, no warnings).

**The bug:** `configASSERT()` is a no-op in release builds, so putting `xQueueSend()` inside it means the entire side-effecting call is removed by the preprocessor — `producer_step()` becomes an empty function and all values are silently dropped, in exactly the builds where no check would notice.

**The fix** (in `answer.c`): perform the send first, store the result, then assert on the result:

```c
void producer_step(uint32_t value)
{
    BaseType_t sent = xQueueSend(rx_queue, &value, 0);
    configASSERT(sent == pdPASS);
}
```

Additionally, since the assert vanishes in release, the failure behavior (queue full) needs a deliberate policy — e.g., blocking with `portMAX_DELAY`, retrying, or an explicit drop — rather than relying on `configASSERT` (discussed in the comments and `answer.md`).