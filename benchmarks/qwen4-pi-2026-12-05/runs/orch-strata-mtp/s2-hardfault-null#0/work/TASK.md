# Task

A Cortex-M4 (no memory mapped at 0x00000000–0x00FFFFFF; flash at 0x08000000)
hits HardFault. Captured state:
  HFSR = 0x40000000   CFSR = 0x00008200   BFAR = 0x00000008
  Stacked: R0=0x00000000  PC=0x08001A3C  LR=0x08001B21  xPSR=0x21000000
  Disassembly at PC:  ldr r3, [r0, #8]

Source:
  typedef struct { uint32_t id; uint32_t flags; void (*cb)(uint32_t); } sensor_t;
  void sensor_poll(sensor_t *s) { s->cb(s->id); }

1. Decode every set bit in HFSR and CFSR.
2. What is the root cause, and how do you find the caller?
3. Why did this escalate to HardFault instead of BusFault?
4. On an STM32F4, flash is aliased at 0x00000000. Would the same bug fault there?
   If not, what would actually happen?

## What to deliver

Write your answer to `answer.md` (Markdown; put any code in fenced ```c blocks).
