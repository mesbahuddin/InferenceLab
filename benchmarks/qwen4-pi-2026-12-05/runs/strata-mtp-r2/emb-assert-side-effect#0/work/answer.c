#include "board.h"

/*
 * Bug: the queue send was placed inside configASSERT(). In release builds
 * configASSERT() expands to nothing, so the preprocessor removes the entire
 * xQueueSend() call along with the check -- the function silently becomes a
 * no-op and every value is dropped. Side effects must never live inside
 * configASSERT(); do the work first, then assert on the result.
 */
void producer_step(uint32_t value)
{
    BaseType_t sent;

    sent = xQueueSend(rx_queue, &value, 0);
    configASSERT(sent == pdPASS);

    /*
     * If the queue was full and the design must not drop the value, handle it
     * explicitly instead of relying on configASSERT, which does not exist in
     * release builds. For example, block until space is available:
     *
     * sent = xQueueSend(rx_queue, &value, portMAX_DELAY);
     * configASSERT(sent == pdPASS);   // unreachable failure if portMAX_DELAY
     *
     * or retry / drop with a defined policy.
     */
    (void)sent;
}