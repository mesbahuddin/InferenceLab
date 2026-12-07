#include "board.h"

/* Explicit failure path for release builds.
 *
 * In debug builds the configASSERT() below halts/flags the fault
 * immediately. In release builds configASSERT() expands to nothing, so a
 * failed queue send is recorded here instead of being silently dropped.
 * Consumers / health-monitor tasks can poll this counter to detect a
 * producer that is losing data.
 */
volatile uint32_t g_producer_send_failures = 0;

void producer_step(uint32_t value)
{
    /* The send must execute in every build configuration: never put a
     * call with side effects inside configASSERT(). */
    BaseType_t sent = xQueueSend(rx_queue, &value, 0);

    /* In debug builds, still assert that the send succeeded (zero-wait
     * send fails if the queue is full; that is a bug the assert catches). */
    configASSERT(sent == pdPASS);

    /* Explicit handling that survives into release builds: record the
     * failure so it is not silently ignored. (A real system might also
     * retry with a timeout, drop into an error state, or notify a
     * supervisor task from here.) */
    if (sent != pdPASS) {
        g_producer_send_failures++;
    }
}