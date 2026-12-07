Done. Summary:

**What goes wrong:** In release builds `configASSERT(x)` is defined away entirely, so the macro argument — including the `xQueueSend(...)` call with its side effect — is eliminated. `producer_step()` becomes an empty function and the producer silently drops every sample, while debug builds appear to work.

**The fix** (in `answer.c`): execute the send unconditionally and assert on the result only:

```c
void producer_step(uint32_t value)
{
    BaseType_t ok = xQueueSend(rx_queue, &value, 0);
    configASSERT(ok == pdPASS);
    (void)ok;
}
```

Verified with the given arm-none-eabi-gcc command — compiles clean with `-Wall -Wextra`, and also compiles with `configASSERT` defined empty, proving the send still runs in release builds. Full explanation is in `answer.md`.