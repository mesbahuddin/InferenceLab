# SysTick 1 ms interrupt at 72 MHz

## Key points

- **Clock source**: Bit 2 of `CTRL` (`SysTick_CTRL_CLKSOURCE_Msk`) is set so
  SysTick uses the **processor clock** (72 MHz), not the external reference.

- **Reload value**: The counter counts *down* from `LOAD` to `0` (inclusive)
  and then reloads, so one period is `LOAD + 1` ticks. For a 1 ms period at
  72 MHz:

  ```
  ticks = 72 000 000 Hz / 1 000 = 72 000
  LOAD  = 72 000 - 1 = 71 999
  ```

- **Interrupt + enable**: Bit 1 (`TICKINT`) enables the SysTick exception, and
  bit 0 (`ENABLE`) starts the timer. All three bits are written together in a
  single store to `CTRL`.

- **Order of writes**: `VAL` is cleared first, `LOAD` is set next, and `CTRL`
  (with `ENABLE`) is written last so the timer begins counting only after the
  reload value is already in place.

- `SysTick_Config()` is **not** called, as required.

## Code

See `answer.c`.