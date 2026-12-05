#include "board.h"

/* Drop accounting: the queue is full (or the handle is invalid). This must be
   handled with real code, because configASSERT() compiles to nothing in
   release builds. */
static volatile uint32_t g_dropped_items = 0;

void producer_step(uint32_t value)
{
    BaseType_t rc = xQueueSend(rx_queue, &value, 0);
    if (rc != pdPASS) {
        /* Runtime failure handling (e.g. queue full). Adjust the policy to
           the project: count/log the drop, resubmit later, etc. */
        g_dropped_items++;
        configASSERT(rc == pdPASS); /* debug-only invariant check */
    }
}
