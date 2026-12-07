/*
 * answer.c -- STM32F4 UART RX driver: USART2 + DMA1 Stream5 Channel 4,
 * register-level CMSIS only (no HAL/LL).  Compiles on-host too when
 * UART_RX_HOST_TEST is defined (see host_mock.h / test_host.c).
 *
 * Hardware assumption: APB1 = 42 MHz (USART2 clock), baud is a parameter.
 * USART2 RX pin: PA3, alternate function 7 (AF7), input pull-up.
 * DMA request mapping: DMA1 Stream5, Channel 4 = USART2_RX.
 *
 * Design overview
 * ---------------
 * The DMA runs in CIRCULAR mode into a fixed 256-byte buffer and never
 * stops.  The write position inside the buffer is derived from NDTR:
 *
 *      pos = UART_RX_BUF_SIZE - NDTR          (NDTR counts remaining bytes)
 *
 * Half-transfer (HT) and transfer-complete (TC) DMA interrupts fire every
 * 128 bytes, and the UART IDLE interrupt fires whenever the line goes idle,
 * so rx_update() is called often enough (at least every 128 byte-times) to
 * make the masked delta computation below unambiguous.
 *
 * Producer/consumer state (lock-free SPSC ring):
 *   - rx_head : monotonic count of bytes PRODUCED (written ONLY by ISRs)
 *   - rx_tail : monotonic count of bytes CONSUMED (written ONLY by main loop)
 *   - rx_last_pos : ISR-private, last DMA position seen
 *   - rx_overruns : written ONLY by the consumer (uart_rx_read)
 *
 * Why this is lock-free: every variable has exactly ONE writer, and all
 * variables are 32-bit aligned, which the Cortex-M4 guarantees to be
 * atomic for single loads/stores (and the host mock uses the same 32-bit
 * types).  volatile forces the compiler to re-load from memory instead of
 * caching values in registers across calls.  __DMB() barriers order the
 * buffer writes (into rx_buf) before the publication of rx_head, and the
 * publication of rx_tail before returning from uart_rx_read().
 *
 * Limitation: the ISR must observe new DMA positions at least once per
 * buffer (256 bytes) or the masked delta becomes ambiguous (a full-buffer
 * lap looks like zero new bytes).  HT/TC guarantee an interrupt every
 * 128 bytes, so this holds as long as ISR interrupt latency is smaller than
 * 128 byte-times (at 9600 baud 128 bytes ~ 133 ms -- huge margin).
 */

#include <stdint.h>
#include <stddef.h>
#include <string.h>

#ifdef UART_RX_HOST_TEST
#include "host_mock.h"
#else
#include "stm32f4xx.h"
#endif

#define UART_RX_BUF_SIZE 256u

/* Compile-time check: the buffer size must be a power of two so we can use
 * "& (SIZE-1)" masking for the wraparound index. */
_Static_assert((UART_RX_BUF_SIZE & (UART_RX_BUF_SIZE - 1u)) == 0u,
               "UART_RX_BUF_SIZE must be a power of two");

static uint8_t rx_buf[UART_RX_BUF_SIZE];

/* Shared ring state (see design notes above: one writer per variable). */
static volatile uint32_t rx_head;      /* total bytes produced (ISR only)   */
static volatile uint32_t rx_tail;      /* total bytes consumed (consumer)   */
static uint32_t          rx_last_pos;  /* ISR-private last DMA index        */
static volatile uint32_t rx_overruns;  /* drop counter (consumer only)      */

/* USART2 RX pin: PA3. */
#define UART_RX_PIN 3u
#define UART_RX_AF  7u

/* IRQ priority shared by both ISRs so they can never preempt each other
 * (single "producer context"). */
#define UART_RX_IRQ_PRIORITY 1u

/* ---------------------------------------------------------------- *
 * Recompute the consumer-visible byte count.  Called ONLY from the
 * two ISRs (single-writer context for rx_head / rx_last_pos).
 * ---------------------------------------------------------------- */
static void rx_update(void)
{
    /* NDTR counts DOWN remaining transfers in the circular buffer, so the
     * DMA write position is SIZE - NDTR.  Right after a TC the DMA may have
     * already reloaded NDTR to SIZE while logically being "at" position 0,
     * which would compute pos == SIZE; normalise that to 0. */
    uint32_t ndtr = DMA1_Stream5->NDTR;
    uint32_t pos = UART_RX_BUF_SIZE - ndtr;
    if (pos >= UART_RX_BUF_SIZE) {
        pos = 0;
    }

    /* Delta modulo the buffer size: unsigned subtraction wraps correctly,
     * so a DMA position that lapped the buffer (e.g. 200 -> 30) still
     * yields the true distance (30 - 200) & 255 == 86. */
    uint32_t delta = (pos - rx_last_pos) & (UART_RX_BUF_SIZE - 1u);
    rx_last_pos = pos;

    /* Publish the data: make sure every byte the DMA wrote into rx_buf is
     * visible to other observers BEFORE we publish the new rx_head.
     * (On the STM32F4 there is no D-cache, so a plain DMB suffices; with a
     * cached core you would also need cache maintenance here.) */
    __DMB();
    rx_head = rx_head + delta;
}

