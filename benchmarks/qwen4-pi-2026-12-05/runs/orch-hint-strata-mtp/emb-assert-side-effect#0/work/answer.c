#include "board.h"

/* Corrected version of the reviewed task code.
 *
 * Original (buggy) version:
 *     configASSERT(xQueueSend(rx_queue, &value, 0) == pdPASS);
 *
 * In release builds configASSERT() is typically defined away (empty), which
 * removes the xQueueSend() call *and all of its side effects*: the message
 * is never queued. The fix is to perform the operation unconditionally and
 * assert only on the stored result.
 */
void producer_step(uint32_t value)
{
    BaseType_t result = xQueueSend(rx_queue, &value, 0);
    configASSERT(result == pdPASS);
    (void)result; /* suppresses "unused variable" if configASSERT() is empty */
}