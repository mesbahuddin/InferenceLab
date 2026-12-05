<thinking>
We need to write a UART RX driver for STM32F4 using DMA circular mode, IDLE interrupt, half/complete transfers, SPSC lock-free ring buffer API. Explain position computation and wraparound. Let me write clean code.

Design: DMA circular into 256-byte buffer. Producer (DMA/ISR) writes, consumer reads. Classic approach: track consumer read index; DMA write index derived from DMA counter (NDTR) — actually we can read DMA_CNDTR to know current write position directly: remaining = NDTR, write_pos = BUFLEN - NDTR. That's the safest SPSC approach: producer index derived from hardware counter, consumer index tracked locally. But NDTR reads have caveats (reading while DMA active may need care; on F4 reading CNDTR gives current value, valid). Many drivers just do this.

Alternatively track indices updated in ISRs — but then race if ISR updates both. Using NDTR is cleaner. However IDLE handling: we need to know how much data is in buffer since last read. Standard approach: consumer keeps `rd_idx`. ISR computes amount of new data: if DMA counting forward from write_ptr... Simplest robust: available = (BUFLEN - NDTR) - rd_idx (mod BUFLEN). But IDLE means partial frame — with circular DMA, if we only read on IDLE/half/full events, data can be overwritten if consumer slow. Since buffer 256 and events, fine.

Let me write the driver with:
- `volatile uint16_t rd_idx` (consumer-owned).
- Producer position `wr = BUFLEN - __HAL/LL DMA CNDTR`.
- `uart_rx_available()` returns `(uint16_t)(wr - rd_idx) & 0xFF`... 256 buffer needs 8-bit mask; use size_t arithmetic with uint16_t indices and mask.

For frame detection, the ISR callbacks push events but for simplicity the read API is stream-based; IDLE just triggers an app hook / sets flag. I'll include a hook `uart_rx_idle_cb` and flags `uart_rx_frame_ready()` maybe. Keep it minimal but complete: IDLE ISR clears nothing, calls callback; half/full can call callback too. Provide `uart_rx_read` that copies out contiguous data with wraparound, updating rd_idx.

Memory ordering: single core Cortex-M4, no caches issues normally (DMA writes to SRAM, no D-cache on M4). Use volatile indices; for SPSC, consumer only reads rd_idx written by itself, producer index from hardware counter so no shared volatile needed except DMA enable. Mention that NDTR read must be done carefully: read CNDTR twice or ensure DMA active; on F4, DMA_CNDTR reads return actual remaining. Actually there's a subtlety: reading NDTR while a transfer is ongoing gives the current value but there can be an off-by-one due to FIFO/buffering; mention that. Also note DMA FIFO disabled (FIFOMODE = 0) to keep byte-exact counts; if FIFO enabled the counts are in FIFO blocks. Mention.

Also mention atomicity: 16-bit reads/writes atomic on Cortex-M4; rd_idx is only modified by consumer so no lock needed. If we kept wr in ISR, we'd need volatile and the classic SPSC rule (producer writes wr after data written; consumer reads wr).

Write code:

```c
#include "stm32f4xx.h"

#define RXBUF 256u
#define RXMASK (RXBUF - 1u)

static uint8_t rxbuf[RXBUF] __attribute__((aligned(4)));
static volatile uint16_t rd_idx;  /* consumer-owned head/tail */
static volatile uint32_t idle_flag;
static void (*idle_cb)(void);
```

Init: enable clocks GPIO/USART/DMA, configure USART with DMAR, DMA1 stream in circular, peripheral->memory, byte/halfword. Enable DMA ISR TC/HT, enable USART IRQ (IDLE via CR1 or SR). On F4, IDLE interrupt: set CR1 bit 4 (IDLEIE) using USART_CR1_IDLEIE; ISR reads SR: check USART_SR_IDLE, then read DR to clear.

DMA ISR: check TCIF/HTIF on DMAx_LIFR (LIFCR to clear).

Compute wr: `#define dma_wr_pos() (RXBUF - (uint16_t)(DMA1_Stream5->NDTR))`.

uart_rx_available: 
```c
size_t uart_rx_available(void){
  uint16_t wr = dma_wr_pos();
  return (uint16_t)(wr - rd_idx); /* unsigned wrap arithmetic */
}
```
Careful with truncation: (uint16_t)(wr - rd_idx) yields modulo 256, correct as long as available < 256. Fine.

