Done. **The bug:** `configASSERT(x)` expands to nothing in release builds, so the entire expression — including the call to `xQueueSend()` — is deleted. In release, `producer_step()` silently becomes a no-op and never sends anything to `rx_queue`. Assertion macros must only test conditions; side-effecting code must live outside them.

**Files:**
- `answer.c` — corrected function:
  ```c
  void producer_step(uint32_t value)
  {
      BaseType_t ok = xQueueSend(rx_queue, &value, 0);
      configASSERT(ok == pdPASS);
      (void)ok; /* add release-safe error handling if overflow is possible */
  }
  ```
- `answer.md` — explanation of the side-effect-in-assert pitfall.

Compiles cleanly with the given arm-none-eabi-gcc command (`-Wall -Wextra`, no warnings).