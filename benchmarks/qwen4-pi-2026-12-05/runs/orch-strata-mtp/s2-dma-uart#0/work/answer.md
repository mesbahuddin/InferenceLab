# STM32F4 UART RX driver — DMA circular + lock-free SPSC ring

## Hardware setup summary

| Item | Choice |
|---|---|
| Peripheral | USART2 |
| RX pin | PA3, alternate function **AF7** (`AFR[0]`, pin 3 nibble = 7), mode `11` (alternate), internal **pull-up** |
| DMA | **DMA1 Stream 5, Channel 4** (the request mapped to USART2_RX) |
| Clocks | GPIOA + DMA1 via `RCC->AHB1ENR`, USART2 via `RCC->APB1ENR`; APB1 frequency passed in as `pclk1_hz` |
| Baud rate | `BRR = (pclk1_hz + baud/2) / baud` (oversampling-by-16, rounded) |
| DMA config | `PAR=&USART2->DR`, `M0AR=rx_buf`, `NDTR=256`, CR = CHSEL=4 \| MINC \| CIRC \| **HTIE \| TCIE \| TEIE** \| DIR=00 (periph→mem) \| PSIZE/MSIZE=byte \| PL = `3<<16` (priority **high**); FCR = 0 (FIFO direct mode) |
| USART config | `CR3 = DMAR \| EIE`, `CR1 = UE \| RE \| IDLEIE` — both **assigned**, not `\|=`, so stale bits from a bootloader can never survive |
| Interrupts | `DMA1_Stream5_IRQn` (16) and `USART2_IRQn` (38) at the **same** NVIC priority (5), both enabled |
| Stream 5 flags | live in **HISR/HIFCR** (streams 4..7), not LISR/LIFCR |

## Real CMSIS macro names and bit positions

Stream 5 is in the **high** half of the DMA interrupt registers, so the macros
are `DMA_HISR_*IF5` / `DMA_HIFCR_C*IF5` — there is no `DMA_LISR_*IF5` or
`DMA_IFCR_*IF5` in ST's headers:

| Macro | Bit | | Macro | Bit |
|---|---|---|---|---|
| `DMA_HISR_FEIF5` / `DMA_HIFCR_CFEIF5` | 6 | | `DMA_SxCR_MINC` | 10 |
| `DMA_HISR_DMEIF5` / `DMA_HIFCR_CDMEIF5` | 8 | | `DMA_SxCR_HTIE` | 3 |
| `DMA_HISR_TEIF5` / `DMA_HIFCR_CTEIF5` | 9 | | `DMA_SxCR_TCIE` | 4 |
| `DMA_HISR_HTIF5` / `DMA_HIFCR_CHTIF5` | 10 | | `DMA_SxCR_TEIE` | 2 |
| `DMA_HISR_TCIF5` / `DMA_HIFCR_CTCIF5` | 11 | | `DMA_SxCR_DIR_Pos` / `PSIZE_Pos` / `MSIZE_Pos` | 6 / 11 / 13 |
| | | | `DMA_SxCR_PL` = `3<<16`, `DMA_SxCR_CHSEL_Pos` = 25, `DMA_SxCR_CIRC` = bit 8 | |

Also used: `USART_SR_PE/FE/NE/ORE/IDLE/RXNE` = bits 0/1/2/3/4/5,
`USART_CR1_RE/IDLEIE/UE` = bits 2/4/13, `USART_CR3_EIE/DMAR` = bits 0/6,
`RCC_AHB1ENR_GPIOAEN` bit 0, `RCC_AHB1ENR_DMA1EN` bit 21,
`RCC_APB1ENR_USART2EN` bit 17.

`test/stm32f4xx.h` defines exactly these names and positions, so the host test
exercises the same bit layout the silicon has.

> **The interrupt enables matter.** `DMA_SxCR_HTIE | DMA_SxCR_TCIE | DMA_SxCR_TEIE`
> must be set in the stream CR: without them the stream never raises an
> interrupt, so `rx_update_head()` would only ever run from the IDLE handler
> and a ≥128-byte gap with no line idle would silently lose the head update.

The buffer is 4-byte aligned and must be placed in normal SRAM, **not CCM RAM**
(the F4 DMA cannot reach the Core Coupled Memory at `0x1000_0000`). The Cortex-M4F
has no D-cache, so no cache maintenance is ever needed.

## How the DMA write position is computed

`NDTR` counts **remaining** transfers before the stream auto-reloads. In circular
mode it is reloaded with 256 every time it reaches zero, so at any moment the
number of bytes written since the last reload is:

```c
pos = UART_RX_BUF_SIZE - NDTR;   /* 0..255 */
```

There is a hardware transient where `NDTR` reads back as **0** after the counter
hits zero but *before* the reload to 256 commits. That would give `pos == 256`,
which is out of range, so it is folded back to 0 — the position after a full
256-byte lap is index 0 anyway, so this is exactly correct.

## How wraparound is handled

