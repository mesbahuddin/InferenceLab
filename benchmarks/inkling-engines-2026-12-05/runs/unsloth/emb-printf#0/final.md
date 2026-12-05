Done. Files:

- **answer.c** — `log_stats()` prints all four values on one line using `PRIu32`, `PRIu64`, `%zu` (for `size_t`), and `PRId16`, all from `<inttypes.h>` via `board.h`. This is warning-free on both 32-bit ARM newlib and 64-bit Linux (where `size_t` is 64-bit, unlike raw `%ld`/`%u`).
- **answer.md** — brief explanation.

Verified with the provided ARM toolchain: compiles with `-Wall -Wextra` and zero warnings. Note: no host 64-bit Linux gcc exists in this environment, so the host-target check is by standard-conformance rather than a live compile.