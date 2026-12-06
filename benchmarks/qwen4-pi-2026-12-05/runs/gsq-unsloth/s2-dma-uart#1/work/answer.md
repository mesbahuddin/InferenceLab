# UART DMA receive driver — design notes

## Hardware configuration

- **USART1** (any STM32F4 UART works identically): 8N1, RX enabled, `IDLEIE` set.
- **DMA2 Stream 2, Channel 4** = USART1_RX. Peripheral→memory, memory pointer
  increments, peripheral pointer fixed, **circular mode**, 128 half-word
  transfers (= 256 bytes). STM32 DMA has no byte-sized transfers, hence the
  half-word sizing; the buffer is 4-byte aligned.
- DMA interrupts: half-transfer (HT), transfer-complete (TC), transfer error.
  USART interrupt: IDLE line detected.
- Circular mode is the key: the DMA never stops, CNDTR reloads to 128 after
  every wrap, so no re-arm code is needed in the ISRs.

## How the DMA write position is computed

The consumer never tracks the write position itself — it **reads the DMA's own
position counter**. `DMA2_Stream2->CNDTR` is the number of half-words still to
be written in the current lap, counting down from 128 and reloading on wrap.
Therefore:

```c
write_index = (RXBUF_WORDS - CNDTR) * 2;   // bytes written this lap, 0..256
```

This is authoritative and race-free: CNDTR is hardware-maintained, so the CPU
always sees the true current write offset without any synchronization with the
producer (the DMA itself is the producer). The ISR-side HT/TC events are used
for *detection/notification* (they bump an event counter, invoke an optional
callback, and are how the driver learns data arrived at half-buffer and
wrap boundaries); the exact byte position comes from CNDTR. The USART IDLE
interrupt fires at the end of each received burst (useful for framing /
low-latency wakeup) and is cleared by the standard read-SR-then-read-DR
sequence.

## Wraparound handling

The buffer size is a power of two, so all modular arithmetic uses a mask:

- The consumer keeps its own read index `g_rx_tail` as a **monotonically
  increasing `uint32_t`** and indexes the buffer with `g_rx_tail & 0xFF`.
- The write index is masked the same way: `head = write_index & 0xFF`.
- Available bytes: `avail = (head - tail) & 0xFF` — unsigned wraparound
  arithmetic gives the correct distance even when the DMA wraps past byte 255
  while the consumer's tail is near the end of the buffer (e.g. head=3,
  tail=250 → `(3-250) & 0xFF = 9` bytes available).
- Copies iterate with `(tail + i) & 0xFF`, so a read spanning the buffer end
  wraps correctly.

## Why it is lock-free and interrupt-safe

Classic single-producer/single-consumer discipline with **disjoint ownership**:

- The **producer** is the DMA hardware. It writes the buffer and its position
  register; no software ever writes the head.
- The **consumer** (main loop) writes only `g_rx_tail`; the ISRs never touch it.

No variable is written by two parties, so there are no locks. `uart_rx_read()`
snapshots the head first, then copies **at most `avail` bytes**, guaranteeing
it never reads bytes the DMA hasn't committed yet. A read racing with DMA
writes is safe: bytes in `[tail, head)` were written before the CNDTR snapshot,
and the DMA can only write *beyond* head during the copy (circular buffer, DMA
is ahead). `volatile` qualifiers on the counter/register accesses prevent
compiler caching. On Cortex-M4 there is no cache coherency problem between DMA
and CPU, so no cache maintenance is required.

One classic SPSC caveat: with a single-index modular scheme a *fully full*
buffer is indistinguishable from empty, so the maximum outstanding data is
**255 bytes**, not 256. If you must distinguish full from empty, use a
monotonically increasing absolute producer count (tracked via the HT/TC events
plus CNDTR) and 64-bit indices, or sacrifice one byte of capacity.

## Overflow detection

Every DMA event (HT or TC) covers exactly 128 bytes, so
`g_rx_dma_events * 128` is a lower bound on total bytes received. If
`tail + 256 < produced_min`, the DMA lapped the consumer and bytes were lost
(`uart_rx_overflowed()`). This detects overrun within ~128 bytes of it
occurring, without any locking.

## Flow summary

1. `uart_rx_init()` configures clocks, pin (PA10 AF7), USART, DMA stream, NVIC.
2. USART RXNE → DMA → circular 256-byte buffer, forever, zero CPU involvement.
3. HT/TC DMA ISRs + IDLE ISR signal new data (counters/callback); clear flags.
4. Main loop polls `uart_rx_available()` / `uart_rx_read()` — O(1) head lookup
   from CNDTR, O(n) byte copy with mask-based wraparound.