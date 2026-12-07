#include "board.h"

void producer_step(uint32_t value)
{
    BaseType_t result = xQueueSend(rx_queue, &value, 0);

    configASSERT(result == pdPASS);
    (void)result;
}