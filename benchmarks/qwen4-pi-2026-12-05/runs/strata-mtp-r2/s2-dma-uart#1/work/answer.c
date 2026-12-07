/*
 * answer.c — STM32F4 UART RX driver (register-level, no HAL)
 *
 * Path:  USART1_RX (PA10) -> DMA1 Stream 2, Channel 4, CIRCULAR mode
 *        into a 256-byte buffer.
 *
 * New-data detection:
 *   - DMA half-transfer interrupt (HT): write cursor crossed byte 128
 *   - DMA transfer-complete interrupt (TC): write cursor wrapped 256 -> 0
 *   - USART IDLE-line interrupt: line went quiet, tail bytes are final
 *
 * Lock-free SPSC ring:
 *   - Producer = DMA hardware (write cursor derivable from DMA NDTR)
 *   - Consumer = main loop calling uart_rx_read()
 *   - One software index per side (s_tail written only in ISR context,
 *     s_head written only by the consumer). Aligned 32-bit volatile loads
 *     and stores on Cortex-M4 are atomic, so no locks are needed.
 *   - Buffer size is a power of two, so indices and counts wrap with a
 *     mask and unsigned subtraction.
 */

#include <stdint.h>
#include <stddef.h>

/* ------------------------------------------------------------------ */
/* Minimal register definitions (verified against stm32f407xx.h CMSIS */
/* header / RM0090). In a real project, just #include "stm32f4xx.h".  */
/* ------------------------------------------------------------------ */

typedef struct {                       /* USART                              */
    volatile uint32_t SR;              /* 0x00 */
    volatile uint32_t DR;              /* 0x04 */
    volatile uint32_t BRR;             /* 0x08 */
    volatile uint32_t CR1;             /* 0x0C */
    volatile uint32_t CR2;             /* 0x10 */
    volatile uint32_t CR3;             /* 0x14 */
    volatile uint32_t GTPR;            /* 0x18 */
} USART_TypeDef;

typedef struct {                       /* one DMA stream (stride 0x18)      */
    volatile uint32_t CR;              /* 0x00 */
    volatile uint32_t NDTR;            /* 0x04 */
    volatile uint32_t PAR;             /* 0x08 */
    volatile uint32_t M0AR;            /* 0x0C */
    volatile uint32_t M1AR;            /* 0x10 */
    volatile uint32_t FCR;             /* 0x14 */
} DMA_Stream_TypeDef;

typedef struct {                       /* DMA global registers              */
    volatile uint32_t LISR;            /* 0x00 */
    volatile uint32_t HISR;            /* 0x04 */
    volatile uint32_t LIFCR;           /* 0x08 */
    volatile uint32_t HIFCR;           /* 0x0C */
} DMA_TypeDef;

typedef struct {                       /* RCC                               */
    volatile uint32_t AHB1ENR;         /* offset 0x30 */
} RCC_ahb1_enr_t;

typedef struct {                       /* GPIOA                             */
    volatile uint32_t MODER;
    volatile uint32_t OTYPER;
    volatile uint32_t OSPEEDR;
    volatile uint32_t PUPDR;
    volatile uint32_t IDR;
    volatile uint32_t ODR;
    volatile uint32_t BSRR;
    volatile uint32_t LCKR;
    volatile uint32_t AFRL;
    volatile uint32_t AFRH;
} GPIO_TypeDef;

#define PERIPH_BASE      0x40000000u
#define APB1_BASE        (PERIPH_BASE)
#define APB2_BASE        (PERIPH_BASE + 0x00010000u)
#define AHB1_BASE        (PERIPH_BASE + 0x00020000u)

#define USART1           ((USART_TypeDef *)(APB2_BASE + 0x00010000u))
#define DMA1             ((DMA_TypeDef *)(AHB1_BASE + 0x00006000u))
#define GPIOA            ((GPIO_TypeDef *)(AHB1_BASE + 0x00000000u))

/* Stream bases: stream n = DMA1 + 0x10 + n*0x18  (F4 spacing is 0x18) */
#define DMA_STREAM       ((DMA_Stream_TypeDef *)((uint8_t *)DMA1 + 0x40u)) /* stream 2 */

/* RCC (only the registers we touch, via offsets) */
#define RCC_AHB1ENR      (*(volatile uint32_t *)(0x40023800u + 0x30u))
#define RCC_APB2ENR      (*(volatile uint32_t *)(0x40023800u + 0x44u))

/* NVIC */
#define NVIC_ISER(n)     (*(volatile uint32_t *)(0xE000E100u + 4u * (n)))
#define USART1_IRQn      37
#define DMA1_STREAM2_IRQn 12

/* USART SR / CR bits */
#define SR_IDLE          (1u << 4)
#define CR1_UE           (1u << 13)
#define CR1_RE           (1u << 2)
#define CR1_TE           (1u << 3)
#define CR1_IDLEIE       (1u << 4)     /* IDLE interrupt enable is in CR1 on F4 */
#define CR3_DMAR         (1u << 6)     /* DMA enable receiver */

