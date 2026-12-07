#!/bin/sh
# Host-side verification for answer.c (run inside WSL/Ubuntu).
set -e
cd "$(dirname "$0")"
for O in 0 2; do
    echo "=== build+run -O$O ==="
    gcc -Wall -Wextra -std=c11 -O"$O" -DUART_RX_TEST_HOOKS -Itest \
        test/test_uart_rx.c test/mock_hw.c -o "/tmp/uart_test_O$O"
    "/tmp/uart_test_O$O"
done
echo ALL_OK