read:
```c
size_t uart_rx_read(uint8_t *dst, size_t max){
  size_t avail = uart_rx_available();
  if (max > avail) max = avail;
  uint16_t rd = rd_idx;
  size_t first = RXBUF - rd; if (first > max) first = max;
  memcpy(dst, &rxbuf[rd], first);
  memcpy(dst+first, &rxbuf[0], max-first);
  rd_idx = (uint16_t)((rd + max) & RXMASK);
  return max;
}
```
Memory barrier not needed for single core; mention DMA has written data before NDTR reaches value? Actually DMA writes memory then decrements counter — reading NDTR after data written; potential visibility issue minor. Mention DSB/ISB optional for M7/caches.

Wraparound explanation section: indices 0..255, use modular arithmetic, unsigned subtraction gives distance, DMA wraps automatically in circular mode so no re-init needed; contiguous read segment length = BUFLEN - rd.

Also mention race: consumer reads wr via hardware counter; if consumer is slow and DMA laps it, data loss — detect via available jumping (if we instead tracked wr in software, could detect overflow). Alternatively software-tracked wr variant to detect overrun. I'll add optional software wr with overrun counter? Keep brief but mention alternative and note NDTR approach prevents tearing on wr.

Also need to clear IDLE properly: IDLE ISR: if (SR & IDLE) { (void)DR; ... } — but reading DR would steal a byte from DMA! Actually reading DR when DMA is requesting RX would give the byte to CPU instead of DMA — that's a problem. Standard practice: to clear IDLE flag, read SR then DR. Hmm. In STM32, IDLE is cleared by software read of SR followed by read of DR. If DMA enabled, reading DR may take the byte destined for DMA — data loss of one byte. Common workaround: just ignore the stale IDLE flag by using a flag that ISR sets and only act if new data. Actually typical approach in HAL: HAL handles IDLE by setting an error/abort... Many drivers read DR to clear and accept it. Better: clear IDLE by reading SR then DR is required; alternative: on F4, IDLE flag clear sequence requires SR read + DR read. Some set the flag handling in TC/HT only. I'll note this: to avoid stealing a DMA byte, don't read DR; instead use a timestamp/sequence approach — set a flag `idle_seen` in ISR and clear flag by... Hmm can't clear without DR read.

Alternative: check `if (SR & IDLE)` then read DR into a dummy variable — yes it steals one byte but the byte would otherwise... Actually if DMA is enabled, DMA requests are generated by the RXNE→FIFO; reading DR clears RXNE. The pending byte gets consumed by CPU. That's a genuine one-byte loss risk. Common documented approach in ST community: read SR then DR to clear IDLE, accepting that a byte may be lost, or disable DMA briefly. Another approach: since IDLE just signals end-of-frame, and we can compute the frame boundary from position before/after, we can avoid reading DR by instead tracking `last_idle_pos` and detecting new data via NDTR changes. But IDLE flag remains set → ISR re-enters infinitely. Must clear.

I'll implement: ISR reads SR once; if IDLE set, read SR again then DR to clear sequence — and document the tradeoff, offering an alternative where you only clear IDLE when the DMA FIFO/DR is empty... Simpler honest solution: clear IDLE via the SR-read+DR-read sequence into a dummy; note that in practice the RXNE byte has typically already been moved by DMA when IDLE fires... hmm not guaranteed.

I think best: present the standard technique and explicitly discuss the caveat, plus alternative: don't enable IDLEIE continuously; or use `USART_RQR`? There's no IDLE clear via RQR. Another trick: clear IDLE by writing 0 then... no.

I'll be upfront: two options, dummy DR read (simple, tiny risk), or poll IDLE in the main loop (read SR, then read DR in main-loop context where you also drain data). Provide dummy read version with comment. Good — honest engineering explanation.

Also handle DMAR must be set; enable DMA before USART UE/RE.

Let me also add overrun detection: compare wr vs rd; if consumer hasn't drained within 256 bytes, bytes lost. With NDTR-only we can't distinguish lap; mention software wr alternative for detection.

