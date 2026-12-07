# STM32F4 UART RX driver — USART2 + DMA circular, lock-free SPSC

Deliverables in this folder: `answer.c` (driver), `host_mock.h` (PC-host register
mock), `test_host.c` (host simulation tests), this file.

## Hardware setup summary

- **USART2 RX** on **PA3**, configured as alternate function **AF7**, input
  pull-up (`MODER=10b`, `PUPDR=01b`, `AFR[0]` nibble 3 = 7).
- **DMA1 Stream5, Channel 4** (= USART2_RX request mapping), peripheral-to-memory,
  byte-to-byte (`PSIZE=MSIZE=00b`), **circular mode**, memory increment on, FIFO
  in **direct mode** (`FCR = 0`), priority high, with **HTIE, TCIE, TEIE**
  enabled, `NDTR = 256`, `PAR = &USART2->DR`, `M0AR = rx_buf`.
- Clocks: GPIOA + DMA1 via `RCC->AHB1ENR`, USART2 via `RCC->APB1ENR`.
- `USART2`: `BRR = (42 MHz + baud/2)/baud`, `CR3 = DMAR`, `CR1 = UE | RE | IDLEIE`.
- NVIC: `USART2_IRQn` and `DMA1_Stream5_IRQn` at the **same priority**, so the
  two ISRs can never preempt each other (they together form the single-producer
  context that writes the shared state).
- Register-level CMSIS only (`#include "stm32f4xx.h"`), no HAL/LL calls. When
  `UART_RX_HOST_TEST` is defined the same source compiles against `host_mock.h`
  instead, so the identical logic is exercised on a PC.

## Computing the DMA write position

The DMA decrements `NDTR` (remaining transfers) toward 0 and reloads it in
circular mode. Therefore the **write position** in the buffer is:

```c
uint32_t pos = UART_RX_BUF_SIZE - DMA1_Stream5->NDTR;   /* 256 - NDTR */
```

**Guard for `pos == 256`:** immediately after a transfer-complete the DMA may
have already reloaded `NDTR` to 256 while logically sitting "at" position 0,
which would compute `pos == 256`. The code normalises it:
`if (pos >= UART_RX_BUF_SIZE) pos = 0;`.

## Wraparound handling

Three layers, each solving a distinct wrap problem:

1. **DMA position delta (ISR-private):** the ISR doesn't need the absolute
   position history — it needs *how many new bytes* arrived since the last
   ISR visit. That is a masked unsigned subtraction:
   `delta = (pos - rx_last_pos) & (SIZE-1)`. Unsigned 32-bit subtraction wraps,
   and the mask keeps the result in `[0, 255]`, so a lapping DMA position
   (e.g. 200 → 30) correctly yields 86 new bytes.
2. **Monotonic 32-bit head/tail counters:** `rx_head` (bytes produced, ISR-only)
   and `rx_tail` (bytes consumed, main-loop-only) never wrap back to the ring
   index — they are free-running counters. `used = rx_head - rx_tail` is
   wrap-safe 32-bit arithmetic and directly gives the occupancy (0..256). The
   ring index for copying is just `tail & (SIZE-1)`.
3. **Two-part memcpy:** a read spanning the end of the buffer is split:
   `first = min(n, SIZE - idx)` bytes from `&rx_buf[idx]`, then `n - first`
   bytes from the start of the buffer.

The buffer size 256 is statically asserted to be a power of two so the mask
`& (SIZE-1)` is a valid modulo.

## Why IDLE *and* HT *and* TC interrupts are all needed

- **DMA HT (every 128 bytes) / TC (every 256 bytes):** the only guarantees
  that fire on a *continuous* stream with no line gaps. HT publishes the first
  half promptly (lowering latency to ≤128 byte-times) and, crucially, both
  together guarantee the ISR visits at least once per buffer, keeping the
  masked-delta computation unambiguous. TC catches the exact wrap point.
- **UART IDLE:** fires when the line goes quiet, which is the natural "burst
  ended" signal for a message-protocol receiver, and it catches data even if
  the DMA half/complete boundaries haven't been crossed (e.g. 37 bytes in a
  pause). It also refreshes the position after a TC in case a partial chunk
  arrived between interrupts.
- Without IDLE, short bursts could sit unpublished indefinitely; without
  HT/TC, long silent-gap-free streams would overflow the ring.

