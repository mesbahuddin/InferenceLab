## The Problem

`configASSERT()` is a **debugging aid**, not error handling. In release builds it compiles to nothing:

```c
// debug build
#define configASSERT(x) if (!(x)) { ... }

// release build
#define configASSERT(x)
```

This means in release, the entire statement — including the `xQueueSend()` call — is **removed by the preprocessor**. The producer silently does nothing.

The queue send must be an unconditional statement; only the *check* of its result belongs inside the assert (or better, handled separately).

## Corrected Code

```c
void producer_step(uint32_t value)
{
    BaseType_t xResult = xQueueSend(rx_queue, &value, 0);
    configASSERT(xResult == pdPASS);
}
```

### Why this is correct

| Build type | `xQueueSend` runs? | Result checked? |
|------------|--------------------|-----------------|
| Debug      | Yes                | Yes (assert fires on failure) |
| Release    | Yes                | No (but the send still happens) |

The side effect (`xQueueSend`) is always executed. The assertion only *verifies* the outcome in debug builds, which is its intended role — catching programming errors early without imposing runtime cost in production.