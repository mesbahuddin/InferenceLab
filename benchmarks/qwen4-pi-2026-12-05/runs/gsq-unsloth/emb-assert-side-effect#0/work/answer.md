# What goes wrong

`configASSERT()` is a **macro**. In release builds it is commonly defined as
empty (e.g. `#define configASSERT(x)` when `NDEBUG` is set). Because it is a
macro, the code inside its parentheses is only present if the macro expands
to something. When it expands to nothing, the whole expression — including
the `xQueueSend()` call — is **compiled out**:

```c
configASSERT(xQueueSend(rx_queue, &value, 0) == pdPASS);
```

In a release build this becomes a statement with no effect at all. Consequences:

1. **The side effect is lost.** `producer_step()` silently does nothing: no
   value is ever sent to `rx_queue`. The consumer starves, with no error, no
   crash, nothing to debug.
2. **The failure check disappears.** Even in debug builds the "assert" only
   catches the symptom (queue full) rather than handling it.

This is the general rule: **never put code with side effects inside a macro
that may be compiled out** (`configASSERT`, `assert`, `log_debug`, ...).

# How it should be written

Evaluate the call unconditionally, store the result in a variable, and then
assert on that plain variable:

```c
void producer_step(uint32_t value)
{
    BaseType_t status = xQueueSend(rx_queue, &value, 0);

    configASSERT(status == pdPASS);
}
```

Now removing the assert in release builds only removes the check, not the
send. If the queue can legitimately be full and that must be handled, check
`status` explicitly instead of relying on the assert:

```c
void producer_step(uint32_t value)
{
    if (xQueueSend(rx_queue, &value, 0) != pdPASS) {
        /* real recovery path: drop, retry, flag an error, ... */
    }
}
```

(If this ever runs from an ISR, use `xQueueSendFromISR()` and
`portEND_SWITCHING_ISR()` instead.)