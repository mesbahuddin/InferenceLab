"""The three embedded prompts from the user's own session (InferenceLab S2, embedded-from-s2.md), with S2's answer keys
turned into checks. Each "must" is one key point; a "must_not" is one of the wrong details S2 saw an earlier model make.
"""
import re
from pathlib import Path

_SOURCE = (Path(__file__).with_name("embedded-from-s2.md")).read_text(encoding="utf-8")


def _prompt(task_number):
    section = _SOURCE.split(f"## Task {task_number}:")[1]
    body = section.split("### Prompt (exact text)")[1]
    fence = "````" if body.lstrip().startswith("````") else "```"
    return body.split(fence)[1].strip("\n")


NOT_F4 = r"USART_ISR_IDLE|USART_ICR_IDLECF|->\s*ICR\b|->\s*ISR\b|->\s*RDR\b"

TASKS = [
    {
        "id": "s2-dma-uart",
        "prompt": _prompt(1),
        "header": None,   # needs a real STM32F4 device header; graded on the key points only
        "must": [r"(BUF\w*|256|SIZE\w*)\s*-\s*\(?\s*\w+\s*->\s*NDTR|NDTR",                  # 1 head from the DMA counter
                 r"->\s*SR\b[\s\S]{0,300}->\s*DR\b",                                            # 2 IDLE clear: read SR then DR
                 r"CIRC", r"MINC", r"HTIE", r"TCIE", r"DMAR", r"IDLEIE",                         # 3 DMA and UART setup
                 r"volatile",                                                                   # 4 SPSC indices
                 r"&\s*\(\s*\w+\s*-\s*1\s*\)|%\s*\w+",                                          # 5 wraparound
                 r"[LH]IFCR"],                                                                  # 6 DMA flags cleared
        "must_not": [NOT_F4, r"\bHAL_\w+\s*\("],
        "code_only": True,
    },
    {
        "id": "s2-freertos-bugs",
        "prompt": _prompt(2),
        "header": None,
        "must": [r"xQueueSendFromISR", r"portYIELD_FROM_ISR|portEND_SWITCHING_ISR",
                 r"NVIC_SetPriority\s*\(\s*ADC_IRQn\s*,\s*([5-9]|1[0-5])\b",
                 r"sizeof\s*\(\s*uint16_t\s*\)", r"xSemaphoreCreateMutex", r"stack", r"volatile"],
        "must_not": [r'"total="\s*PRIu32', r"configASSERT\s*\(\s*xTaskCreate", r"Base_tBaseType_t", r"__bus_fault_handler"],
        "code_only": False,
    },
    {
        "id": "s2-hardfault-null",
        "prompt": _prompt(3),
        "header": None,
        "must": [r"FORCED", r"PRECISERR", r"BFARVALID", r"NULL|null",
                 r"0x0*8001B20|LR\s*&\s*~\s*1|addr2line", r"BUSFAULTENA|SHCSR", r"NMI", r"MSP|stack pointer"],
        "must_not": [r"__bus_fault_handler", r"INVPC\s*\(\s*BFSR", r"IBUSERR\s*\(\s*BFSR\s*bit\s*8"],
        "code_only": False,
    },
]

assert all(t["prompt"] for t in TASKS) and re.search("NDTR|DMA", TASKS[0]["prompt"])
