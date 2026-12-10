# What goes wrong

`configASSERT(x)` in a release build is defined as nothing:

```c
#define configASSERT(x) /* empty */
```

The argument `xQueueSend(rx_queue, &value, 0) == pdPASS` is never evaluated —
the preprocessor discards the whole call, including the side effect. So in
release builds `producer_step()` silently does nothing: the value is never
queued and the send failure (queue full / out of memory) is never noticed.

Even in debug builds, hiding a function call inside the assertion argument is
fragile: the macro relies on the expression being side-effect-free, which it
clearly is not.

# How it should be written

Do the side effect unconditionally, store the result, and let the assertion
check only the stored value. Handle the failure explicitly in release builds
(e.g. count/log the drop), since `configASSERT` is a no-op there.

See `answer.c`.
