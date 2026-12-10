#include "board.h"

void producer_step(uint32_t value)
{
    /* The send is a side effect: it must happen in debug AND release builds.
       Do not hide it inside configASSERT(), which expands to nothing in
       release builds and would swallow the whole expression (the value
       would never be sent). Capture the result first and check it explicitly
       so the failure is observed in every build, not just debug. */
    BaseType_t status = xQueueSend(rx_queue, &value, 0);

    if (status != pdPASS)
    {
        /* Release builds: configASSERT() is empty, so do not rely on it.
           This target provides no other error sink, so fall back to the
           debug trap rather than fail silently. A production build would
           add a drop counter / error log / retry here instead. */
        vAssertCalled(__FILE__, __LINE__);
    }
}
