# What goes wrong

`configASSERT()` in real FreeRTOS ports is:

```c
#define configASSERT(x) ...   // empty in release builds (NDEBUG / configASSERT undefined)
```

When `x` contains a function call with side effects — here `xQueueSend(rx_queue, &value, 0)` — that entire expression lives inside the macro argument. In release builds `configASSERT(x)` expands to nothing, so the compiler discards the whole expression **including the queue send**. The producer silently stops producing: no data ever reaches the queue, and in debug builds the assert fires just when the queue fills, hiding the real bug (that the code relies on the assert for its functionality).

This is a classic "assert must not have side effects" violation: assertions should check state, never change it.

# Corrected code

Perform the side effect unconditionally and assert only on the result:

```c
void producer_step(uint32_t value)
{
    BaseType_t sent = xQueueSend(rx_queue, &value, 0);
    configASSERT(sent == pdPASS);
    (void)sent; /* avoid unused-variable warning when configASSERT is empty */
}
```

Notes:

- The `(void)sent;` cast keeps the variable considered "used" so release builds don't warn about an unused-but-set variable (configASSERT expands to nothing there).
- If the queue being full is a recoverable condition rather than a programming error, prefer handling it explicitly (retry, drop with a counter, block with a timeout) instead of only asserting. An assert documents the assumption that the queue can never be full; if that assumption matters, verify it in debug builds *and* handle failure in release builds.