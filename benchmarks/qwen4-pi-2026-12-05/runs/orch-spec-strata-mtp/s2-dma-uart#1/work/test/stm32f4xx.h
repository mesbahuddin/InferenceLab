/*
 * test/stm32f4xx.h - minimal mock of the ST CMSIS device header, ONLY for
 * host-side compilation/testing of answer.c.  Register names, struct layout
 * and bit positions match the real ST CMSIS stm32f407xx.h (v2.6.x) so that
 * answer.c is byte-for-byte the same code on target and on host.
 */
#ifndef STM32F4XX_H_MOCK
#define STM32F4XX_H_MOCK

#include <stddef.h>
#include <stdint.h>

#define __IO volatile

/* ------------------------------------------------------------ core intrinsics */

/* Host stand-in for the CMSIS data-memory barrier: on the real
 * Cortex-M4 __DMB() is an intrinsic; here a compiler barrier is enough
 * to exercise the ordering constraints in the read path. */
static inline void __DMB(void)
{
    __asm volatile("" ::: "memory");
}

/* ------------------------------------------------------------ NVIC (mock) */

typedef enum {
    DMA1_Stream5_IRQn = 16,
    USART2_IRQn       = 38
} IRQn_Type;

void NVIC_SetPriority(IRQn_Type irq, uint32_t prec);
void NVIC_EnableIRQ(IRQn_Type irq);

extern int mock_nvic_enabled[64];

/* ------------------------------------------------------------ GPIO */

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

#define GPIO_MODER_MODER3_Pos    (6U)
#define GPIO_MODER_MODER3_Msk    (0x3UL << GPIO_MODER_MODER3_Pos)
/* alias used by the real ST header */
#define GPIO_MODER_MODE3_Pos     (GPIO_MODER_MODER3_Pos)
#define GPIO_MODER_MODE3_Msk     (GPIO_MODER_MODER3_Msk)
#define GPIO_AFRL_AFSEL3_Pos     (12U)
#define GPIO_AFRL_AFSEL3_Msk     (0xFUL << GPIO_AFRL_AFSEL3_Pos)

/* ------------------------------------------------------------ RCC */

typedef struct {
    __IO uint32_t RESERVED0[8];
    __IO uint32_t AHB1ENR;   /* offset 0x30 */
    __IO uint32_t RESERVED1[8];
    __IO uint32_t APB1ENR;   /* offset 0x44 */
} RCC_TypeDef;

#define RCC_AHB1ENR_GPIOAEN_Pos   (0U)
#define RCC_AHB1ENR_GPIOAEN_Msk   (0x1UL << RCC_AHB1ENR_GPIOAEN_Pos)
#define RCC_AHB1ENR_DMA1EN_Pos    (21U)
#define RCC_AHB1ENR_DMA1EN_Msk    (0x1UL << RCC_AHB1ENR_DMA1EN_Pos)
#define RCC_APB1ENR_USART2EN_Pos  (17U)
#define RCC_APB1ENR_USART2EN_Msk  (0x1UL << RCC_APB1ENR_USART2EN_Pos)

/* ------------------------------------------------------------ USART */

typedef struct {
    __IO uint32_t SR;
    __IO uint32_t DR;
    __IO uint32_t BRR;
    __IO uint32_t CR1;
    __IO uint32_t CR2;
    __IO uint32_t CR3;
    __IO uint32_t GTPR;
} USART_TypeDef;

#define USART_SR_PE_Pos    (0U)
#define USART_SR_PE_Msk    (0x1UL << USART_SR_PE_Pos)
#define USART_SR_FE_Pos    (1U)
#define USART_SR_FE_Msk    (0x1UL << USART_SR_FE_Pos)
#define USART_SR_NE_Pos    (2U)
#define USART_SR_NE_Msk    (0x1UL << USART_SR_NE_Pos)
#define USART_SR_ORE_Pos   (3U)
#define USART_SR_ORE_Msk   (0x1UL << USART_SR_ORE_Pos)
#define USART_SR_IDLE_Pos  (4U)
#define USART_SR_IDLE_Msk  (0x1UL << USART_SR_IDLE_Pos)
#define USART_SR_TC_Pos    (6U)
#define USART_SR_TC_Msk    (0x1UL << USART_SR_TC_Pos)

