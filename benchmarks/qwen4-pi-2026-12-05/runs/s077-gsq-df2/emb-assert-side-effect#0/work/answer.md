# Review: side effect inside configASSERT()

## What goes wrong

`configASSERT()` is meant to be completely removed in release builds
(typically `#define configASSERT(x)` expands to nothing, or to
`((void)0)`). The original code puts a **side effect** inside the assert:

```c
configASSERT(xQueueSend(rx_queue, &value, 0) == pdPASS);
```

In release builds the entire expression is compiled away, so `xQueueSend()`
is never called. The producer silently stops feeding the queue — data is
lost in release firmware but the bug is invisible in debug builds, where the
assert works. This is the classic "side effect in an assert" defect (MISRA
C: Rule 14.3 / 17.7 spirit; CERT FIA44-C: don't put side effects inside
assertions).

A second, subtler issue: even in debug builds, asserting on every failed
send means the system halts whenever the queue is momentarily full, which
may be a legitimate runtime condition rather than a programming error.

## Corrected pattern

Execute the operation unconditionally, store the result, then assert on the
value:

```c
void producer_step(uint32_t value)
{
    BaseType_t sent = xQueueSend(rx_queue, &value, 0);
    configASSERT(sent == pdPASS);
}
```

If queue-full is an expected runtime condition (not a pure logic error),
handle it instead of asserting, e.g.:

```c
void producer_step(uint32_t value)
{
    if (xQueueSend(rx_queue, &value, 0) != pdPASS) {
        /* drop, retry, or signal back-pressure -- never a silent no-op */
    }
}
```

Either way, the send itself must live outside the assert so it happens in
every build.