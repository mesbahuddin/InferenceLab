Done. The task is complete and `answer.c` compiles cleanly for the Cortex-M4 target with `-Wall -Wextra`.

**What goes wrong:** In release builds FreeRTOS defines `configASSERT(x)` as empty, so the entire macro invocation — including its argument — is deleted by the preprocessor. Since `xQueueSend()` was written *inside* the assertion, the call disappears: `producer_step()` becomes a silent no-op in release builds, and data is never sent to `rx_queue`. The rule is that assertions may only check state, never cause side effects.

**Fix** (`answer.c`):

```c
void producer_step(uint32_t value)
{
    BaseType_t sent = xQueueSend(rx_queue, &value, 0);
    configASSERT(sent == pdPASS);
}
```

The send executes unconditionally in both build types; only the error check is stripped in release.

Files delivered:
- `answer.c` — corrected function (verified with `arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra`)
- `answer.md` — explanation, including the note that with a zero wait time the send can legitimately fail if the queue is full, so production code may also want an explicit error policy (retry/drop-counter/timeout) beyond asserts.