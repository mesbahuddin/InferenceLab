/*
 * answer.c — UART receive driver for STM32F4 (register-level, no HAL)
 *
 * - DMA2 Stream 2 (mapped to USART1_RX, channel 4) in circular mode
 *   filling a static 256-byte buffer (8-bit bytes, periph->memory)
 * - USART IDLE-line interrupt (message-boundary detection)
 * - DMA half-transfer and transfer-complete interrupts (data delivery)
 * - Lock-free SPSC API: uart_rx_available() / uart_rx_read()
 *
 * Target baseline (RM0090, STM32F405xx/07xx):
 *   USART1  @ 0x40011000, IRQ 37   (APB2)
 *   DMA2    @ 0x40026400, Stream 2 IRQ 58 (AHB1)
 *
 * All register offsets / bit names are defined below because CMSIS/HAL
 * headers are not available in this environment.
 */

#include <stdint.h>
#include <stddef.h>

/* --------------------------------------------------------------------------
 * Register definitions (all offsets/bits the driver uses)
 * ------------------------------------------------------------------------*/

#define RCC_BASE                        0x40023800UL
#define RCC_AHB1ENR                     (*(volatile uint32_t *)(RCC_BASE + 0x30UL))
#define RCC_APB2ENR                     (*(volatile uint32_t *)(RCC_BASE + 0x44UL))
#define DMA2_CLK_EN                    (1UL << 22)   /* DMA2EN (AHB1ENR)  */
#define USART1_CLK_EN                  (1UL << 4)    /* USART1EN (APB2ENR) */

#define USART1_BASE                     0x40011000UL
#define USART1_SR                       (*(volatile uint32_t *)(USART1_BASE + 0x00UL))
#define USART1_DR                       (*(volatile uint32_t *)(USART1_BASE + 0x04UL))
#define USART1_BRR                      (*(volatile uint32_t *)(USART1_BASE + 0x08UL))
#define USART1_CR1                      (*(volatile uint32_t *)(USART1_BASE + 0x0CUL))
#define USART1_CR2                      (*(volatile uint32_t *)(USART1_BASE + 0x10UL))
#define USART1_CR3                      (*(volatile uint32_t *)(USART1_BASE + 0x14UL))

/* USART_SR flags (bit numbers per RM0090 Table 58, §30.3.1) */
#define USART_CTS                (1UL << 9)
#define USART_LBD                 (1UL << 8)
#define USART_TXE                 (1UL << 7)
#define USART_TC                  (1UL << 6)
#define USART_RXNE                (1UL << 5)
#define USART_IDLE                (1UL << 4)
#define USART_ORE                 (1UL << 3)
#define USART_NF                  (1UL << 2)
#define USART_FE                  (1UL << 1)
#define USART_PE                  (1UL << 0)

/* USART_CR1 bits (bit numbers per RM0090 §30.3.1) */
#define USART_UE                  (1UL << 13)   /* USART enable          */
#define USART_M                   (1UL << 12)   /* 0: 8-bit data, 1: 9-bit
                                                   (9-bit also for DMA rx here?
                                                    M=0 -> 8-bit)              */
#define USART_WAKE                (1UL << 11)
#define USART_PCE                 (1UL << 10)
#define USART_PS                  (1UL << 9)
#define USART_PEIE                (1UL << 8)
#define USART_TXEIE               (1UL << 7)
#define USART_TCIE                (1UL << 6)
#define USART_RXNEIE              (1UL << 5)
#define USART_IDLEIE              (1UL << 4)    /* IDLE interrupt enable */
#define USART_TE                  (1UL << 3)
#define USART_RE                  (1UL << 2)    /* receiver enable      */
#define USART_RWU                 (1UL << 1)
#define USART_SBK                 (1UL << 0)

/* USART_CR3 bits (bit numbers per RM0090 §30.3.3) */
#define USART_DMAR                (1UL << 6)    /* DMA receiver enable  */
#define USART_DMAT                (1UL << 7)    /* DMA transmitter enable */

/* DMA2 (base 0x40026400), streams 0-3 low group */
#define DMA2_BASE                 0x40026400UL
#define DMA_LISR                  (*(volatile uint32_t *)(DMA2_BASE + 0x04UL))
#define DMA_LIFCR                 (*(volatile uint32_t *)(DMA2_BASE + 0x00UL))