Three complementary mechanisms, all in `answer.c`:

1. **Position delta modulo 256** (`rx_update_head`, ISR context only):
   `delta = (pos - last_pos) & (UART_RX_BUF_SIZE - 1)`. Because the size is a
   power of two (checked by `_Static_assert`), the mask *is* the modulo. This
   correctly computes how many new bytes arrived even when the DMA address
   wrapped from 255 → 0, and it is immune to `pos` values that jumped around
   due to the NDTR-reload transient.
2. **Free-running 32-bit counters** for `rx_head` (produced) and `rx_tail`
   (consumed). They are never masked; only their *difference* matters. A 32-bit
   unsigned subtraction `h - t` handles counter wrap and yields the exact byte
   count. Inside the buffer, the index is `t & (SIZE-1)`.
3. **Two-chunk copy** in `uart_rx_read`: the read region may straddle the ring
   end, so it is copied in up to two `memcpy`-style chunks — from `idx` to the
   end of the buffer, then from the buffer start for the remainder.

## Why three interrupt sources (HT, TC, IDLE)

The DMA alone cannot tell us "bytes arrived" continuously; we poll `NDTR` inside
interrupt handlers. Each source covers a different gap:

- **DMA half-transfer (HT)** fires at byte 128 — publishes the first half.
- **DMA transfer-complete (TC)** fires at byte 256 — publishes the second half.
- **USART IDLE line** fires when the RX line has been idle for one character
  time — publishes a *partial* burst (< 128 bytes) that DMA interrupts can't
  see, so short messages are delivered immediately instead of waiting for 128
  more bytes.

The critical guarantee: **HT and TC fire every 128 bytes**, so `rx_update_head()`
is invoked at least every 128 bytes. The delta computation aliases only if more
than 256 bytes arrive between two calls — impossible here, since the counter is
updated twice per lap. (The IDLE interrupt only adds extra update points.)

The DMA ISR tests **HT and TC together** (`hisr & (DMA_HISR_HTIF5 | DMA_HISR_TCIF5)`)
so a simultaneous HT+TC produces one correct delta, but it must *not* be OR-ed
with the TE test: a lap that completes with only TC set (no pending HT) still
has to publish its bytes, otherwise the head would lag and the ring would
under-report. TE is handled in its own `if` and cleared on its own.

## Why the API is lock-free and safe (SPSC argument)

- **Single writer per variable.** `rx_head` and `last_pos` are written only by
  ISR context; `rx_tail` is written only by `uart_rx_read()` (main loop). No
  variable has two writers, so no mutual exclusion is needed.
- **Atomicity.** All shared accesses are single, 4-byte-aligned 32-bit loads or
  stores — atomic on Cortex-M4. `volatile` stops the compiler from caching,
  merging, or splitting them.
- **Ordering.** `__DMB()` after loading `rx_head` ensures the buffer copy is not
  reordered before the load that justified it; `__DMB()` before publishing the
  new `rx_tail` ensures the copied data is committed before the slots are marked
  free for the producer's *next* lap.
- **Equal ISR priorities.** The DMA ISR and USART ISR both call
  `rx_update_head()` and share `last_pos`; they are given the same NVIC priority
  so neither can preempt the other and interleave a read-modify-write of
  `last_pos`/`rx_head`.

## Overrun detection (and its limitation)

With circular DMA the hardware keeps writing into `rx_buf` **regardless of the
consumer**. If the main loop falls behind by more than a full buffer, the oldest
data is silently overwritten — overflow can only be **detected**, never
prevented. Detection happens in two places in `uart_rx_read()`:

1. **Pre-copy check.** `h - t > 256` at entry means we were already more than a
   full lap behind: drop everything (`rx_tail = h`), count an overrun, return 0.
2. **Post-copy overwrite check.** The pre-copy check only proves the consumer was
   not a lap behind *at entry*; the DMA keeps writing *during* the copy and can
   lap the very region that was just read. After the copy and before publishing
   the tail, `rx_head` is re-read (`h2`); if `(h2 - t) > UART_RX_BUF_SIZE` the
   copied region has been overwritten, so `rx_tail = h2`, `rx_overrun_count++`
   and the function returns 0 instead of publishing a tail over corrupted slots.
   This is **best effort**: `rx_head` only advances in the HT/TC/IDLE ISRs, so a
   lap completing entirely between the two loads can still slip through. The
   `__DMB()`s around both the head load and the tail publish stay.

The consumer contract remains: *drain faster than 256 bytes per inter-arrival
interval.*

## Three separate error counters

Different failures mean different things and are never merged:

| Counter | Getter | Incremented by |
|---|---|---|
| `rx_overrun_count` | `uart_rx_overruns()` | **only** "the consumer fell behind and data was lost" (pre-copy or post-copy overwrite check) |
| `rx_dma_error_count` | `uart_rx_dma_errors()` | `DMA_HISR_TEIF5` — a DMA transfer error on stream 5 |
| `rx_line_error_count` | `uart_rx_line_errors()` | `USART_SR_ORE \| NE \| FE` in `USART2_IRQHandler` |

