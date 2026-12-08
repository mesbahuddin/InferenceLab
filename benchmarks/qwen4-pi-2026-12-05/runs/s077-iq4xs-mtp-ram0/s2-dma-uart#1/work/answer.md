# STM32F4 UART RX: circular DMA + IDLE, lock-free SPSC API

`answer.c` contains the full driver. This note explains the two subtle parts
the task asks about: **computing the DMA write position** and **handling
wraparound**, plus why the API is safe from the main loop.

## 1. Setup

- `USART1_RX` (PA10, AF7) is connected to `DMA2_Stream2`, channel 4,
  configured **circular**, memory-address increment on, peripheral address
  fixed at `&USART1->DR`, 8-bit/8-bit, FIFO disabled (direct mode),
  `NDTR = 256`.
- Enabled interrupts: DMA **HT** (half transfer, at byte 128), DMA **TC**
  (transfer complete, i.e. one full wrap), and USART **IDLE** (`IDLEIE`).
- The DMA is the *only* producer: it writes `rx_buf[]` and maintains the
  write position implicitly in the stream's **CNDTR** register.

## 2. Computing the DMA write position

CNDTR is the DMA's remaining-byte counter. In circular mode it:

1. starts at 256,
2. decrements by 1 after every received byte,
3. is **automatically reloaded with 256** the instant it reaches 0 (the TC
   event), and counting continues.

Therefore the hardware's current write index is always:

```c
head = (RX_BUF_SIZE - CNDTR) & 0xFF;     /* 0..255 */
```

Key point: **the driver never stores its own write pointer.** It derives the
producer position from the register at the moment of use. This is what makes
the design lock-free — there is no shared variable to update, only a
read-only hardware register (CNDTR is 32-bit and atomically readable on
Cortex-M).

The ISRs deliberately do **no data movement**. HT/TC/IDLE only clear flags,
recover from DMA errors, and ack the IDLE sequence (SR read + DR read). They
may release a semaphore or set a "data ready" flag for event-driven apps, but
data visibility never depends on an ISR running: a polled
`uart_rx_available()` against CNDTR is always correct, even if an interrupt
were missed.

The **IDLE interrupt's job** is latency, not bookkeeping: with only DMA HT/TC
events, a frame of, say, 20 bytes would sit unnoticed for up to 128 bytes'
worth of traffic. IDLE fires ~1 frame time after the last stop bit and
guarantees short packets are promptly flagged/woken, while HT/TC guarantee
continuous high-rate streams are never more than half a buffer behind.

## 3. Wraparound handling

Both the producer and consumer are described in one **modular coordinate
space** of the 256 buffer slots:

- producer index: `head = (256 - CNDTR) & 0xFF` (hardware),
- consumer index: `rx_tail` (software, 0..255).

The number of buffered bytes is the modular distance

```c
available = (head - rx_tail) & 0xFF;    /* unsigned wrap = correct across boundary */
```

Unsigned subtraction wraps for free, so no branch on the buffer edge is needed
for counting. Copies in `uart_rx_read()` handle the edge explicitly by
wrapping `tail` one byte at a time:

```c
dst[i] = rx_buf[tail];
if (++tail == RX_BUF_SIZE) tail = 0;
```

Since `tail` is kept reduced to 0..255 at all times, indexing never needs a
mask at run time and the copy is correct whether the data spans the wrap or
not.

### Empty vs. full ambiguity

`head == tail` is ambiguous in a modular ring (0 or 256 bytes?). The classic
SPSC resolution — and what this driver uses — is to **sacrifice one slot**:
usable capacity is 255, `head == tail` means empty, and the distance can never
reach 256. A consumer that falls a full buffer behind loses bytes, which is
unavoidable with a circular DMA buffer (the DMA overwrites unconsumed data
regardless).

## 4. Why `uart_rx_read()` is safe from the main loop

- **Single producer, single consumer, disjoint ownership.** Only the DMA (and
  ISRs clearing flags) touch `rx_buf[]` and CNDTR; only the main loop touches
  `rx_tail`. There is no shared mutable software state between them.
- **Snapshot-then-copy.** `uart_rx_read()` reads CNDTR once, computes
  `avail`, and copies at most `avail` bytes. Bytes DMA'd in *after* the
  snapshot remain unconsumed and are picked up by the next call — the DMA can
  keep writing freely in between without corrupting anything.
- **32-bit atomic reads.** `CNDTR` reads are single-instruction atomic on
  Cortex-M, and `rx_tail` is a 32-bit word, so no torn accesses exist.
- **The one ordering constraint:** the consumer must drain faster than one
  full buffer can arrive (e.g. 256 bytes at 115200 baud ≈ 22 ms), which is a
  throughput requirement, not a locking requirement.

## 5. API

```c
void   uart_rx_init(uint32_t baud, uint32_t apb_clock_hz); /* once, at boot */
size_t uart_rx_available(void);                            /* bytes ready  */
size_t uart_rx_read(uint8_t *dst, size_t max);             /* drains <= max, returns count */
```

Porting to another UART: change the `RX_*` configuration block at the top of
`answer.c` (USART, GPIO pin/AF, DMA stream/channel, IRQ numbers and LIFR flag
bits). Note that streams 0/1 use the `HIFR` register, streams 2–7 use `LIFR`.