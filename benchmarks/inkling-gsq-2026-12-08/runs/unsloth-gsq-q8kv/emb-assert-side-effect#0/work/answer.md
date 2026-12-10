# What goes wrong

```c
configASSERT(xQueueSend(rx_queue, &value, 0) == pdPASS);
```

`configASSERT()` is a debug-only macro. In release builds it expands to nothing
(an empty statement), so the entire expression — including the side effect of
`xQueueSend()` — is discarded. The item is never sent to `rx_queue`, and the
producer silently loses data. In debug builds the call does execute, but the
code only asserts, so the failure path is still unhandled and the queue contract
(item actually queued) is not enforced by the program logic.

Also note: `xQueueSend` has a side effect; putting it inside an assertion couples
an observable side effect to a debug-only macro — exactly the wrong pattern.

# Correct pattern

Perform the real work unconditionally, check the result, and handle the failure.
Use `configASSERT()` only for side-effect-free checks (a plain boolean condition).

`answer.c` does this: `xQueueSend` is called in every build, the non-pdPASS
case is handled (dropped-item counter; replace with your real error policy —
logging, retry, etc.), and `configASSERT(status == pdPASS)` is kept only as a
debug-only extra assertion over an already-computed value, with no side effect
inside the macro.
