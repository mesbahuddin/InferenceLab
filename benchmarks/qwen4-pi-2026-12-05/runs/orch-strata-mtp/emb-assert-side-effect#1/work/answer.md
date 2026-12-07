# Fixing the side-effect-in-assert bug

## What goes wrong

In FreeRTOS release builds, `configASSERT(x)` is defined as empty. If the send
is written *inside* the assert:

```c
configASSERT(xQueueSend(rx_queue, &value, 0) == pdPASS);
```

then in release the entire expression — including the `xQueueSend` call —
compiles away to nothing. The value is never sent to the queue: data is
silently lost. Debug builds send correctly while release builds do not, so
the bug only appears in the configuration where debugging is hardest. This is
a classic heisenbug, and it violates the rule that assertions must never
contain side effects.

## The fix

Call `xQueueSend` unconditionally, store its result, and put only the *check*
inside the assert. The `(void)status;` cast silences `-Wunused-variable` when
`configASSERT` compiles to nothing in release builds.

```c
void producer_step(uint32_t value)
{
    BaseType_t status = xQueueSend(rx_queue, &value, 0);
    configASSERT(status == pdPASS);
    (void)status; /* avoid unused-variable warning when configASSERT is empty */
}
```

Now the send happens in every build; the assert only verifies the outcome in
debug builds.

## Handling failure in production

Note that with a timeout of `0`, a full queue is a realistic runtime
condition, not a programming error. Asserting on it would crash a release
system (if asserts were re-enabled) or be skipped entirely (release builds),
either way leaving the failure unhandled. Production code should treat the
failure as expected — e.g. return the status to the caller, or count/log
dropped items — and reserve asserts for conditions that can only be
programming bugs.