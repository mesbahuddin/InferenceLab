#include "board.h"

/*
 * Bug: the only call to xQueueSend() lived inside configASSERT().
 * In release builds configASSERT() is defined as empty, so the entire
 * expression -- including its side effect (the queue send) -- is compiled
 * away. The producer then silently stops producing anything, and the
 * consumer starves.
 *
 * Rule: never put side effects inside configASSERT() (or any assert).
 * Execute the operation unconditionally first, keep the result in a
 * variable, and assert on the result.
 */
void producer_step(uint32_t value)
{
    BaseType_t sent = xQueueSend(rx_queue, &value, 0);
    configASSERT(sent == pdPASS);
}