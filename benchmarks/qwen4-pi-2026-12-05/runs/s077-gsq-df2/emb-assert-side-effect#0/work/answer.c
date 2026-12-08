#include "board.h"

/*
 * configASSERT() expands to nothing in release builds, so the original
 *     configASSERT(xQueueSend(rx_queue, &value, 0) == pdPASS);
 * removes the whole expression -- including the xQueueSend() side effect.
 * The send silently disappears in release firmware.
 *
 * Correct pattern: perform the operation unconditionally into a variable,
 * then assert on the stored result.
 */
void producer_step(uint32_t value)
{
    BaseType_t sent = xQueueSend(rx_queue, &value, 0);
    configASSERT(sent == pdPASS);
}