## Lock-free SPSC argument

Classic single-producer/single-consumer ring, with **exactly one writer per
variable**:

| Variable | Writer |
|---|---|
| `rx_head`, `rx_last_pos` | ISRs only (same IRQ priority ⇒ they never nest) |
| `rx_tail`, `rx_overruns` | main loop (`uart_rx_read`) only |

- All variables are 32-bit aligned; Cortex-M4 guarantees atomic single
  load/store of aligned 32-bit words, so no torn reads/writes and no critical
  sections are needed.
- `volatile` prevents the compiler from caching these across calls/loops.
- `__DMB()` orders memory operations: in `rx_update()`, the barrier ensures
  the DMA-written buffer contents are visible *before* the new `rx_head` is
  published; in `uart_rx_read()`, the barrier ensures the copy completes
  *before* `rx_tail` is advanced.
- The producer only ever appends (monotonic head); the consumer only ever
  consumes (monotonic tail); they conflict on no cell they both write, so the
  design is lock-free by construction.

## Overrun detection

- **Fast check:** if `used = head - tail > SIZE`, the producer lapped the
  ring before we read — some bytes were overwritten. Drop the batch
  (`rx_tail = head`), increment `rx_overruns`, return 0.
- **Post-copy recheck:** the lap can happen *while* `memcpy` runs. After
  copying, the driver re-reads `rx_head`; if `(head2 - tail) > SIZE` the
  source bytes were overwritten mid-copy, so the copy is discarded, `tail`
  resyncs to `head2`, the overrun counter increments, and 0 is returned.
- **Publish-after-copy:** `rx_tail = tail + n` happens only after the copy is
  complete and validated, so a consumer that takes an overrun drop never
  claims data it didn't copy.
- Test 4 verifies: 300 bytes written unread → `read()` returns 0,
  `uart_rx_overruns() == 1`, and subsequent data reads correctly.

## Limitations & notes

- **ISR latency < 128 byte-times:** the masked delta is unambiguous only if
  `rx_update()` runs at least once per buffer lap; HT/TC guarantee an
  interrupt every 128 bytes, so any ISR latency below 128 byte-times
  (~133 ms at 9600 baud) is safe. Higher baud rates shrink this margin
  (~5 ms at 256000 baud) but DMA ISRs are far faster than that.
- **IDLE clear sequence:** IDLE (and ORE/FE/NE) are cleared by the prescribed
  **read SR then read DR** sequence; the dummy `(void)USART2->DR` read
  discards the byte the DMA already owns.
- **No cache maintenance:** the STM32F4 (Cortex-M4F) has **no D-cache**, so
  `__DMB()` is sufficient for DMA coherency. On an F7/H7 you would additionally
  need `SCB_CleanInvalidateDCache_by_Addr()` on `rx_buf` (or place it in
  non-cacheable RAM) before the consumer reads it.
- `uart_rx_read()` returns 0 both for "no data" and for an overrun drop; call
  `uart_rx_overruns()` to distinguish.
- A DMA transfer error (TE) clears `EN` in hardware; the ISR clears `TEIF5`
  and re-enables the stream to resume reception.

## Build & test

Host test (run from this folder; on this machine gcc was only available inside
WSL Ubuntu, so the command was run via `wsl`):

```
gcc -std=c11 -Wall -Wextra -Werror -O2 -o test_host test_host.c && ./test_host
```

Result — compiles with **zero warnings** under `-Wall -Wextra -Werror`, and:

```
PASS test 1: simple 10-byte read
PASS test 2: 1000-byte wraparound stream matches
PASS test 3: 128 bytes via HT interrupt only
PASS test 4: overrun detected (count=1), stream resumes
PASS test 5: partial read 30 of 100, 70 remain
All tests passed.
```

Notes on the mock: `host_mock.h` uses the real STM32F4 bit values (including
the stream-5 flag positions of DMA1 `HISR`/`HIFCR`: `FEIF5 = 1<<6`,
`DMEIF5 = 1<<8`, `TEIF5 = 1<<9`, `HTIF5 = 1<<10`, `TCIF5 = 1<<11`), `__DMB()` maps to
`__sync_synchronize()`, and `PAR`/`M0AR` are `uintptr_t` in the mock so pointer
addresses are warning-free on 64-bit hosts while remaining 32-bit on target.