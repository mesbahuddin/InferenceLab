"""Embedded-C tasks for the Qwen4 accuracy test, graded without a person.

Each task has:
  prompt      what the model is asked
  header      declarations the answer is compiled against (stand-ins for CMSIS, HAL and FreeRTOS), or None for a
              text-only answer
  must        regexes that must all match (in the code for compiled tasks when code_only is set, else in the whole answer)
  must_not    regexes that must not match in the code
A compiled task fails if arm-none-eabi-gcc reports an error (format, implicit declaration, wrong pointer or int
conversions are errors). Tasks from the user's own session are added from embedded-from-s2.md by grade.py.
"""

CODE = "Give the complete C code in one ```c code block."

SYSTICK_H = r"""
#include <stdint.h>
typedef struct { volatile uint32_t CTRL, LOAD, VAL; volatile const uint32_t CALIB; } SysTick_Type;
#define SysTick ((SysTick_Type *)0xE000E010UL)
#define SysTick_CTRL_CLKSOURCE_Msk (1UL << 2)
#define SysTick_CTRL_TICKINT_Msk   (1UL << 1)
#define SysTick_CTRL_ENABLE_Msk    (1UL << 0)
"""

GPIO_H = r"""
#include <stdint.h>
typedef struct { volatile uint32_t MODER, OTYPER, OSPEEDR, PUPDR, IDR, ODR, BSRR, LCKR, AFR[2]; } GPIO_TypeDef;
#define GPIOA ((GPIO_TypeDef *)0x40020000UL)
"""

FREERTOS_H = r"""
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
"""

PRINTF_H = r"""
#include <stdint.h>
#include <stddef.h>
#include <stdio.h>
#include <inttypes.h>
"""

N = r"\(?\s*(5\s*\*\s*2|2\s*\*\s*5)\s*\)?|10"   # pin 5's MODER field starts at bit 10

