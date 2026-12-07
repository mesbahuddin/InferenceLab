# What goes wrong

`configASSERT(x)` is not a normal function-like check — it is a **macro whose
argument may be entirely eliminated**. In a release build the usual
configuration is:

```c
#define configASSERT(x)   /* nothing */
```

so the compiler sees `producer_step(value) {}` — an empty body. The
`xQueueSend(rx_queue, &value, 0)` call lives **inside** the macro argument,
which is thrown away together with the check. Consequences:

- The queue send is a **side effect hidden inside an assertion**. The producer
  silently drops every sample in release builds, while debug builds work.
- The bug only appears on the target configuration that ships — the classic
  "works in debug, broken in release" FreeRTOS failure.
- The compiler can't warn about it, because with the assert removed the code
  is simply an empty function (and unused `value` at most).

Rule: **configASSERT must never contain expressions with side effects**
(no calls that change state, no I/O, no assignments). Only pure
conditions belong inside it.

# The fix

Perform the operation unconditionally, save the result, and assert on the
result value:

```c
void producer_step(uint32_t value)
{
    BaseType_t ok = xQueueSend(rx_queue, &value, 0);
    configASSERT(ok == pdPASS);
}
```

Now `xQueueSend` runs in every build — debug and release — and the assert
only *checks* an already-computed plain boolean. Verified that `answer.c`
compiles with the given arm-none-eabi-gcc command, and also with
`configASSERT` defined away (empty), confirming the send still executes.

Optional hardening: rather than relying solely on the assert in release,
handle failure explicitly (e.g. drop-and-count, or retry), since the release
build has no error reporting once the assert vanishes.