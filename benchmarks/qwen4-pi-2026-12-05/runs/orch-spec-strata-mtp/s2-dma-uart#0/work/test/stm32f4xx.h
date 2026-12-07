/* test/stm32f4xx.h — minimal host-side stub of the CMSIS register layer
 * used by answer.c.  Macro names AND bit values match the real ST headers
 * (cmsis-device-f4: stm32f411xe.h / stm32f407xx.h) so the same answer.c
 * compiles unmodified on host and target.  Only the registers the driver
 * touches exist.
 *
 * Key mapping facts (RM0090 Table 43 / RM0383 Table 27):
 *   USART2_RX = DMA1 Stream 5, Channel 4 (CHSEL=4).
 *   Stream 5 flags live in DMA1 HISR/HIFCR (high half); LISR/LIFCR only
 *   cover streams 0..3. */
#ifndef STM32F4XX_H
#define STM32F4XX_H

#include <stdint.h>
#include <stddef.h>

typedef struct {
    volatile uint32_t MODER, OTYPER, OSPEEDR, PUPDR, IDR, ODR, BSRR, LCKR;
    volatile uint32_t AFR[2];
} GPIO_TypeDef;

typedef struct {
    volatile uint32_t AHB1ENR, AHB2ENR, AHB3ENR;
    volatile uint32_t APB1ENR, APB2ENR;
} RCC_TypeDef;

typedef struct {
    volatile uint32_t SR, DR, BRR, CR1, CR2, CR3, GTPR;
} USART_TypeDef;

typedef struct {
    volatile uint32_t CR, NDTR;
    /* Address registers are 32-bit on target (uint32_t in the real header);
     * uintptr_t here so host pointers survive the round trip. */
    volatile uintptr_t PAR, M0AR, M1AR;
    volatile uint32_t FCR;
} DMA_Stream_TypeDef;

typedef struct {
    volatile uint32_t LIFCR, LISR, HIFCR, HISR;
} DMA_TypeDef;

/* Shared register instances (defined in stm32_stub.c). */
extern GPIO_TypeDef       *const GPIOA;
extern RCC_TypeDef        *const RCC;
extern USART_TypeDef      *const USART2;
extern DMA_TypeDef        *const DMA1;
extern DMA_Stream_TypeDef *const DMA1_Stream5_inst;

/* ---- Deterministic ISR-injection hook (host test only) -------------------
 * answer.c only touches the stream registers through DMA1_Stream5, so the
 * macro below routes EVERY such access through stub_stream_pre(), which
 * runs an optional one-shot test callback immediately BEFORE the register
 * access.  This lets a test inject "the TC ISR ran right here" at the only
 * point the driver exposes inside its sampling sequence (the NDTR load in
 * rx_unread): the callback fires the real ISR while NDTR still holds its
 * pre-hook value, so the driver observes exactly the sample pair the real
 * DMA-wrap/TC-preemption interleaving produces.
 * The real ST headers define none of this, so answer.c compiles unchanged
 * against both the stub and the real headers. */
typedef void (*stub_stream_hook_t)(void);
void stub_set_stream_hook(stub_stream_hook_t hook);  /* one-shot */
DMA_Stream_TypeDef *stub_stream_pre(void);
#define DMA1_Stream5 (stub_stream_pre(), DMA1_Stream5_inst)

/* IRQ numbers — same values as the real device header. */
typedef enum {
    DMA1_Stream5_IRQn = 16,
    USART2_IRQn       = 38
} IRQn_Type;

void NVIC_EnableIRQ(IRQn_Type irq);
void NVIC_ClearPendingIRQ(IRQn_Type irq);

/* Barrier is a no-op on the host (single-threaded simulation). */
#define __DMB() ((void)0)

/* RCC enable bits */
#define RCC_AHB1ENR_GPIOAEN   (1u << 0)
#define RCC_AHB1ENR_DMA1EN    (1u << 12)
#define RCC_APB1ENR_USART2EN  (1u << 17)

/* USART bits (values per stm32f411xe.h) */
#define USART_SR_PE     (1u << 0)
#define USART_SR_FE     (1u << 1)
#define USART_SR_NE     (1u << 2)
#define USART_SR_ORE    (1u << 3)
#define USART_SR_IDLE   (1u << 4)
#define USART_CR1_RE    (1u << 2)
#define USART_CR1_IDLEIE (1u << 4)
#define USART_CR1_UE    (1u << 13)
#define USART_CR3_EIE   (1u << 0)
#define USART_CR3_DMAR  (1u << 6)

/* DMA stream CR bits (values per stm32f411xe.h stm32f407xx.h). */
#define DMA_SxCR_EN        (0x1UL << 0)
#define DMA_SxCR_TEIE      (0x1UL << 2)
#define DMA_SxCR_HTIE      (0x1UL << 3)
#define DMA_SxCR_TCIE      (0x1UL << 4)
#define DMA_SxCR_CIRC      (0x1UL << 8)
#define DMA_SxCR_MINC      (0x1UL << 10)
#define DMA_SxCR_PINC      (0x1UL << 9)   /* single bit on real hardware */
#define DMA_SxCR_PL_Pos    (16U)
#define DMA_SxCR_PL_Msk    (0x3UL << DMA_SxCR_PL_Pos)
#define DMA_SxCR_CHSEL_Pos (25U)
#define DMA_SxCR_CHSEL_Msk (0x7UL << DMA_SxCR_CHSEL_Pos)
#define DMA_SxCR_CHSEL_0   (0x1UL << DMA_SxCR_CHSEL_Pos)
#define DMA_SxCR_CHSEL_1   (0x2UL << DMA_SxCR_CHSEL_Pos)
#define DMA_SxCR_CHSEL_2   (0x4UL << DMA_SxCR_CHSEL_Pos)  /* CHSEL field = 4 */

/* DMA1 stream-5 interrupt flags: HIGH half (HISR status / HIFCR clear).
 * Values per stm32f411xe.h.  NOTE: LISR/LIFCR cover streams 0..3 only. */
#define DMA_HISR_DMEIF5    (0x1UL << 8)
#define DMA_HISR_TEIF5     (0x1UL << 9)
#define DMA_HISR_HTIF5     (0x1UL << 10)
#define DMA_HISR_TCIF5     (0x1UL << 11)
#define DMA_HIFCR_CDMEIF5  DMA_HISR_DMEIF5
#define DMA_HIFCR_CTEIF5   DMA_HISR_TEIF5
#define DMA_HIFCR_CHTIF5   DMA_HISR_HTIF5
#define DMA_HIFCR_CTCIF5   DMA_HISR_TCIF5
/* A foreign-stream flag (stream 1, low half) to prove the ISR masks. */
#define DMA_LISR_TCIF1     (0x1UL << 11)

#endif /* STM32F4XX_H */