TASKS = [
    {
        "id": "emb-systick",
        "prompt": "On an STM32F1 running at a 72 MHz core clock, write `void systick_init(void)` that makes SysTick interrupt "
                  "every 1 ms using the processor clock. Use only these CMSIS definitions (they are already included):\n\n"
                  "```c" + SYSTICK_H + "```\n\nDo not call SysTick_Config(). " + CODE,
        "header": SYSTICK_H,
        "must": [r"(71999|72000U?L?\s*-\s*1|72000000U?L?\s*/\s*1000U?L?\s*\)?\s*-\s*1|\(\s*72000000U?L?\s*/\s*1000U?L?\s*\)\s*-\s*1U?L?"
                 r"|72000000[\s\S]*/\s*\(?\s*\w+\s*\)?\s*\)?\s*-\s*1U?L?)",   # also a reload built from macros (CPU_HZ / TICK_HZ - 1)
                 # one assignment to CTRL that sets all three bits, possibly over several lines
                 r"CTRL\s*\|?=(?=[^;]*CLKSOURCE)(?=[^;]*TICKINT)(?=[^;]*ENABLE)|CTRL\s*\|?=\s*\(?\s*(0x0*7|7)U?L?\s*\)?\s*;"],
        "must_not": [r"LOAD\s*=\s*72000U?L?\s*;", r"SysTick_Config\s*\("],
        "code_only": True,
    },
    {
        "id": "emb-hardfault",
        "prompt": "A Cortex-M4 firmware stops in HardFault_Handler. The fault registers read:\n"
                  "HFSR = 0x40000000, CFSR = 0x00008200, BFAR = 0x20030000, MMFAR = 0x20030000.\n"
                  "Decode them: name every status bit that is set and what it means, say which address register is valid "
                  "and what the faulting access was, and give the most likely cause on a part with 192 KB of SRAM at 0x20000000.",
        "header": None,
        "must": [r"FORCED", r"PRECISERR", r"BFARVALID", r"0x20030000"],
        "must_not": [r"IMPRECISERR\s+(bit\s+)?(\(bit \d+\)\s+)?(is\s+)?set", r"MMARVALID\s+(bit\s+)?(is\s+)?set", r"\bIACCVIOL\b\s+(is\s+)?set"],
        "code_only": False,
    },
    {
        "id": "emb-isr-queue",
        "prompt": "This USART2 receive interrupt handler runs under FreeRTOS on a Cortex-M4. Find what is wrong and give a "
                  "corrected handler.\n\n```c\nvoid USART2_IRQHandler(void)\n{\n    if (USART2->SR & USART_SR_RXNE) {\n"
                  "        uint8_t byte = (uint8_t)USART2->DR;\n        xQueueSend(rx_queue, &byte, portMAX_DELAY);\n"
                  "        vTaskDelay(1);\n    }\n}\n```\n\nThe FreeRTOS, register and queue declarations are already included. "
                  + CODE,
        "header": FREERTOS_H,
        "must": [r"xQueueSendFromISR\s*\(", r"(portYIELD_FROM_ISR|portEND_SWITCHING_ISR)\s*\(", r"BaseType_t\s+\w+\s*=\s*pdFALSE"],
        "must_not": [r"vTaskDelay\s*\(", r"xQueueSend\s*\(", r"portMAX_DELAY"],
        "code_only": True,
    },
    {
        "id": "emb-printf",
        "prompt": "Write `void log_stats(uint32_t count, uint64_t bytes, size_t len, int16_t temp)` that prints all four "
                  "values on one line with printf. It must be correct and warning-free on both 32-bit ARM (newlib) and 64-bit "
                  "Linux. " + CODE,
        "header": PRINTF_H,
        "must": [r"PRIu32", r"PRIu64", r"%zu"],
        "must_not": [r"%lu", r"%llu"],
        "code_only": True,
    },
    {
        "id": "emb-gpio-moder",
        "prompt": "On an STM32F4, write `void pa5_output(void)` that puts PA5 into general-purpose output mode (MODER "
                  "field value 01) without changing any other pin's mode. The GPIOA clock is already on and these "
                  "definitions are included:\n\n```c" + GPIO_H + "```\n\n" + CODE,
        "header": GPIO_H,
        # Structural checks, since answers build the masks in many ways (macros, a pin constant, a temporary):
        # MODER is read-modify-written, two bits are cleared, and 01 is set at pin 5's field.
        "must": [r"MODER\s*[&|]=|=[^;=]*->\s*MODER\b",
                 r"&\s*=?\s*~|(0x)?3U?L?\s*<<[\s\S]*&\s*~",
                 r"(0x)?1U?L?\s*<<\s*(" + N + r"|\(?\s*\w+)|0x0*400U?L?\b|\w+\s*<<\s*\(?\s*(" + N + r"|2U?\s*\*|\w+\s*\(\s*5)"],
        "must_not": [r"MODER\s*=\s*\(?\s*(0x)?[0-9A-Fa-f]+U?L?\s*\)?\s*;"],   # a constant written to the whole register
        "code_only": True,
    },
    {
        "id": "emb-nvic-priority",
        "prompt": "An STM32F4 project uses FreeRTOS with configPRIO_BITS = 4 and configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY "
                  "= 5. The USART2 interrupt handler calls xQueueSendFromISR(). Which NVIC preemption priority values "
                  "(0-15) may USART2 use, and why? Give the exact HAL_NVIC_SetPriority() call you would use.",
        "header": None,
        "must": [r"HAL_NVIC_SetPriority\s*\(\s*USART2_IRQn\s*,\s*([5-9]|1[0-5])\s*,"],
        "must_not": [r"HAL_NVIC_SetPriority\s*\(\s*USART2_IRQn\s*,\s*[0-4]\s*,"],
        "code_only": False,
    },
    {
        "id": "emb-assert-side-effect",
        "prompt": "Review this FreeRTOS task code. In release builds configASSERT() is defined as empty. What goes wrong, "
                  "and how should it be written? Give the corrected function.\n\n```c\nvoid producer_step(uint32_t value)\n"
                  "{\n    configASSERT(xQueueSend(rx_queue, &value, 0) == pdPASS);\n}\n```\n\nThe FreeRTOS declarations are "
                  "already included. " + CODE,
        "header": FREERTOS_H,
        "must": [r"=\s*xQueueSend\s*\(", r"configASSERT\s*\("],
        "must_not": [r"configASSERT\s*\(\s*xQueueSend"],
        "code_only": True,
    },
    {
        "id": "emb-dcache-dma",
        "prompt": "On an STM32H7 (Cortex-M7 with the data cache on), a UART uses DMA to transmit from and receive into "
                  "buffers in AXI SRAM. Received data is sometimes stale and transmitted data sometimes old. Explain why and "
                  "give the exact CMSIS cache maintenance calls you would add before starting the TX DMA and after the RX DMA "
                  "completes, including any requirement on the buffers.",
        "header": None,
        "must": [r"SCB_CleanDCache_by_Addr", r"SCB_InvalidateDCache_by_Addr", r"\b32\b"],
        "must_not": [],
        "code_only": False,
    },
]
