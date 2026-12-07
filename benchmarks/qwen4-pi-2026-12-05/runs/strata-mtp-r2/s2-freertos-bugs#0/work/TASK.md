# Task

Find every bug in this FreeRTOS code (Cortex-M4, configMAX_SYSCALL_INTERRUPT_PRIORITY = 5).
For each bug: explain the failure mode and give the fix.

static QueueHandle_t adcQueue;
static SemaphoreHandle_t spiLock;
static uint32_t sampleCount;

void ADC_IRQHandler(void) {
    uint16_t val = ADC1->DR;
    xQueueSend(adcQueue, &val, portMAX_DELAY);
    sampleCount++;
}

void ProcessTask(void *arg) {
    uint16_t v; char buf[64];
    for (;;) {
        if (xQueueReceive(adcQueue, &v, portMAX_DELAY) == pdTRUE) {
            xSemaphoreTake(spiLock, portMAX_DELAY);
            sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount);
            SPI_Write(buf, strlen(buf));
            xSemaphoreGive(spiLock);
        }
    }
}

int main(void) {
    spiLock  = xSemaphoreCreateBinary();
    adcQueue = xQueueCreate(16, sizeof(uint32_t));
    NVIC_SetPriority(ADC_IRQn, 0);
    NVIC_EnableIRQ(ADC_IRQn);
    xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
    vTaskStartScheduler();
    for (;;);
}

## What to deliver

Write your answer to `answer.md` (Markdown; put any code in fenced ```c blocks).
