# SysTick 1 ms init for STM32F1 @ 72 MHz

## Calculation

The core clock runs at **72 000 000 Hz**. One millisecond is 1/1000 s, so the
number of clock cycles in 1 ms is:

    72 000 000 / 1000 = 72 000 ticks

SysTick is a **24-bit down-counter**. It generates an interrupt when the
counter reaches zero, and on the next edge it reloads the value written to
`LOAD`. Because the counter counts down through `LOAD, LOAD-1, ..., 1, 0`
and then fires at 0, the number of ticks per period is `LOAD + 1`.
Therefore:

    LOAD = 72 000 - 1 = 71 999 = 0x1193F

71 999 fits comfortably within the 24-bit maximum (0xFFFFFF).

## Register writes

| Register | Value | Meaning |
|----------|-------|---------|
| `LOAD`   | `71999` (0x1193F) | Reload value -> 72 000 ticks per period |
| `VAL`    | `0` | Clear current value so the first period is a full 1 ms |
| `CTRL`   | `CLKSOURCE_Msk \| TICKINT_Msk \| ENABLE_Msk` (= 0x7) | Use processor clock, enable interrupt, enable counter |

### CTRL bits

- **CLKSOURCE (bit 2) = 1**: select the processor/core clock (not the
  external reference clock). This matches the task requirement to "use the
  processor clock".
- **TICKINT (bit 1) = 1**: enable the SysTick exception/interrupt so the
  CPU is actually notified each period.
- **ENABLE (bit 0) = 1**: start the down-counter.

The order of writes is LOAD first, then VAL, then CTRL last. Writing CTRL
last ensures the counter does not begin running before the reload value is
in place.