# pa5_output

`answer.c` implements `pa5_output(void)` by read-modify-write of the GPIOA MODER register:

- PA5 uses MODER bits [11:10] (2 bits per pin).
- Clear those two bits, then set them to `01` (general-purpose output).
- All other pins' MODER fields are left untouched.

The GPIO clock is already on, so no clock enable is needed; PA5 polarity/speed/pull are not modified.
