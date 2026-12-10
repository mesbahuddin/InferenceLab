# STM32F4 UART RX driver: circular DMA with IDLE, HT and TC interrupts

The code is in `answer.c`. It uses registers directly through the CMSIS device header, with no HAL and no LL. The default pins and streams are USART2_RX on PA3 (AF7), and DMA1 Stream 5 Channel 4 in circular mode, filling `uint8_t rx_buf[256]`.

## Overall design

| Variable | Written by | Read by | Meaning |
|---|---|---|---|
| `rx_buf[256]` | DMA hardware | consumer | the ring storage |
| `rx_head` (volatile `uint32_t`) | ISRs only | consumer | total bytes the DMA has written, counted without wrapping, as of the last interrupt |
| `rx_tail` (`uint32_t`) | consumer only | consumer | total bytes consumed, counted without wrapping |

`rx_head` and `rx_tail` both keep counting past 256 and only wrap at 2³². They are never reduced modulo 256. This gives three useful properties:

* `head - tail` in unsigned arithmetic is always the exact number of unread bytes, even after the 32-bit counters wrap.
* An empty buffer (`head == tail`) and a full one (`head - tail == 256`) look different, so no slot has to be left unused.
* An overrun shows up directly: `head - tail > 256` means the DMA has lapped the reader.

The only variable both sides share is `rx_head`. It has one writer (ISR context), and it is an aligned 32-bit word, so each access is a single `LDR`/`STR`, which is atomic on Cortex-M4. `rx_tail` is private to the consumer, because the DMA cannot be told to stop when the buffer is full, so it has no use for the tail. The consumer therefore never disables interrupts, takes no lock and never spins. That makes it a lock-free SPSC queue.

## How the DMA write position is computed

`NDTR` (the number of data items still to transfer) starts at 256 and counts down by one for each byte. In circular mode, when it reaches 0 the hardware reloads it to 256 and wraps the memory pointer back to `rx_buf[0]`. So the index of the next slot the DMA will write is:

```c
pos = (256 - NDTR) & 255;
```

The `& 255` maps NDTR = 256 (just reloaded) to index 0, and also covers NDTR = 0 if it is ever read during the reload.

`pos` alone is ambiguous: it does not show how many times the DMA has wrapped. Each interrupt therefore turns it into a running total:

```c
delta   = (pos - rx_head) & 255;   // bytes written since the last update, 0..255
rx_head = rx_head + delta;
```

This relies on the invariant `rx_head & 255 == DMA index at the last update`. Both start at 0, and each update keeps them in step, so no separate "last position" variable is needed.

Some details:

* **All three interrupts call the same function, `rx_update_from_isr()`, and the function ignores which one fired.** HT fires at index 128, TC at 256 (index 0), and IDLE fires after any burst ends, at any index. The new position is always read from `NDTR`, never assumed from the flag. A late HT that is handled after the DMA has already reached index 140 still adds the correct `delta`. If HT and TC are both pending, one pass handles both.
* **Why HT and TC are needed even though IDLE exists.** The modular `delta` is only correct if fewer than 256 bytes arrive between two updates. A continuous stream never goes idle, so IDLE alone could miss a full lap. HT and TC guarantee an update at least every 128 bytes. That leaves 128 byte-times of margin for interrupt latency, which is about 11 ms at 115200 baud.
* **Why IDLE is needed.** HT and TC only fire at the 128 and 256 boundaries. A short message, say 10 bytes, would stay hidden until 118 more bytes arrived. IDLE publishes it one character-time after the line goes quiet.
* **The DMA flags are cleared before NDTR is read.** If another HT or TC happens after the read, its flag is set again and the IRQ fires again, so no event is lost.
* **The update is atomic.** Both IRQs use the same NVIC priority, so they cannot preempt each other. The read-modify-write of `rx_head` is also wrapped in a PRIMASK save/restore lasting a few cycles. This is ISR-side only; the consumer never masks interrupts.
* **IDLE and error flags are cleared with the documented sequence: read SR, then read DR.** If RXNE is still set, the DMA has not fetched the byte yet. In that case the ISR skips its own DR read and lets the DMA's read complete the sequence, so the ISR does not take a data byte away from the DMA.

