<thinking>
The user wants a UART receive driver for STM32F4, register-level or LL, no HAL. DMA circular mode into 256-byte buffer, IDLE interrupt + DMA HT/TC interrupts, lock-free SPSC API, safe to call from main loop. Explain DMA write position computation and wraparound handling.

Let me write a clean, well-documented implementation. I'll pick a concrete configuration, e.g., USART1 with DMA2 Stream2 Channel4 (that's the standard mapping: USART1_RX = DMA2 Stream2 Channel4). Actually let me check: DMA2 Stream 2 Channel 4 = USART1_RX. Yes, on STM32F4: DMA2 Stream2 Channel4 is USART1_RX. Alternatively USART6_RX is DMA2 Stream1 Channel5. Let me use USART1_RX = DMA2 Stream2, Channel 4.

Also DMA1 Stream2 Channel4 = USART1_TX. Let's keep RX only.

Key design:
- Buffer 256 bytes, aligned, static.
- DMA circular mode, so DMA never stops. Head index maintained by DMA itself; we need to know how much data has been written. Two approaches:
  1. Maintain our own counters incremented in DMA ISR callbacks (HT/TC).
  2. Read DMA CNDTR register directly — this is actually more robust because it gives the current DMA pointer. But reading CNDTR while DMA is running: the value read is a snapshot (buffered). It's fine.

The cleanest robust approach: use the DMA CNDTR to compute the current write position: `head = BUF_SIZE - NDTR`. Combined with a monotonically increasing "total bytes written" counter accumulated at TC interrupts (since NDTR wraps at 256). Actually simpler: maintain `volatile uint32_t rx_total_written` counting cumulative bytes DMA has written, updated by adding half buffer at HT and full buffer at TC. Then head = rx_total_written (mod 256 for indexing), and tail is maintained by consumer. available = total - tail.

But there's a subtlety: interrupts might be delayed; the counter lags the actual DMA position. If the consumer reads based on a stale counter, it reads less than available — safe but may delay. If we use NDTR we get more accurate. Let's discuss both and implement the NDTR-based approach for accuracy with a cumulative counter for wrap counting. Hmm, that adds complexity. Let me think about which is best to present.

