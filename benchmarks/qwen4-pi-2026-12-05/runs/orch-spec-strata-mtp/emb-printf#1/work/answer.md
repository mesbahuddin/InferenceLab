# `log_stats` — explanation

## Implementation (`answer.c`)

```c
printf("%" PRIu32 " %" PRIu64 " %zu %" PRId16 "\n",
       count, bytes, len, (int)temp);
```

## Why this is correct on both targets

The concrete types of the fixed-width types differ between the two ABIs
(verified with `arm-none-eabi-gcc -E -dM` on the actual toolchain):

| type       | 32-bit ARM newlib (ILP32) | 64-bit Linux glibc (LP64) |
|------------|---------------------------|---------------------------|
| `uint32_t` | `unsigned long` (32-bit)  | `unsigned int`            |
| `uint64_t` | `unsigned long long`      | `unsigned long`           |
| `size_t`   | `unsigned int`            | `unsigned long`           |

Key facts:

- **`uint64_t` is NOT `unsigned long` on 32-bit ARM.** There,
  `__UINT64_TYPE__` is `long long unsigned int` and
  `__SIZEOF_LONG__ == 4` (confirmed by `-E -dM` and by
  `_Static_assert(sizeof(unsigned long) == 8, ...)` **failing** on
  arm-none-eabi-gcc). Any solution that casts `bytes` to `unsigned long`
  and prints with `%lu` would therefore **silently truncate** on ILP32:
  `log_stats(0, UINT64_MAX, 0, 0)` would print `4294967295` instead of
  `18446744073709551615`. The cast also hides the mismatch from
  `-Wformat=2`, so a clean compile proves nothing about the output.
- **Use the C99 conversions whose argument types match exactly**:
  - `PRIu32` for `uint32_t`, `PRIu64` for `uint64_t` (expands to `"llu"`
    on ARM, `"lu"` on LP64 — verified by preprocessing).
  - **`%zu` for `size_t`, with no cast.** `%zu` is the C99 conversion
    whose argument type *is* `size_t` itself. An earlier draft routed
    `size_t` through `(uintptr_t)len` with `PRIuPTR`, claiming "size_t and
    uintptr_t are always the same width by definition". **That claim is
    false**: the C standard does not tie the two types to the same width
    (they differ on segmented/CHERI-style models), and `uintptr_t` is
    optional (`<stdint.h>` need not define it if there is no suitable
    integer type). The cast happened to be lossless on both targets here,
    but it was an unjustified conversion; `%zu` needs none.
  - `PRId16` for `int16_t`; the explicit `(int)` cast is a no-op promotion
    (`int16_t` promotes to `int` in the variadic call anyway) and keeps
    the argument exactly `int`.
- No argument passes through a cast that changes its value, and no format
  specifier disagrees with its argument type, so `-Wformat=2` is clean for
  the right reason.

Alternatives considered:

- `%lu` everywhere with `(unsigned long)` casts: **broken** (silent
  truncation on ILP32, as above).
- `%llu` for `bytes` directly: also relies on `uint64_t` *being*
  `unsigned long long`, which is false on LP64; and `-Wformat=2` would
  warn on glibc. `PRIu64` is the correct generalization.
- `PRIuPTR` with `(uintptr_t)len`: rejected — see above; `%zu` is the
  exact conversion for `size_t`.

## newlib-nano caveat (verified against the actual toolchain)

**Verified from the STM32CubeCLT 1.22.0 install.** `--specs=nano.specs`
adds `-isystem <toolchain>/arm-none-eabi/include/newlib-nano`
(see `lib/nano.specs`), and the generated configuration header shipped
there — `include/newlib-nano/newlib.h` — contains:

```c
/* Enable C99 formats support (e.g. %a, %zu, ...) in IO functions like
   printf/scanf. */
/* #undef _WANT_IO_C99_FORMATS */

/* Define to enable long long type support in IO functions like printf/scanf. */
/* #undef _WANT_IO_LONG_LONG */
```

