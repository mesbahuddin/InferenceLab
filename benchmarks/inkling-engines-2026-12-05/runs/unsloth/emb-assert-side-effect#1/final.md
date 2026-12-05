Done. Files created:

- `answer.c` — corrected `producer_step()`: the send is performed unconditionally into a local `status`, `configASSERT` is kept only as a debug-time invariant, and a real `if (status != pdPASS)` path handles the failure in release builds (marked TODO for the application's actual handling).
- `answer.md` — explanation: in release, `configASSERT(x)` expands to nothing, so the argument — including the `xQueueSend` call — is swallowed and never executed; the value is silently lost.

Verified with the required compiler invocation: builds clean with `-Wall -Wextra`.