# What goes wrong

`configASSERT()` is a *debugging* macro. In release builds
(`configASSERT(x)` defined as empty), everything inside its parentheses
is **completely removed at compile time**. `xQueueSend(...)` is not a
pure check — it has a side effect (it actually enqueues the item into
`rx_queue`). So in a release build:

- The queue is never fed; `producer_step()` does nothing at all.
- The consumer downstream blocks/starves forever, or the producer
  data is silently dropped.
- The compiler may even warn about an unused value / empty statement.

This is the classic "assert with side effects" bug: FreeRTOS documentation
explicitly says configASSERT() must not contain code with side effects,
because its semantics are "this should never happen", and release builds
strip it entirely.

A second problem: even in a debug build, `configASSERT` treats a failed
send as a hard fault/hang, whereas a full queue is a recoverable runtime
condition that deserves explicit handling.

# How it should be written

Call `xQueueSend()` unconditionally, outside the assert, and check its
return value with explicit error handling. Here `portMAX_DELAY` is used so
the producer blocks until there is room rather than failing immediately on
a full queue (an alternative is a short timeout plus a defined recovery
action). The failure path still signals an error so the problem is not
silently ignored:

```c
void producer_step(uint32_t value)
{
    if (xQueueSend(rx_queue, &value, portMAX_DELAY) != pdPASS) {
        /* Queue send failed even with an unbounded wait: report it
         * instead of silently dropping the value. */
        vAssertCalled(__FILE__, __LINE__);
    }
}
```

If a hard-error response is truly intended, the check can live in an
`if (!...) { configASSERT(...); }` or a project-level error hook — but the
key rule is: **the side-effecting call must execute in every build, and
only the *reaction* to failure may be compiled out.**