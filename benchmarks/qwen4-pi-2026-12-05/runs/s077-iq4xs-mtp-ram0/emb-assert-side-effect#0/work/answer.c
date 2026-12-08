#include "board.h"

/* Corrected: the queue send is an explicit statement, so it always executes
 * (debug builds and release builds alike). The assert only checks the result. */
void producer_step(uint32_t value)
{
    BaseType_t result = xQueueSend(rx_queue, &value, 0);
    configASSERT(result == pdPASS);
    (void)result;
}