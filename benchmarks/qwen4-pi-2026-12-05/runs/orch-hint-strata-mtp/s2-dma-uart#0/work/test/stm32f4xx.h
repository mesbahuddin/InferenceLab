/* ===========================================================================
 * test/stm32f4xx.h — MINIMAL MOCK of the ST CMSIS device header, just enough
 * to compile and unit-test answer.c on a host (gcc).  Register layouts and
 * bit positions mirror the real stm32f407xx.h / RM0090 so the test exercises
 * the real bit arithmetic.  NOT for hardware use.
 * =========================================================================== */
#ifndef STM32F4XX_H_MOCK
#define STM32F4XX_H_MOCK

#include <stddef.h>
#include <stdint.h>

/* ---- CMSIS core bits we need ------------------------------------------- */
#define __IO volatile

static inline void __DMB(void) { __asm volatile("" ::: "memory"); }
static inline void __DSB(void) { __asm volatile("" ::: "memory"); }

/* ---- Interrupt numbers (real values) ----------------------------------- */
typedef enum {
    DMA1_Stream0_IRQn = 12,
    DMA1_Stream5_IRQn = 16,
    /* ... */
    USART2_IRQn       = 38,
} IRQn_Type;

void NVIC_EnableIRQ(IRQn_Type irq);
void NVIC_DisableIRQ(IRQn_Type irq);
void NVIC_ClearPendingIRQ(IRQn_Type irq);
void NVIC_SetPriority(IRQn_Type irq, uint32_t pri);

/* ---- RCC ---------------------------------------------------------------- */
typedef struct {
    __IO uint32_t AHB1ENR;
    __IO uint32_t AHB2ENR;
    __IO uint32_t AHB3ENR;
    __IO uint32_t APB1ENR;
    __IO uint32_t APB2ENR;
} RCC_TypeDef;

#define RCC_AHB1ENR_GPIOAEN     (1UL << 0)
#define RCC_APB1ENR_USART2EN    (1UL << 17)

extern RCC_TypeDef mock_rcc;
#define RCC (&mock_rcc)

/* ---- GPIO ---------------------------------------------------------------- */
typedef struct {
    __IO uint32_t MODER;
    __IO uint32_t OTYPER;
    __IO uint32_t OSPEEDR;
    __IO uint32_t PUPDR;
    __IO uint32_t IDR;
    __IO uint32_t ODR;
    __IO uint32_t BSRR;
    __IO uint32_t LCKR;
    __IO uint32_t AFR[2];
} GPIO_TypeDef;

/* AFRL pin 3 field = bits 15:12 (real header: GPIO_AFRL_AFSEL3_Pos = 12) */
#define GPIO_MODER_MODE3_Msk    (0x3UL << 6)
#define GPIO_MODER_MODE3_1      (0x2UL << 6)   /* 10b = alternate function  */
#define GPIO_AFRL_AFSEL3_Pos    (12U)
#define GPIO_AFRL_AFSEL3_Msk    (0xFUL << 12)
#define GPIO_PUPDR_PUPD3_Msk    (0x3UL << 6)
#define GPIO_PUPDR_PUPD3_0      (0x1UL << 6)   /* 01b = pull-up             */

extern GPIO_TypeDef mock_gpioa;
#define GPIOA (&mock_gpioa)

/* ---- USART ---------------------------------------------------------------- */
typedef struct {
    __IO uint32_t SR;
    __IO uint32_t DR;
    __IO uint32_t BRR;
    __IO uint32_t CR1;
    __IO uint32_t CR2;
    __IO uint32_t CR3;
    __IO uint32_t GTPR;
} USART_TypeDef;

/* Real bit positions (stm32f407xx.h): */
#define USART_SR_PE             (1UL << 0)
#define USART_SR_FE             (1UL << 1)
#define USART_SR_NE             (1UL << 2)
#define USART_SR_ORE            (1UL << 3)
#define USART_SR_IDLE           (1UL << 4)
#define USART_SR_RXNE           (1UL << 5)
#define USART_CR1_RE            (1UL << 2)
#define USART_CR1_TE            (1UL << 3)
#define USART_CR1_IDLEIE        (1UL << 4)
#define USART_CR1_UE            (1UL << 13)
#define USART_CR3_DMAR          (1UL << 6)

extern USART_TypeDef mock_usart2;
#define USART2 (&mock_usart2)

/* ---- DMA ------------------------------------------------------------------ */
typedef struct {
    __IO uint32_t CR;
    __IO uint32_t NDTR;
    __IO uint32_t PAR;
    __IO uint32_t M0AR;
    __IO uint32_t M1AR;
    __IO uint32_t FCR;
} DMA_Stream_TypeDef;

typedef struct {
    __IO uint32_t LISR;
    __IO uint32_t HISR;
    __IO uint32_t LIFCR;
    __IO uint32_t HIFCR;
    DMA_Stream_TypeDef Stream[8];
} DMA_TypeDef;

/* DMA_SxCR fields (RM0090 / stm32f407xx.h): */
#define DMA_SxCR_EN             (1UL << 0)
#define DMA_SxCR_FTFIE          (1UL << 1)
#define DMA_SxCR_TEIE           (1UL << 2)
#define DMA_SxCR_HTIE           (1UL << 3)
#define DMA_SxCR_TCIE           (1UL << 4)
#define DMA_SxCR_PFCTRL         (1UL << 5)
#define DMA_SxCR_DIR_Pos        (6U)
#define DMA_SxCR_CIRC           (1UL << 8)
#define DMA_SxCR_PINC           (1UL << 9)
#define DMA_SxCR_MINC           (1UL << 10)
#define DMA_SxCR_POSIZE_Pos     (11U)
#define DMA_SxCR_MSIZE_Pos      (13U)
#define DMA_SxCR_PL_Pos         (16U)
#define DMA_SxCR_CT             (1UL << 19)
#define DMA_SxCR_DBM            (1UL << 18)
#define DMA_SxCR_CHSEL_Pos      (25U)
#define DMA_SxCR_CHSEL_Msk      (0x7UL << DMA_SxCR_CHSEL_Pos)
#define DMA_SxCR_PL_Msk         (0x3UL << DMA_SxCR_PL_Pos)
#define DMA_SxCR_DIR_Msk        (0x3UL << DMA_SxCR_DIR_Pos)

/* Stream 5 flags live in the HIGH register block (streams 4..7): */
#define DMA_HISR_TEIF5          (1UL << 9)
#define DMA_HISR_HTIF5          (1UL << 10)
#define DMA_HISR_TCIF5          (1UL << 11)
#define DMA_HIFCR_CTEIF5        (1UL << 9)
#define DMA_HIFCR_CHTIF5        (1UL << 10)
#define DMA_HIFCR_CTCIF5        (1UL << 11)

extern DMA_TypeDef mock_dma1;
#define DMA1   (&mock_dma1)
#define DMA1_Stream5 (&mock_dma1.Stream[5])

#endif /* STM32F4XX_H_MOCK */