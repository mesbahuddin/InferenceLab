Here's a summary of the changes:

### `cobs.py` — two fixes

**1. `encode()` fix (crash on long non-zero runs):**
When a block of non-zero bytes reaches 254, it's flushed immediately with code byte `0xFF` (255), then a new block starts. This prevents `len(block) + 1` from exceeding 255 and overflowing a byte. Previously, 255+ consecutive non-zero bytes would crash with `ValueError: byte must be in range(0, 256)`.

**2. `decode()` implementation:**
Standard COBS decode loop:
- Read each code byte, skip `code - 1` data bytes
- If more data follows and code ≠ `0xFF`, insert an implicit `0x00` (the zero that was stuffed out)
- **Error handling:** raises `ValueError` for a zero byte anywhere in the input, or a code byte that claims more data than remains

### `tests/test_cobs.py` — 8 new tests added

| Test | What it covers |
|------|---------------|
| `test_long_nonzero_run` | 300 non-zero bytes (the original crash) |
| `test_exactly_254_nonzero` | Boundary: single full block |
| `test_255_nonzero` | Boundary: block split + 1 byte |
| `test_all_zeros` | All-zero frame |
| `test_decode_rejects_zero_byte` | Malformed: zero in data |
| `test_decode_rejects_code_past_end` | Malformed: code past end |
| `test_decode_empty` | Empty input |
| `test_roundtrip_random` | 50 random frames (0–600 bytes, seeded RNG) |

All 10 tests pass.