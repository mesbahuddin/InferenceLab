# What goes wrong

```c
void producer_step(uint32_t value)
{
    configASSERT(xQueueSend(rx_queue, &value, 0) == pdPASS);
}
```

In a release build `configASSERT(x)` is defined as empty (a no-op macro). The
preprocessor therefore deletes the whole expression inside it — **including
the call to `xQueueSend()`**, because the argument is simply dropped with the
rest of the expansion. Consequences:

- In release, `producer_step()` never sends anything to `rx_queue`; it becomes
  an empty function. The bug appears only in release builds, so it can pass
  all debug testing and ship broken.
- Compilers generally don't warn about the removed side effect (unused
  parameter maybe, at most).
- General rule: `configASSERT()` (and `assert()` in C in general) must only be
  used to check conditions. Any expression with side effects, or whose value
  the program depends on, must not appear inside it.

# Corrected version

Do the work first, store the result, then assert on the result — and if the
failure is a realistic runtime condition rather than a logical invariant,
handle it in release builds as well:

```c
void producer_step(uint32_t value)
{
    BaseType_t ok = xQueueSend(rx_queue, &value, 0);
    configASSERT(ok == pdPASS);

    /* Release-safe handling if overflow is possible: */
    /* if (ok != pdPASS) { /* error handling: drop, retry, count, ... */ } */
    (void)ok;
}
```

See `answer.c` for the compilable implementation.