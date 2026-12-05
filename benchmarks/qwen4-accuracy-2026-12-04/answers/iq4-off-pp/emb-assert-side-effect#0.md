## The Problem

In release builds, `configASSERT()` is defined as an **empty macro**. This means the entire expression inside it—including the call to `xQueueSend()`—is completely removed by the preprocessor. The queue send never happens in production.

This violates a fundamental rule: **never place code with side effects inside `configASSERT()`.**

## Corrected Code

```c
void producer_step(uint32_t value)
{
    BaseType_t xResult = xQueueSend(rx_queue, &value, 0);
    configASSERT(xResult == pdPASS);

    /* If you need to handle the error in release builds as well: */
    if (xResult != pdPASS) {
        /* Handle failure — e.g., retry, log, set an error flag, etc. */
    }
}
```

## Key Takeaways

| Build | `configASSERT` behavior | What happens here |
|---|---|---|
| **Debug** | Asserts if condition is false | Queue send executes; assertion catches failure |
| **Release** (original code) | Macro expands to nothing | **Queue send is never called** — silent bug |
| **Release** (corrected) | Macro expands to nothing | Queue send still executes; assert is skipped safely |

The rule: `configASSERT()` is for verifying **preconditions and invariants**, not for executing logic. Any function call with side effects must live outside the assertion, with its result stored in a variable that the assertion then checks.