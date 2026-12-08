#include "board.h"

/*
 * configASSERT() is a debugging macro. In release builds (when
 * configASSERT is not defined, e.g. FreeRTOSConfig.h does not define it,
 * or it is defined as empty) everything inside configASSERT(x) is removed
 * at compile time -- including the call to xQueueSend() that was placed
 * there "for the check". In a release build this producer_step() would
 * therefore do nothing at all: the value is never enqueued, with no
 * error or warning.
 *
 * Side effects must never be placed inside configASSERT(). The fix is to
 * call xQueueSend() unconditionally and handle the failure explicitly
 * (assert on the result, or handle it in whatever way suits the system).
 */
void producer_step(uint32_t value)
{
    BaseType_t ok = xQueueSend(rx_queue, &value, 0);
    configASSERT(ok == pdPASS);   /* debug-only check; send already happened */
    (void)ok;                     /* avoid unused-variable warning when configASSERT is empty */
}