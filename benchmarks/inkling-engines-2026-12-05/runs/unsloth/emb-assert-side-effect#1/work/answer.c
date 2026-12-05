#include "board.h"

void producer_step(uint32_t value)
{
    /* Never hide the call inside configASSERT: in release builds configASSERT
       expands to nothing, which would swallow the argument - and with it the
       xQueueSend itself.  Perform the send unconditionally, then handle the
       result explicitly. */
    BaseType_t status = xQueueSend(rx_queue, &value, 0);

    configASSERT(status == pdPASS);   /* debug builds only */

    if (status != pdPASS)
    {
        /* Release-build failure path: the send did not happen (queue full or
           invalid handle).  Do NOT silently drop the value; take an explicit
           action, e.g. count/log/trap as appropriate for the application. */
        (void)0; /* TODO: explicit release-mode handling (log/overrun count/trap) */
    }
}
