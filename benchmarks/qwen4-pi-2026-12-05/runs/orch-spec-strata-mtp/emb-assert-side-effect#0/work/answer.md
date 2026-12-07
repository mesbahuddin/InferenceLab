# What goes wrong in the original

```c
void producer_step(uint32_t value)
{
    configASSERT(xQueueSend(rx_queue, &value, 0) == pdPASS);
}
```

`configASSERT()` is a *debug-only* construct. Its definition depends on the
build configuration:

- **Debug builds** (`configASSERT` defined): the expression runs, and a
  failing result triggers `vAssertCalled()`.
- **Release builds** (`configASSERT` defined as empty, per FreeRTOS
  convention): the macro expands to `((void)0)` and its entire argument is
  **discarded without being evaluated**.

So in release builds the queue send **never happens at all**. The compiler
doesn't even emit the call — this isn't a "send happens but the failure is
ignored" bug; the side effect is compiled out entirely. `producer_step()`
becomes a no-op, every produced value is silently dropped, the consumer never
receives data, and the system fails in the field with no diagnostic. This is
the classic "asserts must not contain side effects" rule.

# Why the corrected version is right

```c
BaseType_t sent = xQueueSend(rx_queue, &value, 0);
configASSERT(sent == pdPASS);
if (sent != pdPASS) { g_producer_send_failures++; }
```

1. **The send is hoisted out of the assert** into a real statement, so
   `xQueueSend()` executes in *every* build configuration — debug and
   release alike.
2. **The assert still checks the result in debug builds**: `configASSERT(sent
   == pdPASS)` only evaluates a comparison of the stored result, catching
   full-queue bugs immediately during development.
3. **Release builds have an explicit, documented failure path**: a volatile
   counter `g_producer_send_failures` records lost items instead of silently
   ignoring them, so a health-monitor task (or field telemetry) can detect
   the problem. In a real product you could extend this to retry with a
   timeout, enter an error state, or notify a supervisor.
4. **No unused-variable warnings in either configuration**: `sent` is used by
   the `if` in all builds (the `configASSERT` use disappears in release, but
   the `if` keeps the variable live), so `-Wall -Wextra` stays clean with
   both the real assert macro and the empty one.
5. **The signature stays `void`**: reporting via the failure counter keeps
   the API stable for existing callers; changing the return type would force
   every call site to handle the status, which is out of scope for a fix of
   this bug (callers that care can check the exported counter).