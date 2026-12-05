#include "board.h"

/*
 * Original (broken) code:
 *
 *     void producer_step(uint32_t value)
 *     {
 *         configASSERT(xQueueSend(rx_queue, &value, 0) == pdPASS);
 *     }
 *
 * In release builds configASSERT() is #defined to nothing, so the ENTIRE
 * expression inside it -- including the xQueueSend() call with its side
 * effect -- is compiled away. The value is silently never enqueued, and
 * the consumer task never sees the data. (Compilers may also warn about
 * the unused result / dead call.)
 *
 * Rule: never place code with side effects inside configASSERT(). The
 * assert may only *check* a result; the operation itself must live in
 * normal code, and the failure path must be handled explicitly.
 *
 * Corrected version: call xQueueSend() unconditionally, check its return
 * value in a normal statement, and recover on failure. A zero timeout can
 * fail whenever the queue is full; here we retry by blocking until the
 * send succeeds (use portMAX_DELAY). If blocking is unacceptable in this
 * context, the alternative is to return an error to the caller (or count
 * and report dropped samples) instead of asserting.
 */
void producer_step(uint32_t value)
{
    /* The operation is real code, so it still runs in release builds. */
    BaseType_t ok = xQueueSend(rx_queue, &value, 0);

    if (ok != pdPASS) {
        /* Queue was full. Block until the slot frees up so the sample is
         * never lost. Remove the configASSERT-based "check" entirely. */
        (void)xQueueSend(rx_queue, &value, portMAX_DELAY);
    }
}