/* Mock CMSIS header for host-side testing of answer.c (scratch only).
 * Emulates just enough of the STM32F4 peripheral set: register storage,
 * the exact bit macros used by answer.c (values verified against
 * ST's cmsis_device_f4), and stub NVIC/barrier functions.
 *
 * Layout/names follow the real ST CMSIS device header:
 *   - DMA streams are separate instances: DMA1_Stream0..7 are
 *     DMA_Stream_TypeDef* (NOT a Stream[] array inside DMA_TypeDef).
 *   - GPIO alternate functions live in AFR[2] (AFR[0] = pins 0..7,
 *     AFR[1] = pins 8..15); there is no AFRL/AFRH member.
 *   - DMA_Stream_TypeDef has CR, NDTR, PAR, M0AR, M1AR, FCR.
 */
#ifndef MOCK_STM32F4XX_H
#define MOCK_STM32F4XX_H

#include <stdint.h>
#include <stddef.h>

typedef struct {
    volatile uint32_t SR, DR, BRR, CR1, CR2, CR3, GTPR;
} USART_TypeDef;

typedef struct {
    volatile uint32_t CR, NDTR, PAR, M0AR, M1AR, FCR;
} DMA_Stream_TypeDef;

typedef struct {
    volatile uint32_t LISR;    /* offset 0x00 */
    volatile uint32_t LIFCR;   /* offset 0x04 */
    volatile uint32_t HISR;    /* offset 0x08 */
    volatile uint32_t HIFCR;   /* offset 0x0C */
    /* Streams follow at 0x10 on real hardware; here they are separate
     * instances (DMA1_StreamN), addressed by base address in the real
     * header and by macro here. */
} DMA_TypeDef;

typedef struct {
    volatile uint32_t MODER, OTYPER, OSPEEDR, PUPDR, IDR, ODR, BSRR, LCKR;
    volatile uint32_t AFR[2];
} GPIO_TypeDef;

typedef struct {
    volatile uint32_t RCC_RESERVED0, AHB1ENR;
    volatile uint32_t RCC_RESERVED1[15];
    volatile uint32_t APB1ENR;
} RCC_TypeDef;

/* Instances (mock storage) */
static DMA_Stream_TypeDef mock_dma_streams[8];
static DMA_TypeDef  mock_DMA1  = {0};
static USART_TypeDef mock_USART2 = {0};
static GPIO_TypeDef  mock_GPIOA = {0};
static RCC_TypeDef   mock_RCC   = {0};

#define DMA1     (&mock_DMA1)
#define USART2   (&mock_USART2)
#define GPIOA    (&mock_GPIOA)
#define RCC      (&mock_RCC)

/* Stream instances, as in the real header's DMA1_StreamN defines. */
#define DMA1_Stream0 ((DMA_Stream_TypeDef *)&mock_dma_streams[0])
#define DMA1_Stream1 ((DMA_Stream_TypeDef *)&mock_dma_streams[1])
#define DMA1_Stream2 ((DMA_Stream_TypeDef *)&mock_dma_streams[2])
#define DMA1_Stream3 ((DMA_Stream_TypeDef *)&mock_dma_streams[3])
#define DMA1_Stream4 ((DMA_Stream_TypeDef *)&mock_dma_streams[4])
#define DMA1_Stream5 ((DMA_Stream_TypeDef *)&mock_dma_streams[5])
#define DMA1_Stream6 ((DMA_Stream_TypeDef *)&mock_dma_streams[6])
#define DMA1_Stream7 ((DMA_Stream_TypeDef *)&mock_dma_streams[7])

/* CMSIS intrinsics used by answer.c. On the host there is no weak-ordered
 * memory model, so a no-op stands in for the data-memory barrier. */
static inline void __DMB(void) { }

/* Bit macros: same values as ST's official cmsis_device_f4 header. */
#define RCC_AHB1ENR_GPIOAEN    (1UL << 0)
#define RCC_AHB1ENR_DMA1EN     (1UL << 0)
#define RCC_APB1ENR_USART2EN   (1UL << 17)

#define USART_SR_PE            (1UL << 0)
#define USART_SR_FE            (1UL << 1)
#define USART_SR_NE            (1UL << 2)
#define USART_SR_ORE           (1UL << 3)
#define USART_SR_IDLE          (1UL << 4)
#define USART_SR_RXNE          (1UL << 5)
#define USART_CR1_RE           (1UL << 2)
#define USART_CR1_TE           (1UL << 3)
#define USART_CR1_IDLEIE       (1UL << 4)
#define USART_CR1_UE           (1UL << 13)
#define USART_CR3_DMAR         (1UL << 6)

#define DMA_SxCR_EN            (1UL << 0)
#define DMA_SxCR_DMEIE         (1UL << 1)
#define DMA_SxCR_TEIE          (1UL << 2)
#define DMA_SxCR_HTIE          (1UL << 3)
#define DMA_SxCR_TCIE          (1UL << 4)
#define DMA_SxCR_DIR_Msk       (0x3UL << 6)
#define DMA_SxCR_DIR_0         (1UL << 6)
#define DMA_SxCR_DIR_1         (1UL << 7)
#define DMA_SxCR_CIRC          (1UL << 8)
#define DMA_SxCR_PINC          (1UL << 9)
#define DMA_SxCR_MINC          (1UL << 10)
#define DMA_SxCR_PSIZE_Msk     (0x3UL << 11)
#define DMA_SxCR_MSIZE_Msk     (0x3UL << 13)
#define DMA_SxCR_PL_Msk        (0x3UL << 16)
#define DMA_SxCR_CHSEL_Msk     (0x7UL << 25)

#define DMA_HISR_HTIF5         (1UL << 10)
#define DMA_HISR_TCIF5         (1UL << 11)
#define DMA_HIFCR_CHTIF5       (1UL << 10)
#define DMA_HIFCR_CTCIF5       (1UL << 11)

typedef enum {
    USART2_IRQn       = 38,
    DMA1_Stream5_IRQn = 51
} IRQn_Type;

static int mock_nvc_en[128];
static inline void NVIC_EnableIRQ(IRQn_Type n)        { mock_nvc_en[n] = 1; }
static inline void NVIC_ClearPendingIRQ(IRQn_Type n) { (void)n; }

#endif /* MOCK_STM32F4XX_H */
