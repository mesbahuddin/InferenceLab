#include "board.h"

/*
 * Problem:
 *   configASSERT(x) evaluates its argument x only inside the macro's
 *   condition. In a release build configASSERT() is defined away
 *   completely (typically `#define configASSERT(x)`), so the expression
 *   `xQueueSend(rx_queue, &value, 0)` inside the macro never executes.
 *   The producer then silently does nothing: every sample is dropped in
 *   release builds while the debug build works, because the queue send
 *   is a side effect hidden inside an assertion.
 *
 * Fix:
 *   Never put code with side effects inside configASSERT(). Call the
 *   function first, store the result, and assert on the plain result.
 */
void producer_step(uint32_t value)
{
    BaseType_t ok = xQueueSend(rx_queue, &value, 0);
    configASSERT(ok == pdPASS);

    /* Release-build behaviour: the send still happened, so nothing more is
     * strictly required. Optionally handle the failure explicitly rather
     * than relying on the assert; e.g. drop the sample and count it, or
     * retry. Left as a no-op here to keep behaviour identical to the
     * debug build on success. */
    (void)ok;
}