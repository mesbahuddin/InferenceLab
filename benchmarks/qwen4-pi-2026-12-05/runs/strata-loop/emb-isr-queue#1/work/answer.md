# What is wrong with the USART2 ISR

The original handler:

```c
void USART2_IRQHandler(void)
{
    if (USART2->SR & USART_SR_RXNE) {
        uint8_t byte = (uint8_t)USART2->DR;
        xQueueSend(rx_queue, &byte, portMAX_DELAY);
        vTaskDelay(1);
    }
}
```

## 1. Blocking API called from an ISR — deadlock
`xQueueSend()` with `portMAX_DELAY` may block. An ISR has no task context to
block in, never receives a tick, and while it is "blocked" nothing else can run
to drain `rx_queue` — so the first time the queue fills, the system deadlocks
(and the USART keeps clocking in bytes, so the overrun flag sets immediately).
The ISR must use `xQueueSendFromISR()` with no blocking semantics; if the queue
is full the byte must be dropped (or counted), not waited for.

## 2. `vTaskDelay(1)` inside an ISR
Illegal. The scheduler is not running in interrupt context, so the delay either
does nothing or corrupts tick/scheduler state. It also keeps the CPU in the
interrupt for at least one tick per byte, throttling throughput to 1 byte/tick.
Any pacing/throttling belongs in the receiving task (e.g. it reads the queue
with a timeout), never in the handler.

## 3. No deferred context switch
If `xQueueSendFromISR()` unblocks a higher-priority task waiting on the queue,
the ISR must end with `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)`. Without it
the unblocked task runs late, defeating the whole point of the queue.

## 4. Error flags ignored (ORE/FE/NE/PE)
Only `RXNE` is tested. Consequences:
* **Overrun (ORE):** the flag is only cleared by the SR-read + DR-read sequence.
  With `RXNEIE` set, a sticky ORE produces a continuous interrupt storm and
  silently lost bytes.
* **FE/NE/PE:** the byte in DR is corrupt but is still pushed onto the queue, so
  the consumer sees garbage with no way to tell.
The handler must take one snapshot of `SR`, clear the flags with a single `DR`
read, and discard bytes that arrived with an error.

## 5. Flag clearing / single DR read
`DR` read clears `RXNE`, so it must happen exactly once per interrupt, with no
early return that leaves an enabled flag set (that would re-enter the ISR
immediately). Also, the interrupt can be shared with TXE/TC/IDLE sources, so
test for "is anything of mine set" before touching `DR` — a stray `DR` read
would swallow a byte that was not meant for us.

## The corrected handler

See `answer.c`. Summary of the logic:

1. Read `SR` once into a local (`volatile`, so ordering is preserved).
2. If neither `RXNE` nor any error flag is set → another interrupt source, return
   without touching `DR`.
3. Read `DR` exactly once — this clears `RXNE` and `ORE`.
4. If an error flag was set → count it and discard the byte (do not queue it).
5. Otherwise `xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken)`;
   on failure (queue full) increment a drop counter.
6. `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)` at the end.

Note: `byte` must stay a local that outlives the `xQueueSendFromISR()` call
(it is copied by value into the queue, so a stack local is fine, but taking
`&byte` of something that goes out of scope before the call would not be).

Build check:

```
arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra -Iinclude -c answer.c -o answer.o
```