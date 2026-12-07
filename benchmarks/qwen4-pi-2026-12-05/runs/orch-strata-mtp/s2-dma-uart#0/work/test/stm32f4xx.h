/* Minimal fake CMSIS-style header for host testing of answer.c.
 * Provides only the register structs, bit macros, IRQn values and
 * CMSIS functions actually used by the driver.
 *
 * IMPORTANT: every macro name and bit position below is the REAL one from
 * ST's CMSIS device headers (stm32f4xx.h / stm32f407xx.h), so that code
 * written against this header compiles and behaves identically on real
 * silicon. Nothing is invented here. */
#ifndef STM32F4XX_FAKE_H
#define STM32F4XX_FAKE_H

#include <stddef.h>
#include <stdint.h>

/* ---------------------------------------------------------------- */
/* Register structures                                                */
/* ---------------------------------------------------------------- */

typedef struct {
    volatile uint32_t CR;
    volatile uint32_t NDTR;
    volatile uint32_t PAR;
    volatile uint32_t M0AR;
    volatile uint32_t M1AR;
    volatile uint32_t FCR;
} DMA_Stream_TypeDef;

typedef struct {
    volatile uint32_t LISR;   /* low  stream interrupt status  */
    volatile uint32_t HISR;   /* high stream interrupt status  */
    volatile uint32_t LIFCR;
    volatile uint32_t HIFCR;  /* high stream interrupt clear   */
} DMA_TypeDef;

typedef struct {
    volatile uint32_t SR;
    volatile uint32_t DR;
    volatile uint32_t BRR;
    volatile uint32_t CR1;
    volatile uint32_t CR2;
    volatile uint32_t CR3;
    volatile uint32_t GTPR;
} USART_TypeDef;

typedef struct {
    volatile uint32_t MODER;
    volatile uint32_t OTYPER;
    volatile uint32_t OSPEEDR;
    volatile uint32_t PUPDR;
    volatile uint32_t IDR;
    volatile uint32_t ODR;
    volatile uint32_t BSRR;
    volatile uint32_t LCKR;
    volatile uint32_t AFR[2];
} GPIO_TypeDef;

typedef struct {
    volatile uint32_t AHB1ENR;
    volatile uint32_t AHB2ENR;
    volatile uint32_t AHB3ENR;
    volatile uint32_t APB1ENR;
    volatile uint32_t APB2ENR;
} RCC_TypeDef;

/* ---------------------------------------------------------------- */
/* Peripheral instances & IRQ numbers                                */
/* ---------------------------------------------------------------- */

extern DMA_Stream_TypeDef *const DMA1_Stream5;
extern DMA_TypeDef *const DMA1;
extern USART_TypeDef *const USART2;
extern GPIO_TypeDef *const GPIOA;
extern RCC_TypeDef *const RCC;

/* Real STM32F407 vector numbers. */
typedef enum {
    DMA1_Stream5_IRQn = 16,
    USART2_IRQn       = 38
} IRQn_Type;

/* ---------------------------------------------------------------- */
/* Bit / field macros used by answer.c                               */
/* ---------------------------------------------------------------- */

/* RCC (real bit positions) */
#define RCC_AHB1ENR_GPIOAEN     (1u << 0)   /* bit 0  */
#define RCC_AHB1ENR_DMA1EN      (1u << 21)  /* bit 21 */
#define RCC_APB1ENR_USART2EN    (1u << 17)  /* bit 17 */

/* DMA stream CR (real bit positions) */
#define DMA_SxCR_EN         (1u << 0)   /* bit 0  */
#define DMA_SxCR_TEIE       (1u << 2)   /* bit 2  transfer error interrupt   */
#define DMA_SxCR_HTIE       (1u << 3)   /* bit 3  half transfer interrupt    */
#define DMA_SxCR_TCIE       (1u << 4)   /* bit 4  transfer complete interrupt */
#define DMA_SxCR_DIR_Pos    6u          /* bits 6..7  */
#define DMA_SxCR_CIRC       (1u << 8)   /* bit 8  */
#define DMA_SxCR_MINC       (1u << 10)  /* bit 10 */
#define DMA_SxCR_PSIZE_Pos  11u         /* bits 11..12 */
#define DMA_SxCR_MSIZE_Pos  13u         /* bits 13..14 */
#define DMA_SxCR_PL         (3u << 16)  /* bits 16..17 = 11 (high) */
#define DMA_SxCR_CHSEL_Pos  25u         /* bits 25..27 */

/* DMA interrupt status register HISR — streams 4..7 live in the HIGH half.
 * Real STM32F4 names are DMA_HISR_*IF<n> (there is no DMA_LISR_*IF5 /
 * DMA_IFCR_*IF5 in CMSIS). */
#define DMA_HISR_FEIF5    (1u << 6)   /* stream 5 FIFO error  */
#define DMA_HISR_DMEIF5   (1u << 8)   /* stream 5 direct mode */
#define DMA_HISR_TEIF5    (1u << 9)   /* stream 5 transfer error   */
#define DMA_HISR_HTIF5    (1u << 10)  /* stream 5 half transfer    */
#define DMA_HISR_TCIF5    (1u << 11)  /* stream 5 transfer complete */

/* DMA interrupt clear register HIFCR (write-1-to-clear) */
#define DMA_HIFCR_CFEIF5   (1u << 6)
#define DMA_HIFCR_CDMEIF5  (1u << 8)
#define DMA_HIFCR_CTEIF5   (1u << 9)
#define DMA_HIFCR_CHTIF5   (1u << 10)
#define DMA_HIFCR_CTCIF5   (1u << 11)

/* USART SR (real bit positions) */
#define USART_SR_PE    (1u << 0)  /* parity error   */
#define USART_SR_FE    (1u << 1)  /* framing error  */
#define USART_SR_NE    (1u << 2)  /* noise error    */
#define USART_SR_ORE   (1u << 3)  /* overrun error  */
#define USART_SR_IDLE  (1u << 4)  /* idle line      */
#define USART_SR_RXNE  (1u << 5)  /* read data reg not empty */

/* USART CR1 / CR3 (real bit positions) */
#define USART_CR1_RE      (1u << 2)
#define USART_CR1_IDLEIE  (1u << 4)
#define USART_CR1_UE      (1u << 13)
#define USART_CR3_EIE     (1u << 0)
#define USART_CR3_DMAR    (1u << 6)

/* ---------------------------------------------------------------- */
/* CMSIS functions (host stubs)                                      */
/* ---------------------------------------------------------------- */

void NVIC_SetPriority(IRQn_Type irq, uint32_t priority);
void NVIC_EnableIRQ(IRQn_Type irq);
#define __DMB() __asm volatile("" ::: "memory") /* compiler barrier */

#endif /* STM32F4XX_FAKE_H */