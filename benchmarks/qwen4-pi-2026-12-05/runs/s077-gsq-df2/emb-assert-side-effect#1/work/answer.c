#include "board.h"

/*
 * configASSERT() is only for checking conditions that cannot fail in
 * correct code, and it is compiled out in release builds. xQueueSend()
 * has a side effect (it enqueues the item), so putting the call inside
 * configASSERT() makes the whole send disappear in release builds.
 *
 * The send must happen unconditionally; the return value is checked
 * separately, and failure is handled explicitly.
 */
void producer_step(uint32_t value)
{
    if (xQueueSend(rx_queue, &value, portMAX_DELAY) != pdPASS) {
        /* Queue send failed even with an unbounded wait: report it
         * instead of silently dropping the value. */
        vAssertCalled(__FILE__, __LINE__);
    }
}