/* DMA Stream 2 registers (base + 0x10 + 0x18*2 = 0x40 .. 0x54) */
#define DMA2_S2_CR                (*(volatile uint32_t *)(DMA2_BASE + 0x40UL))
#define DMA2_S2_NDTR              (*(volatile uint32_t *)(DMA2_BASE + 0x44UL))
#define DMA2_S2_PAR               (*(volatile uint32_t *)(DMA2_BASE + 0x48UL))
#define DMA2_S2_M0AR              (*(volatile uint32_t *)(DMA2_BASE + 0x4CUL))
#define DMA2_S2_FCR               (*(volatile uint32_t *)(DMA2_BASE + 0x54UL))

/* DMA_SxCR bit fields (bit numbers per RM0090 Table 58, §10.5.4) */
#define DMA_CHSEL_SHIFT           25
#define DMA_CHSEL(n)              (((uint32_t)(n) << DMA_CHSEL_SHIFT))
#define DMA_MBURST(n)             (((uint32_t)(n) << 23))
#define DMA_PBURST(n)             (((uint32_t)(n) << 21))
#define DMA_PL_SHIFT              16
#define DMA_PL(n)                 (((uint32_t)(n) << DMA_PL_SHIFT))
/* PL values: 00 Low, 01 Medium, 10 High, 11 Very high */
#define DMA_PL_LOW                0
#define DMA_PL_MED                1
#define DMA_PL_HIGH               2
#define DMA_PL_VHIGH              3
#define DMA_PINCOS                (1UL << 15)
#define DMA_MSIZE(n)              (((uint32_t)(n) << 13))
#define DMA_PSIZE(n)              (((uint32_t)(n) << 11))
#define DMA_MINC                  (1UL << 10)
#define DMA_PINC                  (1UL << 9)
#define DMA_CIRC                  (1UL << 8)
#define DMA_DIR(n)                (((uint32_t)(n) << 6))
/* DIR: 00 periph->memory, 01 memory->periph, 10 memory->memory */
#define DMA_PFCTRL                (1UL << 5)
#define DMA_TCIE                  (1UL << 4)
#define DMA_HTIE                  (1UL << 3)
#define DMA_TEIE                  (1UL << 2)
#define DMA_DMEIE                 (1UL << 1)
#define DMA_EN                    (1UL << 0)

/* DMA flow control / size values */
#define DMA_DIR_P2M               0      /* peripheral-to-memory (DIR[1:0]=00) */
#define DMA_MSIZE_BYTE            0
#define DMA_PSIZE_BYTE            0
#define DMA_CHSEL_USART1_RX       4      /* Table 44: DMA2 channel 4 -> USART1_RX */

/* DMA_SxFCR bit fields (bit numbers per RM0090 §10.5.7) */
#define DMA_FEIE                   (1UL << 7)
/* FS[2:0] bits 5:3 read-only; DMDIS bit 2; FTH[1:0] bits 1:0 — all left at reset */

/* DMA interrupt flag bits (LISR/LIFCR, streams 0-3) — bit positions per RM0090 §10.5.1 */
#define DMA_TCIF2                 (1UL << 21)   /* stream 2 TCIF */
#define DMA_HTIF2                 (1UL << 20)   /* stream 2 HTIF */
#define DMA_TEIF2                 (1UL << 19)
#define DMA_DMEIF2                (1UL << 18)
#define DMA_FEIF2                 (1UL << 16)

/* NVIC (ARMv7-M) — interrupt numbers */
#define USART1_IRQ                37
#define DMA2_STREAM2_IRQ          58

#define NVIC_ISER0                (*(volatile uint32_t *)0xE000E100UL)
#define NVIC_ISER1                (*(volatile uint32_t *)0xE000E104UL)
#define NVIC_AIRCR                 (*(volatile uint32_t *)0xE000E010UL)
#define NVIC_PRIREG_BASE          (*(volatile uint32_t *)0xE000E400UL)

/* --------------------------------------------------------------------------
 * API
 * ------------------------------------------------------------------------*/

#define UART_RX_BUFFER_SIZE       256u

/* Write barriers / read fence */
#define DMB()  __asm volatile ("dmb" ::: "memory")
#define DSB()  __asm volatile ("dsb" ::: "memory")

