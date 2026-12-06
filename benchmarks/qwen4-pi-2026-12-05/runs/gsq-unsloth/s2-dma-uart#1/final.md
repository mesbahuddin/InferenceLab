Done. I've delivered both files in the working folder:

**`answer.c`** — a complete register-level driver for STM32F4 (USART1 + DMA2 Stream2/Channel4):
- 256-byte buffer, DMA in **circular mode** with 128 half-word transfers (STM32 DMA has no byte-sized transfers, hence half-word sizing)
- DMA HT/TC/TE interrupts and USART **IDLE-line interrupt** enabled; circular mode means nothing needs re-arming in the ISRs
- Lock-free SPSC API: `uart_rx_available()` / `uart_rx_read()` — the DMA hardware owns the write index (derived from CNDTR), the main loop owns a monotonic `uint32_t` tail; disjoint ownership means no locks and interrupt-safe reads
- Extras: an optional new-data callback and `uart_rx_overflowed()` diagnostic

**`answer.md`** — the explanation, covering the two points the task asks about:

1. **DMA write position**: never tracked in software — read the DMA's own position counter directly: `write_index = (128 − CNDTR) × 2`. CNDTR is hardware-maintained and counts down/reloads, so it's an authoritative, race-free view of where the DMA currently is. The HT/TC and IDLE ISRs serve for *new-data detection* (counters/callback), while exact positions come from CNDTR.

2. **Wraparound**: buffer size is a power of two, so modular arithmetic is a `& 0xFF` mask instead of a modulo. Available bytes = `(head − tail) & 0xFF` handles unsigned wrap correctly (e.g. head=3, tail=250 → 9 bytes), and copies index with `(tail + i) & 0xFF` so reads spanning the buffer end wrap seamlessly. I also documented the classic SPSC caveat (max 255 outstanding bytes since full ≡ empty with a single-index scheme) and how to fix it if needed.