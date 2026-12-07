#include "stm32f4xx.h"
static RCC_TypeDef rcc; static GPIO_TypeDef gpios; static USART_TypeDef usart1;
static DMA_Stream_TypeDef st2;
RCC_TypeDef *const RCC = &rcc; GPIO_TypeDef *const GPIOA = &gpios;
USART_TypeDef *const USART1 = &usart1; DMA_Stream_TypeDef *const DMA2_Stream2 = &st2;
