# `log_stats`

```c
void log_stats(uint32_t count, uint64_t bytes, size_t len, int16_t temp);
```

## The problem

The four parameters have four different widths, and the widths that the
`printf` conversion specifiers must match are *not* the same on the two
targets:

| type       | 32-bit ARM (newlib, `long` = 32) | 64-bit Linux (LP64, `long` = 64) |
|------------|----------------------------------|----------------------------------|
| `uint32_t` | `unsigned long`                  | `unsigned int`                   |
| `uint64_t` | `unsigned long long`             | `unsigned long`                  |
| `size_t`   | `unsigned int`                   | `unsigned long`                  |
| `int16_t`  | `short`                          | `short`                          |

So hard-coded specifiers such as `"%u %lu %lu %d"` are wrong on one target or
the other: on ARM `uint64_t` is *not* `unsigned long`, and on 64-bit Linux
`uint32_t`/`size_t` are *not* `unsigned long long`/`unsigned int`. Passing a
64-bit value through `%lu` (or a 32-bit value through `%llu`) is undefined
behaviour and also shifts every later argument on the varargs list.

## The solution

Use the `<inttypes.h>` fixed-width macros, which expand to the length modifier
that matches the type on *whichever* target is being compiled:

```c
printf("count=%" PRIu32 " bytes=%" PRIu64 " len=%zu temp=%" PRId16 "\n",
       count, bytes, len, temp);
```

Details worth noting:

* **`PRIu32` / `PRIu64` do not contain the `'%'`.** newlib (and glibc) define
  them as e.g. `"lu"` / `"llu"`, so the `%` must be written by the caller —
  `"%" PRIu32`. Forgetting it silently produces a format string with one fewer
  conversion than arguments (`-Wformat-extra-args` if you build with it; with
  the plain `-Wall -Wextra` command in the task it is the reverse symptom:
  GCC reports `format '%zu' expects argument of type 'size_t', but argument 2
  has type 'uint32_t'` because the `l`/`ll` fragments are not recognised as a
  conversion).
* **`size_t` has its own standard conversion `%zu`**, which is correct by
  definition on both targets, so no macro is needed for `len`.
* **`int16_t` promotes to `int`** in the call. `PRId16` expands to `"hd"`, and
  the `h` length modifier is exactly what `printf` expects for a promoted
  `short`, so no explicit cast is required (and `%d` would happen to work too,
  but `PRId16` documents the intent).
* The `%` macros are string-literal-concatenated into one format string, so
  there is no runtime cost and GCC can still type-check the whole thing with
  `-Wformat`.

## Verification

The task's check command compiles cleanly (no warnings) for the target:

    arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra -Iinclude -c answer.c -o answer.o

It also compiles warning-free under a much stricter set
(`-Wformat=2 -Wshadow -Wconversion -Wstrict-prototypes -Wmissing-prototypes
-Wcast-qual -Werror`). No 64-bit host C compiler is installed in this
environment, so the LP64 side is established by construction: the PRI macros
are supplied by `<inttypes.h>` on glibc, where `PRIu32` is `""` (`%u` for
`unsigned int`) and `PRIu64` is `"l"` (`%lu` for `unsigned long`), which is
precisely why they exist.