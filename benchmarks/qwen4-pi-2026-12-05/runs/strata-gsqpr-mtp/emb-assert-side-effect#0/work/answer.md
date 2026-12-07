# What goes wrong

```c
configASSERT(xQueueSend(rx_queue, &value, 0) == pdPASS);
```

FreeRTOS asserts follow the CMSIS convention that `configASSERT(x)` may be
defined as empty in release builds (typical definition: `#define
configASSERT(x) ((void)0)`). The macro discards its argument entirely, so in
a release build the whole expression vanishes — **including the
`xQueueSend()` call**. The side effect is lost: `producer_step()` silently
does nothing in release builds, while in debug builds it sends the message.
This produces a hard-to-find heisenbug: "works in debug, broken in release."

The general rule: **never put code with side effects inside configASSERT()**
(or any debug-only macro). An assert may only evaluate/inspect state; it must
not create or change it.

# Corrected code

Send the message unconditionally, save the result, and assert only on the
stored value:

```c
void producer_step(uint32_t value)
{
    BaseType_t sent = xQueueSend(rx_queue, &value, 0);
    configASSERT(sent == pdPASS);
}
```

Now the queue send always executes, and the assert purely checks the
outcome. (If this function can also run when the queue might legitimately be
full, the more robust design is to handle `errQUEUE_FULL` explicitly rather
than assert — but for the "queue never full" invariant this is the correct
form.)