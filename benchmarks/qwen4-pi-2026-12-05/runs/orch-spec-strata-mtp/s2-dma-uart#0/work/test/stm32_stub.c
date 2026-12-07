/* test/stm32_stub.c — defines the shared fake peripheral instances. */
#include "stm32f4xx.h"

static GPIO_TypeDef       gpioa_inst;
static RCC_TypeDef        rcc_inst;
static USART_TypeDef      usart2_inst;
static DMA_TypeDef        dma1_inst;
static DMA_Stream_TypeDef dma1_stream5_inst;

GPIO_TypeDef       *const GPIOA            = &gpioa_inst;
RCC_TypeDef        *const RCC              = &rcc_inst;
USART_TypeDef      *const USART2           = &usart2_inst;
DMA_TypeDef        *const DMA1             = &dma1_inst;
DMA_Stream_TypeDef *const DMA1_Stream5_inst = &dma1_stream5_inst;

static stub_stream_hook_t s_stream_hook;

void stub_set_stream_hook(stub_stream_hook_t hook) { s_stream_hook = hook; }

DMA_Stream_TypeDef *stub_stream_pre(void)
{
    stub_stream_hook_t h = s_stream_hook;
    s_stream_hook = NULL;              /* one-shot: consumed here */
    if (h != NULL) {
        h();
    }
    return DMA1_Stream5_inst;
}

void NVIC_EnableIRQ(IRQn_Type irq)       { (void)irq; }
void NVIC_ClearPendingIRQ(IRQn_Type irq) { (void)irq; }