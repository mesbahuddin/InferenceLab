# pa5_output — put PA5 into general-purpose output mode

## Register layout

On the STM32F4, `GPIOA->MODER` uses **2 bits per pin**. Pin *n* occupies
bits `[2n+1 : 2n]`:

| Pin | MODER bits |
|-----|------------|
| PA0 | [1:0]      |
| PA1 | [3:2]      |
| ... | ...        |
| PA5 | [11:10]    |

The mode encoding `01` = general-purpose **output**. For PA5 that means:

- bit 11 = 0
- bit 10 = 1

i.e. bits [11:10] must read `01`.

## Approach: read-modify-write

To change only PA5 and leave every other pin's mode intact:

1. Read the current `MODER`.
2. Clear PA5's two bits: `moder &= ~(3 << 10)`  (mask `0x0C00`).
3. Set them to `01`: `moder |= (1 << 10)`  (set bit 10, `0x0400`).
4. Write the value back.

A direct write of a constant would clobber all other pins; a read-modify-write
with the `0x0C00` mask touches only PA5.

## Verified assembly

The generated code matches the intent exactly:

```
bic.w  r3, r3, #0xC00   ; clear bits [11:10]
orr.w  r3, r3, #0x400   ; set bit 10  -> bits[11:10] = 01
```

`-Wall -Wextra` produces no warnings.