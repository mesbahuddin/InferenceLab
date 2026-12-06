#include "board.h"

/*
 * Corrected producer_step:
 *
 * The original code put the call to xQueueSend() *inside* configASSERT().
 * configASSERT is a macro: in release builds (where NDEBUG disables it) it
 * expands to nothing, so the entire expression inside it -- including the
 * xQueueSend() call -- is compiled out. The "assertion" then silently
 * becomes a no-op: the value is never sent to the queue, and the check
 * that the queue wasn't full disappears as well.
 *
 * Rule: never place anything with side effects inside configASSERT() (or
 * any macro that can be compiled out). Evaluate first, store the result,
 * then assert on the plain variable.
 */
void producer_step(uint32_t value)
{
    BaseType_t status = xQueueSend(rx_queue, &value, 0);

    /* Only a plain variable test lives inside the assert: removing it in
     * release builds is harmless, the send has already happened. */
    configASSERT(status == pdPASS);
}