#define USART_CR1_UE_Pos     (13U)
#define USART_CR1_UE_Msk     (0x1UL << USART_CR1_UE_Pos)
#define USART_CR1_RE_Pos     (2U)
#define USART_CR1_RE_Msk     (0x1UL << USART_CR1_RE_Pos)
#define USART_CR1_IDLEIE_Pos (4U)
#define USART_CR1_IDLEIE_Msk (0x1UL << USART_CR1_IDLEIE_Pos)

#define USART_CR3_DMAR_Pos  (6U)
#define USART_CR3_DMAR_Msk  (0x1UL << USART_CR3_DMAR_Pos)

/* ------------------------------------------------------------ DMA */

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
} DMA_TypeDef;

/* DMA_SxCR bit definitions (real values, channel 4 selection etc.) */
#define DMA_SxCR_EN_Pos        (0U)
#define DMA_SxCR_EN_Msk        (0x1UL << DMA_SxCR_EN_Pos)
#define DMA_SxCR_TEIE_Pos      (2U)
#define DMA_SxCR_TEIE_Msk      (0x1UL << DMA_SxCR_TEIE_Pos)
#define DMA_SxCR_HTIE_Pos      (3U)
#define DMA_SxCR_HTIE_Msk      (0x1UL << DMA_SxCR_HTIE_Pos)
#define DMA_SxCR_TCIE_Pos      (4U)
#define DMA_SxCR_TCIE_Msk      (0x1UL << DMA_SxCR_TCIE_Pos)
#define DMA_SxCR_PSIZE_Pos     (11U)
#define DMA_SxCR_PSIZE_Msk     (0x3UL << DMA_SxCR_PSIZE_Pos)
#define DMA_SxCR_PSIZE_0       (0x1UL << DMA_SxCR_PSIZE_Pos)
#define DMA_SxCR_MSIZE_Pos     (13U)
#define DMA_SxCR_MSIZE_Msk     (0x3UL << DMA_SxCR_MSIZE_Pos)
#define DMA_SxCR_MSIZE_0       (0x1UL << DMA_SxCR_MSIZE_Pos)
#define DMA_SxCR_MINC_Pos      (10U)
#define DMA_SxCR_MINC_Msk      (0x1UL << DMA_SxCR_MINC_Pos)
#define DMA_SxCR_CIRC_Pos      (8U)
#define DMA_SxCR_CIRC_Msk      (0x1UL << DMA_SxCR_CIRC_Pos)
#define DMA_SxCR_CHSEL_Pos     (25U)
#define DMA_SxCR_CHSEL_Msk     (0x7UL << DMA_SxCR_CHSEL_Pos)
#define DMA_SxCR_CHSEL_2       (0x4UL << DMA_SxCR_CHSEL_Pos)

/* Stream-5 flag bits: HISR/HIFCR field for DMA stream 5 is bits [11:6] */
#define DMA_HISR_FEIF5_Pos     (6U)
#define DMA_HISR_FEIF5_Msk     (0x1UL << DMA_HISR_FEIF5_Pos)
#define DMA_HISR_DMEIF5_Pos    (8U)
#define DMA_HISR_DMEIF5_Msk    (0x1UL << DMA_HISR_DMEIF5_Pos)
#define DMA_HISR_TEIF5_Pos     (9U)
#define DMA_HISR_TEIF5_Msk     (0x1UL << DMA_HISR_TEIF5_Pos)
#define DMA_HISR_HTIF5_Pos     (10U)
#define DMA_HISR_HTIF5_Msk     (0x1UL << DMA_HISR_HTIF5_Pos)
#define DMA_HISR_TCIF5_Pos     (11U)
#define DMA_HISR_TCIF5_Msk     (0x1UL << DMA_HISR_TCIF5_Pos)

#define DMA_HIFCR_CFEIF5_Pos   (6U)
#define DMA_HIFCR_CFEIF5_Msk   (0x1UL << DMA_HIFCR_CFEIF5_Pos)
#define DMA_HIFCR_CDMEIF5_Pos  (8U)
#define DMA_HIFCR_CDMEIF5_Msk  (0x1UL << DMA_HIFCR_CDMEIF5_Pos)
#define DMA_HIFCR_CTEIF5_Pos   (9U)
#define DMA_HIFCR_CTEIF5_Msk   (0x1UL << DMA_HIFCR_CTEIF5_Pos)
#define DMA_HIFCR_CHTIF5_Pos   (10U)
#define DMA_HIFCR_CHTIF5_Msk   (0x1UL << DMA_HIFCR_CHTIF5_Pos)
#define DMA_HIFCR_CTCIF5_Pos   (11U)
#define DMA_HIFCR_CTCIF5_Msk   (0x1UL << DMA_HIFCR_CTCIF5_Pos)