## How wraparound is handled

There are two separate wraparounds.

**1. The counters wrapping at 2³².** No special handling is needed. Every comparison is written as an unsigned difference, such as `head - tail` or `live - tail`, and unsigned subtraction gives the right answer across the wrap.

**2. The ring index wrapping at 256.** The buffer index is always `counter & 255`. A read of `n` bytes starting at `idx = tail & 255` is split into at most two `memcpy` calls:

```c
first = min(n, 256 - idx);              // up to the end of the buffer
memcpy(dst,         &rx_buf[idx], first);
memcpy(dst + first, &rx_buf[0],   n - first);   // wrapped part, if any
```

## Making `uart_rx_read()` safe while interrupts fire

`uart_rx_read()` is called from the main loop and works like this:

1. `consumer_sync()` reads `rx_head` once. If `head - tail > 255` (`RX_CAPACITY`), data has already been overwritten. It counts an overrun and sets `tail = head`.
2. It copies `n = min(head - tail, max)` bytes, in at most two pieces. Interrupts can fire and advance `rx_head` at any point; the consumer is working from its own snapshot, so this does no harm.
3. **It checks the copy afterwards (like a seqlock).** The DMA keeps writing while the copy runs and cannot be paused, so the copied bytes might have been overwritten mid-copy. After a `__DMB()`, it works out the live DMA count:

   ```c
   h    = rx_head;                      // read FIRST
   pos  = (256 - NDTR) & 255;           // read SECOND
   live = h + ((pos - h) & 255);
   ```

   The order of these reads matters. If an ISR runs between them, `h` is only stale, and the modular step to the newer `pos` is still correct. Reading NDTR first could produce an `h` that is ahead of the NDTR snapshot, and the result would be off by 256. Both values are `volatile`, so the compiler keeps the order.

   The byte at absolute position `k` is destroyed once the DMA has written byte `k + 256`. The oldest byte copied is `tail`, so in principle the copy is valid while `live - tail ≤ 256`. A 1-byte guard (`RX_GUARD`) covers a byte that may already be in SRAM before its NDTR decrement becomes visible. The actual test is therefore `live - tail ≤ 255` (`RX_CAPACITY`). In effect the ring holds at most 255 unread bytes, which is the same as a classic ring buffer.
4. If the check passes, it commits with `rx_tail = tail + n`. If not, it counts an overrun, resyncs to `rx_head` and returns 0, so corrupted data is never handed out. The count is available from `uart_rx_overruns()`.

`uart_rx_available()` runs the same `consumer_sync()` and returns `head - tail`, a value from 0 to 255. Both API functions belong to a single consumer context; neither may be called from an ISR.

## Error handling

* **USART ORE/NE/FE** are enabled through `CR3.EIE`, which in DMA mode raises an interrupt for these errors. They are counted and cleared. A byte lost to ORE has already been dropped by the hardware.
* **DMA transfer error.** The hardware disables the stream. The ISR restarts it at index 0, then moves `rx_head` up to the next multiple of 256 and adds 256 more. This keeps `rx_head & 255 == 0` matching the restarted DMA, and makes `head - tail > 256`, so the consumer sees an overrun and resyncs cleanly.

## Integration notes

* `rx_buf` must be in DMA-accessible SRAM, not CCM RAM on F405/407/429. The Cortex-M4 has no D-cache, so no cache maintenance is needed. On an F7/H7 you would need to invalidate the cache or use a non-cacheable region.
* Pass the real APB1 clock to `uart_rx_init(pclk1_hz, baud)`. `BRR` assumes oversampling by 16.
* To use another USART or stream, change the `RX_*` macros. Use the stream and channel from the reference manual's DMA request table, and the matching `LISR`/`HISR` flag bits for streams 0–3 or 4–7.
* The main loop can `__WFI()` when `uart_rx_read()` returns 0. The IDLE, HT and TC interrupts wake it.