/* ---------------------------------------------------------------- *
 * Init: clocks, pin AF, DMA stream, USART, NVIC.
 * ---------------------------------------------------------------- */
void uart_rx_init(uint32_t baud)
{
    /* Clocks: GPIOA + DMA1 on AHB1, USART2 on APB1. */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN | RCC_AHB1ENR_DMA1EN;
    RCC->APB1ENR |= RCC_APB1ENR_USART2EN;

    /* PA3 -> alternate function (MODER=10b), pull-up (PUPDR=01b), AF7. */
    GPIOA->MODER = (GPIOA->MODER & ~(3u << (UART_RX_PIN * 2u)))
                 | (2u << (UART_RX_PIN * 2u));
    GPIOA->PUPDR = (GPIOA->PUPDR & ~(3u << (UART_RX_PIN * 2u)))
                 | (1u << (UART_RX_PIN * 2u));
    if (UART_RX_PIN < 8u) {
        GPIOA->AFR[0] = (GPIOA->AFR[0] & ~(0xFu << (UART_RX_PIN * 4u)))
                      | (UART_RX_AF << (UART_RX_PIN * 4u));
    } else {
        uint32_t p = UART_RX_PIN - 8u;
        GPIOA->AFR[1] = (GPIOA->AFR[1] & ~(0xFu << (p * 4u)))
                      | (UART_RX_AF << (p * 4u));
    }

    /* DMA stream 5: make sure it is disabled before touching config. */
    DMA1_Stream5->CR &= ~DMA_SxCR_EN;
    while ((DMA1_Stream5->CR & DMA_SxCR_EN) != 0u) {
        /* wait for the stream to actually switch off */
    }

    /* Fresh ring state, established BEFORE enabling the DMA stream / NVIC
     * IRQs so no ISR can ever observe stale head/tail/last_pos values. */
    rx_head = 0;
    rx_tail = 0;
    rx_last_pos = 0;
    rx_overruns = 0;

    /* Clear all stream-5 flags in HISR (write-1-to-clear via HIFCR). */
    DMA1->HIFCR = DMA_HIFCR_CTCIF5 | DMA_HIFCR_CHTIF5 | DMA_HIFCR_CTEIF5
                | DMA_HIFCR_CDMEIF5 | DMA_HIFCR_CFEIF5;

    /* Periph-to-memory, byte-to-byte, circular. Channel 4 = USART2_RX. */
    DMA1_Stream5->PAR  = (uintptr_t)&USART2->DR;
    DMA1_Stream5->M0AR = (uintptr_t)rx_buf;
    DMA1_Stream5->NDTR = UART_RX_BUF_SIZE;
    DMA1_Stream5->CR = (4u << DMA_SxCR_CHSEL_Pos)   /* channel 4 = USART2_RX */
                     | DMA_SxCR_PL_1                 /* priority high (PL=10b) */
                     | DMA_SxCR_MINC | DMA_SxCR_CIRC /* DIR=00 periph->mem, PSIZE=MSIZE=00 byte */
                     | DMA_SxCR_HTIE | DMA_SxCR_TCIE | DMA_SxCR_TEIE;
    /* FIFO in direct mode (FTH = 0, FMD = direct): data available as soon
     * as it arrives, no FIFO threshold programming needed. */
    DMA1_Stream5->FCR = 0u;

    /* With OVER8=0, USARTDIV*16 = fCK/baud and BRR holds it as
     * mantissa(12 bits):fraction(4 bits), which is exactly the rounded
     * integer fCK/baud. */
    USART2->BRR = (42000000u + baud / 2u) / baud;
    USART2->CR3 = USART_CR3_DMAR;                    /* DMA RX requests enable */
    USART2->CR1 = USART_CR1_UE | USART_CR1_RE | USART_CR1_IDLEIE;

    /* Start the DMA stream. */
    DMA1_Stream5->CR |= DMA_SxCR_EN;

    /* Same priority for both ISRs => they can never nest/preempt each
     * other, so the "single writer" invariant holds for rx_head. */
    NVIC_SetPriority(USART2_IRQn, UART_RX_IRQ_PRIORITY);
    NVIC_SetPriority(DMA1_Stream5_IRQn, UART_RX_IRQ_PRIORITY);
    NVIC_EnableIRQ(USART2_IRQn);
    NVIC_EnableIRQ(DMA1_Stream5_IRQn);
}