/* ------------------------------------------------------------ instances
 * The real header maps these to fixed peripheral addresses; the mock
 * backs them with plain RAM objects defined in mock_hw.c. */
extern GPIO_TypeDef  mock_gpioa;
extern RCC_TypeDef   mock_rcc;
extern USART_TypeDef mock_usart2;
extern DMA_TypeDef   mock_dma1;
extern DMA_Stream_TypeDef mock_dma1_stream5;

#define GPIOA         ((GPIO_TypeDef *)(&mock_gpioa))
#define RCC           ((RCC_TypeDef *)(&mock_rcc))
#define USART2        ((USART_TypeDef *)(&mock_usart2))
#define DMA1          ((DMA_TypeDef *)(&mock_dma1))
#define DMA1_Stream5  ((DMA_Stream_TypeDef *)(&mock_dma1_stream5))

/* ------------------------------------------------------------ short-form
 * mask macros, named exactly like the real ST CMSIS stm32f407xx.h */
#define USART_SR_PE              USART_SR_PE_Msk
#define USART_SR_FE              USART_SR_FE_Msk
#define USART_SR_NE              USART_SR_NE_Msk
#define USART_SR_ORE             USART_SR_ORE_Msk
#define USART_SR_IDLE            USART_SR_IDLE_Msk
#define USART_SR_TC              USART_SR_TC_Msk

#define USART_CR1_UE             USART_CR1_UE_Msk
#define USART_CR1_RE             USART_CR1_RE_Msk
#define USART_CR1_IDLEIE         USART_CR1_IDLEIE_Msk
#define USART_CR3_DMAR           USART_CR3_DMAR_Msk

#define RCC_AHB1ENR_GPIOAEN      RCC_AHB1ENR_GPIOAEN_Msk
#define RCC_AHB1ENR_DMA1EN       RCC_AHB1ENR_DMA1EN_Msk
#define RCC_APB1ENR_USART2EN     RCC_APB1ENR_USART2EN_Msk

#define DMA_SxCR_EN              DMA_SxCR_EN_Msk
#define DMA_SxCR_TEIE            DMA_SxCR_TEIE_Msk
#define DMA_SxCR_HTIE            DMA_SxCR_HTIE_Msk
#define DMA_SxCR_TCIE            DMA_SxCR_TCIE_Msk
#define DMA_SxCR_CIRC            DMA_SxCR_CIRC_Msk
#define DMA_SxCR_MINC            DMA_SxCR_MINC_Msk
#define DMA_HISR_FEIF5           DMA_HISR_FEIF5_Msk
#define DMA_HISR_DMEIF5          DMA_HISR_DMEIF5_Msk
#define DMA_HISR_TEIF5           DMA_HISR_TEIF5_Msk
#define DMA_HISR_HTIF5           DMA_HISR_HTIF5_Msk
#define DMA_HISR_TCIF5           DMA_HISR_TCIF5_Msk

#define DMA_HIFCR_CFEIF5         DMA_HIFCR_CFEIF5_Msk
#define DMA_HIFCR_CDMEIF5        DMA_HIFCR_CDMEIF5_Msk
#define DMA_HIFCR_CTEIF5         DMA_HIFCR_CTEIF5_Msk
#define DMA_HIFCR_CHTIF5         DMA_HIFCR_CHTIF5_Msk
#define DMA_HIFCR_CTCIF5         DMA_HIFCR_CTCIF5_Msk

/* IRQ handlers implemented by the driver under test */
void DMA1_Stream5_IRQHandler(void);
void USART2_IRQHandler(void);

/* Driver public API + init */
void     uart_rx_init(uint32_t baud, uint32_t dma_irq_prio,
                      uint32_t usart_irq_prio);
size_t   uart_rx_available(void);
size_t   uart_rx_read(uint8_t *dst, size_t max);
uint32_t uart_rx_overflow_count(void);

#endif /* STM32F4XX_H_MOCK */