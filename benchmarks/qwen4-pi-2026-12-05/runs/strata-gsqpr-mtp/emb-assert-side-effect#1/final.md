Done. Task complete:

**The bug:** `configASSERT()` is compiled out in release builds, and everything inside its parentheses disappears. Since `xQueueSend()` has the side effect of enqueueing `value`, the release build silently drops **every** message — the producer stops sending anything with no error. The rule: never put side-effecting code inside `configASSERT()`.

**The fix** (in `answer.c`, compiles clean with `-Wall -Wextra` for cortex-m4):

```c
void producer_step(uint32_t value)
{
    BaseType_t ok = xQueueSend(rx_queue, &value, 0);
    configASSERT(ok == pdPASS);
}
```

The send always executes; only the *check* vanishes in release. `answer.md` explains the details and notes that a release build also needs a defined policy for a full queue (bounded timeout, drop counter, or error flag), since the assert can't catch failures there.