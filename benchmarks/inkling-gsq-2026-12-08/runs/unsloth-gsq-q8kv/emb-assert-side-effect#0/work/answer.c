#include "board.h"

/* Side-effect-free assertion only; the real send must happen in every build. */
static volatile uint32_t producer_dropped = 0;

void producer_step(uint32_t value)
{
    BaseType_t status = xQueueSend(rx_queue, &value, 0);

    if (status != pdPASS) {
        /* Queue full (or item not sent): handle the failure for real,
           e.g. log/drop the value. This must NOT live inside configASSERT(). */
        producer_dropped++;
    }

    /* Debug builds only: the assertion itself is side-effect free here. */
    configASSERT(status == pdPASS);
}
