#include "board.h"

void producer_step(uint32_t value)
{
    /* The side effect (xQueueSend) must happen unconditionally.
       configASSERT must only check the result, not wrap the call:
       in release builds configASSERT(...) expands to nothing, so an
       expression like configASSERT(xQueueSend(...) == pdPASS) would
       discard the send entirely and the queue would never receive the
       value. */
    BaseType_t result = xQueueSend(rx_queue, &value, 0);

    configASSERT(result == pdPASS);

    if (result != pdPASS) {
        /* Release build: configASSERT is a no-op, so handle the failure
           explicitly (e.g. count the drop, report it) here. */
        static uint32_t send_drop_count = 0;
        send_drop_count++;
        (void)send_drop_count;
    }
}