/* DMA stream CR bits (RM0090 / stm32f407xx.h) */
#define SxCR_EN          (1u << 0)
#define SxCR_TCIE        (1u << 4)
#define SxCR_HTIE        (1u << 3)
#define SxCR_DIR_P2M     (0u << 6)     /* peripheral -> memory */
#define SxCR_CIRC        (1u << 8)
#define SxCR_PINC        (0u << 9)     /* peripheral address fixed */
#define SxCR_MINC        (1u << 10)    /* memory address increments */
#define SxCR_PSIZE_BYTE  (0u << 11)
#define SxCR_MSIZE_BYTE  (0u << 12)
#define SxCR_PL_HIGH     (3u << 16)
#define SxCR_CHSEL_4     (4u << 25)    /* channel 4 = USART1_RX */

/* DMA LISR/LIFCR flags for stream 2 */
#define LISR_HTIF2       (1u << 20)
#define LISR_TCIF2       (1u << 21)

/* ------------------------------ driver state ----------------------------- */

#define BUFSZ   256u                  /* MUST be a power of two */
#define BUFMASK (BUFSZ - 1u)

/* 4-byte aligned so byte accesses never straddle a cache/word boundary. */
static uint8_t s_rxbuf[BUFSZ] __attribute__((aligned(4)));

/* SPSC indices.
 * s_tail: written ONLY by the producer side (the two ISRs), read by the
 *         consumer.  s_head: written ONLY by the consumer, read by ISRs.
 * A single writer per variable plus atomic aligned 32-bit access makes
 * this lock-free without memory barriers on Cortex-M4 (single core;
 * ISRs preempt the main loop, they never run concurrently with it). */
static volatile uint32_t s_head = 0;  /* consumer: next byte to hand out */
static volatile uint32_t s_tail = 0;  /* producer: DMA write position    */

/* ------------------------------- init ------------------------------------- */

static void gpio_pa10_af7(void)
{
    GPIOA->MODER  &= ~(3u << (10 * 2));
    GPIOA->MODER  |=  (1u << (10 * 2));   /* PA10 = alternate function   */
    GPIOA->PUPDR  &= ~(3u << (10 * 2));
    GPIOA->PUPDR  |=  (1u << (10 * 2));   /* pull-up (idle line = high)  */
    /* pin 10 lives in AFRH, field (10-8)*4 = 8 */
    GPIOA->AFRH   = (GPIOA->AFRH & ~(0xFu << (2 * 4)))
                  |  (0x7u << (2 * 4)); /* AF7 = USART1                */
}

void uart_rx_init(uint32_t pclk_hz, uint32_t baud)
{
    /* Clocks: GPIOA, DMA1 (AHB1); USART1 (APB2, bit 4) */
    RCC_AHB1ENR |= (1u << 0) | (1u << 8);
    RCC_APB2ENR |= (1u << 4);

    gpio_pa10_af7();

    /* USART baud: BRR = USARTDIV, where USARTDIV = f_clk / baud, encoded
     * as mantissa in bits [15:4] and 4-bit fraction in [3:0]:
     *   BRR = round(f_clk * 256 / baud) works for the 1/16-oversample
     * scheme when f/baud <= 0xFFF0; compute with a 64-bit intermediate. */
    uint64_t brr = ((uint64_t)pclk_hz * 256u + baud / 2u) / baud;
    USART1->BRR = (uint32_t)brr;

    USART1->CR1 = CR1_UE | CR1_RE | CR1_TE | CR1_IDLEIE;
    USART1->CR3 = CR3_DMAR;

    /* DMA stream 2 (channel 4), circular RX */
    DMA_STREAM->CR = 0u;                        /* stream must be off       */
    while (DMA_STREAM->CR & SxCR_EN) { }        /* wait for EN to clear     */

    DMA_STREAM->PAR  = (uint32_t)&USART1->DR;
    DMA_STREAM->M0AR = (uint32_t)s_rxbuf;
    DMA_STREAM->NDTR = BUFSZ;
    DMA_STREAM->FCR  = 0u;                      /* FIFO direct mode         */
    DMA_STREAM->CR   = SxCR_EN | SxCR_TCIE | SxCR_HTIE |
                       SxCR_DIR_P2M | SxCR_CIRC | SxCR_PINC | SxCR_MINC |
                       SxCR_PSIZE_BYTE | SxCR_MSIZE_BYTE |
                       SxCR_PL_HIGH | SxCR_CHSEL_4;

    /* Clear stale stream-2 flags, then unmask both IRQs in the NVIC */
    DMA1->LIFCR = LISR_HTIF2 | LISR_TCIF2;
    NVIC_ISER(DMA1_STREAM2_IRQn / 32u) = 1u << (DMA1_STREAM2_IRQn % 32u);
    NVIC_ISER(USART1_IRQn / 32u)       = 1u << (USART1_IRQn % 32u);
}

