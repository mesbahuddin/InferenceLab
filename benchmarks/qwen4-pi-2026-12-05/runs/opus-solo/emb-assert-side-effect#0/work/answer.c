#include "board.h"

/* Number of items that could not be queued (queue full). Readable from a
 * debugger or telemetry task; survives release builds. */
volatile uint32_t producer_dropped_count = 0;

void producer_step(uint32_t value)
{
    /* Do the work unconditionally: the call with side effects must never sit
     * inside configASSERT(), because in release builds configASSERT(x)
     * expands to nothing and the argument is never evaluated. */
    BaseType_t status = xQueueSend(rx_queue, &value, 0);

    if (status != pdPASS)
    {
        /* Queue full (timeout 0): handle it at runtime in every build. */
        producer_dropped_count++;
    }

    /* Debug builds: still stop here so the overflow is noticed. In release
     * builds this disappears, and only the side-effect-free check of the
     * saved result is removed. The (void) keeps -Wunused quiet if both
     * the assert and the branch above were ever compiled out. */
    configASSERT(status == pdPASS);
    (void)status;
}
