#include "board.h"

/*
 * configASSERT() must only be used to test side-effect-free expressions.
 * In release builds configASSERT(x) typically expands to nothing, so the
 * expression inside it is not evaluated at all. Here xQueueSend() is the
 * call that does the real work (enqueuing the value); wrapping it in
 * configASSERT() means the send silently disappears in release builds.
 *
 * Correct pattern: perform the side effect unconditionally, then assert or
 * handle the result.
 */
void producer_step(uint32_t value)
{
    BaseType_t ok = xQueueSend(rx_queue, &value, 0);

    /* The send above always happens; the check is for debug only. */
    configASSERT(ok == pdPASS);

    /* If you need defined behaviour in release builds too, handle it
     * explicitly rather than relying on configASSERT():
     *
     * if (ok != pdPASS) { ...drop value, count the error, retry... }
     */
    (void)ok;
}