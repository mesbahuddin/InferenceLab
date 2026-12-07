/* test/mock_hw.c - backing storage for the mocked STM32F4 peripherals. */
#include "stm32f4xx.h"

GPIO_TypeDef        mock_gpioa;
RCC_TypeDef         mock_rcc;
USART_TypeDef       mock_usart2;
DMA_TypeDef         mock_dma1;
DMA_Stream_TypeDef  mock_dma1_stream5;

/* NVIC mock: record that interrupts were enabled/configured. */
int mock_nvic_enabled[64];

void NVIC_SetPriority(IRQn_Type irq, uint32_t prec)
{
    (void)irq;
    (void)prec;
}

void NVIC_EnableIRQ(IRQn_Type irq)
{
    mock_nvic_enabled[(int)irq] = 1;
}