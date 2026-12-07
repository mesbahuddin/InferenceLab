# What goes wrong

`configASSERT()` is removed in release builds (it expands to nothing, or is
compiled out). The queue send `xQueueSend(rx_queue, &value, 0)` lives *inside*
the assert macro, so in a release build the whole statement vanishes:
`producer_step()` becomes an empty function and every value is silently
dropped. Worse, the failure it was supposed to catch (queue full) now happens
in *every* build configuration, including the one where nobody is checking.

Rule: never put code with side effects inside `configASSERT()`. Perform the
operation, store the result, then assert on the result. And because the assert
disappears in release, a fallback policy for the failure case (block, retry, or
defined drop behavior) must be chosen deliberately, not via configASSERT.

# Corrected function

```c
void producer_step(uint32_t value)
{
    BaseType_t sent = xQueueSend(rx_queue, &value, 0);
    configASSERT(sent == pdPASS);
}
```

See `answer.c` for the version with comments and the blocking-alternative
discussion.