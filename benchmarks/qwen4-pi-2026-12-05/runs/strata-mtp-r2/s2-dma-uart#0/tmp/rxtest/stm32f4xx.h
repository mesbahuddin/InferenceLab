/* Minimal stub of the STM32F4 CMSIS header, layout mirrors RM0390. */
#ifndef STUB_STM32F4XX_H
#define STUB_STM32F4XX_H
#include <stdint.h>
typedef struct { volatile uint32_t MODER, OTYPER, OSPEEDR, PUPDR, IDR, ODR, BSRR, LCKR, AFR[2], BRR; } GPIO_TypeDef;
typedef struct { volatile uint32_t SR, DR, BRR, CR1, CR2, CR3, GTPR, RTOR, RQR, ISR, ICR, RDR; } USART_TypeDef;
typedef struct {
    volatile uint32_t CR, NDTR, PAR, M0AR, M1AR, FCR;
    volatile uint32_t rsv[20];
    volatile uint32_t LISR, LIFCR, HISR, HIFCR;
} DMA_Stream_TypeDef;
typedef struct { volatile uint32_t ID; volatile uint32_t AHB1ENR, AHB2ENR, AHB3ENR, APB1ENR, APB2ENR; } RCC_TypeDef;
extern RCC_TypeDef       *const RCC;
extern GPIO_TypeDef      *const GPIOA;
extern USART_TypeDef     *const USART1;
extern DMA_Stream_TypeDef *const DMA2_Stream2;
#define USART1_IRQn        37
#define DMA2_Stream2_IRQn  60
#define RCC_AHB1ENR_GPIOAEN  (1u<<0)
#define RCC_AHB1ENR_DMA2EN   (1u<<22)
#define RCC_APB2ENR_USART1EN (1u<<4)
#define USART_CR1_RE     (1u<<2)
#define USART_CR1_TE     (1u<<3)
#define USART_CR1_IDLEIE (1u<<4)
#define USART_CR1_UE     (1u<<13)
static inline void NVIC_SetPriority(int n, int p) { (void)n; (void)p; }
static inline void NVIC_EnableIRQ(int n)  { (void)n; }
static inline void NVIC_DisableIRQ(int n) { (void)n; }
static inline void __DSB(void) { __asm volatile("" ::: "memory"); }
#endif
