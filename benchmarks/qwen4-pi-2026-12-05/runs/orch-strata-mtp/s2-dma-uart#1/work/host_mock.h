/*
 * host_mock.h -- minimal register mock so answer.c compiles & runs on a PC.
 *
 * Only the registers/fields actually touched by answer.c are modelled.
 * Bit values are the real STM32F4 (RM0090 / ST CMSIS device header) values.
 */
#ifndef HOST_MOCK_H
#define HOST_MOCK_H

#include <stdint.h>
#include <stddef.h>
#include <string.h>

/* Memory barrier: real DMB on Cortex-M4. */
#define __DMB() __sync_synchronize()

/* ------------------------------------------------------------------ */
/* Peripheral register structs (only used fields, all volatile u32)   */
/* ------------------------------------------------------------------ */

typedef struct {
    volatile uint32_t SR;
    volatile uint32_t DR;
    volatile uint32_t BRR;
    volatile uint32_t CR1;
    volatile uint32_t CR3;
} USART_Mock_t;

typedef struct {
    volatile uint32_t  CR;
    volatile uint32_t  NDTR;
    volatile uintptr_t PAR;   /* uintptr_t: 64-bit-safe host address */
    volatile uintptr_t M0AR;
    volatile uint32_t  FCR;
} DMA_Stream_Mock_t;

typedef struct {
    volatile uint32_t HISR;   /* read: status */
    volatile uint32_t HIFCR;  /* write-1-to-clear */
} DMA_Mock_t;

typedef struct {
    volatile uint32_t AHB1ENR;
    volatile uint32_t APB1ENR;
} RCC_Mock_t;

typedef struct {
    volatile uint32_t MODER;
    volatile uint32_t AFR[2];
    volatile uint32_t PUPDR;
} GPIO_Mock_t;

/* ------------------------------------------------------------------ */
/* Global mock instances + peripheral macros                          */
/* ------------------------------------------------------------------ */

static USART_Mock_t      mock_USART2;
static DMA_Mock_t        mock_DMA1;
static DMA_Stream_Mock_t mock_DMA1_Stream5;
static RCC_Mock_t        mock_RCC;
static GPIO_Mock_t       mock_GPIOA;

#define USART2        (&mock_USART2)
#define DMA1          (&mock_DMA1)
#define DMA1_Stream5  (&mock_DMA1_Stream5)
#define RCC           (&mock_RCC)
#define GPIOA         (&mock_GPIOA)

/* ------------------------------------------------------------------ */
/* USART bit definitions (STM32F4 values)                             */
/* ------------------------------------------------------------------ */
#define USART_SR_PE     ((uint32_t)0x00000001u)
#define USART_SR_FE     ((uint32_t)0x00000002u)
#define USART_SR_NE     ((uint32_t)0x00000004u)
#define USART_SR_ORE    ((uint32_t)0x00000008u)
#define USART_SR_IDLE   ((uint32_t)0x00000010u)

#define USART_CR1_RE    ((uint32_t)0x00000004u)
#define USART_CR1_IDLEIE ((uint32_t)0x00000010u)
#define USART_CR1_TE    ((uint32_t)0x00000008u)
#define USART_CR1_UE    ((uint32_t)0x00002000u)

#define USART_CR3_DMAR  ((uint32_t)0x00000040u)

/* ------------------------------------------------------------------ */
/* DMA stream CR bit definitions (real STM32F4 CMSIS names/values)    */
/* ------------------------------------------------------------------ */
#define DMA_SxCR_EN          ((uint32_t)0x00000001u) /* bit 0  */
#define DMA_SxCR_TEIE        ((uint32_t)0x00000004u) /* bit 2  */
#define DMA_SxCR_HTIE        ((uint32_t)0x00000008u) /* bit 3  */
#define DMA_SxCR_TCIE        ((uint32_t)0x00000010u) /* bit 4  */
#define DMA_SxCR_CIRC        ((uint32_t)0x00000100u) /* bit 8  */
#define DMA_SxCR_MINC        ((uint32_t)0x00000400u) /* bit 10 */
#define DMA_SxCR_PL_1        ((uint32_t)(1u<<17))    /* PL=10b: priority high */
#define DMA_SxCR_CHSEL_Pos   (25u)                   /* channel-select field position */

/* ------------------------------------------------------------------ */
/* DMA1 HISR / HIFCR bit definitions for stream 5 (real STM32F4/RM0090)*/
/* ------------------------------------------------------------------ */
#define DMA_HISR_FEIF5   ((uint32_t)(1u<<6))  /* bit 6  */
#define DMA_HISR_DMEIF5  ((uint32_t)(1u<<8))  /* bit 8  */
#define DMA_HISR_TEIF5   ((uint32_t)(1u<<9))  /* bit 9  */
#define DMA_HISR_HTIF5   ((uint32_t)(1u<<10)) /* bit 10 */
#define DMA_HISR_TCIF5   ((uint32_t)(1u<<11)) /* bit 11 */

#define DMA_HIFCR_CFEIF5   ((uint32_t)(1u<<6))  /* bit 6  */
#define DMA_HIFCR_CDMEIF5  ((uint32_t)(1u<<8))  /* bit 8  */
#define DMA_HIFCR_CTEIF5   ((uint32_t)(1u<<9))  /* bit 9  */
#define DMA_HIFCR_CHTIF5   ((uint32_t)(1u<<10)) /* bit 10 */
#define DMA_HIFCR_CTCIF5   ((uint32_t)(1u<<11)) /* bit 11 */

/* ------------------------------------------------------------------ */
/* RCC / GPIO bit definitions                                         */
/* ------------------------------------------------------------------ */
#define RCC_AHB1ENR_GPIOAEN  ((uint32_t)0x00000001u)  /* bit 0  */
#define RCC_AHB1ENR_DMA1EN   ((uint32_t)(1u<<21))     /* bit 21 */
#define RCC_APB1ENR_USART2EN ((uint32_t)0x00020000u)  /* bit 17 */

/* ------------------------------------------------------------------ */
/* NVIC stubs                                                         */
/* ------------------------------------------------------------------ */
typedef enum IRQn_Mock {
    NonMaskableInt_IRQn   = -14,
    USART2_IRQn           = 38,
    DMA1_Stream5_IRQn     = 53,
} IRQn_Mock_t;

static inline void NVIC_SetPriority(IRQn_Mock_t irq, uint32_t prio)
{
    (void)irq; (void)prio;
}

static inline void NVIC_EnableIRQ(IRQn_Mock_t irq)
{
    (void)irq;
}

#endif /* HOST_MOCK_H */