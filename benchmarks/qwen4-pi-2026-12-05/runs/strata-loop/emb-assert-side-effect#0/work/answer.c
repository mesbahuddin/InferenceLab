#include "board.h"

/*
 * The original code hid the side effect inside configASSERT():
 *
 *     configASSERT(xQueueSend(rx_queue, &value, 0) == pdPASS);
 *
 * In release builds FreeRTOS defines configASSERT(x) as empty, so the
 * preprocessor deletes the entire statement: xQueueSend() is never
 * called at all, and the function silently does nothing. The queue
 * send is functional behavior and must be executed unconditionally;
 * only the error checking may be removed in release builds.
 *
 * Correct pattern: call the function outside configASSERT(), keep the
 * result in a variable, and assert on the result.
 */
void producer_step(uint32_t value)
{
    BaseType_t sent = xQueueSend(rx_queue, &value, 0);
    configASSERT(sent == pdPASS);
}