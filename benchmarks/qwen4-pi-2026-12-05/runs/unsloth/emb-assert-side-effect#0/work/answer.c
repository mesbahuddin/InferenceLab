#include "board.h"

/*
 * Bug: the xQueueSend() call is embedded inside configASSERT().
 * In release builds configASSERT() expands to nothing, so the entire
 * expression — including the side-effecting call to xQueueSend() — is
 * compiled away. The queue send silently never happens.
 *
 * Fix: call xQueueSend() unconditionally, store the result, and only use
 * configASSERT() to check the (side-effect-free) result.
 */
void producer_step(uint32_t value)
{
    BaseType_t sent = xQueueSend(rx_queue, &value, 0);
    configASSERT(sent == pdPASS);
    (void)sent; /* keep the variable "used" in release builds */
}