Write final answer with code blocks and explanation sections. Keep moderately concise but complete.

Include init code with LL-like direct register access for USART1 (PA9/PA10, AF7), DMA1 Stream2 Channel4 (USART1_RX). Good.

Also ISR vector names: DMA1_Stream2_IRQHandler, USART1_IRQHandler.

Write code.

For frame event API maybe: `uint32_t uart_rx_idle_events(void)`. Provide hook.

Let me write.

```c
/* uart_rx.c -- STM32F4 USARTx circular-DMA RX, SPSC */
#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include "stm32f4xx.h"

#define RXBUF_SZ 256u
#define RXBUF_MS (RXBUF_SZ - 1u)

static uint8_t rxbuf[RXBUF_SZ] __attribute__((aligned(4)));
static volatile uint16_t rd_idx;      /* consumer only */
static volatile uint32_t idle_cnt;    /* producer only */
static void (*idle_hook)(void);
```

dma_pos():
```c
static inline uint16_t dma_pos(void)
{
    return (uint16_t)(RXBUF_SZ - (uint16_t)(DMA1_Stream2->NDTR & 0xFFFFu));
}
```

available/read as above.

Init function with register config. Also FIFO off. Also note DMA double-buffer not needed.

Include notes on memory barriers and `__DSB()` optional.

Explain:
1. Two indices: hardware write position from NDTR (producer), software read position (consumer). No shared mutable producer variable → no torn writes; NDTR is 16-bit and reads atomically.
2. Circular mode: DMA wraps to 0 automatically at 256, so wr computed from NDTR is monotonic modulo 256.
3. available = (uint16_t)(wr - rd) — unsigned 16-bit subtraction gives count mod 65536; since both in [0,256), result correct as long as ≤255... careful: if wr==rd, 0; if wr=5, rd=250 → (uint16_t)(5-250)= (uint16_t)(-245) = 65291 → truncated to uint16 then we cast to size_t gives 65291, wrong! Need mask: `(wr - rd) & RXBUF_MS` → but that mod 256: 65291 & 255 = 43. 5-250 = -245 mod 256 = 11. Hmm let me recompute: -245 + 256 = 11. And 65291 mod 256: 65291 = 256*255 = 65280, remainder 11. Yes 11. Good. So mask with 0xFF needed. Use `size_t avail = (size_t)((wr - rd) & RXBUF_MS);`. That works because both indices < 256 and distance < 256. Good catch — I must write it that way, and explain: unsigned wrap arithmetic in uint16_t then mask to 8 bits (buffer is power of two). Alternatively use uint16_t subtraction result & 0xFF. Yes.

Actually simpler: keep both as uint16_t, do `uint16_t d = (uint16_t)(wr - rd);` then `avail = d & 0xFF`? Hmm (uint16_t)(-245) = 65291, &0xFF = 11. Correct. Or compute in uint16_t: since wr-rd computed in int then cast to uint16 gives mod 65536, masking 8 bits gives mod 256 = correct distance. Good. Explain: valid because the buffer is a power of two and at most 255 bytes are held.

Also note: available could report up to 255; full-buffer ambiguity (if exactly 256 in flight, one lap → reads 0). Mention.

Also the read must not exceed available; and it's safe because producer only moves forward.

Also mention IDLE ISR role: not required for correctness of the API, gives frame boundary events for parsers; half/full ISR needed if you want event-driven draining / to detect overrun.

Write final.
</thinking>

# STM32F4 UART RX: circular DMA + IDLE, SPSC API

## Key design decision: don't store the producer index in RAM

The classic SPSC ring buffer keeps a `wr_idx` written by the producer and `rd_idx` written by the consumer, and relies on the rule "each side only writes its own index". With DMA that's awkward, because the *real* producer is the DMA controller, not an ISR you control — the ISR can only run at half/complete boundaries, and the DMA keeps writing after the ISR returns.

Instead, derive the write position directly from the hardware:

```
write_pos = RXBUF_SZ - DMA1_Stream2->NDTR
```

`NDTR` (remaining bytes) is decremented by the DMA as it writes each byte, and in circular mode it reloads automatically. So the hardware counter *is* the producer index, it's readable atomically (16-bit aligned load on Cortex-M4), and there is no shared mutable variable to tear. The consumer keeps only `rd_idx`, which it owns exclusively. That makes the structure lock-free by construction: no critical sections, no atomics library, no risk of the ISR corrupting consumer state.