/* --------------------------------------------------------------------------
 * Shared state — single producer (DMA engine / ISR), single consumer
 * (the main loop). Lock-free SPSC.
 * ------------------------------------------------------------------------*/

/* 256-byte receive buffer. DMA writes it via the memory bus; the main loop
 * reads it. 8-bit MSIZE — no alignment requirement beyond byte. */
static volatile uint8_t rx_buffer[UART_RX_BUFFER_SIZE];

/* Absolute byte counters (not masked). 64-bit avoids overflow entirely. */
static volatile uint32_t rx_head_abs = 0;    /* written ONLY by DMA ISR */
static uint32_t           rx_tail_abs = 0;   /* written ONLY by uart_rx_read() */

/* IDLE-event diagnostic counter (message boundary detected) */
static volatile uint32_t rx_idle_events = 0;

/* --------------------------------------------------------------------------
 * NVIC helpers
 * ------------------------------------------------------------------------*/

static inline void nvic_enable_irq(uint8_t irq)
{
    /* ISER0 covers IRQ 0..31, ISER1 covers IRQ 32..63 */
    if (irq < 32u) {
        NVIC_ISER0 = (1UL << irq);
    } else {
        uint8_t bit = (uint8_t)(irq - 32u);
        NVIC_ISER1 = (1UL << bit);
    }
}

static inline void nvic_set_priority(uint8_t irq, uint8_t priority)
{
    NVIC_AIRCR = 0x05FA0000UL;
    NVIC_PRIREG_BASE[irq] = (uint32_t)priority;
    NVIC_AIRCR = 0u;
}

/* --------------------------------------------------------------------------
 * uart_rx_init — called once from the startup/main before any DMA traffic
 * ------------------------------------------------------------------------*/

void uart_rx_init(uint32_t pclk_hz, uint32_t baud_rate)
{
    /* 1. Enable clocks */
    RCC_AHB1ENR |= DMA2_CLK_EN;
    RCC_APB2ENR |= USART1_CLK_EN;

    /* 2. Clear stale DMA interrupt flags (required before enabling TCIE/HTIE) */
    DMA_LIFCR = DMA_HTIF2 | DMA_TCIF2;

    /* 3. Compute BRR for 8N1, 16x oversampling (OVER8=0):
     *    BRR = round(pclk / (16 * baud)), stored as mant(12b)<<4 | frac(4b) */
    {
        uint32_t den  = 16u * baud_rate;                 /* 16 * baud */
        uint64_t num  = (uint64_t)pclk_hz * 16u;         /* (real*16) numerator */
        uint32_t fixed = (uint32_t)((num + den / 2u) / den); /* round(pclk/baud) * 1 */
        /* fixed = real_BRR * 16, i.e. mant*16+frac in Q4 */
        uint32_t mant = (fixed >> 4) & 0x0FFFu;
        uint32_t frac = (fixed & 0x0Fu);
        USART1_BRR = (mant << 4) | frac;
    }

    /* 4. Configure USART1: UE=1, M=0 (8-bit), RE=1, IDLEIE=1 (RXNEIE=0) */
    USART1_CR1 = USART_UE | USART_RE | USART_IDLEIE;

    /* 5. Configure DMA: stream 2, channel 4 (USART1_RX), 8-bit, CIRC */
    DMA2_S2_PAR  = (uint32_t)&USART1_DR;                 /* source = DR */
    DMA2_S2_M0AR = (uint32_t)rx_buffer;                  /* destination = buffer */
    DMA2_S2_NDTR = UART_RX_BUFFER_SIZE;                  /* 256 bytes per cycle */

    DMA2_S2_CR = DMA_CHSEL(DMA_CHSEL_USART1_RX)
               | DMA_MSIZE(DMA_MSIZE_BYTE)
               | DMA_PSIZE(DMA_PSIZE_BYTE)
               | DMA_MINC
               | DMA_CIRC
               | DMA_DIR(DMA_DIR_P2M)
               | DMA_PL(DMA_PL_MED)
               | DMA_HTIE
               | DMA_TCIE;
    /* (EN stays 0 while we have no traffic; enables at the end) */

    /* 6. Enable DMA receiver on the USART (DMAR=1) */
    USART1_CR3 = USART_DMAR;

    /* 7. Clear any flags raised while we configured the stream */
    DMA_LIFCR = DMA_HTIF2 | DMA_TCIF2;

    /* 8. Enable NVIC */
    nvic_set_priority(USART1_IRQ, 5u);
    nvic_set_priority(DMA2_STREAM2_IRQ, 3u);
    nvic_enable_irq(USART1_IRQ);
    nvic_enable_irq(DMA2_STREAM2_IRQ);

    /* 9. Activate the stream */
    DMA2_S2_CR |= DMA_EN;
}