/* ---------------------------------------------------------------- *
 * USART2 ISR: IDLE line detection (plus error flags, which on this
 * part also require the classic SR-then-DR read to clear).
 * ---------------------------------------------------------------- */
void USART2_IRQHandler(void)
{
    uint32_t sr = USART2->SR;
    if ((sr & (USART_SR_IDLE | USART_SR_ORE | USART_SR_FE | USART_SR_NE)) != 0u) {
        /* Reading SR then DR is the prescribed clear sequence for IDLE,
         * ORE, FE and NE.  The byte (if any) popped from DR is discarded:
         * the DMA already owns the data. */
        (void)USART2->DR;
        rx_update();
    }
}

/* ---------------------------------------------------------------- *
 * DMA1 ISR for stream 5: HT/TC publish new data, TE re-arms stream.
 * ---------------------------------------------------------------- */
void DMA1_Stream5_IRQHandler(void)
{
    uint32_t hisr = DMA1->HISR;

    if ((hisr & (DMA_HISR_HTIF5 | DMA_HISR_TCIF5)) != 0u) {
        /* Clear half/complete flags (write 1 to clear). */
        DMA1->HIFCR = DMA_HIFCR_CHTIF5 | DMA_HIFCR_CTCIF5;
        rx_update();
    }

    if ((hisr & DMA_HISR_TEIF5) != 0u) {
        DMA1->HIFCR = DMA_HIFCR_CTEIF5;
        /* A transfer error automatically clears EN; re-enable the stream to
         * resume reception.  (Could also count this as an error here.) */
        DMA1_Stream5->CR |= DMA_SxCR_EN;
    }
}

/* ---------------------------------------------------------------- *
 * Number of bytes currently available for reading (0..256).
 * 0 is also returned in the transient overrun case; uart_rx_read()
 * then detects and recovers from it.
 * ---------------------------------------------------------------- */
size_t uart_rx_available(void)
{
    uint32_t used = rx_head - rx_tail; /* unsigned wrap-safe */
    if (used > UART_RX_BUF_SIZE) {
        return 0; /* producer lapped us; handled/recovered in read() */
    }
    return (size_t)used;
}

/* ---------------------------------------------------------------- *
 * Copy up to `max` received bytes into dst, in order.
 * Returns the number of bytes copied (0 on "no data" OR on an overrun
 * drop -- check uart_rx_overruns() to distinguish).
 *
 * Lock-free SPSC consumer side: only we write rx_tail, only the ISRs
 * write rx_head, so no critical section is needed.  The subtle case is
 * the producer lapping the ring WHILE we memcpy: after copying we
 * re-check whether head has moved so far ahead that our source bytes were
 * overwritten mid-copy; if so we drop the batch and resync tail.
 * ---------------------------------------------------------------- */
size_t uart_rx_read(uint8_t *dst, size_t max)
{
    uint32_t tail = rx_tail;
    uint32_t head = rx_head;
    __DMB(); /* stable snapshot: tail not ahead of the head we read */

    uint32_t used = head - tail; /* unsigned subtraction: wrap-safe */
    if (used > UART_RX_BUF_SIZE) {
        /* Producer lapped the ring: some bytes were overwritten before we
         * read them.  Drop everything, resync, count the drop. */
        rx_tail = head;
        rx_overruns++;
        return 0;
    }

    size_t n = (used < max) ? (size_t)used : max;
    if (n == 0u) {
        return 0;
    }

    /* Copy with wraparound: possibly two memcpys (head part + tail part). */
    uint32_t idx = tail & (UART_RX_BUF_SIZE - 1u);
    size_t first = UART_RX_BUF_SIZE - (size_t)idx; /* bytes until end of buf */
    if (first > n) {
        first = n;
    }
    memcpy(dst, &rx_buf[idx], first);
    memcpy(dst + first, rx_buf, n - first);

    /* Post-copy re-check: the DMA may have wrapped and overwritten source
     * bytes while we were copying.  If head advanced by more than a full
     * buffer since our snapshot, our copy is corrupt -> drop it. */
    __DMB();
    uint32_t head2 = rx_head;
    if ((head2 - tail) > UART_RX_BUF_SIZE) {
        rx_tail = head2;
        rx_overruns++;
        return 0;
    }

    /* Publish consumption only after the copy is complete. */
    __DMB();
    rx_tail = tail + n;
    return n;
}

/* Number of batches dropped due to overruns. */
uint32_t uart_rx_overruns(void)
{
    return rx_overruns;
}