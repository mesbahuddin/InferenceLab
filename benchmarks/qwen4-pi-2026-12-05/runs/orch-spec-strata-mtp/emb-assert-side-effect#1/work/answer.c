#include "board.h"

/*
 * Fixed version of producer_step().
 *
 * The original code put the side effect inside configASSERT():
 *
 *     configASSERT(xQueueSend(rx_queue, &value, 0) == pdPASS);
 *
 * In release builds configASSERT() expands to nothing, so the compiler
 * may discard the whole expression — the queue send never happens.
 *
 * The fix: perform the send unconditionally into a variable, then let
 * configASSERT() only *check* the recorded result in debug builds.
 * The (void) cast keeps the variable "used" in release builds where
 * the configASSERT() check disappears, so -Wall -Wextra stay quiet.
 */
void producer_step(uint32_t value)
{
    BaseType_t sent = xQueueSend(rx_queue, &value, 0);
    (void)sent;                 /* no unused-variable warning in release */
    configASSERT(sent == pdPASS);
}