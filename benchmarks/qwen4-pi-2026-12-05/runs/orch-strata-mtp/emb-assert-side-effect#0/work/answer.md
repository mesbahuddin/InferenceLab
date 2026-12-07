# configASSERT side-effect bug

## Problem

The `xQueueSend()` call was placed inside `configASSERT()`. In release builds,
`configASSERT` is typically defined as empty, so the preprocessor removes the
entire expression — including the function call. The value is therefore never
sent to `rx_queue`. Debug and release builds behave differently, and the
consumer starves silently because the failure is invisible.

## Fix

Call `xQueueSend()` unconditionally, store its result in a variable, and assert
only on that stored result. The `(void)status` cast silences the
unused-variable warning in release builds where the assert expands to nothing.

## Note

Asserting on a full queue with a timeout of 0 is a runtime condition, not a
programming error. In production, consider handling the failure explicitly —
count dropped items, retry, or block with a timeout — instead of only asserting.

## Corrected function

```c
void producer_step(uint32_t value)
{
    BaseType_t status = xQueueSend(rx_queue, &value, 0);
    configASSERT(status == pdPASS);
    (void)status; /* avoid unused-variable warning when configASSERT is empty */
}
```