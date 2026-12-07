# What goes wrong

`configASSERT()` is a *debugging aid*, not a control-flow construct. In
release builds it is commonly defined as empty (`#define configASSERT(x)`).
Because the condition is passed to it as a macro argument, **the entire
expression is discarded in release builds** — including its side effects.

In this code the side effect *is* the operation: `xQueueSend(rx_queue,
&value, 0)` is what puts the value into the queue. So:

- **Debug build:** value is enqueued; a failed send trips the assert and
  halts the system (with a zero timeout, a full queue is a realistic
  failure).
- **Release build:** `configASSERT(...)` expands to nothing, the compiler
  throws away the call, and `producer_step()` silently does nothing —
  no value is ever enqueued. This is a classic "works in debug, broken in
  release" bug ( compilers also warn about this with `-Wunused-result` /
  `-Wparentheses`-style diagnostics on some configurations).

# How it should be written

Keep the side effect outside the assertion. Evaluate the queue send
unconditionally, store the result, and assert (or handle) the result:

```c
void producer_step(uint32_t value)
{
    BaseType_t ok = xQueueSend(rx_queue, &value, 0);
    configASSERT(ok == pdPASS);   /* debug-only check; the send already happened */
}
```

Additional guidance:

1. `configASSERT()` should only ever guard side-effect-free invariants
   (`x != NULL`, state consistency, etc.).
2. If the failure must have defined behaviour in release builds too
   (e.g. the queue can legitimately fill up), don't use `configASSERT()`
   at all — branch on the return value: retry, drop with an error counter,
   block with a timeout, etc.
3. Same rule applies to `if (configASSERT(...))` style tricks and to
   `xQueueReceive`, `malloc`, and any other call with side effects.