#include "board.h"

/* configASSERT() is empty in release builds, so it must never contain code
 * with side effects. Call xQueueSend() unconditionally, then check the
 * result. The check itself is safe to disappear; the send is not.
 */
void producer_step(uint32_t value)
{
    BaseType_t sent = xQueueSend(rx_queue, &value, 0);
    configASSERT(sent == pdPASS);
}