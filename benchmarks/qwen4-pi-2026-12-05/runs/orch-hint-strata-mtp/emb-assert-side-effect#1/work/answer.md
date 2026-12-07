# Review of `producer_step`

## What goes wrong

In the original code the entire side effect lives inside the assertion:

```c
configASSERT(xQueueSend(rx_queue, &value, 0) == pdPASS);
```

In release builds FreeRTOS convention defines `configASSERT(x)` as empty, which
expands the statement to nothing. The call to `xQueueSend` is therefore
**compiled away entirely**: the producer silently stops producing anything, the
RX queue never receives data, and the failure mode is a hard-to-diagnose
"system receives no data" bug that only appears in release builds. This is the
classic misuse of assertions: they must never contain code with side effects,
because assertions may be removed from the build.

(A secondary issue: even in debug builds the original ignores the failure
result beyond aborting; the fixed version keeps the send result in a variable
so it can be checked/asserted, and is trivially extensible to real error
handling in release builds.)

## The fix

```c
void producer_step(uint32_t value)
{
    BaseType_t result = xQueueSend(rx_queue, &value, 0);

    configASSERT(result == pdPASS);
    (void)result;
}
```

- The `xQueueSend` call is performed unconditionally, in every build
  configuration, so behaviour is identical in debug and release.
- `configASSERT` is used only to *check* a stored result, which is the correct
  role of an assertion.
- The `(void)result;` cast consumes the variable when `configASSERT` expands
  to empty, so there is no `unused variable` warning in release builds; in
  debug builds the variable is genuinely used inside the assertion, so no
  warning there either.

Both configurations compile with `-Wall -Wextra` and zero warnings (verified
with `arm-none-eabi-gcc`).