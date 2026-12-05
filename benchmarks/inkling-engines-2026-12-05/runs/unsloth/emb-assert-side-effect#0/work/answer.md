# Problem

In release builds `configASSERT()` is defined as an empty statement (e.g. `((void)0)`). The original code puts the whole `xQueueSend(...)` call inside the assert argument:

```c
configASSERT(xQueueSend(rx_queue, &value, 0) == pdPASS);
```

Because the entire expression — including the side-effecting `xQueueSend` call — is discarded in release builds, the value is never placed on the queue. The producer silently stops sending and the consumer never receives anything, with no warning at all. Side effects must never live inside an assertion argument: an assert is a debug-only check of an already-computed condition, not a place to perform work.

In debug builds it is also wrong as written: on failure it traps via `vAssertCalled()`, which says the code is broken rather than handling the runtime condition (queue full is a normal, expected outcome of a zero-wait send — it is not an invariant violation).

# Fix

Hoist the call out of the assert so it always executes, check the return value with real `if` code, and handle the failure explicitly (drop/count, retry policy, etc. — whatever the project requires). Keep `configASSERT()` only as an optional debug check.

```c
#include "board.h"

static volatile uint32_t g_dropped_items = 0;

void producer_step(uint32_t value)
{
    BaseType_t rc = xQueueSend(rx_queue, &value, 0);
    if (rc != pdPASS) {
        g_dropped_items++;               /* explicit release-build handling */
        configASSERT(rc == pdPASS);      /* debug-only invariant check */
    }
}
```
