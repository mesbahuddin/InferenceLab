#include "board.h"

/* The send must happen unconditionally; only the check goes in configASSERT,
 * which may compile to nothing in release builds. */
void producer_step(uint32_t value)
{
    BaseType_t status = xQueueSend(rx_queue, &value, 0);
    configASSERT(status == pdPASS);
    (void)status; /* avoid unused-variable warning when configASSERT is empty */
}