All three are reset by `uart_rx_init()`. A framing/noise/overrun glitch on the
wire says nothing about whether the main loop kept up, and a DMA fault says
nothing about the consumer either — folding them into one counter would make
`uart_rx_overruns()` useless as a "my consumer is too slow" signal.

## Usage example

```c
uint8_t chunk[64];

int main(void)
{
    uart_rx_init(16000000u, 115200u);   /* e.g. 16 MHz APB1 */

    for (;;) {
        size_t n = uart_rx_read(chunk, sizeof(chunk));
        if (n > 0) {
            process(chunk, n);
        } else {
            /* nothing new; could __WFI() or do other work */
        }
        if (uart_rx_overruns() != 0) {
            handle_overrun();          /* consumer fell >256 B behind */
        }
        if (uart_rx_dma_errors() != 0 || uart_rx_line_errors() != 0) {
            handle_error();            /* DMA fault / wire glitch */
        }
    }
}
```

## Test results

`test/stm32f4xx.h` provides minimal fake peripheral structs, **the real CMSIS
macro names and bit positions**, real IRQn values (`DMA1_Stream5_IRQn = 16`,
`USART2_IRQn = 38`) and no-op NVIC/`__DMB` stubs; `test/host_test.c` includes
`../answer.c`, simulates DMA writes (writing `rx_buf` and decrementing fake
`NDTR` with a 256→wrap reload) and raises HT/TC/TE and IDLE/ORE interrupts.
One fake limitation is noted in the test: writing the fake `HIFCR` does **not**
clear `HISR` (real hardware clears on write-1), so each simulation helper resets
`HISR` itself after calling the handler.

Test cases:

| | Scenario |
|---|---|
| a | 10 bytes + IDLE → read back |
| b | wraparound across the 256 boundary (200 + 100 bytes) |
| c | partial reads with small `max` |
| d | consumer >256 bytes behind → overrun detected, ring resynced |
| e | **TC-only** interrupt (no HT) still publishes; two laps of 128 bytes |
| f | after init: CR has `HTIE\|TCIE\|TEIE`, `CIRC`, `MINC`, `EN`, `CHSEL==4`; CR3 has `DMAR`, CR1 has `UE\|RE\|IDLEIE` |
| g | a TE-only ISR call increments `uart_rx_dma_errors()`, an ORE increments `uart_rx_line_errors()`, and neither touches `uart_rx_overruns()` |

Build & run (`gcc -std=c11 -Wall -Wextra -I test test/host_test.c -o test/host_test`,
via WSL Ubuntu gcc 15.2.0 — no native Windows gcc on this machine):

```
--- UART RX driver host tests ---
PASS: a: available == 10
PASS: a: 10 bytes read back
PASS: a: empty after read
PASS: b: first 200 read
PASS: b: first 200 contents
PASS: b: 100 available after wrap
PASS: b: second batch length
PASS: b: wrapped contents
PASS: c: first partial read = 20
PASS: c: first partial contents
PASS: c: 30 left
PASS: c: second read = 30
PASS: c: second read contents
PASS: c: empty read returns 0
PASS: d: available clamped
PASS: d: overrun drops all data
PASS: d: overrun count incremented
PASS: d: ring resynced to empty
PASS: d: data after overrun OK
PASS: e: TC-only publishes 128 bytes
PASS: e: TC-only data read back
PASS: e: second TC-only batch published
PASS: e: second batch contents
PASS: e: empty after both reads
PASS: e: no overrun on TC-only path
PASS: f: CR has HTIE|TCIE|TEIE
PASS: f: CR has CIRC
PASS: f: CR has MINC
PASS: f: CHSEL == 4 (USART2_RX)
PASS: f: CR has EN
PASS: f: init clears all stream 5 HISR flags
PASS: f: USART CR3 has DMAR
PASS: f: USART CR1 has UE|RE|IDLEIE
PASS: g: dma error counter starts at 0
PASS: g: line error counter starts at 0
PASS: g: pre-error data read
PASS: g: TE sets dma_errors to 1
PASS: g: TE does not set overruns
PASS: g: second TE counted
PASS: g: still no overrun
PASS: g: ORE sets line_errors to 1
PASS: g: ORE does not set overruns
PASS: g: ORE does not set dma_errors
--- ALL TESTS PASSED (0 failures) ---
```

All 43 checks pass with **zero warnings** under `-Wall -Wextra`.

Additionally, `answer.c` was cross-compiled with the available
`arm-none-eabi-gcc` (GNU Tools for STM32 14.3.1, `-mcpu=cortex-m4 -mthumb
-std=c11 -Wall -Wextra`):

```
arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=c11 -Wall -Wextra -I test \
    -c answer.c -o /tmp/answer_check.o
$ (no output, exit status 0)
```