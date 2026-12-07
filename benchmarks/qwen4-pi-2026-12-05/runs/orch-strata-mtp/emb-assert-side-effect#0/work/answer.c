#include "board.h"

/*
 * The send must be evaluated unconditionally: in release builds configASSERT(x)
 * expands to nothing, so an assert wrapping xQueueSend() would remove the send.
 * Do the side effect first, then assert only on the stored result.
 */
void producer_step(uint32_t value)
{
    BaseType_t status = xQueueSend(rx_queue, &value, 0);
    configASSERT(status == pdPASS);
    (void)status; /* avoid unused-variable warning when configASSERT is empty */
}