# PA5 output mode

`pa5_output()` sets PA5's MODER field (bits 11:10) to `01` (general-purpose
output) without disturbing any other pin's mode.

Key points:

- **Only PA5's field is touched.** The clear mask `~(3UL << 10)` zeroes only
  bits 11:10; the set mask `1UL << 10` writes `01`. All other 2-bit fields in
  MODER are preserved from the read value.
- **Atomic read-modify-write.** MODER is a single 32-bit register, but the
  sequence read → modify → write can be interrupted. Since the header notes the
  environment includes FreeRTOS, an ISR or another task could write MODER
  between the read and the write, and that write would be lost. The function
  therefore wraps the RMW in a critical section (`CPSID i` / restore PRIMASK),
  implemented with plain inline assembly because `include/board.h` is a stand-in
  and does not provide the CMSIS intrinsics.
- **Single store.** The write-back is one 32-bit volatile store to MODER, which
  is atomic on the AHB bus, so no other register update can be corrupted.
- No other peripheral registers are modified, and no assumptions are made about
  the previous value of PA5's mode (OTYPER, OSPEEDR, PUPDR are untouched).