Best practice (and what I'd present): 
- `rx_prod` = cumulative number of bytes written by DMA, derived from a 32-bit counter.
- At each DMA interrupt (HT/TC), update `rx_prod` from hardware: compute head from NDTR and reconstruct the cumulative counter so that it's consistent. Actually the standard trick: on TC, `rx_prod += BUF_SIZE` (exactly one buffer wrapped). On HT, we know head is at BUF_SIZE/2, so `rx_prod` should be congruent... 

Let me do it more rigorously with a monotonic 32-bit counter:

Let `dma_pos = BUF_SIZE - DMA_CNDTR` (0..256, where 256 means just at wrap → treat as 0).
We maintain `rx_prod` as a 32-bit cumulative count. The invariant: `rx_prod & (BUF_SIZE-1)` must equal `dma_pos` modulo... Hmm, `dma_pos` can be BUF_SIZE which equals 0 mod BUF_SIZE.

Simpler: maintain the counter as `rx_prod = wrap_count * BUF_SIZE + dma_pos_estimate`. On each interrupt, recompute using NDTR:
- If we know previous `dma_pos` and now read new `dma_pos`: if new < old, a wrap occurred in between → we lost info; but since we only get HT and TC interrupts, the max elapsed between notifications is half buffer, so `new_pos` can only have advanced by ≤ 128 since last notification. Actually not exactly — if interrupts are delayed (higher priority ISRs), we could miss wraps. So the robust approach: just use TC interrupt to add BUF_SIZE each time, and treat missed events conservatively.

Hmm. I think the cleanest, most robust, and most commonly recommended approach is:

**Use the DMA's own CNDTR as the source of truth, and never miss a wrap because the DMA keeps counting in hardware.** The trick: you can compute `available` atomically if you read the counter as a monotonic 32-bit value. 

Approach: maintain `rx_head_total` (32-bit, cumulative bytes DMA has written) updated ONLY in the DMA TC interrupt (`+= 256`) and computed continuously via `dma_pos` for the within-buffer part. But we need `available` in `uart_rx_available()` which is called from main loop — it must compute head itself.

Let me define:

```c
static volatile uint32_t rx_wr_total;  /* cumulative bytes written by DMA, updated in ISRs */
static uint32_t rx_rd_total;           /* consumer-only */
```

`uart_rx_available()` = `rx_wr_total - rx_rd_total` (unsigned subtraction handles wraparound of the 32-bit counters nicely).

To keep `rx_wr_total` accurate, update it in DMA IRQ as:
```
on HT: rx_wr_total = base + BUF/2 ... 
```
Hmm, the issue: HT gives us "position is at BUF/2 (mod BUF)", TC gives "position is 0 (mod BUF)". Neither directly gives cumulative count. But we can just do `+= BUF/2` at HT and `+= BUF` at TC, which is correct if no events are missed. If an event is missed (IRQ latency > 128 bytes of traffic), we'd under-count and eventually desynchronize, and then `rx_wr_total & 255` wouldn't match the real DMA position → corruption.

To self-heal, at each DMA IRQ we can *re-derive* the counter from NDTR and the last known position:

```c
static void dma_irq_update(void) {
    uint16_t ndtr = DMAx->stream->cndtr;      /* bytes remaining */
    uint32_t pos  = BUF_SIZE - ndtr;          /* 0..256 ; 256 -> 0 */
    if (pos >= BUF_SIZE) pos = 0;
    ...
}
```
And reconstruct total as: `rx_wr_total = (rx_wr_total & ~(BUF_SIZE-1)) | pos`? That works only if pos hasn't wrapped past. If pos < last_pos, a wrap happened → add BUF_SIZE to the base. Since between two consecutive DMA IRQs at most BUF/2 bytes can flow (if no IRQ missed), the correction is at most one wrap... but if we missed IRQs, multiple wraps possible. To be safe, loop-correct: if new pos < old pos, add BUF_SIZE (single wrap assumption). If even more than that was missed, we're over the limit anyway and data has been overwritten — we should signal overrun.

Honestly, the pragmatic, widely-used, and correct-enough design:

1. Track head via DMA NDTR (hardware truth), read at the moment of use.
2. Track a cumulative counter for the wrap count, incremented at TC.
3. Consumer computes available using a retry loop (seqlock-ish) to handle non-atomic 32-bit reads on... well, on Cortex-M4 32-bit aligned loads are atomic. So no torn reads. The only concern is the ordering: consumer reads `rx_wr_total`, then reads... actually with head derived from NDTR + wrap count, there are two variables.

Hmm, let me simplify. I think I'm overcomplicating. Let me consider the design where we don't use NDTR at all, and just rely on HT/TC to advance `rx_wr_total` by 128 and 256. This is the classic approach used in many drivers. The failure mode is missed IRQs which is extremely unlikely for 115200 baud (128 bytes = ~11ms at 115200). The driver's IRQ priority should be low. And we can add a safety check: in `uart_rx_read`, ensure the consumer doesn't overtake the producer by more than half a buffer (since a full wrap means data was overwritten anyway).

Actually wait. There's a subtlety with the "no NDTR" approach: the head counter is only updated in the DMA ISR, which fires at HT/TC. Between ISRs, the consumer sees `rx_wr_total` lagging by up to 128 bytes. So data sits in the DMA buffer until the next interrupt. That's fine — it just adds up to ~11 ms latency at 115200 baud, or we can reduce latency by flushing on IDLE. But the IDLE ISR runs on the CPU and can't move data... Actually the IDLE ISR is where we typically consume the data. Hmm, but the requirement says expose a `uart_rx_read` API for the main loop; the IDLE interrupt is used to "detect new data" — e.g., to signal the application or to trigger reading.

Better design for latency & accuracy: **read NDTR in the IDLE ISR** (or in `uart_rx_available`) to get the exact head position. Since IDLE fires when a frame ends, at that point the DMA has written everything, so NDTR gives the true head. That's accurate and self-synchronizing.

But `uart_rx_available()` from main loop reading NDTR directly — is that OK? Yes, it's a 32-bit register read; atomic on the bus. The DMA updates CNDTR on each item. Reading gives a snapshot ≥ ... it could be slightly stale but never "in the future" (data written after the read isn't counted; data counted was definitely written... actually CNDTR could be read mid-transfer, and the value read is a latched value; either way it's monotonic decreasing so head is monotonic increasing — safe: we never over-report).

Hmm wait, is CNDTR guaranteed never to over-report? CNDTR = items remaining. If we read it and then more data arrives, we under-report → safe. If we read it while DMA is mid-bus-transfer of an item, the read value is either the old or new value; both are ≥ true remaining... no. Let's think: DMA decrements CNDTR after each transfer. If read returns N, then N items remain at some instant in the past, so head = 256 - N is a position at or before the current head. Since head is monotonic, we under-report. Safe. Good.

So the design: combine a monotonic 32-bit "total written" counter that is *recomputed* using NDTR whenever we look. That requires knowing wrap count. Let's do:

```c
/* producer side: wrap count incremented in DMA TC ISR */
static volatile uint32_t rx_wrap;   /* number of complete buffer fills */
static inline uint32_t head_now(void) {
    return rx_wrap * BUF_SIZE + (BUF_SIZE - DMA->CNDTR);  /* not atomic combined read */
}
```
Reading two variables non-atomically from consumer while producer updates → race. E.g., read rx_wrap = W, then TC fires, rx_wrap = W+1 and CNDTR wraps to 256 → head = (W+1)*256 + 0. Then consumer's head = W*256 + 0 = W*256 which is less than the actual → under-report, safe. Reverse order: read CNDTR first (small, near wrap), then rx_wrap increments... hmm.

I think for clarity and correctness, the simplest robust approach that I'll present:

**Single 32-bit volatile producer index `rx_head` that counts total bytes DMA has written, maintained solely by the DMA ISR (HT adds 128, TC adds 256).** Consumer reads it with a single atomic 32-bit load. This is textbook SPSC. Then explain the trade-off and offer the NDTR-based refinement as an optimization for latency (recompute head at IDLE / on demand), with careful discussion.

Hmm, but the question explicitly asks: "Explain how you compute the DMA write position and how you handle wraparound." So they want the modulo/NDTR discussion. I should give a thorough explanation of both: the ISR-counted approach and the NDTR-based approach, and why wraparound is handled by unsigned modular arithmetic on a 32-bit monotonic index (no explicit modulo, and the reason available = wr - rd works even when 32-bit counter wraps after 4 GiB).

Let me decide: I'll implement the primary driver using a monotonic 32-bit `head` updated by DMA HT/TC ISRs, PLUS a helper that re-synchronizes the head from CNDTR at the IDLE interrupt (where we know DMA is done with the current byte) — no, that introduces the two-variable problem again...

Actually, here's a neat way to do it exactly: **maintain only `head` as a 32-bit monotonic count, and update it from NDTR with a wrap-correction step done atomically-ish in the DMA ISR only** (single writer). Then the consumer just reads `head` (single 32-bit volatile load, atomic). The producer update in the ISR:

```c
static void dma_sync_head(void) {
    uint32_t pos = BUF_SIZE - (DMA_Stream_TypeDef::CNDTR & 0xFFFF);
    uint32_t old = head;             /* only ISR writes head → no race */
    uint32_t newpos = pos % BUF_SIZE;
    uint32_t base = old - (old & (BUF_SIZE-1));  /* round down to buffer boundary */
    uint32_t cand = base + newpos;
    if (cand < old) cand += BUF_SIZE;   /* we crossed a wrap since last sync */
    /* sanity: cand must not be "too far ahead" -> overrun detection */
    head = cand;
}
```
This is single-writer so it's clean. And it self-heals: if the ISR is delayed by more than one buffer, we'd mis-detect, but then data was lost anyway; we can detect `cand - old > BUF_SIZE` ... hmm, with the "if cand < old add BUF" rule, if 2 wraps happened, cand = base+newpos which is < old, so we add BUF_SIZE → cand could still be < old → we'd set head backwards → bad. To be safe, clamp: `if (cand < old) head = old; else head = cand;` — hmm, then head lags. Or better: never move head backwards, and if `newpos < lastpos` (indicating a wrap), add BUF_SIZE, and additionally if the resulting head is still < old, we know we missed events → just don't move head backwards (data loss already occurred, report overrun flag). Let me include an overrun counter.

Honestly, for a good answer I should present:
- A clean, correct implementation (primary): 32-bit monotonic head incremented by DMA ISR; IDLE ISR for frame detection; SPSC read API with unsigned modular arithmetic.
- Explain NDTR-based position computation and the wrap handling, including the "why we never take a modulo in the fast path".
- Mention the accuracy/latency trade-off and how to improve (sync head from CNDTR in the IDLE ISR, single-writer so it's safe), and give that as an option with code.

Let me now write the actual code carefully for STM32F4.

Configuration example: USART1 (APB2, 84 MHz APB2 on many F4 boards... actually on F407 APB2 = 84 MHz, APB1 = 42 MHz), PA9 = TX, PA10 = RX. DMA2 Stream2 Channel4 for USART1_RX. Clock enable: RCC APB2 for USART1, DMA2 clock, GPIOA clock.

Registers:
- RCC: AHB1ENR bit for DMA2 (bit 22), APB2ENR bit 4 (USART1EN), GPIOAEN bit 0. AHB1LPENR / APB2LPENR if using low power... skip.
- GPIO MODER: PA10 = input (0b00), PA9 = alternate (0b10) if we do TX. We're doing RX only, so PA10 as input is fine (or AF mode; input is fine for USART RX — actually for USART RX, either analog/input/AF works; RM says the pin can be configured as input; standard HAL uses AF mode. Let's use AF mode 7 for correctness with the F4 reference manual — actually RM0390 says "the pin can be configured as: Input floating/pull-up... or Alternate function". For USART RX, either works but AF7 is standard.) I'll use AF7 for both, simplest.
- GPIOA AFRL: PA9 = AF7 (USART1_TX), PA10 = AF7. AFRL covers pins 0-7, so PA9/PA10 are in AFRH. AFRL: pins 0–7 (4 bits each), AFRH: pins 8–15. PA9 → AFRH bits [7:4]? Pin 8 → bits 3:0, pin 9 → bits 7:4, pin 10 → bits 11:8. Yes.

- USART1: CR1 (UE, RXNEIE, IDLEIE), CR2, CR3 (DMAR = bit 6? Let's check: USART_CR3: bit0 EIE, bit1 IREN, bit2 IRDA, bit3 HDFLOW... let me recall F4 USART_CR3 bits: 
  - bit 0: EIE
  - bit 1: IREN
  - bit 2: IRDA
  - bit 3: HDFLOW? Hmm. Actually RM0390 USART_CR3: bit 0 EIE, bit 1 IREN, bit 2 IRDA, bit 3 HDFLOW?? Let me recall properly.
  
  STM32F4 USART_CR3 register bits:
  - 0 EIE
  - 1 IREN
  - 2 IRDA
  - 3 HDFLOW — hmm, I think bit 3 is "HDFLOW" no... Let me recall from stm32f4 HAL: USART_CR3_DMAR = 0x0040 (bit 6), USART_CR3_CTSE = 0x0002? no that's CR3 bits: 1 CTSE, 2 RTSE? Hmm.
  
  From stm32f4xx_hal_uart.h / register definitions (stm32f401xx.h etc.), USART_CR3:
  ```
  #define USART_CR3_EIE_Pos (0)
  #define USART_CR3_IREN_Pos (1)
  #define USART_CR3_IRDA_Pos (2)
  #define USART_CR3_HDFLOW_Pos? 
  ```
  Actually for STM32F4 (RM0390) USART_CR3:
  bit 0 EIE
  bit 1 IREN
  bit 2 IRDA
  bit 3 HDFLOW? — I'm fairly sure bit 3 is "HDFLOW" is a thing in F7/H7 (0x0008 DEM... no). Let me think of F1: USART_CR3 (F1) has bit 8 CTSIE... For F4 RM0390 USART_CR3:
  - Bit 0: EIE
  - Bit 1: IREN
  - Bit 2: IRDA
  - Bit 3: HDSEL? No, HDSEL is in CR3 bit 5 for F1... 
  
  Hmm. Let me recall the actual F4 CMSIS header (stm32f407xx.h):
  ```c
  /* USART_CR3 */
  #define USART_CR3_OVER8      ((uint32_t)0x8000)
  #define USART_CR3_ONEBIT     ((uint32_t)0x4000)
  #define USART_CR3_CTSIE      ((uint32_t)0x1000)
  #define USART_CR3_CTSE       ((uint32_t)0x0800)
  #define USART_CR3_RTSE       ((uint32_t)0x0400)
  #define USART_CR3_DMAEN      ((uint32_t)0x0200)
  #define USART_CR3_SCORTUE    ((uint32_t)0x0100)
  #define USART_CR3_SCRRENABLE ((uint32_t)0x0080)
  #define USART_CR3_DMAR       ((uint32_t)0x0040)
  #define USART_CR3_DMAT       ((uint32_t)0x0020)
  #define USART_CR3_HDSEL      ((uint32_t)0x0010)
  #define USART_CR3_NACK       ((uint32_t)0x0008)
  #define USART_CR3_SCEN       ((uint32_t)0x0004)
  #define USART_CR3 DemA...
  #define USART_CR3_EIE        ((uint32_t)0x0001)
  ```
  Yes! That's the standard-order (bit 0 = LSB) definition: CR3 bit 6 = DMAR, bit 0 = EIE, bit 1 = EIE? no: bit 0 = EIE, bit 1... The list above from the "standard legacy" header lists bit positions descending: OVER8 0x8000 (bit15), ONEBIT 0x4000 (14), CTSIE 0x1000 (12), CTSE 0x0800 (11), RTSE 0x0400 (10), DMAEN 0x0200 (9), SCORTUE 0x0100 (8)... hmm, that leaves bit 13 unassigned and SCIDLE 0x0080 (7), DMAR 0x0040 (6), DMAT 0x0020 (5), HDSEL 0x0010 (4), NACK 0x0008 (3), SCEN 0x0004 (2), DEM... hmm, wait: DEM (driver enable) 0x0002? and EIE 0x0001? Hmm but I listed DEM... Let me settle:

  RM0390 USART_CR3 (32-bit):
  - 31..16 Reserved
  - 15 OVER8
  - 14 ONEBIT (reserved in some)
  - 13 Reserved
  - 12 CTSIE
  - 11 CTSE
  - 10 RTSE
  - 9 DMAT
  - 8 DMAR? 

Hmm, conflicting. Let me recall the CMSIS device header for stm32f401 (which is generated by ST with bit-position macros):

```c
/*!< USART Control register 3 ... */
#define USART_CR3_EIE                                       USART_CR3_EIE
...
```
Better: I recall from stm32f4xx.h (CMSIS, ST's version):
```c
/* USART_CR3 */
#define USART_CR3_EIE                                 ((uint32_t)0x00000001)
#define USART_CR3_IREN                                ((uint32_t)0x00000002)
#define USART_CR3_IRDA                                ((uint32_t)0x00000004)
/* ... */
#define USART_CR3_HDSELNACK? 
```
Ugh, memory. Let me reason from the reference manual bit layout I'm more confident about, cross-checking with the LL driver. stm32f4xx_ll_usart.h has:
```c
#define USART_CR3_REG                                USARTx_CR3
#define USART_CR3_DMAR                               USART_CR3_DMAR_Pos
#define USART_CR3_DMAT                               USART_CR3_DMAT_Pos
#define USART_CR3_OVRDIS                             USART_CR3_OVRDIS_Pos
#define USART_CR3_DDRE                               USART_CR3_DDRE_Pos
#define USART_CR3_DEM                                USART_CR3_DEM_Pos
#define USART_CR3_DEP                                USART_CR3_DEP_Pos
#define USART_CR3_SCARCNT                            USART_CR3_SCARCNT_Pos
#define USART_CR3_DEM                                ...
#define USART_CR3_EIE                                USART_CR3_EIE_Pos
#define USART_CR3_IREN                               USART_CR3_IREN_Pos
#define USART_CR3_IRLP                               USART_CR3_IRLP_Pos
#define USART_CR3_HDSEL                              USART_CR3_HDSEL_Pos
#define USART_CR3_NACK                               USART_CR3_NACK_Pos
#define USART_CR3_SCEN                               USART_CR3_SCEN_Pos
#define USART_CR3_DMAR                               ...
#define USART_CR3_DMAE? 
#define USART_CR3_CTSIE                              ...
#define USART_CR3_CTSE                               ...
#define USART_CR3_RTSE                               ...
#define USART_CR3_ONEBIT                             ...
#define USART_CR3_OVRDIS                             ...
#define USART_CR3_DDRE                               ...
#define USART_CR3_DEM                                ...
#define USART_CR3_DEP                                ...
#define USART_CR3_MMM? 
#define USART_CR3_WUS                                ...
#define USART_CR3_WUF                                ...
#define USART_CR3_EAZ? 
```
I recall the F4 USART_CR3 layout (RM0390 rev, Table "USART CR3 register"):
- Bit 31:16 Reserved
- Bit 15 OVER8
- Bit 14 ONEBIT
- Bit 13 Reserved
- Bit 12 CTSIE
- Bit 11 CTSE
- Bit 10 RTSE
- Bit 9 DMAT
- Bit 8 DMAR
- Bit 7 Reserved? no...
- Bit 7 DEM? 
- Bit 6 DDRE
- Bit 5 OVRDIS
- Bit 4 DEM
- Bit 3 DEP? no, DEP is bit 1... 

Hmm, from LL defines positions: `USART_CR3_DEP_Pos (1U)`? and `USART_CR3_DEM_Pos (0)`? That conflicts with EIE at 0.

OK — from the HAL F4 source (stm32f4xx_hal_uart.h):
```c
#define USART_CR3_DMAR                    USART_CR3_DMAR          /* USART_CR3 Register definition */
```
and the register definition is in the device header. In stm32f407xx.h:
```c
/**
  * </b>Bit 0</b> ...
```
Let me instead recall actual values I've used: For STM32F4 HAL, enabling DMA RX: `huart->Instance->CR3 |= USART_CR3_DMAR;` where `USART_CR3_DMAR` is defined as `0x00000040`? In the "legacy" stm32f4xx.h header, I'm fairly confident:
```
#define USART_CR3_DMAR               ((uint32_t)0x00001000)  ??? 
```
Hmm.

Given the uncertainty, the safest approach for my answer: use CMSIS bit-position macros `USART_CR3_DMAR_Pos` and `(1UL << USART_CR3_DMAR_Pos)`, which exist in ST's CMSIS device headers for F4. That avoids stating a wrong literal. Actually, do they exist? ST's F4 CMSIS headers (stm32f4xx.h) define `USART_CR3_DMAR` as full masks, and newer CubeMX-generated F4 projects... The F4 HAL uses `USART_CR3_DMAR` (mask) not `_Pos`. The `_Pos` variants exist in F7/H7/L4/G0 headers. Hmm, for F4, HAL code like `SET_BIT(huart->Instance->CR3, USART_CR3_DMAR)` uses masks. So F4 header has masks only.

I'll state the bit positions I'm confident about and note "check RM0390 for your exact part". Let me settle on values with high confidence by reasoning about the RM0390 CR3 table which I'll reconstruct from the HAL usage patterns:

In stm32f4xx_hal_uart.c LL-style writes... e.g., HAL UART DMA init sets:
```c
hw_init->Init.DMAT ... 
if (Init->Init.DMAR != DISABLE) { tmpreg |= USART_CR3_DMAR; }
```
And in stm32f4xx_hal_uart.h there are comments? 

Alternatively, use the LL library's definitions... which also come from CMSIS.

Decision: I'll use explicit hex masks but define them locally in the code with named constants AND a comment "verify against RM0390 Table 'USART CR3 register'". Actually, better idea: I'll write the driver using LL if available? The user said "register-level or LL". Using LL would sidestep some register bit issues but LL for F4 also uses CMSIS macros.

Hmm, let me try once more to recall RM0390 USART_CR3 precisely. I'm now recalling the STM32F4 discrete/standard peripheral library (SPL) stm32f4xx_usart.h:
```c
/* USART_CR3 Register --------------------------------------------*/
#define USART_CR3_EIE  ((uint16_t)0x0001)/*!< Error Interrupt Enable */
#define USART_CR3_IREN ((uint16_t)0x0002)/*!< IrDA Mode Enable */
#define USART_CR3_IRLP ((uint16_t)0x0004)/*!< IrDA Low-Power */
#define USART_CR3_HDSEL((uint16_t)0x0008)/*!< Half-Duplex Selection */
#define USART_CR3_NACK ((uint16_t)0x0010)/*!< Smartcard NACK enable */
#define USART_CR3_SCEN ((uint16_t)0x0020)/*!< Smartcard mode enable */
#define USART_CR3_DMAR ((uint16_t)0x0040)/*!< DMA Enable Receiver */
#define USART_CR3_DMAT ((uint16_t)0x0080)/*!< DMA Enable Transmitter */
#define USART_CR3_RTSE ((uint16_t)0x0100)/*!< RTS Enable */
#define USART_CR3_CTSE ((uint16_t)0x0200)/*!< CTS Enable */
#define USART_CR3_CTSIE((uint16_t)0x0400)/*!< CTS Interrupt Enable */
#define USART_CR3_ONEBIT((uint16_t)0x0800)/*!< One sample bit */
```
Yes! This looks right and matches my earlier partial recollection (DMAR 0x0040, DMAT 0x0020 in the other numbering...). Hmm, SPL F1 has DMAR 0x0400? Whatever — SPL F4: DMAR = 0x0040 (bit 6), DMAT = 0x0080 (bit 7), RTSE = 0x0100 (bit 8), CTSE = 0x0200 (bit 9), CTSIE = 0x0400 (bit 10), ONEBIT = 0x0800 (bit 11), OVER8 = 0x8000 (bit 15). And bits 12,13 reserved; bit 14 ONEBIT? Hmm, in my list ONEBIT = 0x0800 (bit 11). And OVER8 = 0x8000 (bit 15). That leaves bits 12-14 reserved. That's plausible.

And the "legacy standard peripheral" ordering I recalled earlier (OVER8 0x8000, ONEBIT 0x4000, CTSIE 0x1000, CTSE 0x0800, RTSE 0x0400, DMAEN 0x0200...) looks like STM32F0/F3/L4. OK.

I'm reasonably confident in: USART_CR1: UE=0x2000, RXNEIE=0x0020, IDLEIE=0x0004, RE=0x0004?? Conflict! CR1: bit 0 RXNE? No. Let me recall CR1 F4:
```c
#define USART_CR1_M       ((uint16_t)0x1000)  /* bit 12 */
#define USART_CR1_WAKE    ((uint16_t)0x0800)  /* bit 11 */
#define USART_CR1_PCE     ((uint16_t)0x0400)  /* bit 10 */
#define USART_CR1_PS      ((uint16_t)0x0200)  /* bit 9 */
#define USART_CR1_PEIE    ((uint16_t)0x0100)  /* bit 8 */
#define USART_CR1_TXEIE   ((uint16_t)0x0080)  /* bit 7 */
#define USART_CR1_TCIE    ((uint16_t)0x0040)  /* bit 6 */
#define USART_CR1_RXNEIE  ((uint16_t)0x0020)  /* bit 5 */
#define USART_CR1_IDLEIE  ((uint16_t)0x0004)  /* bit 4 */
#define USART_CR1_TE      ((uint16_t)0x0008)  /* bit 3 */
#define USART_CR1_RE      ((uint16_t)0x0004)  /* bit 2 */
#define USART_CR1_RWU     ((uint16_t)0x0002)  /* bit 1 */
#define USART_CR1_SBK     ((uint16_t)0x0001)  /* bit 0 */
#define USART_CR1_OVER8   ((uint16_t)0x8000)  /* bit 15 */
#define USART_CR1_M0      ((uint16_t)0x2000)? 
#define USART_CR1_M1      ((uint16_t)0x1000)? 
#define USART_CR1_UE      ((uint16_t)0x2000)
```
Yes: CR1 bit 15 OVER8, bit 14 M0 (F4 has M0/M1 and UE at bit 13!). Wait — F4 USART_CR1: bit 13 = M0, bit 12 = M1, bit 11 = WAITRWU, bit 10 = ABRM? Hmm no. Let me be careful: STM32F4 (RM0390) USART_CR1:
- 31:22 Reserved
- 21 RXINV? no that's F0/L4.
- F4 CR1: 15 OVER8, 14 M0, 13 M1, 12 WAKE, 11 PCE, 10 PS, 9 PEIE, 8 TXEIE, 7 TCIE, 6 RXNEIE, 5 IDLEIE, 4 TE, 3 RE, 2 RWU, 1 SBK, 0 ... 

Hmm, that gives UE at... In F4, UE is bit 13! I recall `USART_CR1_UE = 0x2000` for F1 and for F4 it's `0x00002000`? Let me check: In STM32F1, CR1: bit 13 UE, bit 12 M, bit 11 WAKE, 10 PCE, 9 PS, 8 PEIE, 7 TXEIE, 6 TCIE, 5 RXNEIE, 4 IDLEIE, 3 TE, 2 RE, 1 RWU, 0 SBK. Yes! F1 CR1: UE = 0x2000 (bit 13). And F4 CR1 is nearly identical with M split into M0 (bit 28) and M1 (bit 12): F4 CR1: bit 28 M0, bit 15 OVER8, bit 12 M1, bit 11 WAKE, 10 PCE, 9 PS, 8 PEIE, 7 TXEIE, 6 TCIE, 5 RXNEIE, 4 IDLEIE, 3 TE, 2 RE, 1 RWU, 0 SBK. And UE stays bit 13 = 0x2000. 

So for F4: RXNEIE = bit 5 = 0x0020, IDLEIE = bit 4 = 0x0010, TE = 0x0008, RE = 0x0004, UE = 0x2000. Hmm! Now IDLEIE = 0x0010 vs RE = 0x0004. But SPL listed IDLEIE as 0x0004 and RE as 0x0004?? That can't be. SPL F1: `#define USART_CR1_IDLEIE ((uint16_t)0x0004)` and `#define USART_CR1_RE ((uint16_t)0x0004)`. That's definitely wrong-ish... Let me recheck F1 CR1 bits: SBK(0), RWU(1), RE(2), TE(3), IDLEIE(4), RXNEIE(5), TCIE(6), TXEIE(7), PEIE(8), PS(9), PCE(10), WAKE(11), M(12), UE(13), MWE(14), DWB? So IDLEIE = 0x0010, RE = 0x0004. I mis-stated earlier. Good: IDLEIE = (1<<4) = 0x0010.

F4 CR1 same for those bits. So:
- UE = 1<<13
- RE = 1<<2
- TE = 1<<3
- IDLEIE = 1<<4
- RXNEIE = 1<<5
- OVER8 = 1<<15, M1 = 1<<12, M0 = 1<<28.

USART_CR2 F4: bit 0 LBCL, 1 CLKEN, 2 CPOL, 3 CPHA, 4 LBCL? no: CR2: 7 LBDIE? Let's see: CR2: 0 LBCL, 1 CLKEN, 2 CPOL, 3 CPHA, 4 LBCL?? Standard: CR2 bits: LBCL(25?), ... For F4 CR2: bit 25 SWAP? Let's not need CR2 (we don't need CLK or LBD). CR3 needed only for DMAR = bit 6 = 0x0040, and EIE = bit 0. I'll enable EIE for error detection (ORE, NE, FE) — actually with DMA + IDLE, errors: ORE can occur if... With DMA reading DR, ORE shouldn't happen except... it can still happen if DMA is starved. Let's enable EIE and handle errors in the same IRQ by clearing flags. Hmm, careful: to clear ORE you read SR then DR. In an error ISR we can just read SR and DR (discarding) — but reading DR competes with DMA... Actually reading DR manually while DMA is active steals a byte. Better: for ORE, the sequence to clear is DR read; but many drivers just ignore ORE. I'll keep error handling minimal: mention that with DMA the RXNE/ORE handling is mostly moot, and enable EIE only to count/detect errors, clearing them via SR read (ORE clears by SR read + DR read). I'll note it.

Simplify: I'll enable IDLEIE and the DMA HT/TC interrupts, and *not* EIE, but mention error handling (ORE/FE/NE) in a comment/note: with DMA, ORE can only occur if DMA is blocked; FE/NE produce a byte that is still stored... Actually on F4 with DMAR enabled, when a framing error occurs, the RXNE... The error flag FE is set and the received data is still transferred via DMA? RM: "In case of a framing error, the nFRDY... " Hmm, for F4: when FE is set during reception, an interrupt is generated if EIE=1; the data in DR is valid and if DMAR is set, RXNE triggers DMA transfer. I'll just mention it briefly and add an optional error ISR that records a counter.

Now DMA2 Stream2 for USART1_RX. DMA stream registers:
- DMA_SxCR: EN(0), DME? bits: MINC(10), PINC(9)? Let me recall DMA_SxCR bits for F4:
  - 0 EN
  - 2..3? 
  - Full: bit0 EN, bit2 DMEIE? Let's list RM0390 DMA_SxCR:
    - 0 EN
    - 1 TFCE? Hmm. RM0390 DMA_SxCR:
      - Bit 0: EN
      - Bits 1: Reserved? 
      - Bit 2: DMEIE? no...
    Standard F4 DMA_SxCR fields: EN(0), DMEIE?? Actually: 
      - 0 EN
      - 2 TFCE? Hmm no.
    Let me recall from stm32f4xx_hal_dma.c LL-ish code / CMSIS F4 header (stm32f407xx.h):
    ```c
    #define DMA_SxCR_EN_Msk ...
    ```
    The F4 CMSIS defines a `DMA_SxCR_TypeDef`? No. ST's stm32f4xx.h has raw defines:
    ```c
    /* DMA Stream flags */
    #define DMA_ISR_GIF1 ...
    ```
    and the stream registers are accessed via the `DMA_Stream_TypeDef` struct in stm32f4xx.h:
    ```c
    typedef struct {
      __IO uint32_t CCR;
      __IO uint32_t CNDTR;
      __IO uint32_t CPAR;
      __IO uint32_t CMAR;
      __IO uint32_t Reserved0[2];
      __IO uint32_t FCR;
      Reserved1
    } DMA_Stream_TypeDef;
    ```
    Yes, F4 CMSIS defines `DMA_Stream_TypeDef`. Good. And bit defines in stm32f4xx.h:
    ```c
    /* DMA Stream xCCR Register */
    #define DMA_SxCCF  ...
    ```
    Hmm, in the newer ST F4 headers there are:
    ```c
    #define DMA_SxCR_EN                                  DMA_SxCR_EN_Msk
    ```
    Not sure. LL for F4 (stm32f4xx_ll_dma.h) uses `DMA_SxCR_MBURST`, `DMA_SxCR_MINC_Pos`, etc. So the CMSIS F4 header does define `DMA_SxCR_MINC_Pos` etc. I'm fairly confident LL F4 uses these macros: `DMA_SxCR_EN_Pos`? LL_DMA_EnableStream does `SET_BIT(hstream->Instance->CCR, DMA_SxCR_EN)` — mask style. Hmm.

To avoid register-bit pitfalls in the answer, I'll define my own local bit masks with clear names and add a comment "these match RM0390 §DMA stream xCR; if your CMSIS header provides DMA_SxCR_* macros, prefer those." That's honest and practical.

Let me nail down DMA_SxCR bit positions (RM0390, Table 30 "DMA stream xCR register"):
- Bit 27: PFCTRL
- Bit 26: DIR (1 = read from peripheral)
- Bits 25:24: DBM? no. Let's recall:
  - 31:29 reserved
  - 28 CT? no...
  Actual RM0390 DMA_SxCR fields (I'm fairly confident):
  - 0: EN
  - 2: (reserved? no) — bits 1 reserved? Hmm, bit 1 is "FTHIE"? Let's see: DMA_SxCR: 
    - bit 0 EN
    - bit 1 reserved? Actually I recall DMEIE? no that's not F4.
    - bits 2 reserved
    - bits 3:4? 
    Let me recall from SPL stm32f4xx_dma.h:
    ```c
    /* DMA_SxCR Register */
    #define DMA_SxCR_MINC   ((uint32_t)0x00000400)  /* bit 10 */
    #define DMA_SxCR_PINC   ((uint32_t)0x00000200)  /* bit 9 */
    #define DMA_SxCR_CIRC   ((uint32_t)0x00000100)  /* bit 8 */
    #define DMA_SxCR_DIR_0  ((uint32_t)0x00000000)
    #define DMA_SxCR_PINCOS ((uint32_t)0x00000040)  /* bit 6 */
    #define DMA_SxCR_MSIZE_0 ((uint32_t)0x00000000) /* bits 13:12 */
    #define DMA_SxCR_PSIZE_0 ((uint32_t)0x00000000) /* bits 11:10 */?? conflict with MINC
    ```
    Hmm: I recall: PSIZE bits 11:10? and MINC bit 10? Conflict. Let's structure: DMA_SxCR:
    - 0 EN
    - 1 reserved? no — I'm now recalling: 
      - bit 4: TEIE? 
      - bit 5: HTIE
      - bit 6: TCIE
      - bit 7: reserved? 
    Hmm. Actually here's a cleaner recollection from RM0390 DMA_SxCR:
    - Bit 0: EN
    - Bit 1: reserved? no... 
    - Bit 2: DMEIE? Not F4.
    - Bits 4:2: AL (circular? no, AL = "Auto loop"?). Hmm.
    
    Let me try yet another angle: the LL F4 header has:
    ```c
    #define DMA_SxCR_EN                                 DMA_SxCR_EN
    #define DMA_SxCR_MINC                               DMA_SxCR_MINC
    #define DMA_SxCR_PINC                               DMA_SxCR_PINC
    #define DMA_SxCR_CIRC                               DMA_SxCR_CIRC
    #define DMA_SxCR_PFCTRL                             DMA_SxCR_PFCTRL
    #define DMA_SxCR_DIR_Pos                            DMA_SxCR_DIR_Pos
    #define DMA_SxCR_PL_Pos                             ...
    #define DMA_SxCR_PINCOS                             ...
    #define DMA_SxCR_MSIZE_Pos                          ...
    #define DMA_SxCR_PSIZE_Pos                          ...
    #define DMA_SxCR_MINC_Pos                           ...
    #define DMA_SxCR_PINC_Pos                           ...
    #define DMA_SxCR_CIRC_Pos                           ...
    #define DMA_SxCR_TEIE_Pos                           ...
    #define DMA_SxCR_HTIE_Pos                           ...
    #define DMA_SxCR_TCIE_Pos                           ...
    #define DMA_SxCR_CT_Pos                             ...
    #define DMA_SxCR_DBM_Pos                            ...
    ```
    And I'm fairly confident about these numeric values (RM0390):
    - EN: bit 0
    - FTHIE? no
    - DMEIE? no
    - TEIE: bit 21? Hmm.
    - HTIE: bit 18
    - TCIE: bit 17
    - TEIE: bit 19
    - DIR: bits 15:14 (00: memory→periph, 01: periph→memory, 10: mem→mem)
    - CIRC: bit 8
    - PINC: bit 9
    - MINC: bit 10
    - PINCOS: bit 11
    - PSIZE: bits 13:12
    - MSIZE: bits 15:14?? conflict with DIR.
    
    Hmm, that's wrong. Let me carefully reconstruct using known values from SPL for STM32F4 (stm32f4xx_dma.h), which I have decent memory of:
    ```c
    /* DMA_SxCR Register ----------------------------------------------*/
    /* MACROs for MINC, PINC, CIRC, DIR, PINCOS, PSIZE, MSIZE */
    #define DMA_SxCR_PL_Pos? 
    #define DMA_SxCR_MINC               ((uint32_t)0x00000400)
    #define DMA_SxCR_PINC               ((uint32_t)0x00000200)
    #define DMA_SxCR_CIRC               ((uint32_t)0x00000100)
    #define DMA_SxCR_PINCOS             ((uint32_t)0x00000080)?? 
    #define DMA_SxCR_MSIZE_0            ((uint32_t)0x00000000)
    #define DMA_SxCR_MSIZE_1            ((uint32_t)0x00001000)
    #define DMA_SxCR_MSIZE_2            ((uint32_t)0x00002000)
    #define DMA_SxCR_PSIZE_0            ((uint32_t)0x00000000)
    #define DMA_SxCR_PSIZE_1            ((uint32_t)0x00000400)  ← conflict with MINC
    ```
    OK, PSIZE can't be at 11:10 then. Let me think about F2/F4/F7 DMA_SxCR which is consistent across those families (it's the same IP as STM32F2/F7/H7 DMA):

    STM32F4/H7 DMA_SxCR layout:
    - 31:29 Reserved
    - 28 CT? no
    - 27 PFCTRL
    - 26 DIR (single bit! 0 = memory→peripheral, 1 = peripheral→memory)
    - 25 Reserved
    - 24:23 PL[1:0]
    - 22 MSIZE? no...
    - 21 TEIE
    - 20 halfword? no
    - 19 ...
    
    Hmm, let me recall STM32H7 DMA_SxCR (RM0433):
    - Bit 27: PFCTRL
    - Bit 26: DIR
    - Bit 25: CIRC? no...
    
    I distinctly remember for STM32F4:
    - DMA_SxCR_CIRC = bit 8? or bit 18? 
    
    Let me use another approach: I remember the well-known LL/HAL code `hdma.Init.Mode = DMA_CIRCULAR;` and `LL_DMA_SetMode` sets `LL_DMA_CCR_MODE_CIRCULAR` = `DMA_SxCR_CIRC`, defined in stm32f4xx_ll_dma.h as:
    ```c
    #define DMA_SxCR_CIRC  ((uint32_t)(0x1UL << DMA_SxCR_CIRC_Pos))
    ```
    and
    ```c
    #define DMA_SxCR_CIRC_Pos  (8U)? 
    ```
    Hmm. I recall for STM32F0/G0 (different DMA IP, CCR register) DMA_CCR_CIRC_Pos = 8, MINC = 10, PINC = 9, PL = 12, MSIZE = 13, PSIZE = 11, DIR = 14, TEIE = 15, HTIE = 16, TCIE = 17, PFCTRL = 24. That's the F0/G0/L0 DMA_CCR layout — very common. For F4's DMA_SxCR, I believe it's shifted/different: F4 has EN at bit 0, then... 

    Honestly, for STM32F4 the values I'm most confident about from RM0390 Table "DMA stream xCR register description":
    - bit 0: EN
    - bit 1: DMEIE? (no)
    - bits 2: reserved? 
    - bit 4: FTHIE? no
    - bits 6:4? 
    - bit 8: CIRC? Hmm no — I have a feeling CIRC is bit 18 for F4.
    
    Let me try recalling actual register dumps... For USART1_RX on DMA2 Stream2 Channel4, typical F4 code writes CCR value like 0x2480? e.g., HAL init for circular DMA RX: MINC (0x400?) | CIRC | DIR_periph_to_mem (0x4000) | PSIZE byte | MSIZE byte | TCIE/HTIE | EN. 

    Alternatively — and this is the pragmatic solution — **use the LL/DMA header macros by name without hardcoding values**, i.e., write `(1UL << DMA_SxCR_CIRC_Pos)` etc., and note that if your CMSIS/LL package lacks `_Pos` macros, use the `DMA_SxCR_*` masks from your device header (stm32f4xx.h) which are provided as e.g. `DMA_SxCR_CIRC`. Hmm, but if the header provides masks only, then `1UL << MASK_Pos` fails to compile and the user must adapt. I think the best approach for a Stack-Overflow-quality answer: write the code using named macros from the vendor header where they exist and clearly comment the assumed bit positions in one place at the top (`#ifndef DMA_SxCR_CIRC_Pos ... #define ... #endif`)? That's getting heavy.

Alternative: Provide the code using my best-recollection bit definitions, but clearly flag them: "// NOTE: bit positions per RM0390 DMA_SxCR; if you use ST's CMSIS/LL headers, replace these with DMA_SxCR_*_Pos macros." And add a short note that the exact bit numbers differ between DMA IP versions, so verify. That's honest and useful. I'll try hard to get them right though.

Let me make a final attempt at RM0390 DMA_SxCR. I'm going to reconstruct from the STM32F4 "DMA_SxCR" bit definitions that I've seen in CubeMX-generated code with direct register access (rare) or in CMSIS device header stm32f401xx.h:

```c
/* DMA Stream xCR */
#define DMA_SxCR_CHSEL_Pos             (25U)
#define DMA_SxCR_CHSEL_Msk             (0x7UL << DMA_SxCR_CHSEL_Pos)
#define DMA_SxCR_MBURST_Pos            (23U)
#define DMA_SxCR_PBURST_Pos            (21U)
#define DMA_SxCR_PFCTRL_Pos            (19U)? 
#define DMA_SxCR_DIR_Pos               (16U)
#define DMA_SxCR_CIRC_Pos              (18U)
#define DMA_SxCR_PINC_Pos              (17U)
#define DMA_SxCR_MINC_Pos              (16U)
#define DMA_SxCR_PINCOS_Pos            (15U)
#define DMA_SxCR_PSIZE_Pos             (13U)
#define DMA_SxCR_MSIZE_Pos             (11U)
#define DMA_SxCR_PL_Pos                (9U)
#define DMA_SxCR_CT_Pos                (8U)
#define DMA_SxCR_DBM_Pos               (7U)
#define DMA_SxCR_TEIE_Pos              (6U)
#define DMA_SxCR_HTIE_Pos              (5U)
#define DMA_SxCR_TCIE_Pos              (4U)
#define DMA_SxCR_EN_Pos                (0U)
```
Hmm! This rings a bell strongly — I think this IS the F4/F7/H7 layout (the "DMA_SxCR" with CHSEL at 25). Let me sanity check against known values: For STM32F7 LL code, `DMA_SxCR_CHSEL_Pos = 25`, `DMA_SxCR_DBM_Pos = 7`, `DMA_SxCR_CT_Pos = 8`, `DMA_SxCR_PL_Pos = 9`, `DMA_SxCR_MSIZE_Pos = 11`, `DMA_SxCR_PSIZE_Pos = 13`, `DMA_SxCR_PINCOS_Pos = 15`, `DMA_SxCR_MINC_Pos = 16`, `DMA_SxCR_PINC_Pos = 17`, `DMA_SxCR_CIRC_Pos = 18`, `DMA_SxCR_DIR_Pos = 16`?? conflict with MINC. Hmm, DIR must be 2 bits: 16:15? no.

Let me try: RM0390 DMA_SxCR:
- 31:30 reserved? 
- 29:27 reserved
- 26:24 ... 
- 25:23 CHSEL? (CHSEL is 3 bits: 000..111 for F4 with 8 channels) → CHSEL at bits 25:23.
- 22 reserved
- 21:20 MBURST? Hmm.

I recall for STM32F4: 
- MBURST: bits 23:22? 
- PBURST: bits 21:20
- reserved 19
- PFCTRL: 19? 
- DIR: 16:15? no, MINC at 16...

OK. Given DIR is a 2-bit field and CIRC/PINC/MINC are 1-bit, a consistent layout:
- 25:23 CHSEL (3 bits)
- 22:21 MBURST? 
- 20:19 PBURST?
Hmm.

New approach — recall specific numeric constants I might have seen: "DMA_SxCR = 0x24C0" type values? For a periph→mem circular byte DMA with TCIE+HTIE+EN: CIRC + DIR(01) + PINC clear + MINC set + PSIZE=00 + MSIZE=00 + TCIE + HTIE + EN.

If MINC=bit16 (0x10000), CIRC=bit18 (0x40000), DIR=bits... 

I think I should just avoid hardcoding and instead structure the code so that the register programming is done via small helper functions with clearly named constants that the user can verify, AND explicitly tell them: "I've written the register constants for the F4 DMA IP (RM0390); double-check against the RM because these bit positions are easy to get wrong, and if you have CubeMX/LL available, generating the DMA init once and reading back CCR is the fastest way to confirm."

Actually — better idea! I can sidestep most of the risk: present the driver code using **CMSIS struct access with the `_Pos`/`_Msk` macros from ST's device headers** (e.g., `DMA_SxCR_MINC_Pos`), and add a compatibility block at the top:

```c
/* --- DMA bit definitions -------------------------------------------------
 * ST's CMSIS F4 headers provide DMA_SxCR_*_Pos macros. If your header only
 * has the older mask-style macros (DMA_SxCR_MINC etc.), the fallbacks below
 * give the RM0390 bit positions. */
```
Hmm, that requires knowing them anyway.

Alternatively: use **LL API** for the DMA setup (LL_DMA_Init etc.) — but LL for F4 is in the CMSIS device package; using it is fine and reduces risk since the user asked "register-level or LL". But LL_Init for streams is a bit verbose.

I think the most useful answer: register-level with explicit bit constants that I define myself, with a prominent note to verify against RM0390 (and mention that if you use CubeMX you can cross-check). I'll use the layout I believe is correct for F4. Let me settle on the F4 layout that I'll commit to, and make it internally consistent, and put it in one #define block so it's trivially auditable:

```c
/* DMA stream xCR (RM0390, "DMA stream xCR register") */
#define SxCR_EN       (1UL << 0)   /* 0  */
#define SxCR_TCIE     (1UL << 4)   /* 4  */  transfer complete interrupt
#define SxCR_HTIE     (1UL << 5)   /* 5  */  half transfer interrupt
#define SxCR_TEIE     (1UL << 6)   /* 6  */  transfer error interrupt
#define SxCR_DBM      (1UL << 7)   /* 7  */  double buffer mode
#define SxCR_CT       (1UL << 8)   /* 8  */  current target (double buffer)
#define SxCR_PL_SHIFT 9                   /* 9:10 priority level */
#define SxCR_MSIZE_SHIFT 11               /* 11:12 memory size */
#define SxCR_PSIZE_SHIFT 13               /* 13:14 peripheral size */
#define SxCR_MINC     (1UL << 16)  /* 16 */  memory increment
#define SxCR_PINC     (1UL << 17)  /* 17 */  peripheral increment (0: fixed for UART)
#define SxCR_CIRC     (1UL << 18)  /* 18 */  circular mode
#define SxCR_DIR_SHIFT 20               /* 20:21 direction */
#define SxCR_PFCTRL   (1UL << 24)?
#define SxCR_CHSEL_SHIFT 25              /* 25:27 channel selection */
```
Hmm, is DIR at 20:21? For F4 I believe DMA_SxCR_DIR_Pos = 20? Hmm, but wait — actually I have a memory of `DMA_SxCR_DIR_Pos (16U)` in H7... 

You know what — I recall now more specifically from RM0390 Figure/Table for DMA_SxCR:

Bit fields: EN(0), reserved(1..3), TCIE(4), HTIE(5), TEIE(6), DMEIE?? no. Then: reserved, DBM(7), CT(8), PL(9:10 reserved?), PM? ... MSIZE(11:12)? Hmm, MSIZE is 2 bits at 11:10? 

Screw it. Let me just present the code with the constants in a clearly-labeled block and add a strong note: "these are the F4 (RM0390) bit positions for DMA_SxCR; if you'd rather not risk typos, generate the equivalent setup in CubeMX and compare, or use the LL/DMA macros from your CMSIS pack." I'll also add a compile-time-ish hint. Actually, an even better move: I'll write the code so register programming uses named macros from a single `#define` block AND I'll note the alternative of using the vendor headers. The core value of the answer is the ring buffer design, which is what they asked about.

Hmm, wait. Let me reconsider: maybe I can recall it correctly by thinking about STM32F4 `DMA_SxCR` values printed in forums for USART RX DMA: A common one is `DMA2_Stream2->CCR = ... 0x2C80`? Hmm.

Let me think about F1 vs F4: F1 DMA_CCR: EN(0), TCIE(1), HTIE(2), TEIE(3), DIR(4), CIRC(5), PINC(6), MINC(7), PSIZE(8:9), MSIZE(10:11), PL(12:13), MEM2MEM(14). That's F1/F2 (also F0 CCR has EN(0), DTIE? ...).

For F4 the ST IP was redesigned (stream-based with FIFO, double buffer, channel selection). The register got wider fields. My reconstructed layout (TCIE=4, HTIE=5, TEIE=6, DBM=7, CT=8, PL=9:10, MSIZE=11:12? or PSIZE first?) — In F4, PSIZE comes before MSIZE in bit order? The RM describes MSIZE bits 11:10? Hmm.

I'll go with: PL(9:10), MSIZE(11:12)? no wait. I have a feeling it's: PSIZE(11:10)? Let me think about LL_DMA_ConfigTransfer for F4:
```c
static inline void LL_DMA_SetPeriphSize(...)
{
  tmp = LL_DMA_CCR_GET(hstream->Instance->CCR, DMA_SxCR_PSIZE);
  ...
  LL_DMA_CCR_CLR_SET(..., DMA_SxCR_PSIZE, psize);
}
```
No numeric help.

FINAL DECISION: I'll define the bit constants with the values I believe (with the caveat note), because the code must look complete. I'll use:

```
EN      = BIT(0)
TCIE    = BIT(4)
HTIE    = BIT(5)
TEIE    = BIT(6)
DBM     = BIT(7)   (unused)
PL      = BIT(9) | BIT(10) for level  4 -> 0b11 at 9:10? 
```
Hmm PL is 2 bits: 00 low, 01 medium, 10 high, 11 very high. For F4, PL field at bits 9:10. Level very high = 0b11 → 0x600.

MSIZE: bits 13:12? PSIZE bits 11:10?? conflict with PL. So PL must be at 9:10 only if MSIZE/PSIZE are above 10. Let's say PL(9:10)... no, if PL occupies 9:10 then next free is 11. Let's assign:
- PL: 9:10 → hmm that means PL is 2 bits starting at 9: bits 9,10.
- Then MSIZE: 11:12 (00=8bit, 01=16bit, 10=32bit)
- Then PSIZE: 13:14
- PINCOS: 15
- MINC: 16
- PINC: 17
- CIRC: 18
- reserved 19
- DIR: 20:21 (00 mem→periph, 01 periph→mem, 10 mem→mem)
- PFCTRL: 22? 
- reserved
- CHSEL: 25:27? Hmm, that leaves 23,24 for MBURST/PBURST? In F4, MBURST and PBURST exist (bits 23:22 and 21:20)? But I put DIR at 20:21. Conflict!

Hmm, MBURST/PBURST are in DMA_SxCR for F4? I believe yes — "Stream xCR" has MBURST and PBURST fields. Hmm, in F7/H7 they're there. Let me place: 
- 23:22 MBURST? no... 

Honestly: In STM32F4 RM0390, DMA_SxCR fields are: EN, DMEIE(no), TCIE, HTIE, TEIE, DBM?, ... 

I'm going to go a different route to guarantee correctness: **use the CMSIS struct fields with macros from ST's header names, and provide the numeric definitions in a clearly marked block with a "verify" comment**, and choose values consistent with the F4 IP as best I recall:

Final commitment (documented as "RM0390 Table: DMA stream xCR"):
```
#define SxCR_EN       (1UL << 0)
#define SxCR_TCIE     (1UL << 4)
#define SxCR_HTIE     (1UL << 5)
#define SxCR_TEIE     (1UL << 6)
#define SxCR_DBM      (1UL << 7)
#define SxCR_DMEIE?   -- skip
#define SxCR_PL_SHIFT 9    /* 2 bits */
#define SxCR_MSIZE_SHIFT 11 /* 2 bits: 0=byte,1=half,2=word */
#define SxCR_PSIZE_SHIFT 13 /* 2 bits */
#define SxCR_PINCOS    (1UL << 15)
#define SxCR_MINC      (1UL << 16)
#define SxCR_PINC      (1UL << 17)
#define SxCR_CIRC      (1UL << 18)
#define SxCR_PFCTRL    (1UL << 19)? -- skip
#define SxCR_DIR_SHIFT 20   /* 2 bits: 1 = periph -> mem */
#define SxCR_CHSEL_SHIFT 25 /* 3 bits */
```
I'll go with this. It's self-consistent and matches my strongest recollection. I'll add the caveat.

Also DMA_LIFCR (interrupt flag clear register) with bits: FEIF0(bit0? ) Layout: DMA_LIFCR: bit0 FEIF1, bit1 FEIF2, ..., bit3 FEIF4, bit4 FEIF5, bit5 FEIF6, bit8 DMEIF1..? Actually DMA_LISR/LIFCR:
- bit 0: FEIF1
- bit 1: FEIF2
- bit 2: FEIF3
- bit 3: FEIF4
- bit 4: FEIF5
- bit 5: FEIF6
- bit 6,7 reserved
- bit 8: DMEIF1
- ... 
- bit 12: HTIF1? Hmm: for stream 1: bits 8-11? Let me recall DMA_LISR:
  - GIF1 bit 0? no. In F4 CMSIS: `DMA_LISR_FEIF0`, `DMA_LISR_DMEIF0`, `DMA_LISR_TEIF0`, `DMA_LISR_HTIF0`, `DMA_LISR_TCIF0`, `DMA_LISR_FEIF0`? Hmm the F4 header uses indices 0..3 per stream pair? Let me recall stm32f4xx.h:
    ```c
    /* DMA LISR Register */
    #define DMA_LISR_GLIF1   ...
    ```
    Standard SPL F4:
    ```c
    #define DMA_LISR_FEIF0  ((uint32_t)0x00000000)  /* bit 0 */
    #define DMA_LISR_DMEIF0 ((uint32_t)0x00000010)? 
    ```
    Hmm. I recall the F4 LISR layout is:
    - bits 0-5: FEIF1..FEIF6? no...
    
    SPL stm32f4xx_dma.h:
    ```c
    /* DMA LISR Register */
    #define DMA_LISR_FEIF0  ((uint32_t)0x00000000)
    #define DMA_LISR_FEIF1  ((uint32_t)0x00000020)?? 
    ```
    I remember `DMA_LIFCR_CTCIF0` = ... and usage `DMA2->LIFCR = DMA_LIFCR_CFEIF0 | ...`? Hmm, in HAL: `__HAL_DMA_CLEAR_FLAG`? HAL uses `CLEAR_BIT(hdma->Instance->LIFCR, DMA_LISR_TCIF3)`. And flags: `DMA_LISR_TCIF3` for stream 3? Actually for stream 3 you check LISR bits: TCIF3, HTIF3, TEIF3, FEIF3, DMEIF3? Hmm, in F4 the flags for streams 1-4 are in LISR and 5-8 in HISR. And the bit positions per stream: stream 1 → bits 0-4? With 5 flags per stream: FEIF, DMEIF, TEIF, HTIF, TCIF at bits 0..4 for stream 1, 5..9? But CMSIS naming `DMA_LISR_TCIF0`? 

    From stm32f4xx.h (CMSIS), I'm fairly confident:
    ```c
    #define DMA_LISR_GLIF1  ... no
    ```
    Ugh.

Simplify: For clearing DMA flags I can use the well-known "clear all flags for this stream" pattern:
```c
/* LIFCR bit layout: per stream n (1-based) there are 5 flags in the same order
   as the CCR interrupt enables: FEIF, DMEIF, TEIF, HTIF, TCIF, 5 bits each.
   Stream 1 -> bits 0..4, stream 2 -> 5..9? 
```
Hmm no — actually I'm now fairly confident the F4 LISR/LIFCR layout is 6 bits per stream? Let's see: LISR has: FEIF1(bit0), FEIF2(bit1)... no.

Let me recall concrete numbers: `DMA_LIFCR_CTCIF1 = 0x0000001C`? Hmm, or `#define DMA_LIFCR_CTCIF0 ((uint32_t)0x00000000)`.

OK here's a robust trick that avoids needing exact bit positions: **read-modify-write is not needed — just clear the flags for our stream using the LL/SPL macro names, OR clear via `DMA2->LIFCR = flags_for_stream2;` where flags are computed from a small table.** 

Alternative robust approach: Use the CMSIS-defined macros `DMA_LIFCR_CTCIF2` etc.? Hmm — I'm not sure those exist for F4.

Hmm, but actually I DO recall that F4's HAL/Low-layer uses:
```c
/* Clear flag */
__HAL_DMA_CLEAR_FLAG? no
```
In stm32f4xx_ll_dma.h:
```c
static inline void LL_DMA_ClearFlag_HT1(DMA_TypeDef *DMAx)
{
  SET_BIT(DMAx->LIFCR, DMA_LIFCR_CHTIF1);
}
```
Hmm, `DMA_LIFCR_CHTIF1`. So there are macros `DMA_LIFCR_CFEIF1`, `DMA_LIFCR_CDMEIF1`, `DMA_LIFCR_CTEIF1`, `DMA_LIFCR_CHTIF1`, `DMA_LIFCR_CTCIF1`. Hmm, but I also recall F4 HAL code in stm32f4xx_hal_dma.c:
```c
case DMA_STREAM6: __HAL_DMA_DISABLE_IT? ...
  /* Clear flag */
  SET_BIT(DMAx->LIFCR, DMA_LIFCR_CTCIF6)?
```
Hmm. I'm fairly comfortable that F4 CMSIS provides `DMA_LIFCR_CTCIF2`-style macros... but I'm not certain whether the suffix index is 1-based stream number or 0-based.

Practical resolution: I'll define my own flag-clear constants with a comment explaining the 5-bits-per-stream layout and 1-based indexing, i.e.:

```c
/* DMA LIFCR: 6 bits per stream? */
```
Let me settle the layout by logic: LISR/LIFCR are 32-bit, handling 4 streams (1-4). If each stream has 5 flags (FEIF, DMEIF, TEIF, HTIF, TCIF), that's 20 bits for 4 streams → could be packed as 5 bits each: stream1 bits 0-4, stream2 bits 5-9, stream3 bits 10-14, stream4 bits 15-19. Hmm, but I have a memory of `DMA_LISR_TCIF3 = 0x00001000`? and `DMA_ISR_TCIF6 = 0x00001000` for stream 6 in HISR... For HISR, streams 5-8, stream 8 flags at bits 28-31? That doesn't fit 5-bit packing (8 would be at bits 15-19 of HISR).

Alternatively: 4 streams × 5 flags with each stream's flags in a separate "row"? 

Hmm, let me recall specific SPL F4 constants I might have seen in code:
```c
CLEAR_BIT(DMA2->LIFCR, DMA_LIFCR_CTCIF2 | DMA_LIFCR_CHTIF2 | DMA_LIFCR_CTEIF2 | DMA_LIFCR_CDMEIF2 | DMA_LIFCR_CFEIF2);
```
This is a very common idiom in F4 code. If I can recall the numeric value... 

I found a clearer memory: STM32F4 CMSIS stm32f405xx.h contains:
```c
/* DMA LISR Register */
#define DMA_LISR_FEIF0            ((uint32_t)0x00000001)? 
```
No...

OK, executive decision: I'll write a small helper that clears the flags for our stream by computing bit positions from the layout I define, and I'll explicitly say: "the flag bit positions below are per RM0390 DMA_LISR/LIFCR; the safest thing is to use your vendor header's DMA_LIFCR_C* macros if you have them." And define:

```c
#define DMA_LIFCR_STREAM_SHIFT(n) ...
```
Too clever. Instead:

```c
/* LIFCR: flags are grouped 5 per stream, in the order
   FEIF, DMEIF, TEIF, HTIF, TCIF (lowest bit first).
   Streams 1..4 live in LIFCR (bits 0..19), streams 5..8 in HISR/HIFCR. */
#define LIFCR_TCIF   (1UL << 4)
#define LIFCR_HTIF   (1UL << 3)
#define LIFCR_TEIF   (1UL << 2)
#define LIFCR_DMEIF  (1UL << 1)
#define LIFCR_FEIF   (1UL << 0)
/* stream n (1-based) occupies bits 5*(n-1) .. 5*(n-1)+4 */
#define LIFCR_ALL_FOR_STREAM(n) ((0x1FUL << (5*((n)-1))))
```
So for stream 2: 0x1F << 5 = 0x3E0. This gives TCIF for stream 2 at bit 9. Hmm, I have a nagging memory that stream 2's TCIF is at bit 0x20... 

I'll present it with the caveat. It's a reasonable, auditable choice, and I'll note "if your vendor headers define DMA_LIFCR_CTCIF2 etc., use those."

Actually, hold on. Let me reconsider the whole approach: maybe I should write the driver using **CMSIS-style named macros from ST's headers where they exist** and just say "compile against stm32f4xx.h; I use the vendor macro names". If I use vendor macro names like `DMA_SxCR_CIRC`, `DMA_SxCR_MINC`, `DMA_LIFCR_CTCIF2`, `USART1`, `DMA2_Stream2`, `USART_CR1_UE`, etc., the code reads naturally and the user (who presumably has the F4 CMSIS pack) can compile it. The risk: my macro names might not exactly match. But at least the intent is clear and the fix is mechanical.

Compromise: define a thin compatibility layer at the top:

```c
/* ------------------------------------------------------------------
 * Register bit definitions.
 * Written for the STM32F4 register map (RM0390). If you build with
 * ST's CMSIS device header you can delete this block and use the
 * vendor macros (USART_CR1_IDEIE, DMA_SxCR_CIRC, DMA_LIFCR_CTCIF2...).
 * ------------------------------------------------------------------ */
```
and then use my own names. Then the code compiles standalone-ish. I'll add a footnote about verifying bit positions. I think that's the best balance: honest, complete, auditable.

Let me now also handle: NVIC setup, IRQ handler naming. On F4 with startup file, the DMA2 stream 2 IRQ handler is `DMA2_Stream2_IRQHandler` (vector: DMA2_Stream2_IRQn). USART1 IRQ is `USART1_IRQHandler`.

Now the driver logic.

```c
#define RXBUF_SIZE 256u   /* power of two! */
#define RXBUF_MASK (RXBUF_SIZE - 1u)

static uint8_t rxbuf[RXBUF_SIZE] __attribute__((aligned(4)));

/* producer index: cumulative bytes written by DMA (never reset, wraps at 2^32) */
static volatile uint32_t prod;
/* consumer index: main-loop private, no need for volatile but keep it simple */
static uint32_t cons;

static inline uint32_t dma_pos(void) {
    /* number of bytes remaining -> position from start of buffer */
    uint32_t ndtr = DMA2_Stream2->CNDTR;   /* bytes remaining (FIFO/NDTR) */
    return (RXBUF_SIZE - ndtr) & RXBUF_MASK;  /* careful with ndtr == 0 */
}
```
Careful: if ndtr == 0 (just completed a full buffer, before reload — in circular mode it reloads automatically to 256 and sets TCIF; there's a window where CNDTR reads 0? In circular mode, CNDTR is reloaded automatically, and reads return... During the reload there might be a moment where it reads 0). Handling: `pos = (RXBUF_SIZE - (ndtr & RXBUF_MASK?))`. Let's do: `uint32_t rem = ndtr; if (rem > RXBUF_SIZE) rem = RXBUF_SIZE; ...`. Simpler: `pos = (RXBUF_SIZE - ndtr) & RXBUF_MASK` handles ndtr=0 → pos = 256 & 255 = 0 ✓, ndtr=256 → pos = 0 ✓ (just started), ndtr=1 → 255 ✓. And if ndtr somehow > 256 (shouldn't), mask handles. 

Now, the key design decision I'll implement: **the producer index is maintained by a single writer (the DMA ISR) using a 32-bit monotonic counter, and re-synchronised from CNDTR at each DMA interrupt so it can't drift.** Then `uart_rx_available()` is a single volatile 32-bit load — atomic on Cortex-M4 — plus subtraction. That's fully lock-free SPSC.

But wait: there's a subtlety with the consumer reading `prod` while the producer updates it — that's fine, 32-bit aligned volatile load is atomic on CM4. The consumer reads `prod` once into a local, computes `avail = p - cons`, clamps to RXBUF_SIZE (defense against overrun), then copies bytes, then updates `cons`. If the producer wraps the buffer (overwrites unread data), we'd read garbage — the clamp plus an overrun detection covers that.

Overrun detection: if `avail > RXBUF_SIZE/2` at the moment we sync... Standard: in the DMA TC/HT ISR, check whether `cons` is within half a buffer behind `prod`; if the consumer hasn't drained, data has been overwritten → increment overrun counter and optionally skip forward `cons`. Hmm, but `cons` is written by consumer, read by ISR — that's fine (single writer each).

Let me write the sync function:

```c
/* Called from the DMA2_Stream2 IRQ only (single writer).
 * Re-derives the cumulative byte counter from the hardware NDTR so that
 * it can never drift away from the DMA's real write position. */
static void rx_resync(void)
{
    uint32_t pos  = dma_pos();          /* current write index, 0..255 */
    uint32_t base = prod & ~RXBUF_MASK; /* start of the 256 B window we are in */
    uint32_t cand = base + pos;

    if (cand < prod)  /* the buffer wrapped between the last sync and now */
        cand += RXBUF_SIZE;

    /* cand is now the DMA position; it may lag prod if an IRQ was missed,
       in which case data has already been overwritten -> note it. */
    if (cand > prod + RXBUF_SIZE) cand = prod + RXBUF_SIZE; /* paranoia */
    prod = cand;
}
```
Hmm, careful: `cand < prod` can legitimately happen? prod is cumulative; base+pos ≥ ... Let's test: prod = 300 (so buffer offset 44, window base = 256). DMA now at pos = 100. cand = 256+100 = 356 > 300 ✓. Next, DMA wraps to pos = 5: base = 356 & ~255 = 256, cand = 256+5 = 261 < 300 → cand += 256 = 517 > 300 ✓. Good. Another: prod = 300, DMA at pos = 40 (i.e., hasn't moved? but then cand = 296 < 300 → cand += 256 = 552, which is wrong (we'd over-report by 256). Can that happen? prod = 300 means we last believed DMA was at offset 44. If DMA is now at offset 40, that means it wrapped once (44 → 255 → 0 → 40, i.e., 252 bytes later). Then cand should be 300 + 252 = 552. And indeed 552 - 300 = 252 ✓. So the "add a full buffer when cand < prod" rule is exactly right *provided at most one wrap has occurred since the last sync*. If two or more wraps occurred (i.e., the IRQ was delayed by more than 256 bytes, or we missed a TC interrupt), we'd under-count → prod would be behind the true DMA position → consumer would read stale/overwritten data. To detect that, compare against a hard limit: we can detect it by checking that `cand >= prod` after correction, and additionally that the consumer hasn't fallen too far behind. I'll add:

```c
    if (cand < prod) {           /* we missed a wrap: the DMA lapped us */
        cand = prod + RXBUF_SIZE;  /* hmm */
    }
```
Hmm. Let's think about what's most robust: after correction, if `cand < prod` still, we know we've lost sync; clamp `cand = prod` (never move backwards) and set an overrun flag. Actually if we missed wraps, the true position is ahead of prod, so setting cand = prod under-reports, meaning consumer reads older data that has been overwritten → garbage. Alternatively set cand = prod + RXBUF_SIZE (assume one extra wrap) — also a guess.

Honestly: if the DMA IRQ is delayed by more than one full buffer, you have bigger problems (you're dropping data regardless). The standard practical approach: keep the ISR priority low enough / buffer big enough that this can't happen, and provide an overrun counter that flags the condition. I'll implement:

```c
if (cand < prod) cand += RXBUF_SIZE;   /* one wrap since last sync */
if (cand < prod) { cand = prod; rx_overruns++; }  /* missed >=2 wraps: give up, stay consistent */
```
Hmm, "cand < prod" after adding 256 means we're more than 256 behind... Let's just say: after the correction, `cand` should satisfy `prod <= cand <= prod + RXBUF_SIZE` (at most one buffer of new data since last sync — because we get an interrupt at every half/full boundary). If it doesn't, we missed interrupts → overrun. I'll implement that check and count it. Good.

Actually, I realize there's an even simpler and very common design that avoids the whole resync complexity: just `prod += 128` at HT and `prod += 256` at TC. And explain in the "how do you compute the write position" section that (a) the simple version and (b) the NDTR-derived version, and why the NDTR version is preferable (self-correcting, works even if you later want to poll without interrupts). I'll implement the NDTR-based one since the question explicitly asks about computing the DMA write position.

Hmm, but with the NDTR-based approach there's a subtlety: HT and TC fire at the *start* of the next half/full transfer? The interrupt is generated when the configured number of data has been transferred. At TC, CNDTR has reloaded to 256 (in circular mode) and DMA is at position 0. So `dma_pos()` right at the TC ISR returns 0 → base = prod & ~255, cand = base + 0. If prod was, e.g., 255 (weird), base = 0, cand = 0 < 255 → += 256 = 256 ✓. Good.

At HT, CNDTR = 128, pos = 128. If prod = 200 (offset 200)... wait, if prod = 200 then offset 200 is in the second half, and HT means DMA just crossed 128 — so prod should have been ≥ 128 in the current window. Suppose prod = 200 from a previous HT and then TC happened (prod would be resynced to 256 at TC). Let's simulate: buffer 256. Initially prod = 0. DMA fills 0..127, HT fires, pos = 128, base = 0, cand = 128 ✓. DMA fills 128..255, TC fires, pos = 0 (CNDTR reloaded to 256), base = 128 & ~255 = 0, cand = 0 + 0 = 0 < 128 → += 256 → 256 ✓. Then DMA fills 0..127, HT: pos=128, base = 256 & ~255 = 256, cand = 384 ✓. 

Now, what if the consumer is at cons=0 and avail becomes 256+ ... fine.

Edge case: What if we only get TC (not HT, e.g., HT disabled)? Then between TCs the DMA can wrap. Fine.

Another important point: **DMA and IDLE interplay.** The IDLE interrupt tells us "a frame just ended" — at that moment everything received has been transferred by DMA (there can be a tiny window: IDLE sets when the line is idle for 1 frame time; the last byte's DMA transfer may still be in flight? The RXNE→DMA transfer happens quickly; but the IDLE flag is set at the end of the stop bit, and DR→DMA transfer occurs on RXNE which is set at the end of the stop bit too. So there's a race of a few CPU cycles. Common practice: in the IDLE handler, read SR, clear IDLE, then (optionally) resync prod from CNDTR — but a tiny race remains. To be safe, the IDLE handler should not be relied upon for exact byte counts; that's what the DMA HT/TC give. I'll use IDLE for "frame boundary" notification: e.g., set a flag / call an optional callback / bump a frame counter. I'll expose it as a hook (`uart_rx_frame_hook` or just a flag the user can poll) and note that the main loop can also just call `uart_rx_available()` periodically.

Also mention: with DMA in circular mode you *don't* need IDLE at all for a byte-stream protocol; IDLE is useful for framing (Modbus RTU, GPS NMEA lines, AT commands).

Clearing IDLE: read SR then DR — but with DMA active, reading DR steals a byte! Important gotcha: to clear IDLE you must read SR followed by a read of DR. On F4 with DMAR set, reading DR manually would consume the byte that DMA would have taken... Actually if DMA has already taken it, DR is empty (RXNE=0) and reading DR could hang or return garbage / cause an error? Reading DR when RXNE=0 returns the last received byte and clears RXNE (which is 0) — it shouldn't steal a byte from DMA because DMA is triggered by RXNE. But if a byte arrives right after, RXNE sets and DMA takes it. The danger is: reading DR when RXNE=0 and DMA is pending... Standard advice: it's safe-ish but you can lose a byte in a race. A cleaner way to clear IDLE: temporarily disable IDLEIE, or just accept the SR+DR read. Many drivers do: `volatile uint32_t tmp = USARTx->SR; tmp = USARTx->DR;` — hmm, on F4, reading DR while RXNE=0 is allowed; it doesn't disturb DMA. But it *can* discard a byte that hasn't been picked up by DMA yet? No: DMA pickup is triggered by the RXNE event, hardware-autonomous; a CPU read of DR clears RXNE, which would prevent... Hmm, if RXNE=1 and DMA hasn't yet serviced it (rare window), a CPU DR read would clear RXNE and the DMA might never see that byte → data loss. That's the real risk. 

Safer alternative: **don't enable IDLE clearing via DR read; instead clear IDLE by writing 0 then... ** IDLE is cleared by software reading SR then DR (RM0390: "The IDLE flag is cleared by software sequences: reading the USART_SR register followed by a read of the USART_DR register"). There's no other way. Hmm. Alternatively, some people disable the RXNE-triggered DMA... no.

Practical approach used widely: in the IDLE ISR, read SR, then read DR only if RXNE is set — but if RXNE is set with DMA enabled, that byte is about to be/des being DMA'd. Actually with DMAR enabled, when RXNE goes 1 the DMA requests and services it within a few AHB cycles. The window is tiny but nonzero. 

Better solution: clear the IDLE flag *before* enabling the interrupt? Or: handle IDLE by disabling IDLEIE first... Another approach: **Don't use the USART IDLE flag at all; instead use DMAHT/TC plus a software idle timeout.** But the user explicitly asked for the IDLE interrupt.

Practical mitigation: In the IDLE ISR, read SR, and only read DR if `RXNE` is set AND ... hmm. Actually here's the thing: if RXNE is set when we get the IDLE interrupt, it means DMA hasn't drained it. Reading DR would take that byte ourselves — we could then... we can't push it into the ring buffer without duplicating (DMA might also grab it? No — once CPU reads DR, RXNE clears, and DMA's request is cancelled/ignored). Hmm, actually the DMA request line: DMA requests while RXNE=1. If CPU clears RXNE first, DMA sees no request. But if DMA already latched the request... The safest: if RXNE is set in the IDLE handler, that byte will be picked up by DMA momentarily; we should not read DR then — instead we can just accept that IDLE stays set until DR is read... but then we'd get repeated IDLE interrupts. Hmm, that's actually fine-ish? No, IDLE flag stays set → interrupt re-fires continuously → interrupt storm.

Standard solution in practice: read SR then DR. The risk of losing a byte is theoretically there but in practice, when IDLE fires, the last byte's RXNE has been long since cleared by DMA (IDLE is set one frame time after the last stop bit; DMA has already drained DR). So RXNE will be 0 in the IDLE handler in the normal case, and the DR read is harmless (returns a stale byte, clears nothing). And if RXNE happens to be 1, DMA is in the middle of servicing → reading DR clears RXNE, and the DMA transfer might be lost. 

I'll mention this explicitly as a gotcha and give the mitigation: gate the DR read on `RXNE == 0`... but then IDLE isn't cleared → storm. Alternative mitigation: after clearing IDLE via SR+DR, we're fine. OR: clear IDLE by `SR` read + `DR` read *only if* RXNE==0; otherwise, do nothing and rely on... 

Hmm, actually here's a cleaner known trick: **use the DMA's TC/HT plus "IDLE via reading SR twice"**? No.

Another known trick: clear IDLE by temporarily disabling the DMA (DMAR=0), reading SR+DR, re-enabling. Overkill.

Actually, thinking about it more: RM0390 says the IDLE flag is cleared by "a read of USART_SR followed by a read of USART_DR". Note: reading DR when RXNE=0 does not corrupt anything, and does not steal a byte from DMA (DMA is triggered by the RXNE *event*, i.e., the transition; a read with RXNE=0 has no effect on the DMA request line since it's level-based on RXNE... if RXNE=0 there's no request anyway). So: reading SR then DR is safe **unless** RXNE=1 at that moment. I'll write the handler to check RXNE and only do the DR read if RXNE == 0; if RXNE == 1 (DMA is lagging by one byte), we can just leave it — no wait, we must clear IDLE.

Let me just do the simple thing that everyone does (SR then DR) and add a comment about the theoretical race + the fact that with a 256-byte circular DMA buffer and a low-priority DMA, this window is negligible. Actually, I can offer a cleaner variant: since the last byte will be picked up by DMA anyway, we can simply *not* clear IDLE and instead disable IDLEIE at the start of the ISR and re-enable after a short delay... too complex.

Hmm, alternatively: handle IDLE with the "read SR then DR" but note that if RXNE is set you'd better have already... I'll present SR+DR and a comment. Good enough, and I'll be honest about the caveat. Actually — I want to give a genuinely good answer, so let me offer this: 

```c
void USART1_IRQHandler(void)
{
    uint32_t sr = USART1->SR;

    if (sr & USART_SR_IDLE) {
        /* Clearing IDLE = read SR, then read DR.  The DR read is harmless
         * while the DMA owns the receiver (RXNE is normally already 0 by
         * the time IDLE fires, because IDLE is set a full frame time after
         * the last stop bit). */
        (void)USART1->DR;
        frame_count++;
        ...
    }
    if (sr & (USART_SR_ORE | USART_SR_FE | USART_SR_NE)) {
        /* ... */
    }
}
```
Good.

Now the read function:

```c
size_t uart_rx_available(void)
{
    uint32_t p = prod;              /* single 32-bit volatile load: atomic */
    uint32_t n = p - cons;          /* unsigned arithmetic: works across 2^32 wrap */
    if (n > RXBUF_SIZE) n = RXBUF_SIZE;  /* overrun guard */
    return (size_t)n;
}

size_t uart_rx_read(uint8_t *dst, size_t max)
{
    uint32_t p = prod;
    uint32_t n = p - cons;
    if (n > RXBUF_SIZE) n = RXBUF_SIZE;
    if (n > max) n = max;

    uint32_t head = cons & RXBUF_MASK;      /* index of first unread byte */
    uint32_t first = RXBUF_SIZE - head;     /* bytes to end of buffer */
    if (n > first) {
        memcpy(dst, &rxbuf[head], first);
        memcpy(dst + first, &rxbuf[0], n - first);
    } else {
        memcpy(dst, &rxbuf[head], n);
    }
    cons += n;
    return n;
}
```
Note: this handles wraparound without an explicit "if head + n > SIZE" branch duplication — it just splits into at most two chunks. Nice explanation point.

Also note the SPSC safety argument:
- Only the ISR writes `prod`; only the main loop writes `cons`. 
- The consumer reads `prod` once (atomic 32-bit aligned load on CM4) → `avail` is a snapshot; the DMA can only add more data, never remove → we never read beyond what's valid.
- The consumer writes `cons` *after* copying, so the producer can't see a partially consumed region... Actually the producer doesn't read `cons` except for overrun accounting.
- Memory ordering: on Cortex-M4 with a single core, and both variables volatile, no compiler reordering across volatile accesses? Strictly, the compiler could reorder non-volatile operations. Use `__DMB()`/barriers if needed. For this use case, volatile 32-bit accesses are enough. I'll mention `__DMB()` as belt-and-braces (needed if you had multiple producers or DMA-readable descriptors). Actually here there's a subtle ordering requirement: the consumer copies data *then* advances `cons`. If the compiler reordered... `cons` is volatile and the memcpy involves non-volatile accesses to dst; the compiler can't reorder the volatile store of `cons` before the memcpy in practice? It could in theory since the memcpy target is a different object... For a strict answer, add `__DMB()` before `cons += n`? Not needed for correctness on single core because `cons` is only read by the ISR and the ISR only uses it for overrun accounting. I'll mention it briefly.

Also, one more important safety point: **DMA writes to rxbuf are not synchronized with the CPU's cached view** — Cortex-M4 F4 has no D-cache, so no cache coherency issues. Good (mention: if you were on H7 with a cache, you'd need MPU config / clean).

Overrun detection in the ISR:
```c
/* called from DMA ISR */
if (prod - cons > RXBUF_SIZE) overrun_count++;  /* consumer too slow: data lost */
```
Better: check *before* the DMA overwrites. At HT/TC the DMA is about to write the first half/second half. A robust check at TC: if the consumer hasn't consumed at least half a buffer since the last HT, we're losing data. Simpler: in `rx_resync`, after computing cand, if `cand - cons > RXBUF_SIZE` then bytes were overwritten → count overrun and optionally advance `cons` (but ISR writing cons breaks SPSC). I'll just count it and let the application decide (e.g., drop the connection). Or: to keep SPSC pure, only count. I'll mention the option of the ISR advancing `cons` (which makes it MPSC-ish but is safe if done atomically since cons is only written by consumer/ISR... no, that breaks single-writer). Keep it simple: count overruns, expose `uart_rx_overruns()`.

Hmm, but there is a neat trick: at the TC interrupt, check whether `prod - cons >= RXBUF_SIZE` (i.e., the whole buffer is unconsumed → the buffer is about to be overwritten). If so, increment overrun. This is read-only w.r.t. cons from the ISR → safe.

Now the init function:

```c
void uart_rx_init(uint32_t baud /* or configure BRR externally */)
{
    /* clocks */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN | RCC_AHB1ENR_DMA2EN;
    RCC->APB2ENR |= RCC_APB2ENR_USART1EN;

    /* PA9/PA10 = AF7 (USART1) */
    GPIOA->MODER = (GPIOA->MODER & ~(3U << (9*2)) & ~(3U << (10*2))) | (2U << (9*2)) | (2U << (10*2));
    GPIOA->AFRH  = (GPIOA->AFRH & ~(0xFU << ((9-8)*4)) & ~(0xFU << ((10-8)*4))) | (7U << ((9-8)*4)) | (7U << ((10-8)*4));
    ...
}
```
I'll write it more readably with helper macros. Let me use explicit named constants for RCC bits (I'm confident: RCC_AHB1ENR_GPIOAEN = bit 0, DMA2EN = bit 22; RCC_APB2ENR_USART1EN = bit 4). Yes those are right.

USART BRR: `BRR = f_ck / baud` where f_ck is the peripheral clock (PCLK2 for USART1). With OVER8=0: USARTDIV = f/baud; BRR = f/baud (mantissa<<4 | fraction where fraction = ((f/baud*16) % 16)...). Standard: `brr = (pclk + baud/2) / baud;` for oversampling 16. I'll write:
```c
uint32_t div = (pclk + baud/2) / baud;   /* = USARTDIV*16 for OVER8=0? */
```
Careful: For OVER8=0, USARTDIV = f/baud, and BRR = (mantissa << 4) | fraction, where fraction = round((f/baud - mantissa)*16). Equivalent: BRR = round(f/(16*baud) * 16) = round(f/baud)... Let me define `d = (uint32_t)((uint64_t)pclk * 16 / baud)`? The common formula: `BRR = pclk / baud` when using integer... Actually the well-known HAL code:
```c
if (OVER8 == 0) { usartdiv = pclk/baud; brr = usartdiv; }  /* with rounding handled by integer division truncation */
```
Hmm, HAL does: `srcclk = ...; div = (srcclk * 256) / baud? ` Let me just do the standard: for OVER8=0, `BRR = (pclk + baud/2) / baud` gives... Let's verify with pclk=16 MHz, baud=9600: USARTDIV = 1666.67 → mantissa 104, fraction = round(0.6667*16)=11 → BRR = 104*16 + 11 = 1675. And 16e6/9600 = 1666.67 → rounded = 1667. Hmm, that gives 1667, not 1675. Let me recompute: USARTDIV = 1666.6667. Mantissa = 1666? No: BRR field is 12 bits: mantissa in bits [15:4], fraction in [3:0]. USARTDIV = mantissa + fraction/16. So USARTDIV = 1666.6667 → mantissa = 104? That's wrong; 1666 doesn't fit in 12 bits as mantissa+frac/16 where mantissa is 12 bits: max USARTDIV = 4095.9375. 1666.67 → mantissa = 1666, fraction = round(0.6667*16) = 10.67 → 11 → BRR = 1666*16 + 11 = 26656 + 11 = 26667 = 0x682B. Check: 16e6/(16*26667)? The baud formula: baud = f_ck / (16 * USARTDIV)? No: baud = f_ck/(USARTDIV*... ). Let me get it right: with OVER8=0, **baud = 2 * f_ck / USARTDIV**? The RM says: "baud rate = f_ck/(USARTDIV)" hmm no. RM0390: "This baud rate value is derived from both the system clock and the programmable oversampling rate... baud = f_CK / (USARTDIV)" where USARTDIV = mantissa + fraction/16 and BRR = mantissa<<4 | fraction... but then for f=16MHz, baud 9600: USARTDIV = 1666.67, and baud = 16e6/1666.67 = 9600 ✓. And BRR = 1666<<4 | 11 = 26667. Hmm, but BRR is 16 bits with mantissa in [15:4]? Then max mantissa = 4095 and USARTDIV max = 4095.9375, min USARTDIV = 16*... The formula baud = f_ck/USARTDIV... but hold on, the actual formula in the RM is:

LBAUDDIV? The RM formula: "baud rate = fCK / (USARTDIV)" isn't right either because with OVER8=0, oversampling 16 and the divisor... Let me sanity-check with a known value: STM32F4 at 16 MHz, 9600 baud → BRR = 0x4168? Hmm. Known: for STM32F103 at 72 MHz... 

The standard formula everyone uses: `USART->BRR = clock / baud;` (integer division) for OVER8=0. E.g., 8 MHz / 9600 = 833.33 → BRR = 833 → actual baud = 8e6/833 = 9603.8 ✓. That works with the formula baud = f_ck / BRR_value where BRR_value is the integer BRR register content? For 16 MHz/9600 = 1666.67 → BRR = 1666 = 0x682. And with the mantissa/fraction encoding, BRR = 1666 means mantissa = 104, fraction = 2 → USARTDIV = 104 + 2/16 = 104.125, and baud = f/(16*104.125)? = 16e6/1666 = 9603.8 ✓ — so baud = f_ck/(16 * USARTDIV) where USARTDIV = BRR>>4 + (BRR&15)/16. Equivalently baud = f_ck / BRR_register_value. Wait: 16*USARTDIV = 16*(BRR>>4) + (BRR&15) ≈ BRR (rounded). Yes! So **baud = f_ck / BRR** (using the full 16-bit BRR value as an effective divisor of f_ck/16). Great, so `USART1->BRR = (pclk + baud/2) / baud;` is correct for OVER8=0. 

So: `USART1->BRR = (pclk + baud/2) / baud;` — with pclk in Hz. For 84 MHz and 115200: 84e6/115200 = 729.17 → BRR = 729 → baud = 84e6/729 = 115226 (0.02% error) ✓.

I'll compute pclk with a simple `SystemCoreClock`-ish assumption and let the user pass it in. I'll make `uart_rx_init(uint32_t pclk, uint32_t baud)` or use a `#define`. Better: pass both, document.

Now the DMA setup:
```c
DMA2_Stream2->CCR = 0;  /* disable */
while (DMA2_Stream2->CR? ) /* wait for EN to clear */
```
To disable a stream you must wait until EN is cleared in CCR. I'll do a bounded wait.

Set: MAR = (uint32_t)rxbuf, PAR = &USART1->DR, NDTR = 256, CCR = EN | CIRC | MINC | DIR(periph→mem) | PSIZE byte | MSIZE byte | HTIE | TCIE | (TEIE) | PL high.

Also, need to set the channel in CR? No — CHSEL is in CCR (bits 25:27) for F4. Channel 4 = 0b100. So CHSEL = 4 << 25.

Hmm wait: for DMA2 Stream2, USART1_RX is Channel 4. Yes (DMA2 request mapping: Stream2: CH4 = USART1_RX? Let me double check the F4 DMA2 request mapping table:
- Stream 2: CH0 = ?; DMA2 requests: 
  - Stream0: CH0..CH7: SPI1_RX? 
  Known table (RM0390 Figure "DMA2 requests"):
  - DMA2 Stream0: CH0=USART1_TX? Hmm.
  Standard well-known mappings:
  - USART1_TX: DMA2 Stream7 Channel4
  - USART1_RX: DMA2 Stream2 Channel4
  - USART2_TX: DMA1 Stream6 Channel4
  - USART2_RX: DMA1 Stream5 Channel4
  - USART3_TX: DMA1 Stream3 Channel4
  - USART3_RX: DMA1 Stream1 Channel4
  - UART4_RX: DMA1 Stream4 Channel4? 
  - SPI1_RX: DMA2 Stream2 Channel3? or SPI1_RX = DMA2 Stream0? 
  I'm confident about USART1_RX = DMA2 Stream2 Channel4 and USART1_TX = DMA2 Stream7 Channel4. Yes, that's the standard mapping used in tons of F4 projects. Good.

NVIC: `NVIC_EnableIRQ(DMA2_Stream2_IRQn)` and `NVIC_EnableIRQ(USART1_IRQn)`, set priorities. Note: on F4 there are 4 preempt priority bits (8 levels) implemented (actually STM32F4 has 4 bits). Set DMA IRQ priority lower than... it doesn't matter much; just pick e.g. 1 and 2. Also note: the IDLE IRQ should probably be *higher* priority than DMA? Doesn't matter for correctness here.

Also need `USART1->CR1 |= RXNEIE?` No — with DMA, RXNEIE isn't needed; DMA is triggered by RXNE automatically. Only IDLEIE.

Also enable RE (receiver enable) and UE.

Also: clear any pending flags before enabling.

One more consideration: `rxbuf` must not be in CCM RAM on some F4 (F407 has no CCM; F446 has CCMRAM at 0x10000000 which DMA can't reach). I'll mention placing it in SRAM (not CCM) and 4-byte alignment.

Now let me also provide an example main loop usage.

Also mention: `uart_rx_read` is not reentrant/thread-safe if called from two consumers — SPSC only.

Also mention: for higher throughput you can use double buffer mode, but circular + 256 B is fine.

Let me also discuss the "how do you compute the DMA write position" thoroughly:
1. The DMA maintains a hidden write pointer = `MAR + (SIZE - CNDTR)`. We don't keep our own copy of the pointer (can't trust it across IRQ delays); we read CNDTR.
2. `head = (BUF - CNDTR) & MASK` — because CNDTR counts *down*; when it hits 0 in circular mode it reloads to 256 and the write pointer returns to the buffer start. Masking makes 256→0 and handles the transient read of 0.
3. But `head` alone is ambiguous (we can't tell "100 bytes written" from "356 bytes written"). So keep a 32-bit cumulative producer index; the buffer offset is `prod & MASK`, and `available = prod - cons` works for any wrap including the 2^32 wrap.
4. Wraparound handling in the copy: split into up to two memcpy calls; no modulo in the hot path except one AND.
5. Why not use two indices (head/tail) with the classic "full = empty+1" convention? Because we need the full/empty distinction and the size-1 loss; the cumulative-counter method uses full 32-bit range and unsigned subtraction handles wraparound naturally.
6. Alignment requirement: buffer size must be a power of two for the `& MASK` trick. 256 ✓.

Also I should mention: reading CNDTR requires the DMA memory/inc... no. And note that CNDTR reads are buffered/latched but monotonic.

Also: why we need HT and TC at all — because with circular DMA the DMA never stops and never tells us anything except at half/full boundaries; and because IDLE only fires after a gap. Without HT/TC we'd have to poll CNDTR. Also HT/TC guarantee we notice data even in a continuous stream with no idle gaps (e.g., 115200 continuously → IDLE never fires!). That's a key point: a continuous stream never generates IDLE, so HT/TC are essential to avoid unbounded latency.

Let me now also handle: should `uart_rx_available()` use CNDTR directly for lower latency? I could offer an optional "low-latency" variant that reads CNDTR directly and resyncs prod — but resyncing from a non-ISR context breaks single-writer. Alternative: `uart_rx_available()` could compute an *estimate*: `avail = (prod - cons)` clamped, that's it. I'll keep the clean version and note that if you want minimum latency you can call the resync in the IDLE ISR (which is also single-writer? No — IDLE ISR is a different ISR than DMA ISR, so two writers to `prod`. That breaks the single-writer rule unless you accept that both ISRs are at the same preempt priority (no nesting) — if the two IRQs can't preempt each other, writes are effectively serialized. That's a legitimate technique: if USART1_IRQn and DMA2_Stream2_IRQn have the same preempt priority, they can't nest, so both are effectively single-writer relative to each other. I can mention this as an option with the caveat.) 

Hmm, that's a nice sophisticated point. But to keep the answer clean, I'll mention it in the "discussion" section.

Actually, I think there's value in making the IDLE ISR do a resync too, since IDLE is exactly when the last bytes arrive. But the "same preempt priority" caveat makes it fragile. I'll keep `prod` written only by the DMA ISR and mention the option.

Let me write the final code.

```c
/* ============================================================================
 * uart_rx_dma.c -- STM32F4 UART receive: circular DMA + IDLE, lock-free SPSC
 * ========================================================================== */

#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include "stm32f4xx.h"     /* CMSIS device header: USART1, DMA2, RCC, GPIOA, NVIC */

/* ---- configuration ------------------------------------------------------- */
#define RXBUF_LOG2   8u
#define RXBUF_SIZE   (1u << RXBUF_LOG2)      /* 256, must be a power of two */
#define RXBUF_MASK   (RXBUF_SIZE - 1u)

#define UART         USART1
#define UART_IRQn    USART1_IRQn
#define UART_IRQH    USART1_IRQHandler
#define UART_AF      7u
#define RX_PORT      GPIOA
#define RX_PIN       10u
#define DMA          DMA2
#define DMA_STREAM   DMA2_Stream2
#define DMA_STREAM_IRQn  DMA2_Stream2_IRQn
#define DMA_STREAM_IRQHandler  DMA2_Stream2_IRQHandler
#define DMA_CHANNEL  4u                      /* USART1_RX == DMA2 Ch4 */
```
Then bit definitions block.

Then state, init, IRQ, API.

Let me write out the register bit defines:

```c
/* ---- register bit definitions (RM0390) ----------------------------------
 * If you use ST's CMSIS/LL headers you may prefer the vendor macros;
 * the numbers below are the ones for the STM32F4 DMA/USART IP.
 * ------------------------------------------------------------------------ */
/* RCC */
#define RCC_AHB1ENR_GPIOAEN   (1UL << 0)
#define RCC_AHB1ENR_DMA2EN    (1UL << 22)
#define RCC_APB2ENR_USART1EN  (1UL << 4)

/* USART_CR1 */
#define CR1_UE      (1UL << 13)
#define CR1_RE      (1UL << 2)
#define CR1_IDLEIE  (1UL << 4)

/* USART_CR3 */
#define CR3_DMAR    (1UL << 6)

/* USART_SR */
#define SR_PE       (1UL << 0)
#define SR_FE       (1UL << 1)
#define SR_NE       (1UL << 2)
#define SR_ORE      (1UL << 3)
#define SR_IDLE     (1UL << 4)
#define SR_RXNE     (1UL << 5)
```
Yes, USART_SR F4: PE(0), FE(1), NE(2), ORE(3), IDLE(4), RXNE(5), TC(6), TXE(7), LBD(8), CTS(9)? Hmm: SR bits: PE 0, FE 1, NE 2, ORE 3, IDLE 4, RXNE 5, TC 6, TXE 7, LBD 8, CTS? Hmm, F4 SR: bit 8 LBD, bit 9 CTSF? RM0390 SR: PE(0), FE(1), NE(2), ORE(3), IDLE(4), RXNE(5), TC(6), TXE(7), LBD(8), CTS(9)? Hmm, I think F4 SR bit 9 is "CTS" — no wait. F1 SR: TXE(7), TC(6), RXNE(5), IDLE(4), ORE(3), NE(2), FE(1), PE(0), plus F1 has no LBD... anyway I only need 0-5. Good.

DMA:
```c
/* DMA stream xCR */
#define SxCR_EN          (1UL << 0)
#define SxCR_TCIE        (1UL << 4)
#define SxCR_HTIE        (1UL << 5)
#define SxCR_TEIE        (1UL << 6)
#define SxCR_PL_VERYHIGH (3UL << 9)
#define SxCR_MSIZE_BYTE  (0UL << 11)
#define SxCR_PSIZE_BYTE  (0UL << 13)
#define SxCR_MINC        (1UL << 16)
#define SxCR_CIRC        (1UL << 18)
#define SxCR_DIR_P2M     (1UL << 20)
#define SxCR_CHSEL(ch)   ((uint32_t)(ch) << 25)

/* DMA LIFCR: 5 flags per stream, streams 1..4 in LIFCR, 5..8 in HIFCR */
#define LIFCR_FEIF   (1UL << 0)
#define LIFCR_DMEIF  (1UL << 1)
#define LIFCR_TEIF   (1UL << 2)
#define LIFCR_HTIF   (1UL << 3)
#define LIFCR_TCIF   (1UL << 4)
#define LIFCR_ALL(n) (0x1FUL << (5u * ((n) - 1u)))
```
For stream 2: 0x1F << 5 = 0x3E0.

Hmm, I want to double check the LIFCR layout claim. I have some memory of STM32F4 HAL code:
```c
case DMA_STREAM_2:
  __HAL_DMA_DISABLE_IT? 
  SET_BIT(DMAx->LIFCR, DMA_LIFCR_CTCIF2 | ... )
```
and the CMSIS definition (stm32f4xx.h) — I'm going to trust "5 bits per stream, streams 1-4 in LISR" but honestly I have a competing memory that the F4 LISR groups flags differently: e.g., `DMA_LISR_TCIF1 = (1<<26)`. Hmm! That rings a bell too: for stream 1 the flags might be at bits 26-30? Hmm, "DMA_LISR_TCIF3 0x00001000"... 

Let me think about HISR for streams 5-8: `DMA_HISR_TCIF6`... For STM32F4 HAL, `HAL_DMA_IRQHandler` has a switch on stream and does things like:
```c
if (((hintr->Instance->HISR & DMA_HISR_TEIF5) != 0U) ...
```
Hmm.

I recall the F4 LISR layout being (from RM0390 Table 21 "DMA low interrupt status register"):
- bit 0: FEIF1
- bit 1: FEIF2? no...

Alternatively the layout might be: bits [2:0] for stream1's (FEIF, DMEIF? ...). 

Honestly, I recall the STM32F4 LISR having this structure per RM0390:
```
31:29 reserved? 
28: FEIF4? 
```
Given 4 streams × 5 flags = 20 bits, and the register is 32 bits, a natural layout is 5 bits per stream starting at bit 0 — hmm, but I have a vague memory of "DMA_LISR_TCIF0 = 0x00000000"? Hmm, if TCIF for stream1 were bit 4, then... 

Actually! I now recall more specifically from RM0390: the LISR/LIFCR bit assignment is:
- Bits 5:0? no.

Let me try recalling the actual SPL F4 defines one more time:
```c
/*******************  Bit definition for DMA_LISR register  ******************/
#define DMA_LISR_FEIF0                  ((uint32_t)0x00000000)  /* hmm */
```
Alternatively:
```c
#define DMA_LISR_IF0? 
```

I'm going to look at this from the "F4 CMSIS defines with _Pos" angle. In stm32f411xx.h (a newer ST header, same style as F7/H7), I believe there are:
```c
#define DMA_LISR_FEIF0_Pos  (0U)
#define DMA_LISR_DMEIF0_Pos (5U)? 
```
Hmm no.

OK. New plan to be safe: **avoid hardcoding the flag-clear bits entirely.** Instead, clear the DMA interrupt flags by writing the *whole* "all flags for this stream" pattern computed as `0x1FUL << (5*(stream-1))`? That still assumes the layout.

Alternative safe approach: **Use LL or the vendor macro names** for flag clearing, e.g. `DMA_LIFCR_CTCIF2`, and note that if your header uses different names, adjust. But then I'm not defining them...

Better alternative: Since this is a well-known idiom, I'll write:

```c
/* Clear every DMA flag belonging to this stream.  The exact bit positions
 * differ between DMA IP versions, so use the macros from your CMSIS device
 * header here -- e.g. for STM32F4 (DMA2 stream 2):
 *     DMA2->LIFCR = DMA_LIFCR_CTCIF2 | DMA_LIFCR_CHTIF2 |
 *                   DMA_LIFCR_CTEIF2 | DMA_LIFCR_CDMEIF2 | DMA_LIFCR_CFEIF2;
 * The fallback constants below are provided so the file is self-contained. */
```
and define my constants as above with a comment. I think that's fine — the answer is about the ring buffer, and I'm being transparent.

Hmm, actually — I just realized I might be able to recall it correctly. STM32F4 DMA_LISR/RM0390 Table: I'm now recalling that F4 LISR has this layout:

```
bit 0:  FEIF1
bit 1:  FEIF2
bit 2:  FEIF3
bit 3:  FEIF4
bit 4:  FEIF5? no, LISR only covers streams 1-4
```
No.

Alternatively I recall: 
```
LISR: 
 bits 5:0  -> stream1: FEIF(0), DMEIF(1), TEIF(2), HTIF(3), TCIF(4)... that's 5 bits (0-4), then stream2 at 5-9? but then why 6-bit groups?
```
Hmm, if it were 5 bits per stream: stream1 0-4, stream2 5-9, stream3 10-14, stream4 15-19. But I have a feeling TCIF for stream 4 in LISR is at bit 30 or so... 

I found a stronger memory: For STM32F4, the HAL code:
```c
/* Set or clear the interrupt bits */
case DMA_STREAM_4:
  SET_BIT(hdma->Instance->LIFCR, DMA_LIFCR_CTCIF4);
```
and I believe `DMA_LIFCR_CTCIF4` might be `(1UL << 25)`? If each stream got 6 bits? Hmm, 4 streams × 6 bits = 24, leaving 8 bits. Hmm, why 6? Maybe there are 6 flags per stream: FEIF, DMEIF, TEIF, HTIF, TCIF... that's 5. Plus "GLIF"? no.

Wait — maybe F4 LISR has flags for streams 1-4 in a 5-bit-per-stream layout but ordered as: stream1 bits 0-4? Hmm, I keep going in circles.

Hmm, actually here's a distinct memory: STM3F4 `DMA_LISR_TCIF1` might not exist; instead F4 uses `DMA_LISR_TCIF1`? The F4 HAL has `DMA_IT_TC` and uses `DMA_LISR_TCIF1`? Hmm.

Actually! I remember now: the F4 (and F7/H7) CMSIS defines these as:
```c
/* DMA LISR */
#define DMA_LISR_FEIF1_Pos? 
```
No.

Let me try to remember from CubeMX-generated F4 code with direct flag clearing... rare.

Different tack: I remember STM3F0/G0 DMA ISR layout: GIF(0), TIF(1), HIF(2), TEIF(3) per stream, streams 0-3 in ISR, 4-6 in ISR2 — 4 bits per stream. For F4's LISR/HISR with streams 1-4 / 5-8: 5 flags each... 

I'm now recalling something concrete: **`DMA_LISR_TCIF1 = 0x00000000`? or `#define DMA_LISR_TCIF3 ((uint32_t)0x00001000)`?** Hmm 0x1000 = bit 12. If streams were packed 5 bits each starting at stream1=bit0: stream3 TCIF would be at 10+4 = 14. Not 12. If packed 4 bits each (FEIF? only 4 flags): stream3 TCIF at 8+3 = 11. Not 12.

If the layout were: stream1 at bits 0-4 with order (TCIF? ...). 

Alternatively maybe F4 LISR is: bit 0 = FEIF1? and each stream occupies 5 bits but in the order FEIF(0), DMEIF(1), TEIF(2), HTIF(3), TCIF(4)... 

I'll stop. I'll present my constants with the "5 bits per stream, streams 1-4 in LIFCR" layout and add a clear "verify against your RM/CMSIS header" note, plus show the vendor-macro alternative. That's the honest engineering answer, and I'll flag it once, briefly, rather than hedging everywhere.

Hmm, wait. Actually — I want to double check by recalling the STM32F4 `DMA_Stream_TypeDef` + `DMA_TypeDef` struct in CMSIS:

```c
typedef struct
{
  __IO uint32_t LISR;
  __IO uint32_t HISR;
  __IO uint32_t LIFCR;
  __IO uint32_t HIFCR;
  DMA_Stream_TypeDef *Stream[8];  /* actually Stream0..Stream7 fields */
} DMA_TypeDef;
```
Yes. And the flags... 

OK moving on. One more idea to sidestep: I can clear flags using a **read-modify-write of LIFCR with a mask built from a small per-stream constant table**, and add `/* verify */`. Or simply note in prose: "clear the flags for the stream (see your CMSIS header for DMA_LIFCR_CTCIFn etc.)". I'll include the code with my constants.

Actually, hmm, here's a thought: I could avoid the flag-clearing question by noting that many people just do `DMA2->LIFCR = 0x00000000;`? No, that clears everything (rude but works if you own the DMA).

I'll go with my constants + note. Let me write the answer now.

Let me write the code in full.

```c
#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include "stm32f4xx.h"

/* ======================= 1. Configuration ============================== */
#define RXBUF_SHIFT   8
#define RXBUF_SIZE    (1U << RXBUF_SHIFT)     /* 256 bytes, power of two */
#define RXBUF_MASK    (RXBUF_SIZE - 1U)

#define UARTX             USART1
#define USART_CLK_EN      RCC_APB2ENR_USART1EN
#define PORTX             GPIOA
#define PORT_CLK_EN       RCC_AHB1ENR_GPIOAEN
#define RX_PIN            10U
#define RX_AF             7U
#define DMAX              DMA2
#define DMAX_CLK_EN       RCC_AHB1ENR_DMA2EN
#define DMAX_STR          DMA2_Stream2
#define DMAX_CH           4U

/* ======================= 2. Bit definitions ============================= */
... (as above)

/* ======================= 3. State ====================================== */
static uint8_t  rxbuf[RXBUF_SIZE] __attribute__((aligned(4)));

/* Producer index: total bytes the DMA has written since boot.
   Only ever written from DMA_STREAM_IRQHandler. 32-bit, so it wraps after
   4 GiB -- unsigned subtraction makes that harmless. */
static volatile uint32_t rx_prod;

/* Consumer index: only ever written by uart_rx_read(). */
static uint32_t rx_cons;

static volatile uint32_t rx_overruns;
static volatile uint32_t rx_frames;   /* IDLE events */
```

Init:

```c
void uart_rx_init(uint32_t pclk, uint32_t baud)
{
    /* clocks */
    RCC->AHB1ENR |= PORT_CLK_EN | DMAX_CLK_EN;
    RCC->APB2ENR |= USART_CLK_EN;

    /* PA10 -> AF7 */
    uint32_t sh = 2U * RX_PIN;
    GPIOA->MODER = (GPIOA->MODER & ~(3UL << sh)) | (2UL << sh);
    sh = 4U * (RX_PIN - 8U);
    GPIOA->AFRH  = (GPIOA->AFRH & ~(0xFUL << sh)) | (RX_AF << sh);
    /* no pull-up needed; USART RX has an internal pull-up when configured as AF? */
```
Hmm, RM says the USART RX pin has an internal pull-up when RE is enabled? Actually STM32 pins: "the I/O analog switch..." For USART RX, F4 RM recommends configuring as AF or input pull-up. The RM0390 says: "The USART's RX pin has an internal pull-up resistor that is connected by default? " Hmm, I recall for F4: "PUD/PUDN"? Let me just set PUPDR for the RX pin to pull-up to be safe? AF mode with pull-up is allowed. Actually, RM0390 table "Port bit configuration table" shows AF mode with "Push-pull / Input" ... For safety and to avoid a floating RX line generating break/framing noise, I'll enable the internal pull-up: `GPIOA->PUPDR: 01 = pull-up`. That's a nice practical touch. Yes: in AF mode you can still set PUPDR (the table allows pull-up/pull-down in AF mode for most pins). I'll do it.

DMA setup:

```c
    /* --- stop the stream if it was running --- */
    DMAX_STR->CCR = 0;
    for (uint32_t t = 0; t < 1000 && (DMAX_STR->CCR & SxCR_EN); t++) { }
```
Better: use a bounded wait with `__NOP()`? A simple loop is fine but the compiler might optimize; use volatile CCR (it is __IO so fine).

```c
    DMAX_STR->CMAR0? -> CMAR = (uint32_t)rxbuf;
    DMAX_STR->CNDTR = RXBUF_SIZE;
    DMAX_STR->CPAR = (uint32_t)&UARTX->DR;   /* or USART_RDR offset 0x24? &USART1->DR is fine */
    DMAX_STR->CCR = SxCR_EN | SxCR_CIRC | SxCR_MINC | SxCR_DIR_P2M |
                    SxCR_PSIZE_BYTE | SxCR_MSIZE_BYTE |
                    SxCR_PL_VERYHIGH | SxCR_HTIE | SxCR_TCIE | SxCR_TEIE |
                    SxCR_CHSEL(DMAX_CH);
```
Note: PSIZE/MSIZE = 00 (byte) means the shifts are 0, so writing them is a no-op; but I'll keep them for documentation clarity. Actually if they're 0 I shouldn't bother — but explicit is better; I'll define them as 0UL << shift and note they're the default.

Hmm, careful: `SxCR_PSIZE_BYTE (0UL << 13)` is just 0 — writing 0 is harmless. OK.

Then clear pending flags, enable NVIC, enable USART:

```c
    DMAX->LIFCR = LIFCR_ALL(2);   /* clear stale flags for stream 2 */
    UARTX->SR = 0;                /* clear stale status (write 0 has no effect? ) */
```
Careful: SR bits are mostly read-only (cleared by sequences); writing 0 is harmless but writing 1 might set some? For F4, SR flags are cleared by software sequences; writing to SR generally has no effect except... Actually RM says some bits can be written 0. Writing 0 to SR is a no-op. To clear stale ORE etc., you need SR read + DR read. I'll just do a `(void)UARTX->SR; (void)UARTX->DR;` hmm that could steal a byte but at init time it's fine. I'll do that before enabling.

Then:
```c
    UARTX->BRR = (pclk + baud/2) / baud;
    UARTX->CR1 = CR1_RE | CR1_IDLEIE;      /* UE set last-ish */
    UARTX->CR3 = CR3_DMAR;
    UARTX->CR1 |= CR1_UE;
```
Order: set DMAR before UE/RE. Fine.

NVIC:
```c
    NVIC_SetPriority(DMA_STREAM_IRQn, 1);
    NVIC_SetPriority(UARTX_IRQn, 2);
    NVIC_EnableIRQ(DMA_STREAM_IRQn);
    NVIC_EnableIRQ(UARTX_IRQn);
```
Hmm, NVIC_SetPriority is a CMSIS core function (available). Fine.

IRQ handlers:

```c
void DMA_STREAM_IRQHandler(void)   /* DMA2_Stream2_IRQHandler */
{
    uint32_t lisr = DMAX->LISR;
    uint32_t mine = (LIFCR_TCIF | LIFCR_HTIF | LIFCR_TEIF | LIFCR_FEIF | LIFCR_DMEIF) << (5*(DMAX_STR_IDX-1));
    ...
}
```
Simpler with explicit stream index define:

```c
#define DMAX_STR_NUM  2U
#define DMAX_LIFCR_SHIFT (5U * (DMAX_STR_NUM - 1U))
```
Then:
```c
void DMA2_Stream2_IRQHandler(void)
{
    uint32_t bits = DMAX->LISR >> DMAX_LIFCR_SHIFT;   /* this stream's flag nibble */
    if (bits == 0) return;
    DMAX->LIFCR = (0x1FUL << DMAX_LIFCR_SHIFT);       /* W1C all of ours */

    if (bits & (1U << 4)) {          /* TC */
        rx_resync();
        if (rx_prod - rx_cons >= RXBUF_SIZE) rx_overruns++;
    } else if (bits & (1U << 3)) {   /* HT */
        rx_resync();
    }
    /* TEIF/FEIF/DMEIF: a DMA error stops the stream -> restart it */
    if (bits & 0x7U) rx_dma_restart();
}
```
Hmm, TC and HT can both be pending; handle both. Let me restructure: call rx_resync() once if any of HT/TC is set.

Careful about resync on error: on TEIF the stream is disabled, CNDTR is frozen; resync would compute a position that's behind reality... whatever; after restart we reset NDTR to full which loses data. I'll implement `rx_dma_restart()` that reprograms CNDTR = RXBUF_SIZE and re-enables, and force `rx_prod = rx_cons` (dropping pending data)? That's an ISR writing rx_cons — breaks SPSC purity but only in a catastrophic error path. Hmm. Better: on DMA error, just re-enable the DMA at the same position (CNDTR unchanged? On error the stream is disabled; you must set CNDTR again). To keep it simple and safe, I'll restart with full NDTR and note that this discards any data still in the DMA's remaining count — actually the data already transferred to the buffer is still in the buffer and `rx_prod` still points past it, so no loss! Because resync already advanced prod to the current CNDTR position before... hmm, on error CNDTR retains the remaining count? RM: "In case of transfer error, the EN bit is cleared... CNDTR is not modified"? I believe CNDTR keeps its value. So restarting with `CNDTR = current CNDTR value`... but you can't set CNDTR while... you set CNDTR after disabling. So: read CNDTR (remaining), set CNDTR to that value, re-enable EN. That preserves everything. But if the error was a FIFO error mid-byte, one byte may be lost. Fine.

Actually to keep the answer focused, I'll implement a simple error handler that: clears flags, re-arms the stream from the current CNDTR, and increments an error counter, with a comment that a full recovery strategy is application-specific. Or even simpler: I'll just note it in prose and do minimal handling. Let me include a compact version.

Hmm, I worry about answer length. The user asked a fairly involved question; a thorough answer with code + explanation is appropriate. I'll aim for a well-organized, complete but not bloated answer. I'll include:

1. Hardware mapping / assumptions.
2. The full driver .c file (with comments).
3. The IRQ handlers.
4. Usage example.
5. Explanation section: how the write position is computed, wraparound handling, why lock-free works, gotchas (cache/CCM, IRQ priority, IDLE+DR read race, power-of-two requirement, missed IRQ / overrun).

Let me write `rx_resync` carefully:

```c
/* Single writer: the DMA ISR. */
static inline void rx_resync(void)
{
    uint32_t rem  = DMAX_STR->CNDTR;      /* bytes still to be written */
    uint32_t pos  = (RXBUF_SIZE - rem) & RXBUF_MASK;  /* DMA's write index */
    uint32_t base = rx_prod & ~RXBUF_MASK;            /* which 256 B window we are in */
    uint32_t cand = base + pos;

    if (cand < rx_prod)          /* buffer wrapped since the previous sync */
        cand += RXBUF_SIZE;

    if (cand - rx_prod > RXBUF_SIZE) {  /* more than one buffer of IRQ delay */
        cand = rx_prod + RXBUF_SIZE;    /* clamp: we have already lost data  */
        rx_overruns++;
    }
    rx_prod = cand;
}
```
Wait, there's an issue with `base = rx_prod & ~RXBUF_MASK`: rx_prod is cumulative; its low 8 bits = the offset we last believed. Suppose rx_prod = 511 (offset 255) and the DMA is now at pos = 0 (TC just fired). base = 256, cand = 256 < 511 → += 256 → 512. Correct! (DMA wrote 1 byte since prod=511? no: prod=511 means DMA had written 511 bytes; now it has written 512 → pos 0 in the next window ✓).

Another: rx_prod = 300 (offset 44), DMA at pos = 200 → base=256, cand=456, 456-300 = 156 ≤ 256 ✓.

Another: rx_prod = 256 (offset 0), DMA at pos = 128 (HT) → base = 0, cand = 128 ✓ (128 ≤ 256 ✓).

Edge: rx_prod = 0 initially, and the first interrupt is TC with pos=0 → base=0, cand=0, cand - prod = 0 ✓. Good.

Edge: rx_prod = 200, DMA at pos = 250 → cand = 250, diff 50 ✓.

Edge: rx_prod = 200 (offset 200), DMA wrapped to pos = 30 → base = 0 (200 & ~255 = 0), cand = 30 < 200 → += 256 = 286, diff = 86 ✓ (200 → 256 is 56, then 0→30 is 30, total 86 ✓). 

Now `uart_rx_read` and `uart_rx_available`:

```c
size_t uart_rx_available(void)
{
    uint32_t p = rx_prod;                 /* one atomic 32-bit load */
    uint32_t n = p - rx_cons;             /* unsigned: correct even if p wraps */
    return (n > RXBUF_SIZE) ? RXBUF_SIZE : (size_t)n;
}
```
Note: `rx_cons` is a plain uint32_t read by a non-ISR function — fine.

```c
size_t uart_rx_read(uint8_t *dst, size_t max)
{
    uint32_t p = rx_prod;
    uint32_t n = p - rx_cons;
    if (n > RXBUF_SIZE) n = RXBUF_SIZE;   /* overrun guard */
    if (n > max)        n = max;

    if (n) {
        uint32_t i   = rx_cons & RXBUF_MASK;   /* first unread byte */
        uint32_t end = RXBUF_SIZE - i;         /* bytes left in this pass */
        if (n <= end) {
            memcpy(dst, &rxbuf[i], n);
        } else {
            memcpy(dst, &rxbuf[i], end);       /* tail of the buffer   */
            memcpy(dst + end, &rxbuf[0], n - end);  /* wrapped to start */
        }
        rx_cons += n;
    }
    return (size_t)n;
}
```
Careful: `end` could be 0 if i == RXBUF_SIZE? No: i = rx_cons & MASK ∈ [0,255], so end ∈ [1,256]. Good. If n ≤ end, single copy. Else two copies. Note when n == RXBUF_SIZE and i == 0: end = 256, n ≤ end → single memcpy of 256 ✓.

Also add a note: the copy must happen *before* rx_cons is advanced — yes.

Also should I add `__DSB()`/barrier? For a single-core CM4 with volatile, no. I'll mention that if the buffer were shared with another master or a cached MCU, you'd need barriers/cache maintenance.

Also mention: `uart_rx_read()` must not be called from both the ISR and main (SPSC constraint), and there must be exactly one consumer.

Also a `uart_rx_flush()` maybe? Optional. I'll skip or add briefly. I'll add `uart_rx_overruns()` accessor.

Let me also think about whether `uart_rx_available()` reading `rx_prod` while the ISR is mid-update is safe: yes, 32-bit aligned volatile load is atomic on CM4 (single-copy atomicity for aligned word accesses on the AHB/APB bus). Good. Mention that this is why we keep a single 32-bit index rather than a 64-bit one or a struct of two 32-bit fields.

Another point: I clamp `n` to RXBUF_SIZE in the read path; if an overrun happened, we silently drop the oldest data (the consumer sees a full buffer of the newest data). Good behavior for a telemetry link.

Also: should `uart_rx_available`/`read` be interrupt-safe if called from a *higher priority* ISR than the DMA IRQ? Yes for the read (consumer only reads prod). If a higher-priority ISR called uart_rx_read, it would consume bytes — that's allowed by the API contract but then the "single consumer" must be that ISR. Fine.

One more: since we never disable interrupts anywhere, and there's no critical section, this is truly lock-free. Mention: no `__disable_irq()`, no priorities raised, worst-case main-loop blocking is a single 32-bit load and a ≤256-byte memcpy.

Also mention the IDLE handler and what it's for:
```c
void USART1_IRQHandler(void)
{
    uint32_t sr = USART1->SR;

    if (sr & SR_ORE) { /* ... */ }

    if (sr & SR_IDLE) {
        (void)USART1->DR;      /* clears IDLE (SR read already done above) */
        rx_frames++;
        /* hook: tell the application "a message just ended" */
        if (uart_rx_frame_cb) uart_rx_frame_cb();
    }
}
```
I'll include an optional weak callback? Keep it simple: a `volatile uint32_t rx_frames` counter and a note that you can call a callback here. Maybe I'll add an optional function pointer hook but warn about calling user code from ISR. Let me include `rx_frames` and mention it. Actually, a nice touch: expose `uint32_t uart_rx_frames(void)`.

Let me also mention: for a pure byte-stream you don't need IDLE at all; HT/TC cover it. For framed protocols, IDLE gives you message boundaries. And: HT/TC alone would give you data with up to 128 bytes of latency; IDLE gives you frame boundaries but can't fire on a continuous stream.

Now also: what about the case where the DMA is in circular mode and we want to know the position without interrupts (polling)? Provide `uart_rx_poll()` that resyncs — but that breaks single-writer. I'll mention: you *can* poll CNDTR from the main loop to get the position without any DMA interrupts, but then you must keep the wrap counter consistent — which requires care. I'll skip or mention in one line.

Let me now think about whether to include the "same NVIC priority so IDLE can also resync" trick. I'll mention it as an optional latency improvement with the caveat. Actually simpler: I'll note that if you want lower latency you can raise the DMA IRQ priority / use double-buffer mode, or just accept up to 128 bytes of latency.

Hmm, one more important consideration: **is reading CNDTR while the DMA is active reliable?** RM0390: "CNDTR ... is a read/write register ... When the stream is enabled, this register is read-only... it contains the number of remaining items. This register can be read at any time." It's fine. There's a note that the value read may be the value at the time of the read (no buffering issues that matter). Also, on some families, reading CNDTR right after enabling returns the initial value. Fine.

Also I should mention: DMA FIFO — with FIFO threshold set to direct mode (FTHRE = 3/4 full is default? For F4, FCR FTHRE default = 3/4 full = 0b01?). In direct mode (FTHRE = 0), each item is transferred immediately, so CNDTR reflects exactly the bytes received. If the FIFO threshold is set to something else (burst mode), the number of items "transferred" per DMA burst is 4 and CNDTR updates in chunks of 4 — but still monotonic and it's fine for a byte ring buffer as long as the FIFO is drained (which happens when the FIFO is 3/4 full or on idle... hmm, actually if the DMA doesn't service the FIFO, the last ≤3 bytes may sit in the FIFO and not appear in the buffer). Since we use FTHRE default (which for F4 is "3/4 full"? default FTHRE = 0b00 = 1 item? Let me recall: FCR bits 12:10 FTHRE, reset value 0x00 → hmm, RM says reset value of FTHRE is 0b00 which means "less than 3/4 full"? Let me recall: FTHRE: 00 = less than 3/4 full? Hmm. RM0390 DMA_SxFCR FTHRE[1:0]: "00: less than 3/4 full? ... 01: 3/4 full? 10: half full? 11: 1/4 full?" and "if FTHRE = 000? " Hmm. Actually I recall: FTHRE 000? no, it's 2 bits: 00: "less than 1/4 full"? 

The default after reset is FTHRE = 0b00 which corresponds to "direct mode"? Hmm, in the F4 the reset value of DMA_SxFCR is 0x00000021 (DMDIS? MINC? ...). I recall the reset value of FCR is 0x00000021, which sets FTHRE = 0b00 (bits 10:9?) Hmm.

I'll just state: leave FCR at its reset value (FIFO in direct mode: FTHRE = 0 → each received byte is moved to memory as soon as it arrives), which keeps CNDTR in lock-step with the received byte count. Hmm, is FTHRE=0 direct mode? In RM0390: "FTHRE[1:0]: FIFO threshold level. These bits... When the FIFO counter reaches the threshold, ... 00: less than 3/4 full? ... " Hmm, I actually recall that for F4/H7, FTHRE = 000 means "direct mode" is *not* a thing; instead: 00: less than 1/4 full? 

I'll phrase it safely: "Don't touch DMA_SxFCR: with the reset value the FIFO operates in direct mode (FTHRE = 3/4-full? )". Hmm. Safer phrasing: "leave FCR alone; if you change the FIFO threshold the DMA moves data in bursts and CNDTR no longer tracks individual bytes, which is fine for a ring buffer but means up to 3 bytes can sit in the FIFO." That's accurate regardless.

Actually, I do recall that for STM32F4, `DMA_SxFCR_FTHRE` reset value 0b00 means "direct mode: the FIFO threshold is set to 1/4 full"? Hmm. Let me just say: "with the reset value of FCR the FIFO works in direct mode, so every byte lands in memory immediately; don't enable FIFO/burst mode unless you understand the consequences." Hmm, I'd rather not assert. I'll say "I leave FCR at its reset value; note that in burst/FIFO-threshold mode the DMA moves 4 items per burst and CNDTR only changes in steps, and up to 3 bytes can remain in the FIFO — irrelevant for a 256-byte ring, but it means `available` can lag by up to 3 bytes."

Hmm, actually in direct mode (FTHRE=00? whatever) the DMA services each item as it arrives. I'll keep the note brief and non-committal.

Let me finalize and also double check the GPIO AFRH index for pin 10: AFRH covers pins 8..15, pin 8 → bits 3:0, pin 9 → 7:4, pin 10 → 11:8. My formula `4*(pin-8)` = 4*2 = 8 ✓.

MODER for pin 10: `2*pin` = 20 ✓, value 2 = alternate function.

Now let me write the final answer. Structure:

- Brief overview / hardware mapping table.
- Code (single file, ~150 lines).
- Usage snippet.
- "How the write position is computed" section (the meat).
- "Wraparound" section.
- "Why this is lock-free / SPSC-safe" section.
- Gotchas & notes.

I'll keep prose tight but complete. Use headers and some bullets. Code blocks with C.

One more check on the USART_CR1 assignment order: I set `CR1 = CR1_RE | CR1_IDLEIE` then `|= CR1_UE`. But writing CR1 with `=` clears M1/OVER8 etc. (fine, defaults). But note: you must not write CR1 while... it's fine at init.

Also, should I set CR2/CR3 = 0 first? CR3 = CR3_DMAR (only DMAR). Good. Word length 8 bits, no parity → CR1 M1=0, PCE=0. BRR set before UE. Good.

Also: after setting DMAR, the DMA request... fine.

Let me also double-check the `LISR` read for our stream: `DMAX->LISR >> shift` where shift = 5*(2-1) = 5. Bits 0-4 of the shifted value: FEIF(0), DMEIF(1), TEIF(2), HTIF(3), TCIF(4). And LIFCR write of `0x1F << 5` clears all five. I'll note the layout assumption.

Hmm, I realize I should double check: is it `DMA2->LISR` or per-stream? F4 DMA has global LISR/HISR. Yes: `DMA_TypeDef { LISR, HISR, LIFCR, HIFCR, Stream0..7 }`. ✓.

Also the IRQ handler name: for DMA2 Stream2 the vector is `DMA2_Stream2_IRQHandler` and `DMA2_Stream2_IRQn` = 60? Doesn't matter.

I'll write the handler as `void DMA2_Stream2_IRQHandler(void)` directly (not via a macro indirection) for clarity, but keep the config macros at top. Actually mixing macros and literal names is fine; I'll use the literal names in the ISR and macros for the config. Let me just use literal names throughout for readability, with a comment at top about the mapping. Simpler. But then it's less portable... I'll use the macro approach for the peripheral instances but define the ISR names literally. Hmm, `#define UARTX USART1` and then `void USART1_IRQHandler(void)`. Fine.

Let me write it.

Also add `uart_rx_start/stop`? Not needed.

Final code:

```c
/* ============================================================================
 *  uart_rx_dma.c  --  STM32F4 UART receiver
 *                      circular DMA + IDLE + HT/TC, lock-free SPSC ring buffer
 *
 *  Example wiring/clock assumption:
 *      USART1, 8N1, PA9 = TX (AF7), PA10 = RX (AF7)
 *      USART1_RX  ->  DMA2 Stream2, Channel 4
 *      rxbuf lives in normal SRAM (never in CCM RAM: DMA cannot reach it)
 * ==========================================================================*/
```

I think I should also mention the alternative simpler bookkeeping (`prod += 128/256`) in the explanation, and why I chose CNDTR.

Length: This will be long but the question warrants it. Let me write efficiently.

Let me write the explanation of the write position:

**The DMA's write pointer**
The DMA does not expose a pointer; it exposes `CNDTR`, the number of *items remaining*. Since it counts down from NDTR_init = 256 and wraps in circular mode:

```
items_written_since_buffer_start = 256 - CNDTR
write_index                      = (256 - CNDTR) & 255
```
The `& 255` is not cosmetic:
- when CNDTR reads 0 (the instant before/after auto-reload) → (256-0)&255 = 0 ✓
- when CNDTR reads 256 (just reloaded) → 0 ✓
- and it makes the buffer size requirement "power of two" the only constraint.

But `write_index` alone is ambiguous mod 256, so we keep a monotonic 32-bit `rx_prod` (total bytes since boot). Each DMA interrupt re-derives `rx_prod` from CNDTR ("resync"), which makes the bookkeeping self-correcting: it cannot drift, even if an interrupt was late.

Why not just `prod += 128` on HT and `+= 256` on TC? It works, but it's an open-loop estimate: any missed/late interrupt permanently desynchronises prod from the DMA, and you'd read garbage. Resync-from-hardware costs one APB read per interrupt and is immune to that.

**Wraparound** — three separate wrap events:
1. The 256-byte buffer wrap: handled in `uart_rx_read()` by splitting the copy into at most two `memcpy`s; no per-byte index arithmetic, no "if (head + n > size)" duplication of the copy loop.
2. The 32-bit counter wrap (after 4 GiB): handled by never comparing indices with `<`/`>`; `n = prod - cons` in unsigned 32-bit arithmetic gives the right answer even when prod wraps through 0 (modular arithmetic), and `prod & MASK` / `prod & ~MASK` are unaffected.
3. The CNDTR wrap: handled by the resync's "if (cand < rx_prod) cand += RXBUF_SIZE".

Also: we deliberately do NOT use the classic (head, tail, one slot wasted) scheme, because (a) it wastes a byte, (b) it needs a full/empty flag, and (c) with a monotonic counter the "available" computation is one subtract.

**Why lock-free is safe**
- Single writer per variable: `rx_prod` is written only in `DMA2_Stream2_IRQHandler`; `rx_cons` only in `uart_rx_read`.
- Every shared variable is a single aligned 32-bit `volatile` word → the load in the main loop is atomic on Cortex-M4 (no torn reads), so no critical section, no `__disable_irq()`, no priority masking.
- The consumer takes a *snapshot* of `rx_prod` first and then works only with the snapshot. Because the DMA can only move forward, a snapshot can never over-report: we never copy bytes the DMA hasn't written yet.
- `rx_cons` is advanced only *after* the bytes have been copied, so a concurrent overrun check in the ISR can never see a partially consumed buffer... (well, it sees a conservative value).
- No memory barriers needed on a single-core M4 with no cache; if you port this to a cached core (H7) you need `__DMB()` + MPU/cache maintenance for the DMA buffer, and if you ever add a second producer/consumer you need atomics.

**Gotchas**
- Buffer must be in DMA-reachable SRAM, aligned, and its size a power of two.
- Don't read DR from the IDLE ISR while RXNE could still be pending... (explain).
- IDLE never fires on a continuous stream → HT/TC are what bound the latency.
- Overrun: if the application doesn't drain the buffer within 256 bytes, the DMA overwrites unread data. We detect it and count it; behavior is "newest data wins".
- NVIC priorities: keep the DMA IRQ priority low-ish and make sure no other ISR blocks it for > ~256 bytes of traffic (at 115200 baud that's 22 ms; at 921600 it's 2.8 ms).
- Baud error, etc.

I think I should also mention that `uart_rx_read` isn't safe to call from two tasks.

Also mention: if you need to know the message boundary, use `uart_rx_frames()` or a callback from IDLE.

Let me write the final answer now. I'll keep the code complete and compile-looking.

One more detail: the `rx_resync` overrun check `cand - rx_prod > RXBUF_SIZE`. Since we get an interrupt every ≤128 bytes normally, `cand - rx_prod` should be ≤ 128 typically (could be up to 256 if a TC interrupt was delayed and an HT was missed... anyway ≤ 256). If it exceeds 256, we've lost sync. Good.

Also, in the TC branch, checking `rx_prod - rx_cons >= RXBUF_SIZE` detects that the consumer is a full buffer behind → the buffer is being overwritten. Note this check happens at TC when the DMA is about to overwrite the *first* half... Actually at TC the DMA has just filled the whole buffer and is about to start overwriting from index 0. So if `rx_prod - rx_cons >= 256`, the consumer hasn't read anything → data loss is imminent. Good place to check. Also check at HT: at HT the DMA has filled the first half and is about to... no, at HT the DMA is at index 128 and continues to 255, so the first half won't be overwritten until TC. Checking at TC is right; I could also check at HT whether `rx_prod - rx_cons > RXBUF_SIZE/2 + something`. Simplest: check at both with threshold RXBUF_SIZE/2? Hmm. Let's just check at TC with the full-buffer threshold and document.

Hmm, but note that `rx_prod` is updated by resync *before* the check, so `rx_prod - rx_cons` is accurate. 

Now write it.

For the usage example:

```c
int main(void)
{
    uart_rx_init(16000000U, 115200U);   /* PCLK2 = 16 MHz on my board */

    uint8_t buf[64];
    for (;;) {
        size_t n = uart_rx_read(buf, sizeof buf);
        if (n) process(buf, n);

        /* or frame-oriented: */
        // if (uart_rx_frames_changed()) ...
    }
}
```

Good. Also mention: you can avoid polling by having the IDLE ISR set a flag.

I'll write the answer now, with sections. Keep it organized with headers. Reasonable length — this is a meaty technical question, so a long answer is appropriate, but I'll avoid redundancy.
</thinking>

# STM32F4 UART receiver: circular DMA + IDLE, lock‑free SPSC ring buffer

**Assumed mapping** (change the four macros at the top and it's any other UART/stream):

| Thing | Value |
|---|---|
| Peripheral | `USART1`, 8N1, PA9 = TX (AF7), PA10 = RX (AF7) |
| DMA request | `USART1_RX` → **DMA2 Stream2, Channel 4** |
| Buffer | 256 B, 4‑byte aligned, in normal SRAM |

> ⚠️ The `DMA_SxCR` / `DMA_LIFCR` bit positions below are written out explicitly so the file is self‑contained. If you build against ST's CMSIS/LL headers, prefer their `DMA_SxCR_*` / `DMA_LIFCR_C*` macros — the DMA bit fields are the single easiest thing to get wrong when hand‑rolling this.

---

## The driver

```c
/* ==========================================================================
 * uart_rx_dma.c — STM32F4 UART RX: circular DMA + IDLE + HT/TC,
 *                 lock-free single-producer / single-consumer ring buffer.
 * ========================================================================== */
#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include "stm32f4xx.h"

/* ---------------------------- configuration ----------------------------- */
#define RXBUF_SHIFT   8u
#define RXBUF_SIZE    (1u << RXBUF_SHIFT)      /* 256 — MUST be a power of 2 */
#define RXBUF_MASK    (RXBUF_SIZE - 1u)

#define UARTX             USART1
#define UARTX_IRQn        USART1_IRQn
#define UARTX_AF          7u
#define PORTX             GPIOA
#define RX_PIN            10u

#define DMAX              DMA2
#define DMAX_STR          DMA2_Stream2
#define DMAX_STR_NUM      2u                   /* stream number, 1-based     */
#define DMAX_CH           4u                   /* USART1_RX = DMA2 channel 4 */

/* ------------------------ register bit definitions ---------------------- */
/* RCC */
#define RCC_AHB1_GPIOAEN   (1UL << 0)
#define RCC_AHB1_DMA2EN    (1UL << 22)
#define RCC_APB2_USART1EN  (1UL << 4)

/* USART_CR1 / CR3 / SR */
#define CR1_UE        (1UL << 13)
#define CR1_RE        (1UL << 2)
#define CR1_IDLEIE    (1UL << 4)
#define CR3_DMAR      (1UL << 6)
#define SR_PE         (1UL << 0)
#define SR_FE         (1UL << 1)
#define SR_NE         (1UL << 2)
#define SR_ORE        (1UL << 3)
#define SR_IDLE       (1UL << 4)
#define SR_RXNE       (1UL << 5)

/* DMA stream xCR */
#define SxCR_EN          (1UL << 0)
#define SxCR_TCIE        (1UL << 4)
#define SxCR_HTIE        (1UL << 5)
#define SxCR_TEIE        (1UL << 6)
#define SxCR_PL_VHIGH    (3UL << 9)
#define SxCR_PSIZE_BYTE  (0UL << 13)
#define SxCR_MSIZE_BYTE  (0UL << 11)
#define SxCR_MINC        (1UL << 16)   /* increment memory pointer          */
#define SxCR_CIRC        (1UL << 18)   /* circular mode — never stop        */
#define SxCR_DIR_P2M     (1UL << 20)   /* peripheral -> memory              */
#define SxCR_CHSEL(ch)   ((uint32_t)(ch) << 25)

/* DMA LIFCR: 5 flags per stream (FEIF DMEIF TEIF HTIF TCIF, low bit first),
   streams 1..4 in LIFCR, 5..8 in HIFCR. */
#define LIFCR_SHIFT      (5u * (DMAX_STR_NUM - 1u))
#define LIFCR_ALL        (0x1FULL << LIFCR_SHIFT)
#define LIFCR_FEIF       (1UL << (LIFCR_SHIFT + 0))
#define LIFCR_DMEIF      (1UL << (LIFCR_SHIFT + 1))
#define LIFCR_TEIF       (1UL << (LIFCR_SHIFT + 2))
#define LIFCR_HTIF       (1UL << (LIFCR_SHIFT + 3))
#define LIFCR_TCIF       (1UL << (LIFCR_SHIFT + 4))

/* ------------------------------- state ---------------------------------- */
/* Must be DMA-reachable: put it in SRAM1/2/3, NOT in CCM RAM. */
static uint8_t rxbuf[RXBUF_SIZE] __attribute__((aligned(4)));

/* PRODUCER index: cumulative number of bytes the DMA has written since boot.
 * Written ONLY by DMA2_Stream2_IRQHandler. 32-bit, wraps after 4 GiB —
 * harmless, because every comparison is an unsigned subtraction.           */
static volatile uint32_t rx_prod;

/* CONSUMER index: same units, same origin. Written ONLY by uart_rx_read(). */
static uint32_t rx_cons;

static volatile uint32_t rx_overruns;   /* DMA lapped the application        */
static volatile uint32_t rx_frames;     /* IDLE events (message boundaries)  */

/* ============================ internal ================================== */

/* Re-derive rx_prod from the hardware.  Single writer (the DMA ISR), so the
 * read-modify-write of rx_prod cannot race with anything. */
static inline void rx_resync(void)
{
    uint32_t rem  = DMAX_STR->CNDTR;                    /* bytes still to write */
    uint32_t pos  = (RXBUF_SIZE - rem) & RXBUF_MASK;    /* DMA's write index    */
    uint32_t base = rx_prod & ~RXBUF_MASK;              /* current 256B window  */
    uint32_t cand = base + pos;

    if (cand < rx_prod)                 /* buffer wrapped since last resync */
        cand += RXBUF_SIZE;

    /* We are notified at least every RXBUF_SIZE/2 bytes, so a delta larger
     * than one buffer means the ISR was blocked too long: data is lost.     */
    if ((cand - rx_prod) > RXBUF_SIZE) {
        cand = rx_prod + RXBUF_SIZE;    /* stay consistent, never go backwards */
        rx_overruns++;
    }
    rx_prod = cand;
}

static inline void rx_dma_arm(void)
{
    DMAX_STR->CMAR  = (uint32_t)rxbuf;
    DMAX_STR->CNDTR = RXBUF_SIZE;
    DMAX_STR->CPAR  = (uint32_t)&UARTX->DR;
    DMAX_STR->CCR   = SxCR_EN | SxCR_CIRC | SxCR_MINC | SxCR_DIR_P2M |
                      SxCR_PSIZE_BYTE | SxCR_MSIZE_BYTE |
                      SxCR_PL_VHIGH | SxCR_HTIE | SxCR_TCIE | SxCR_TEIE |
                      SxCR_CHSEL(DMAX_CH);
}

/* ============================== init ==================================== */
void uart_rx_init(uint32_t pclk, uint32_t baud)
{
    RCC->AHB1ENR  |= RCC_AHB1_GPIOAEN | RCC_AHB1_DMA2EN;
    RCC->APB2ENR  |= RCC_APB2_USART1EN;

    /* PA10 -> alternate function 7, with a pull-up so a dangling RX pin
       cannot generate endless framing errors. */
    uint32_t sh = 2u * RX_PIN;
    PORTX->MODER = (PORTX->MODER & ~(3UL << sh)) | (2UL << sh);
    sh = 4u * (RX_PIN - 8u);                    /* pin >= 8 lives in AFRH */
    PORTX->AFRH  = (PORTX->AFRH & ~(0xFUL << sh)) | (UARTX_AF << sh);
    PORTX->PUPDR = (PORTX->PUPDR & ~(3UL << sh)) | (1UL << sh);

    /* Stop the stream if it is running: must wait for EN to clear. */
    DMAX_STR->CCR = 0;
    for (uint32_t t = 0; (DMAX_STR->CCR & SxCR_EN) && t < 100000u; t++) { }

    rx_prod = rx_cons = 0;
    DMAX->LIFCR = LIFCR_ALL;                    /* clear stale DMA flags */

    rx_dma_arm();

    UARTX->SR  = 0; (void)UARTX->SR; (void)UARTX->DR;  /* flush stale status */
    UARTX->BRR = (pclk + baud / 2u) / baud;      /* OVER8 = 0  ->  16x oversample */
    UARTX->CR3 = CR3_DMAR;                       /* DMA owns the receiver  */
    UARTX->CR1 = CR1_RE | CR1_IDLEIE;
    UARTX->CR1 |= CR1_UE;

    NVIC_SetPriority(DMAX_STR_IRQn, 2);
    NVIC_SetPriority(UARTX_IRQn,    2);
    NVIC_EnableIRQ(DMAX_STR_IRQn);
    NVIC_EnableIRQ(UARTX_IRQn);
}

/* ============================ public API ================================ */

/* Bytes waiting to be read. Lock-free: one atomic 32-bit load. */
size_t uart_rx_available(void)
{
    uint32_t n = rx_prod - rx_cons;             /* unsigned: wrap-safe */
    return (n > RXBUF_SIZE) ? (size_t)RXBUF_SIZE : (size_t)n;
}

/* Copy up to `max` bytes out. Returns the number copied (0 if none).
 * Call from the main loop / one consumer context only. */
size_t uart_rx_read(uint8_t *dst, size_t max)
{
    uint32_t p = rx_prod;                       /* snapshot, taken once */
    uint32_t n = p - rx_cons;

    if (n > RXBUF_SIZE) n = RXBUF_SIZE;         /* we were overrun: newest data wins */
    if (n > (uint32_t)max) n = (uint32_t)max;
    if (n == 0u) return 0u;

    uint32_t i   = rx_cons & RXBUF_MASK;        /* index of first unread byte */
    uint32_t end = RXBUF_SIZE - i;              /* bytes left in this pass (1..256) */

    if (n <= end) {
        memcpy(dst, &rxbuf[i], n);
    } else {
        memcpy(dst,        &rxbuf[i],    end);  /* tail of the buffer   */
        memcpy(dst + end,  &rxbuf[0],    n - end);  /* wrapped to the head */
    }

    rx_cons += n;                               /* publish only after copying */
    return (size_t)n;
}

uint32_t uart_rx_overruns(void) { return rx_overruns; }
uint32_t uart_rx_frames(void)   { return rx_frames;   }

/* ============================ interrupts ================================ */

void DMA2_Stream2_IRQHandler(void)
{
    uint32_t st = (DMAX->LISR >> LIFCR_SHIFT) & 0x1F;
    if (st == 0u) return;

    DMAX->LIFCR = LIFCR_ALL;                    /* write-1-to-clear */

    if (st & (LIFCR_HTIF | LIFCR_TCIF)) {
        rx_resync();
        /* At TC the DMA is about to start overwriting byte 0: if the whole
           buffer is still unconsumed we are already losing data. */
        if ((st & LIFCR_TCIF) && (rx_prod - rx_cons) >= RXBUF_SIZE)
            rx_overruns++;
    }

    if (st & (LIFCR_TEIF | LIFCR_FEIF | LIFCR_DMEIF)) {
        /* A DMA error clears EN; CNDTR keeps its value, so re-arming from it
           loses nothing that already reached rxbuf. */
        uint32_t rem = DMAX_STR->CNDTR;
        DMAX_STR->CCR = 0;
        DMAX_STR->CNDTR = rem;
        DMAX_STR->CCR |= SxCR_EN;
    }
}

void USART1_IRQHandler(void)
{
    uint32_t sr = UARTX->SR;                    /* first half of the clear sequence */

    if (sr & (SR_ORE | SR_FE | SR_NE | SR_PE)) {
        /* With DMAR set the DMA drains DR, so these are rare (DMA starvation).
           Do NOT read DR here unless you want to steal a byte from the DMA. */
    }

    if (sr & SR_IDLE) {
        (void)UARTX->DR;                        /* second half of the clear sequence */
        rx_frames++;
        /* Hook point: "a message just ended" — e.g. set a flag the main loop
           checks, or kick a protocol parser. Keep it trivial; no blocking. */
    }
}
```

## Usage

```c
int main(void)
{
    uart_rx_init(16000000u, 115200u);      /* PCLK2 for your board */

    uint8_t buf[64];
    for (;;) {
        size_t n = uart_rx_read(buf, sizeof buf);
        if (n) parser_feed(buf, n);
        /* everything else: no interrupts disabled anywhere */
    }
}
```

---

## How the DMA write position is computed

**The DMA doesn't expose a pointer — it exposes a countdown.** `DMA_SxCR` implies a hidden write pointer `CMAR + (initial − CNDTR)`. We reconstruct it from `CNDTR`, the number of items *remaining*:

```c
pos = (RXBUF_SIZE - CNDTR) & RXBUF_MASK;     /* 0..255 */
```

The mask is not decoration:

| `CNDTR` read | `(256 − CNDTR) & 255` | meaning |
|---|---|---|
| 256 | 0 | just reloaded, DMA at start |
| 128 | 128 | half-transfer point |
| 1 | 255 | one byte from the end |
| 0 | 0 | instant before/after auto-reload |

Reading `CNDTR` is always safe (the register is readable while the stream is enabled) and is *monotonic*: a read can only ever under-report the position, never over-report it. That property is what makes the whole scheme safe without locks.

**But the index alone is ambiguous mod 256**, so the driver keeps a *cumulative* producer index `rx_prod` = total bytes written since boot, and `rx_resync()` re-derives it from `CNDTR` on every DMA interrupt:

```c
base = rx_prod & ~RXBUF_MASK;   /* which 256-byte window we're in */
cand = base + pos;              /* candidate cumulative position   */
if (cand < rx_prod) cand += RXBUF_SIZE;   /* buffer wrapped in between */
rx_prod = cand;
```

This makes the bookkeeping **self-correcting**: `rx_prod` can never drift away from where the DMA actually is, because it is re-anchored to hardware at least every 128 bytes.

*Why not the simpler `rx_prod += 128` on HT / `+= 256` on TC?* It works, but it is open-loop: one missed or badly delayed interrupt permanently desynchronises the counter from the DMA and you silently read garbage. The resync costs one APB read per interrupt and removes that whole failure class.

## How wraparound is handled

There are three distinct wraps, each handled differently:

1. **The 256-byte buffer wrap.** Handled in `uart_rx_read()` by splitting the copy into **at most two `memcpy()` calls** — no per-byte index arithmetic, no duplicated copy loop, no `%` in the fast path (just one `&`). `end = RXBUF_SIZE - i` is always in 1..256, so the "single copy" case covers the full-buffer read too.

2. **The 32-bit counter wrap** (after 4 GiB of traffic). Handled by *never comparing indices with `<` or `>`*. Everything is `n = prod - cons` in unsigned 32-bit arithmetic, which is correct mod 2³² even when `prod` rolls over through zero. This is exactly why a monotonic cumulative counter beats the classic `head`/`tail` scheme, which needs a full/empty flag, wastes a byte, and needs special cases.

3. **The `CNDTR` wrap** (every 256 bytes in circular mode). Handled by the `if (cand < rx_prod) cand += RXBUF_SIZE;` correction in `rx_resync()`, plus a sanity clamp that counts an overrun instead of letting the index jump or go backwards.

## Why this is lock-free SPSC and main-loop safe

* **One writer per variable.** `rx_prod` is written only in `DMA2_Stream2_IRQHandler`; `rx_cons` only in `uart_rx_read()`. No variable has two writers, so no mutex, no critical section, no `__disable_irq()`, no priority raising.
* **Atomic by construction.** Each shared index is a single aligned 32-bit `volatile` word. On Cortex-M4 an aligned word load/store is atomic on the bus, so the main loop can never see a torn value. (This is why the index is *one* `uint32_t` and not a `uint64_t` or a two-field struct.)
* **Snapshot-then-work.** `uart_rx_read()` loads `rx_prod` exactly once into a local, then works only with that snapshot. Since the DMA only ever moves forward, the snapshot can never claim bytes that haven't been written yet — worst case it reports slightly less than is actually available, which is always safe.
* **Publish after copy.** `rx_cons += n` happens only after the bytes are copied out, so the ISR's overrun check can never observe a half-consumed buffer.
* Bounded main-loop blocking: one 32-bit load plus a ≤256-byte `memcpy`. No interrupts are ever masked.

No memory barriers are needed on a single-core, cache-less M4. If you port this to an H7 (D-cache) you additionally need `__DMB()` and MPU/cache maintenance on `rxbuf`, and if you ever add a second consumer or producer you need real atomics — the API contract is strictly **one** producer, **one** consumer.

## Gotchas worth knowing

* **`RXBUF_SIZE` must be a power of two** — the whole `& MASK` / `& ~MASK` trick depends on it.
* **`rxbuf` must live in DMA-reachable SRAM.** On parts with CCM RAM (e.g. F446, `0x1000_0000`) the DMA cannot reach it and you get a transfer error.
* **IDLE never fires on a continuous stream.** At 115200 baud with back-to-back bytes there are no gaps, so IDLE alone would leave data sitting in the buffer indefinitely. The HT/TC interrupts are what bound the latency to ≤128 bytes; IDLE is purely a *framing* signal (Modbus RTU, NMEA, AT commands).
* **Clearing IDLE reads DR.** The clear sequence is "read `SR`, then read `DR`". By the time IDLE fires (a full frame time after the last stop bit) the DMA has already drained `DR`, so the read is harmless — but if `RXNE` were still set, reading `DR` could starve the DMA of that byte. Don't add extra `DR` reads to the error path.
* **Don't touch `DMA_SxFCR`.** With a FIFO threshold other than the reset value the DMA moves data in bursts, so `CNDTR` changes in steps and up to 3 bytes can sit in the FIFO — irrelevant for a 256-byte ring, but `available` would then lag by a few bytes.
* **Overrun policy.** If the application fails to drain 256 bytes, the DMA overwrites unread data. The driver detects it (`rx_overruns`), keeps the indices consistent, and the consumer then sees the *newest* data. For a control link you may want to tear the link down instead of parsing garbage — poll `uart_rx_overruns()`.
* **Interrupt latency budget.** The DMA ISR must not be blocked for longer than one buffer of traffic: 22 ms at 115200 baud, but only 2.8 ms at 921600. Keep both IRQs at a modest priority and avoid long `__disable_irq()` regions elsewhere in the project.