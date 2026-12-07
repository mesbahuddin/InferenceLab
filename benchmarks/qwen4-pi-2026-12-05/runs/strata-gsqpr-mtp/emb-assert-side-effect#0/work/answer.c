#include "board.h"

/*
 * Bug in the original code:
 *
 *     configASSERT(xQueueSend(rx_queue, &value, 0) == pdPASS);
 *
 * In release builds configASSERT() is defined as empty, e.g.
 *
 *     #define configASSERT(x) ((void)0)
 *
 * The macro simply discards its argument, so the entire expression inside
 * it disappears — including the xQueueSend() call. The "assertion" is not
 * just skipped; the side effect (sending the message) never happens. The
 * function silently does nothing in release builds and works in debug
 * builds: a classic heisenbug caused by putting code with side effects
 * inside an assertion macro.
 *
 * Rule: never place anything with side effects (function calls that mutate
 * state, I/O, increments, etc.) inside configASSERT() or any other macro
 * that may compile to nothing.
 *
 * Fix: perform the queue send unconditionally, store the result in a
 * variable, and let configASSERT() only check the stored result.
 */
void producer_step(uint32_t value)
{
    BaseType_t sent = xQueueSend(rx_queue, &value, 0);
    configASSERT(sent == pdPASS);
}