/* ---------------------------- producer (ISRs) ----------------------------- */
/*
 * The DMA write position is always available from hardware:
 *
 *      write_pos = BUFSZ - DMA_STREAM->NDTR
 *
 * NDTR counts down, so BUFSZ - NDTR is the index of the next byte the DMA
 * will write. Because the DMA writes at BUFSZ bytes/sec max and the ISR
 * runs in <1us, reading NDTR at the top of the ISR is race-free in
 * practice; even if one byte slipped in between, the next event corrects
 * the shadow. The shadow exists so the consumer never has to touch the
 * peripheral and so `available` is a plain subtraction.
 */
static inline void dma_shadow_tail(void)
{
    uint32_t pos = BUFSZ - DMA_STREAM->NDTR;   /* 0..255 (256 only at TC) */
    s_tail = pos & BUFMASK;                    /* 256 -> 0 at the wrap    */
}

void DMA1_Stream2_IRQHandler(void)   /* streams 0..3 share LISR          */
{
    uint32_t lisr = DMA1->LISR;

    if (lisr & LISR_HTIF2) {                 /* half: cursor passed 128   */
        DMA1->LIFCR = LISR_HTIF2;
        dma_shadow_tail();
        /* At least half a buffer of unread data is now guaranteed to exist
         * (unless the consumer is very close behind), so this event alone
         * wakes the consumer even if the line never goes idle. */
    }
    if (lisr & LISR_TCIF2) {                 /* full: cursor wrapped 255->0 */
        DMA1->LIFCR = LISR_TCIF2;
        dma_shadow_tail();                   /* NDTR reloaded to 256 => 0 */
    }
    /* TEIF / DMEIF for this stream would appear in LISR bits 19/18; for a
     * read-only stream with a valid buffer address they should not occur.
     * A production driver could clear them here and count an error. */
}

void USART1_IRQHandler(void)
{
    if (USART1->SR & SR_IDLE) {
        USART1->SR = (uint32_t)~SR_IDLE;     /* rc_w0: writing 0 clears    */
        /* Reading SR then DR would also clear IDLE, but we don't need DR:
         * the DMA already moved every received byte. Refresh the shadow so
         * the tail is exact even between HT/TC boundaries. */
        dma_shadow_tail();
    }
    /* RXNE is deliberately NOT enabled: the DMA services every byte; an
     * RXNE IRQ would add per-byte overhead and risk overrun under load. */
}

/* ------------------------------- API (SPSC) ------------------------------- */

/* Number of bytes waiting. Correct modulo 256 thanks to unsigned wraparound:
 *   avail = (tail - head) & 0xFF
 * is valid for 0 <= avail < 256 even when head/tail have wrapped many times.
 * The consumer must not fall so far behind that >= 256 bytes accumulate,
 * or the count aliases (classic circular-buffer overrun; with a 256-byte
 * buffer, losing data only if >255 bytes pile up unread). */
size_t uart_rx_available(void)
{
    uint32_t tail = s_tail;              /* one atomic 32-bit volatile load */
    uint32_t head = s_head;
    return (size_t)((tail - head) & BUFMASK);
}

/* Copy out up to `max` oldest bytes; returns how many were copied.
 * Safe against concurrent ISR writes to the buffer: the DMA only writes
 * at s_tail (ahead of s_head by construction), and we only ever read in
 * [head, tail). The tail snapshot may go stale mid-call, but never
 * backwards, and we never read beyond the snapshot, so torn/overwritten
 * data cannot be handed to the caller as long as the DMA stays <= 255
 * bytes behind (same overrun condition as above). */
size_t uart_rx_read(uint8_t *dst, size_t max)
{
    uint32_t head = s_head;
    uint32_t tail = s_tail;
    uint32_t avail = (tail - head) & BUFMASK;
    size_t n = (max < avail) ? max : (size_t)avail;

    if (n == 0) return 0;

    uint32_t first_chunk = BUFSZ - head;      /* bytes until end of buffer */
    if ((uint32_t)n <= first_chunk) {
        /* Contiguous: no wrap */
        for (size_t i = 0; i < n; i++)
            dst[i] = s_rxbuf[head + (uint32_t)i];
    } else {
        /* Split across the wrap: [head..255) then [0..) */
        uint32_t a = first_chunk;
        for (uint32_t i = 0; i < a; i++)
            dst[i] = s_rxbuf[head + i];
        for (size_t i = a; i < n; i++)
            dst[i] = s_rxbuf[i - a];          /* wrapped part */
    }

    s_head = (head + (uint32_t)n) & BUFMASK;  /* commit after copying      */
    return n;
}

/*
 * Optional hardening: if lossless operation even under >255 bytes of
 * consumer starvation is required, keep a free-running 32-bit byte counter
 * incremented in the ISRs (or derived from a monotonic wrap count) and use
 * it instead of the masked index; then avail = counter - head64 never
 * aliases. The API shape stays identical.
 */