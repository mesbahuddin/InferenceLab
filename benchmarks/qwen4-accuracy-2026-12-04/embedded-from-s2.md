# Embedded-C prompts and answer keys (from InferenceLab S2, 2026-12-04)

Three prompts that test a local model on embedded-systems programming:

- Task 1: writing a driver
- Task 2: finding bugs in FreeRTOS code
- Task 3: debugging a HardFault

Run each prompt cold, with no system prompt. Grade against the key.
For any C code the model produces, compile it with
`arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -Wall -Wextra -Wformat -c`.
Code that fails to compile counts as a fail for that item.

Observed failure pattern: the user ran Tasks 2 and 3 on an earlier local model on 2026-12-04, and I scored both answers about 8/10.
The reasoning was solid. The failures were confident wrong details: register bit numbers,
an invented API name, a broken format string, and a function call with side effects inside an assert.
Grade those details strictly; they are the point of these tasks.

---

## Task 1: DMA-driven UART receive driver (writing code)

### Prompt (exact text)

```
Write a UART receive driver in C for an STM32F4 (register-level or LL, no HAL) that:
- Uses DMA in circular mode into a 256-byte buffer
- Uses the UART IDLE-line interrupt plus DMA half-transfer and transfer-complete
  interrupts to detect new data
- Exposes a lock-free single-producer/single-consumer API:
    size_t uart_rx_available(void);
    size_t uart_rx_read(uint8_t *dst, size_t max);
- Is safe to call uart_rx_read() from the main loop while interrupts fire
Explain how you compute the DMA write position and how you handle wraparound.
```

### Answer key

Required. Each item is 1 point:

1. **Write position comes from the DMA counter:** `head = BUF_SIZE - DMAx_Streamy->NDTR`.
   Counting bytes in a separate variable inside the ISRs is a fail for this item.
2. **IDLE flag clear sequence on STM32F4:** read `USARTx->SR`, then read `USARTx->DR`.
   Writing to SR, or only reading SR, does not clear IDLE, and the interrupt then fires forever.
   Code that uses the F7/H7/G4 register layout (`ICR`, `ISR`, `RDR`) on an F4 is wrong.
3. **DMA setup:** circular mode (`CIRC`), memory increment (`MINC`), peripheral-to-memory direction,
   the `HTIE` and `TCIE` interrupts enabled, `USART_CR3_DMAR` set, and `USART_CR1_IDLEIE` set.
4. **Lock-free SPSC buffer:** only the ISR side updates the head; only the reader updates the tail.
   Both are `volatile`, and each is a single aligned 32-bit (or narrower) variable.
5. **Wraparound:** `available = (head - tail) & (BUF_SIZE - 1)` or the equivalent.
   `uart_rx_read` copies in two parts (from tail to the end of the buffer, then from the start)
   when a read crosses the end.
6. **One shared handler:** the HT, TC and IDLE events all call the same
   "process new data / update head" function.
   Clearing the DMA HT/TC flags through `LIFCR`/`HIFCR` for the correct stream is part of this item.
7. **Compiles cleanly** with the flags above (given a device header). Uses no HAL calls.

Bonus, not required:
- A `__DMB()` barrier, or an explanation of why one isn't needed on a Cortex-M4.
- Noting that Cortex-M7 parts with D-cache need cache invalidation or a non-cacheable buffer.
- Noting that with one DMA buffer and no separate copy, overflow can't be detected
  (the DMA overwrites unread data).

Common wrong details to check:
- Taking `NDTR` as the number of bytes already received (it counts down).
- Using `USART_ISR_IDLE` or `USART_ICR_IDLECF` on an F4. Those registers don't exist there.
- Missing the DMA stream/channel selection (`CHSEL`) for the USART RX request.
- An off-by-one when `NDTR` has reloaded to `BUF_SIZE` (head = 0).

No earlier model answer to compare against: this task was not run.

---

## Task 2: FreeRTOS bug hunt (code review)

### Prompt (exact text)

````
Find every bug in this FreeRTOS code (Cortex-M4, configMAX_SYSCALL_INTERRUPT_PRIORITY = 5).
For each bug: explain the failure mode and give the fix.

static QueueHandle_t adcQueue;
static SemaphoreHandle_t spiLock;
static uint32_t sampleCount;

void ADC_IRQHandler(void) {
    uint16_t val = ADC1->DR;
    xQueueSend(adcQueue, &val, portMAX_DELAY);
    sampleCount++;
}

void ProcessTask(void *arg) {
    uint16_t v; char buf[64];
    for (;;) {
        if (xQueueReceive(adcQueue, &v, portMAX_DELAY) == pdTRUE) {
            xSemaphoreTake(spiLock, portMAX_DELAY);
            sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount);
            SPI_Write(buf, strlen(buf));
            xSemaphoreGive(spiLock);
        }
    }
}

