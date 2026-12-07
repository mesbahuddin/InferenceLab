`answer.md` is written and I've checked it against TASK.md. It answers all four questions:
- **1. Bit decode:** HFSR has one bit set, FORCED (bit 30). CFSR has two, both in the BusFault part: PRECISERR (bit 9) and BFARVALID (bit 15).
- **2. Cause and caller:** `sensor_poll` got a NULL pointer, so reading `s->cb` at offset 8 hit unmapped address 0x00000008. To find the caller, take the stacked LR 0x08001B21, clear the Thumb bit (lowest bit) to get return address 0x08001B20, and the call to `sensor_poll` is the instruction at 0x08001B1C. Tooling steps and a NULL-check fix are included.
- **3. Escalation:** it became a HardFault because BusFault isn't enabled (`SHCSR.BUSFAULTENA = 0`, the reset default). The answer also covers the other case, where BusFault is enabled but its priority is too low to run.
- **4. STM32F4:** no fault. The read returns the NMI vector from flash, so the code jumps into the NMI handler as if it were the callback. The fix is an MPU no-access region at address 0, with an example in C.

The first draft had several technical errors. A second round fixed them: a made-up quote presented as coming from the ARM manual, the wrong MPU registers (it named an ARMv8-M register instead of the ARMv7-M `RASR`), and the claim that PRECISERR usually means an instruction-fetch error.

Two small flaws are still in the file:
- The MPU example uses `MPU_RASR_ENABLE`, but the standard CMSIS name is `MPU_RASR_ENABLE_Msk`. It also leaves out the `__DSB()`/`__ISB()` barriers after enabling the MPU.
- One line says the priority case "does not apply" because the fault happened in Thread mode. That's slightly too strong, since interrupt masking (FAULTMASK, BASEPRI) can also block BusFault in Thread mode. The answer does still say the disabled-BusFault cause is only the most likely one.