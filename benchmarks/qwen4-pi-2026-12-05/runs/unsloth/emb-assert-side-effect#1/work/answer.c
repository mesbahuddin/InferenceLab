#include "board.h"

/*
 * Bug: the queue send is hidden inside configASSERT(). In release builds
 * configASSERT() expands to nothing, so the entire expression -- including
 * the call to xQueueSend() -- is compiled away. The function becomes a
 * no-op in release: no data is ever sent to rx_queue, and the compiler may
 * not even warn. Assertion macros must only check conditions; any code with
 * side effects (or whose value matters) must live outside them.
 *
 * Corrected version: perform the send unconditionally, then assert (or
 * handle) the outcome.
 */
void producer_step(uint32_t value)
{
    BaseType_t ok = xQueueSend(rx_queue, &value, 0);
    configASSERT(ok == pdPASS);

    /* If the queue can genuinely overflow (not a "can't happen" case),
     * handle the failure in release builds too, e.g.:
     *   if (ok != pdPASS) { drop, count error, block, retry, ... }
     */
    (void)ok;
}