/* --------------------------------------------------------------------------
 * DMA Stream 2 interrupt handler — runs on half-transfer / transfer complete
 * ------------------------------------------------------------------------*/

void DMA2_Stream2_IRQHandler(void)
{
    uint32_t flags = DMA_LISR;

    if (flags & DMA_HTIF2) {
        /* half cycle of 256 bytes delivered -> +128 bytes */
        rx_head_abs += (UART_RX_BUFFER_SIZE / 2u);
    }
    if (flags & DMA_TCIF2) {
        /* full cycle of 256 bytes delivered -> +128 bytes */
        rx_head_abs += (UART_RX_BUFFER_SIZE / 2u);
    }
    if (flags & (DMA_HTIF2 | DMA_TCIF2)) {
        /* clear exactly the flags we handle (write 1 to LIFCR) */
        DMA_LIFCR = (flags & (DMA_HTIF2 | DMA_TCIF2));
    }
}

/* --------------------------------------------------------------------------
 * USART1 interrupt handler — IDLE line detected (message boundary)
 * ------------------------------------------------------------------------*/

void USART1_IRQHandler(void)
{
    uint32_t sr = USART1_SR;

    if ((sr & USART_IDLE) != 0u) {
        rx_idle_events++;
        /* Documented IDLE clear sequence: read SR then read DR.
         * Guard the DR read: if a byte is pending (RXNE set) it will be
         * consumed by the DMA — do not grab it in software, otherwise the
         * byte would be lost (the DMA request has not yet been serviced). */
        if ((sr & USART_RXNE) == 0u) {
            (void)USART1_SR;               /* re-read SR */
            (void)USART1_DR;               /* second read clears IDLE */
        }
        /* The IDLE flag will be re-raised if a new idle frame occurs;
         * the interrupt will fire again and re-clear. */
    }
}

/* --------------------------------------------------------------------------
 * SPSC lock-free API (main loop side)
 * ------------------------------------------------------------------------*/

static inline uint32_t rx_available_abs(void)
{
    /* Plain 32-bit volatile reads — no atomic type needed on 32-bit ARM. */
    uint32_t head = rx_head_abs;
    uint32_t tail = rx_tail_abs;
    /* Overflow check: if producer is >1 full cycle ahead, the consumer has
     * fallen behind and bytes were overwritten; resync tail. */
    if ((uint32_t)(head - tail) > UART_RX_BUFFER_SIZE) {
        rx_tail_abs = head - UART_RX_BUFFER_SIZE;
        tail = rx_tail_abs;
    }
    return (uint32_t)(head - tail);
}

size_t uart_rx_available(void)
{
    return (size_t)rx_available_abs();
}

size_t uart_rx_read(uint8_t *dst, size_t max)
{
    if (dst == NULL || max == 0u)
        return 0u;

    uint32_t head = rx_head_abs;
    uint32_t tail = rx_tail_abs;

    /* Overflow resync */
    if ((uint32_t)(head - tail) > UART_RX_BUFFER_SIZE) {
        tail = head - UART_RX_BUFFER_SIZE;
        rx_tail_abs = tail;
    }

    uint32_t avail = (uint32_t)(head - tail);

    /* Barrier: buffer reads must not be hoisted above the head load. */
    DMB();

    if ((uint32_t)max > avail)
        max = avail;

    /* Copy bytes out. Position = tail & 0xFF (256-byte buffer, power of 2). */
    for (size_t i = 0u; i < max; i++) {
        dst[i] = rx_buffer[(tail + i) & (UART_RX_BUFFER_SIZE - 1u)];
    }

    rx_tail_abs = (uint32_t)(tail + max);

    return max;
}

/* Diagnostic: how many IDLE (message-boundary) events were seen. */
size_t uart_rx_idle_events(void)
{
    return (size_t)rx_idle_events;
}
