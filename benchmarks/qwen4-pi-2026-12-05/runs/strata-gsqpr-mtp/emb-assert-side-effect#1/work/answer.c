#include "board.h"

/*
 * Problem: configASSERT() is a debugging aid only. In release builds it is
 * defined away (empty), so everything inside its parentheses disappears.
 * xQueueSend() has a side effect (the item is enqueued). Placing the call
 * inside configASSERT() means the entire send is compiled out in release
 * builds, silently dropping every message.
 *
 * Rule: never put code with side effects inside configASSERT(). Evaluate the
 * call first, store the result, then assert on the stored result.
 */
void producer_step(uint32_t value)
{
    BaseType_t ok = xQueueSend(rx_queue, &value, 0);

    /* The send already happened; in release this check vanishes, but the
     * queue operation still executes. */
    configASSERT(ok == pdPASS);

    /* Optional: handle failure in release builds instead of crashing, e.g.
     * count drops or set an error flag so the system stays observable. */
    if (ok != pdPASS) {
        (void)0; /* e.g. g_queue_full_drops++; */
    }
}