Done. Compiles cleanly for the target with `-Wall -Wextra`.

## What goes wrong

`configASSERT()` is debug-only; in release builds it's typically `#define configASSERT(x) ((void)0)`. The macro **discards its argument entirely**, so the original code:

```c
configASSERT(xQueueSend(rx_queue, &value, 0) == pdPASS);
```

doesn't merely skip the check in release builds — it deletes the `xQueueSend()` call itself. The function silently does nothing in release while working in debug: a classic heisenbug. The rule is: never put side-effecting code inside an assertion macro.

## Fix (`answer.c`)

```c
#include "board.h"

void producer_step(uint32_t value)
{
    BaseType_t sent = xQueueSend(rx_queue, &value, 0);
    configASSERT(sent == pdPASS);
}
```

The send now always executes; the assert only inspects the saved result. Explanation is in `answer.md`.