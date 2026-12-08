# Review: side effects inside configASSERT()

## What goes wrong

`configASSERT()` is a *diagnostic* macro, not a general-purpose `if`. In
release builds it expands to nothing (`#define configASSERT(x)`), which means
**the entire expression inside it is compiled away, side effects included**.

In the original code:

```c
configASSERT(xQueueSend(rx_queue, &value, 0) == pdPASS);
```

- Debug build: the send happens, and a failure trips the assert. Fine.
- Release build: `configASSERT` is empty, so `xQueueSend()` is **never
  called**. `producer_step()` becomes a silent no-op — the producer stops
  delivering data, with no compiler warning and no runtime error. This is a
  classic "works in debug, breaks in release" bug.

Two further reasons the original is bad style:

1. Even in a debug build, the assert changes program semantics: passing the
   condition through a checking macro is fragile if the macro definition ever
   changes.
2. `vAssertCalled()` can return (e.g., with a debugger attached), in which
   case execution continues after a failed send, masking the real error.

## The rule

Never put code with side effects (function calls that mutate state, I/O,
increment/decrement, etc.) inside `configASSERT()`. Assertions should only
*observe* state. Perform the action first, store/check the result, then
assert on the result.

## Corrected code (answer.c)

```c
void producer_step(uint32_t value)
{
    BaseType_t result = xQueueSend(rx_queue, &value, 0);
    configASSERT(result == pdPASS);
    (void)result;
}
```

The send always executes in every build configuration; `configASSERT()` only
verifies the outcome. The `(void)result;` cast keeps the variable "used" so
`-Wall -Wextra` stays quiet in release builds where the assert compiles away.