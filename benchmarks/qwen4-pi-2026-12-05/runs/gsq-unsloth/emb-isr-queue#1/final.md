Done. The corrected handler in `answer.c` compiles cleanly for the Cortex-M4 target. The three bugs were:

1. **`xQueueSend` → `xQueueSendFromISR`** — blocking queue APIs are not safe in an ISR.
2. **Removed `vTaskDelay(1)`** — task-level delay is illegal in interrupt context.
3. **Added `portYIELD_FROM_ISR(woken)`** — needed so a woken higher-priority task gets scheduled promptly.