while the full newlib configuration (`include/newlib.h`) defines both:

```c
#define _WANT_IO_C99_FORMATS 1
#define _WANT_IO_LONG_LONG 1
```

Consequences for a build of this code with `--specs=nano.specs` on this
toolchain:

- `PRIu64` expands to `"llu"` on 32-bit ARM; the nano `printf` does not
  honor the `ll` modifier (`_WANT_IO_LONG_LONG` undefined), so `bytes`
  would print **incorrectly at runtime** even though the code compiles
  warning-free (the compiler checks format strings, not library
  capabilities).
- `%zu` is likewise **not supported** by this nano build: the `z`
  modifier is part of C99 formats, and `_WANT_IO_C99_FORMATS` is
  undefined, so `len` would also print incorrectly at runtime.

Remedies (documented, not applied — `answer.c`'s main path is unchanged):

1. **Link the full newlib**: drop `--specs=nano.specs` (use plain
   `-lc`/`libc.a`, which is configured with both options defined).
   This is the clean fix; the cost is roughly a few KB of extra flash/RAM
   versus nano.
2. **Stay on nano and split values**: print `bytes` as two 32-bit halves
   (`(unsigned)(bytes >> 32)` and `(unsigned)bytes`, each with `"%"
   PRIu32`), and print `len` as two halves of `size_t` or — if `size_t`
   fits in 32 bits, guaranteed on ILP32 — with a plain `"%" PRIu32` after
   a checked narrowing cast. This keeps the nano footprint, at the cost
   of hand-rolled formatting code and a narrowing assumption that must be
   maintained per-target.

There is no format-string-only workaround on nano: the library simply
cannot format 64-bit values or the `z` modifier.

## Verification results

1. **32-bit ARM newlib (STM32CubeCLT 1.22.0, arm-none-eabi-gcc,
   `-mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra -Wformat=2`):**
   `answer.c` compiles with **zero warnings**.

2. **Type-width proof (compile-time):** `typecheck.c` (separate file, not
   part of the deliverable) asserts `sizeof(uint32_t)==4`,
   `sizeof(uint64_t)==8`, and — on ILP32 (`__SIZEOF_LONG__==4`) — that a
   distinct 64-bit type (`unsigned long long`) exists. It compiles
   warning-free on arm-none-eabi. It deliberately asserts **nothing**
   about `size_t == uintptr_t` (not a standard guarantee; see above).
   Additionally, `arm-none-eabi-gcc -E -dM` shows
   `__UINT64_TYPE__ == long long unsigned int` and
   `__SIZEOF_LONG__ == 4`, and `_Static_assert(sizeof(unsigned long)==8)`
   *fails* on ARM, disproving the earlier "uint64_t is unsigned long on
   both targets" claim. Preprocessing `PRIu64` on ARM yields `"ll" "u"`.

3. **64-bit Linux glibc (WSL Ubuntu, GCC):** compiles `answer.c` +
   `test_harness.c` with `-Wall -Wextra -Wformat=2` — **zero warnings** —
   and runs:

   ```
   4294967295 18446744073709551615 18446744073709551615 -32768
   0 0 0 -1
   123 456789 42 12345
   ```

   All extreme values (`UINT32_MAX`, `UINT64_MAX`, `SIZE_MAX`,
   `INT16_MIN`) print exactly, one line each, newline-terminated.

4. **Not run:** a 32-bit host (`gcc -m32`) build and any ARM *run* — the
   WSL image lacks multilib headers and no QEMU/board is available here.
   The ILP32 case is covered by the real arm-none-eabi compilation and
   type-width checks.

## Files

- `answer.c` — the deliverable.
- `answer.md` — this explanation.
- `test_harness.c` — host test harness with `_Static_assert` width checks.
- `typecheck.c` — compile-time type-width check for the ARM target.