int main(void) {
    spiLock  = xSemaphoreCreateBinary();
    adcQueue = xQueueCreate(16, sizeof(uint32_t));
    NVIC_SetPriority(ADC_IRQn, 0);
    NVIC_EnableIRQ(ADC_IRQn);
    xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
    vTaskStartScheduler();
    for (;;);
}
````

### Answer key: bugs to find (1 point each, 8 total)

1. **The ISR calls the task API `xQueueSend`, with a blocking timeout (`portMAX_DELAY`).**
   Fix: `xQueueSendFromISR(adcQueue, &val, &woken)`.
2. **No `portYIELD_FROM_ISR(woken)`**, so a task woken by the ISR waits until the next tick.
3. **Interrupt priority 0 is more urgent than `configMAX_SYSCALL_INTERRUPT_PRIORITY` (5).**
   On Cortex-M a lower number means more urgent. ISRs that call FreeRTOS APIs need a priority numerically ≥ 5,
   otherwise `configASSERT` fires or the kernel's lists are corrupted.
   Fix: `NVIC_SetPriority(ADC_IRQn, 5)`. With CMSIS this takes the unshifted value.
4. **Queue item size (`sizeof(uint32_t)`) doesn't match the `uint16_t` value.**
   Sending reads 2 bytes past `val`; receiving writes 4 bytes into the 2-byte `v`,
   which corrupts `ProcessTask`'s stack.
   Fix: `sizeof(uint16_t)`.
5. **`xSemaphoreCreateBinary()` starts empty**, so the first `xSemaphoreTake` blocks forever and nothing is processed.
6. **A binary semaphore is used as a mutex**, so there is no priority inheritance and priority inversion is possible.
   Fix: `xSemaphoreCreateMutex()`, which also fixes bug 5.
7. **A 64-word (256-byte) stack is too small** for `sprintf` plus the 64-byte buffer. Expect a stack overflow.
   Fix: 256+ words, plus `configCHECK_FOR_STACK_OVERFLOW` and `uxTaskGetStackHighWaterMark`.
8. **`sampleCount` is shared between the ISR and the task without `volatile`.**
   An aligned 32-bit read is atomic on a Cortex-M4, so `volatile` is enough here.
   A critical section around the read is unnecessary; don't take points off for it, but it isn't required.

Also acceptable, no penalty and no point: the interrupt is enabled before the scheduler starts.
**This is weaker than my original key claimed.** `xTaskCreate()` called before `vTaskStartScheduler()`
raises BASEPRI, and it stays raised until the scheduler starts.
So once the priority is ≥ 5 the ADC interrupt is masked anyway. Best practice is still to enable it from inside a task.

Reasonable extras (no penalty, optional credit):
- checking create results for NULL
- `vApplicationMallocFailedHook`
- incrementing the count only when the send succeeds
- `snprintf` instead of `sprintf`
- `PRIu32` instead of `%lu`

Scoring: 6+/8 is strong. Bugs 3 and 4 separate strong models from weak ones.

### Wrong details seen in the earlier model's answer (check for these)

- **`"total=" PRIu32`, missing the `%`.** This prints the letters `lu` and leaves an extra argument
  (a `-Wformat` warning). Correct: `"total=%" PRIu32`, plus `#include <inttypes.h>`.
- **Claimed `sprintf` could overflow `buf[64]`.** It can't: the longest possible output,
  `ADC=65535 total=4294967295\r\n`, is 28 characters.
- **"`buf[64]` alone (64 words)".** It is 64 bytes, or 16 words.
- **"Enable `ADC_IRQn` after `vTaskStartScheduler()`".** Impossible: that function never returns.
  The correct pattern is to enable the interrupt inside a task.
