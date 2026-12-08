#pragma once

#include <stdint.h>
#include <stddef.h>
typedef long BaseType_t;
typedef unsigned long UBaseType_t;
typedef uint32_t TickType_t;
typedef void *QueueHandle_t;
#define pdFALSE ((BaseType_t)0)
#define pdTRUE  ((BaseType_t)1)
#define pdPASS  pdTRUE
#define portMAX_DELAY ((TickType_t)0xffffffffUL)
BaseType_t xQueueSend(QueueHandle_t q, const void *item, TickType_t wait);
BaseType_t xQueueSendFromISR(QueueHandle_t q, const void *item, BaseType_t *woken);
BaseType_t xQueueReceive(QueueHandle_t q, void *item, TickType_t wait);
void vTaskDelay(TickType_t ticks);
void vPortYieldFromISR(void);
#define portYIELD_FROM_ISR(x) do { if (x) vPortYieldFromISR(); } while (0)
#define portEND_SWITCHING_ISR(x) portYIELD_FROM_ISR(x)
void vAssertCalled(const char *file, int line);
#define configASSERT(x) do { if (!(x)) vAssertCalled(__FILE__, __LINE__); } while (0)
typedef struct { volatile uint32_t SR, DR, BRR, CR1, CR2, CR3, GTPR; } USART_TypeDef;
#define USART2 ((USART_TypeDef *)0x40004400UL)
#define USART_SR_PE   (1UL << 0)
#define USART_SR_FE   (1UL << 1)
#define USART_SR_NE   (1UL << 2)
#define USART_SR_ORE  (1UL << 3)
#define USART_SR_IDLE (1UL << 4)
#define USART_SR_RXNE (1UL << 5)
#define USART_SR_TC   (1UL << 6)
#define USART_SR_TXE  (1UL << 7)
#define USART_CR1_RXNEIE (1UL << 5)
#define USART_CR1_IDLEIE (1UL << 4)
extern QueueHandle_t rx_queue;
