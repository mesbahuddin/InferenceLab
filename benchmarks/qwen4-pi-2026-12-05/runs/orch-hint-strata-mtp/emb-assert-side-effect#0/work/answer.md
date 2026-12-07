# What goes wrong

The original code is:

```c
void producer_step(uint32_t value)
{
    configASSERT(xQueueSend(rx_queue, &value, 0) == pdPASS);
}
```

`configASSERT(x)` is a macro that wraps its argument. In **debug** builds it
evaluates `x` and traps on failure — fine. But in **release** builds it is
conventionally defined as empty (i.e. `#define configASSERT(x)`), so the
*entire expression inside it is removed by the preprocessor*. That expression
contains the `xQueueSend()` call, which is the whole point of the function.
The result: in release builds `producer_step()` becomes an empty function,
the message is silently dropped, and — because `value` is then no longer used
— some compilers additionally emit an "unused parameter/variable" warning.

This is the classic "don't put code with side effects inside an assert" bug,
mirrored in C by the `assert(f())` idiom (same issue in C++ `NDEBUG` builds).

# The fix

```c
void producer_step(uint32_t value)
{
    BaseType_t result = xQueueSend(rx_queue, &value, 0);
    configASSERT(result == pdPASS);
    (void)result; /* suppresses "unused variable" if configASSERT() is empty */
}
```

* `xQueueSend()` now executes **unconditionally**, in both debug and release
  builds — the side effect (queuing the value) no longer depends on the build
  configuration.
* In debug builds the failure check still runs and traps via
  `vAssertCalled()` if the queue send fails (e.g. queue full or ISR misuse).
* In release builds the check disappears but the operation is preserved.
* `(void)result;` keeps the result variable "used" even if `configASSERT`
  expands to nothing, so no `-Wunused-variable` warning appears.

This matches the FreeRTOS coding standard: never place function calls with
side effects inside `configASSERT()`.