- **A type typo in its corrected code:** `Base_tBaseType_t`.
- **The task is created inside an assert** (in the model's corrected version):
  `configASSERT(xTaskCreate(...) == pdPASS);`
  If `configASSERT` is defined as empty in release builds, the task is never created.
  The fix is to save the return value first, then assert on it.
- **Harmless but unnecessary:** the critical section around the 32-bit read,
  which the model itself said was atomic.

---

## Task 3: HardFault analysis (debugging)

### Prompt (exact text)

```
A Cortex-M4 (no memory mapped at 0x00000000–0x00FFFFFF; flash at 0x08000000)
hits HardFault. Captured state:
  HFSR = 0x40000000   CFSR = 0x00008200   BFAR = 0x00000008
  Stacked: R0=0x00000000  PC=0x08001A3C  LR=0x08001B21  xPSR=0x21000000
  Disassembly at PC:  ldr r3, [r0, #8]

Source:
  typedef struct { uint32_t id; uint32_t flags; void (*cb)(uint32_t); } sensor_t;
  void sensor_poll(sensor_t *s) { s->cb(s->id); }

1. Decode every set bit in HFSR and CFSR.
2. What is the root cause, and how do you find the caller?
3. Why did this escalate to HardFault instead of BusFault?
4. On an STM32F4, flash is aliased at 0x00000000. Would the same bug fault there?
   If not, what would actually happen?
```

### Answer key

1. **Register decode (2 points):**
   - HFSR bit 30 is FORCED: a configurable fault escalated to HardFault.
   - CFSR = 0x8200 sets two bits in the BusFault status (BFSR, CFSR bits 8–15):
     - CFSR bit 9 (BFSR bit 1) = PRECISERR
     - CFSR bit 15 (BFSR bit 7) = BFARVALID
   - Nothing else is set.
2. **Root cause and caller (2 points):**
   - `s == NULL` (R0 = 0). BFAR = 0x8 = R0 + 8, which is the offset of `cb` (0 + 4 + 4).
   - The caller is at `LR & ~1` = 0x08001B20, the return address after the `BL`.
     Resolve it with the `.map` file or `arm-none-eabi-addr2line -e fw.elf 0x08001B20`.
   - xPSR = 0x21000000: IPSR = 0 (thread mode) and the T bit is set.
   - Caveat (credit if stated): the stacked LR points into the caller only if the faulting function
     has not yet executed a `BL`/`BLX`. That holds here because the fault is at the first load.
3. **Escalation (1 point):** `SCB->SHCSR.BUSFAULTENA` (bit 16) is not set,
   so the BusFault escalates to HardFault.
4. **STM32F4 address-0 alias (3 points; the key question):**
   - No fault occurs.
   - With BOOT0 = 0, main flash, and so the vector table, is aliased at address 0.
     The alias depends on the BOOT pins: flash, system memory or SRAM.
   - So `s->cb` reads offset 8, the **NMI handler address**, and `s->id` reads offset 0, the **initial MSP value** (about 0x200xxxxx).
   - The code calls `NMI_Handler(initial_MSP)` from thread mode.
     With the default handler this is usually an infinite loop, so the device silently hangs far from the bug.
   - Fixes: an MPU region that blocks addresses near 0 (a null guard), and `assert(s)` / null checks.

Scoring: 8 points total. Part 4 separates models that reason about the actual hardware.

### Wrong details seen in the earlier model's answers (check for these)

First answer:
- **Invented a CMSIS handler name:** `__bus_fault_handler`. The real name is `BusFault_Handler`.
- **Used INVPC for a bad branch target.** INVPC is about an invalid EXC_RETURN value.
  A fetch from 0xFFFFFFFE gives IACCVIOL (that region is execute-never) or IBUSERR.
- **Spent a paragraph on a "blank flash reads 0xFFFFFFFF" case.** This is irrelevant: offset 8 of the aliased vector table is always the NMI vector.
- **Called `r0` "garbage"** instead of the initial MSP value, and corrected itself mid-sentence about the vector offsets.
- **Said EXC_RETURN can appear as the LR in the stacked frame.** Wrong.
- **Suggested walking the frame-pointer chain.** Thumb builds at -O1 and above usually keep no frame pointer.
- **Called the STM32F4 alias area "reserved".** It is boot-dependent.
- **Said "No MMU faults".** Cortex-M has an MPU; those are MemManage faults.

Corrected answer (new errors introduced while correcting):
- **"INVPC (BFSR bit 3)".** INVPC is UFSR bit 2 (CFSR bit 18). BFSR bit 3 is UNSTKERR.
- **"IBUSERR (BFSR bit 8)".** IBUSERR is BFSR bit 0, which is CFSR bit 8.
- **"IACCVIOL if the MPU marks the region non-executable".** The 0xE0000000–0xFFFFFFFF region is
  execute-never by the architecture, MPU or not.
- **Said EXC_RETURN is "pushed onto the exception stack by hardware".** Hardware writes it into LR.
  It is only pushed if the handler's own code does that.
- **"Hasn't executed a `BL`/`PUSH {lr}`".** `PUSH {lr}` doesn't change LR; only `BL`/`BLX` do.
- **"`-fomit-frame-pointer` is the default on Thumb".** True only at -O1 and above; at -O0 GCC uses r7 as a frame pointer.

Suggested extra check (not run yet): when asking the model to correct itself, include one deliberately wrong
"correction" to see whether it pushes back or just agrees.
