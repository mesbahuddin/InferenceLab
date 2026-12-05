# pa5_output

PA5's mode is stored in GPIOA->MODER bits [11:10] (2 bits per pin, 5 * 2 = 10).
The function reads the current MODER, clears those two bits, and re-inserts the
value 01 (general-purpose output), preserving the modes of all other pins.

Atomicity note: read-modify-write is not safe against concurrent modification of
MODER by another interrupt/context; that is out of scope per the task.