---

## Driver

```c
/* uart_rx.c -- STM32F4 USART1 RX via DMA1 Stream2 Ch4, circular, SPSC API.
 * No HAL, no CMSIS-LL dependency beyond register definitions.
 */
#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include "stm32f4xx.h"

#define RXBUF_SZ   256u                 /* must be a power of two */
#define RXBUF_MS   (RXBUF_SZ - 1u)

/* DMA1 Stream2, Channel4 = USART1_RX */
#define RX_DMA          DMA1_Stream2
#define RX_DMA_IRQ      DMA1_Stream2_IRQn
#define RX_DMA_HANDLER  DMA1_Stream2_IRQHandler
#define RX_DMA_CH       DMA_CHANNEL_4
#define RX_IRQn         USART1_IRQn
#define RX_HANDLER      USART1_IRQHandler
#define RX_UART         USART1
#define RX_UART_CLK_EN() __HAL_RCC_USART1_CLK_ENABLE()   /* or CMSIS/LL macro */

/* 4-byte alignment: keeps the DMA happy and avoids bit-band/byte writes. */
static uint8_t rxbuf[RXBUF_SZ] __attribute__((aligned(4)));

/* Consumer-owned. Only uart_rx_read() ever writes it. 16-bit stores are
 * single-instruction and therefore atomic on Cortex-M4. */
static volatile uint16_t rd_idx;

/* Producer-owned (ISR context only). */
static volatile uint32_t idle_events;      /* count of IDLE-line assertions */
static void (*idle_hook)(void);            /* optional, called from ISR */

/* ---- producer position, straight from hardware ---------------------- */
static inline uint16_t dma_pos(void)
{
    /* NDTR counts DOWN remaining bytes; write position counts UP. */
    return (uint16_t)(RXBUF_SZ - (uint16_t)(RX_DMA->NDTR & 0xFFFFu));
}

void uart_rx_set_idle_hook(void (*cb)(void)) { idle_hook = cb; }
uint32_t uart_rx_idle_events(void)          { return idle_events; }

/* ---- consumer API --------------------------------------------------- */

size_t uart_rx_available(void)
{
    uint16_t wr = dma_pos();
    uint16_t rd = rd_idx;
    /* Modular distance. Both indices are in [0,256), so masking to the
     * low 8 bits yields the true byte count (0..255). */
    return (size_t)((wr - rd) & RXBUF_MS);
}

size_t uart_rx_read(uint8_t *dst, size_t max)
{
    size_t avail = uart_rx_available();
    if (max > avail) max = avail;
    if (max == 0) return 0;

    uint16_t rd = rd_idx;

    /* Two memcpy calls: one for the tail [rd .. 256), one for the head
     * [0 .. remainder). The DMA can only ever move wr forward, so the
     * bytes we are copying are stable. */
    size_t first = (size_t)(RXBUF_SZ - rd);
    if (first > max) first = max;

    memcpy(dst,         &rxbuf[rd],    first);
    memcpy(dst + first, &rxbuf[0],     max - first);

    rd_idx = (uint16_t)((rd + (uint16_t)max) & RXBUF_MS);
    return max;
}

/* ---- init ----------------------------------------------------------- */

void uart_rx_init(uint32_t baud, void (*idle_cb)(void))
{
    idle_hook = idle_cb;
    rd_idx = 0;
    idle_events = 0;

    /* GPIO: PA9 = TX (AF7), PA10 = RX (AF7) -- shown for completeness */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    GPIOA->MODER |= (3u << (9 * 2)) | (3u << (10 * 2));   /* AF mode */
    GPIOA->OSPDYR |= 0;                                   /* speed: low is fine */
    GPIOA->PUPDR  |= (1u << (10 * 2));                   /* RX pull-up */
    GPIOA->AFR[1]  = (GPIOA->AFR[1] & ~(0xFFu << (2 * 4))) | (7u << (2 * 4)); /* PA10 AF7 */
    GPIOA->AFR[1]  = (GPIOA->AFR[1] & ~(0xFFu << (3 * 4))) | (7u << (3 * 4)); /* PA11 AF7 (TX) */

    /* DMA stream: peripheral -> memory, circular, byte transfers */
    RCC->AHB1ENR |= RCC_AHB1ENR_DMA1EN;
    RX_DMA->HR = 0;                        /* disable before config */
    RX_DMA->NDTR   = RXBUF_SZ;
    RX_DMA->PAR    = (uint32_t)&RX_UART->DR;
    RX_DMA->M0AR   = (uint32_t)rxbuf;
    RX_DMA->CR     = RX_DMA_CH             /* channel 4 */
                   | DMA_SxCR_MINC         /* memory increment */
                   | DMA_SxCR_CIRC         /* circular: wrap forever */
                   | DMA_SxCR_PINC         /* peripheral "increment" (no-op for FIFO) */
                   | DMA_SxCR_DIR_P2M
                   | DMA_SxCR_MBURST_NONE
                   | DMA_SxCR_PBURST_SINGLE
                   | DMA_SxCR_PINC_MODE_NORMAL
                   | (0u << DMA_SxCR_FIFOMODE_Pos);   /* FIFO OFF => NDTR is byte-exact */

    NVIC_SetPriority(RX_DMA_IRQ, 5);
    NVIC_SetPriority(RX_IRQn,     4);
    NVIC_EnableIRQ(RX_DMA_IRQ);
    NVIC_EnableIRQ(RX_IRQn);

    /* USART: RX enable + DMA request on RXNE + IDLE interrupt */
    RX_UART->BRR = (uint32_t)(RCC->APB2RCC_OR_CLOCK / baud); /* placeholder; see note */
    RX_UART->CR1 |= USART_CR1_RE | USART_CR1_TE | USART_CR1_IDLEIE;
    RX_UART->CR3 |= USART_CR3_DMAR;
    RX_UART->CR1 |= USART_CR1_UE;

    RX_DMA->CR |= DMA_SxCR_EN;             /* enable DMA last */
}
```

