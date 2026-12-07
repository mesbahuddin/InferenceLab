# The `configASSERT` side-effect bug

## Original code

```c
void producer_step(uint32_t value)
{
    configASSERT(xQueueSend(rx_queue, &value, 0) == pdPASS);
}
```

## What goes wrong in release builds

In debug builds `configASSERT(x)` evaluates `x` and calls `vAssertCalled()`
on failure — the code works.

In release builds, `configASSERT(x)` is defined as empty (typically
`#define configASSERT(x)` or `((void)0)`). The preprocessor deletes the
entire expression, including the call to `xQueueSend()`. The function body
becomes empty: **no byte is ever sent to the queue**. The bug is silent —
the compiler sees nothing wrong — the producer simply stops producing.

The root cause is a general C hazard: **never put side effects inside a
macro that may compile to nothing.** `configASSERT()` looks like a
statement but is not guaranteed to be one; wrapping a function call with
observable behavior (I/O, queue writes, register writes) inside it ties
that behavior to the build configuration.

Secondary problem: if you merely hoist the call out but keep a variable only
used inside the assert, e.g.

```c
BaseType_t sent = xQueueSend(rx_queue, &value, 0);
configASSERT(sent == pdPASS);
```

then in release builds `sent` is set but never read, and `-Wall -Wextra`
(`-Wunused-variable` / set-but-unused analysis) fires — or, worse, a build
with `-Werror` breaks.

## Corrected version (answer.c)

```c
void producer_step(uint32_t value)
{
    BaseType_t sent = xQueueSend(rx_queue, &value, 0);
    (void)sent;                    /* keeps release builds warning-free */
    configASSERT(sent == pdPASS);
}
```

- `xQueueSend()` is executed **unconditionally**, so the queue send happens
  in both debug and release builds.
- In debug builds, `configASSERT(sent == pdPASS)` still checks the recorded
  result and traps on failure.
- In release builds, the assert vanishes but the send survives; the `(void)`
  cast marks `sent` as intentionally unused, so `-Wall -Wextra` report
  nothing.

## Handling send failure at runtime in release builds

Since asserts disappear in release, a failed send (queue full, since the
wait time is 0) must be handled with ordinary code, not diagnostics.
Common patterns:

- **Block or retry**: use a bounded timeout instead of `0`, e.g.
  `xQueueSend(rx_queue, &value, pdMS_TO_TICKS(100))`, and act on `errQUEUE_FULL`.
- **Drop and count**: increment a statistics counter (dropped samples) that
  a health-monitor task or debug interface can read.
- **Overwrite**: if only the newest sample matters (typical for sensor RX),
  `xQueueOverwrite()` on a length-1 queue always succeeds.
- **Fall back / buffer elsewhere**: spill to a ring buffer or flag an error
  state the rest of the system can react to.

The key rule: the failure path must be compiled in during release builds —
guard it with runtime state or error variables, never with `configASSERT`.