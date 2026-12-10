# What goes wrong

```c
configASSERT(xQueueSend(rx_queue, &value, 0) == pdPASS);
```

The real work, `xQueueSend()`, is inside the assert's argument. In release
builds `configASSERT(x)` is defined as empty, so the preprocessor deletes the
whole expression, including the call. The release firmware **never sends
anything to `rx_queue`**. The consumer waits forever or never sees data. There
is no error and no warning, and the debug build works fine. That makes it a
bug that only shows up in release.

Also, with a 0 tick timeout, `xQueueSend()` fails whenever the queue is full.
That can happen during normal operation, so it is not an "impossible"
condition and an assert alone is the wrong tool for it. Even in debug builds
the original code only traps the failure. It never handles it.

# Fix

Rules: an assert must check, never do. Call the function unconditionally, save
the result, handle failure at runtime, and only then assert on the saved value
if you want debug builds to stop.

```c
#include "board.h"

volatile uint32_t producer_dropped_count = 0;

void producer_step(uint32_t value)
{
    BaseType_t status = xQueueSend(rx_queue, &value, 0);

    if (status != pdPASS)
    {
        producer_dropped_count++;   /* queue full: record the drop */
    }

    configASSERT(status == pdPASS); /* debug-only trap; no side effects */
    (void)status;
}
```

Notes:
- The `(void)status;` stops "set but not used" warnings in builds where the
  assert expands to nothing.
- If the caller needs to react (retry, back off, raise an error), change the
  return type to `BaseType_t` and return `status`. Or, if blocking is
  acceptable, use a non-zero timeout instead of 0.
- Compiled cleanly with `arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra`.