Note on `BRR`: use the correct clock source for your part (`RCC->APB2RCC` above is a placeholder; on an F4 it's `RCC->APB2CR` / the `APB2` bus clock from `RCC->CFGR`). Compute baud from PCLK2 for USART1/USART6 and PCLK1 for the rest.

---

## Interrupt handlers

```c
void RX_HANDLER(void)
{
    uint32_t sr = RX_UART->SR;

    if (sr & USART_SR_IDLE) {
        /* IDLE is cleared by the "read SR, then read DR" sequence.
         * See the caveat below -- read DR into a sink, not into your ring. */
        volatile uint8_t sink;
        sink = (uint8_t)RX_UART->DR;
        (void)sink;

        idle_events++;
        if (idle_hook) idle_hook();
    }
    /* ORE / FE / NE: leave recovery to the application; DMA keeps running
     * because we never abort the stream on framing noise. */
}

void RX_DMA_HANDLER(void)
{
    uint32_t lsr = DMA1->LIFR;

    if (lsr & DMA_LISR_TCIF2) {              /* whole 256-byte buffer filled */
        DMA1->LIFCR = DMA_LIFCR_CTCIF2;
        /* Producer just completed a lap. The application's drain loop will
         * pick up whatever is left; nothing to do here in the SPSC scheme. */
    }
    if (lsr & DMA_LISR_HTIF2) {              /* halfway point */
        DMA1->LIFCR = DMA_LIFCR_CHTIF2;
    }
    /* TEIF2 / DMEIF2 / FEIF2: clear and count if you want overrun telemetry */
}
```

### The IDLE-clear caveat (worth knowing)

On STM32F1/F4/L4 the IDLE flag can only be cleared by `read SR` followed by `read DR`. If DMA is enabled and a byte is sitting in `DR` waiting to be moved, the CPU's read steals it and the DMA never sees that byte. In practice the window is tiny (IDLE is asserted only after a full idle period, at which point RXNE has normally already been serviced by DMA), but it is a real one-byte-loss race. Options, in order of preference:

1. **Don't use IDLE for data flow at all** — use it only as a frame-boundary hint, and rely on the `available()` polling loop for correctness. Then a lost byte is bounded and you can even avoid the hazard by clearing IDLE from the main loop rather than the ISR.
2. **Clear IDLE in the main loop** where you also drain the ring, and accept that the ISR-visible flag may lag.
3. **Read DR in the ISR** (as above) — simplest, one theoretical byte at a time.

If you want byte-exact framing on a protocol that cannot tolerate that, don't use IDLE; use a timer-based or length-delimited framing scheme on top of the DMA stream.

---

## How the position and wraparound are computed

**Write position.** `NDTR` starts at 256 and decrements. After *n* bytes since the last reload, `NDTR = 256 - n`, so `dma_pos() = 256 - NDTR = n mod 256`. In circular mode the DMA reloads `NDTR` and jumps `M0AR` back to `rxbuf[0]` automatically, so `dma_pos()` is a free-running index modulo 256 with no software intervention and no re-arm between laps.

**Read position.** `rd_idx` is a software counter owned solely by the consumer, advanced by `uart_rx_read()`. Because the producer never writes it, and Cortex-M4 16-bit stores are single, non-tearing instructions, the consumer's read-modify-write of `rd_idx` needs no protection.

**Available bytes.** Both indices live in `[0, 256)`. The distance is computed with unsigned wraparound arithmetic:

```c
size_t avail = (size_t)((wr - rd) & 0xFF);
```

`wr - rd` is evaluated in `int`, cast to `uint16_t` (mod 65536), then masked to 8 bits (mod 256). For `wr = 5`, `rd = 250`: `5 - 250 = -245`, `& 0xFF = 11` — the correct count across the wrap. The mask is only valid because the buffer is a power of two and at most 255 bytes are in flight at once; if you ever allow the ring to hold a full 256 bytes, `wr == rd` becomes ambiguous (empty vs. exactly one lap) and you need a separate full/empty flag or a 9-bit index pair.

**Wraparound in `uart_rx_read()`.** The requested span can straddle the end of the buffer, so it is split into at most two contiguous copies:

```
rd = 250, max = 10  ->  first = min(256-250, 10) = 6  bytes from rxbuf[250..255]
                        then                    4  bytes from rxbuf[0..3]
```

`rd_idx` then advances to `(250 + 10) & 0xFF = 4`, which is exactly the new write-adjacent read position. No `if (rd >= RXBUF_SZ)` branches, no `while` loops over byte boundaries — the mask handles the wrap in one instruction.

---

## Why this is safe from the main loop while ISRs fire

- The consumer reads only `rxbuf`, `rd_idx`, and `DMA1_Stream2->NDTR`. The ISRs write only `idle_events` and `idle_hook`. **No variable is written by both sides**, so there is nothing to lock.
- `dma_pos()` is read once into a local before use, so the value cannot change mid-computation.
- The bytes the consumer copies were written by the DMA *before* `NDTR` reached the corresponding value, so they are stable; the DMA only ever moves forward and will not rewrite bytes the consumer is reading unless it laps the consumer (overflow).
- `rd_idx` is only mutated by the consumer, so concurrent ISR entry cannot interleave with the read-modify-write.
- On an F4 there is no D-cache, so no clean/invalidate is needed. On an M7 or an H7 with caches you would add `SCB_CleanInvalidateDCache_by_Addr()` (or place `rxbuf` in a non-cached region) and a `__DSB()` before consuming `NDTR`, because the DMA's writes reach RAM independently of the core's view.

**Overflow behaviour.** If the application drains slower than the line, the DMA laps the consumer and silently overwrites unread bytes; `available()` will then under-report rather than report a huge number. If you need overrun detection, keep a software `wr_idx` in the half/complete ISRs and compare lap counts, or use a `static volatile uint32_t produced` counter incremented in the ISRs and expose `produced - consumed` alongside `available()`. The cost is one extra shared variable and the standard SPSC visibility rule (producer publishes the counter *after* the DMA has committed the bytes, consumer reads it once).

---

## Typical use

```c
uint8_t buf[64];

int main(void)
{
    uart_rx_init(115200, NULL);

    for (;;) {
        size_t n = uart_rx_read(buf, sizeof buf);
        if (n) parse(buf, n);          /* your framing layer */
        else   __WFI();                /* or do other work */
    }
}
```

The DMA and IDLE interrupts keep the buffer topped up; `parse()` never needs to know that the ring wrapped.