# STM32F4 UART DMA RX driver — design notes

## Setup

- **USART1_RX → DMA1 Stream5, Channel 4** (the fixed mapping for USART1 RX on STM32F4).
- DMA configured **circular**, byte-wide, memory-increment, peripheral fixed, priority high.
- Buffer: 256 bytes (power of two, so modulo is a bitmask).
- Enabled interrupts: DMA half-transfer (HT) + transfer-complete (TC), and UART **IDLE line**.
  - HT/TC fire at 128-byte and 256-byte boundaries (including every wrap).
  - IDLE fires when the line goes idle after < N bytes, so the last short
    chunk (never aligned to 128) is not lost waiting for a DMA interrupt.

## Computing the DMA write position

The key idea: **the write index is never stored in software.** The DMA
hardware maintains the remaining-count register `DMA1_Stream5->NDTR`,
which counts bytes still to write before the buffer wraps. Because the
buffer is circular and size 256:

```
write_pos = (256 − NDTR) & 255
```

After `N` total bytes received, `NDTR = 256 − (N mod 256)`, so this formula
gives the current write index directly, at any instant, whether the DMA is
mid-burst or idle.

## Why this is lock-free

- The "producer" is the DMA controller: it advances NDTR autonomously; no
  software variable is shared.
- The "consumer" (main loop) keeps a private read index `rd_pos`, which the
  ISRs never touch.
- `uart_rx_available() = (write_pos − rd_pos) & 255` (0..255).
- Reading NDTR is a single 32-bit load — atomic on Cortex-M4 — so the consumer
  always sees a consistent snapshot even if the DMA is actively writing.
- The ISRs only clear status flags (HT/TC in `DMA1->IFCR`, IDLE in
  `USART1->ICR`); they do no bookkeeping, so there is nothing to race with.

This is a classic lock-free SPSC pattern with the producer index held in
hardware instead of updated by an ISR.

## Wraparound handling

Both indices live in `[0, 256)`. Available bytes:

```
avail = (write_pos − rd_pos) & 255
```

 Unsigned modulo arithmetic makes the subtraction wrap correctly whether
`write_pos` is ahead of or behind `rd_pos`. Note `avail` maxes at 255, so the
buffer can never truly be "full" ambiguously (256 bytes outstanding would look
like 0) — with a 256-byte buffer and byte-granular consumption this is fine;
if you wanted to use all 256 slots unambiguously you'd add one spare byte.

`uart_rx_read()` copies in up to two segments:

1. From `rx_buf[rd_pos]` to the end of the buffer (`256 − rd_pos` bytes), then
2. From `rx_buf[0]` for the remainder.

The read index is then advanced modulo 256.

## Caveats / notes

- The consumer must drain before the DMA laps it (more than 256 unread bytes
  would silently overwrite unread data); the DMA runs circular, so it never
  stalls the UART, but the overrun data is lost.
- `ORE` (overrun) errors: on STM32F4 with DMA, RXNE is fed by DMA so ORE is
  rare, but you may clear it in the UART ISR for robustness.
- Pinning: driver as written assumes USART1 on GPIOA PA9/PA10 (AF7); adjust
  `uart_rx_init` arguments or remap for other ports.
- For USART6_RX it's DMA2 Stream0 Channel 5, etc. — same pattern applies.