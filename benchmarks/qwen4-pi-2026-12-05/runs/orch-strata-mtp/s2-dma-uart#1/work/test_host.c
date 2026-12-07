/*
 * test_host.c -- host simulation tests for answer.c (the driver source is
 * included directly so the tests can poke the mock registers and rx_buf).
 *
 * Build & run:
 *   gcc -std=c11 -Wall -Wextra -Werror -O2 -o test_host test_host.c && ./test_host
 */
#define UART_RX_HOST_TEST
#include "answer.c"

#include <stdio.h>
#include <stdlib.h>

/* ---------------------------------------------------------------- *
 * DMA simulation state
 * ---------------------------------------------------------------- */
static uint32_t sim_pos;   /* next DMA write index into rx_buf, 0..255 */

/* Reset everything between tests: buffer, simulated DMA position/NDTR,
 * pending flags and the driver state (uart_rx_init resets head/tail/etc). */
static void reset_sim(void)
{
    memset(rx_buf, 0, sizeof(rx_buf));
    sim_pos = 0;
    mock_DMA1_Stream5.NDTR = UART_RX_BUF_SIZE;
    mock_DMA1.HISR = 0;
    mock_DMA1.HIFCR = 0;
    mock_USART2.SR = 0;
    uart_rx_init(115200);
}

/* Run the DMA ISR once (if any stream-5 flag is pending) and model the
 * write-1-to-clear semantics of HIFCR by clearing the cleared bits. */
static void fire_dma_irq_if_pending(void)
{
    if ((mock_DMA1.HISR & (DMA_HISR_HTIF5 | DMA_HISR_TCIF5 | DMA_HISR_TEIF5)) != 0u) {
        DMA1_Stream5_IRQHandler();
        mock_DMA1.HISR &= ~mock_DMA1.HIFCR;
    }
}

/* Simulate DMA writing n bytes into the circular buffer.  NDTR is kept
 * consistent with the write position (NDTR = remaining bytes), reloaded to
 * SIZE on wrap, and the HT (at 128) / TC (at wrap-to-0) interrupts fire. */
static void dma_put(const uint8_t *p, size_t n)
{
    for (size_t i = 0; i < n; i++) {
        rx_buf[sim_pos] = p[i];
        sim_pos = (sim_pos + 1u) & (UART_RX_BUF_SIZE - 1u);
        mock_DMA1_Stream5.NDTR =
            (sim_pos == 0u) ? UART_RX_BUF_SIZE : (UART_RX_BUF_SIZE - sim_pos);
        if (sim_pos == 128u) {
            mock_DMA1.HISR |= DMA_HISR_HTIF5;
        } else if (sim_pos == 0u) {
            mock_DMA1.HISR |= DMA_HISR_TCIF5;
        }
        fire_dma_irq_if_pending();
    }
}

/* Simulate an IDLE-line event on USART2 and run its ISR. */
static void fire_idle_irq(void)
{
    mock_USART2.SR |= USART_SR_IDLE;
    USART2_IRQHandler();
    /* Model the SR-then-DR read sequence clearing IDLE in real hardware. */
    mock_USART2.SR = 0;
}

/* Deterministic pseudo-random generator (LCG) so tests are reproducible. */
static uint32_t lcg_state = 123456789u;
static uint32_t rnd(void)
{
    lcg_state = lcg_state * 1103515245u + 12345u;
    return lcg_state;
}

/* ---------------------------------------------------------------- *
 * Test 1: 10 bytes + idle -> available == 10, read returns in order.
 * ---------------------------------------------------------------- */
static void test_simple(void)
{
    reset_sim();
    uint8_t in[10];
    for (size_t i = 0; i < sizeof(in); i++) in[i] = (uint8_t)(0xA0 + i);

    dma_put(in, sizeof(in));
    fire_idle_irq();

    if (uart_rx_available() != 10) { printf("FAIL t1 available\n"); exit(1); }

    uint8_t out[16];
    size_t n = uart_rx_read(out, sizeof(out));
    if (n != 10) { printf("FAIL t1 read n\n"); exit(1); }
    if (memcmp(out, in, 10) != 0) { printf("FAIL t1 order\n"); exit(1); }
    if (uart_rx_available() != 0) { printf("FAIL t1 drained\n"); exit(1); }
    if (uart_rx_overruns() != 0) { printf("FAIL t1 overruns\n"); exit(1); }
    printf("PASS test 1: simple 10-byte read\n");
}

/* ---------------------------------------------------------------- *
 * Test 2: wraparound -- 1000 pseudo-random bytes in chunks of 1..100,
 * idle after each chunk, reads with varying maxima between chunks.
 * ---------------------------------------------------------------- */
static void test_wraparound(void)
{
    reset_sim();
    enum { TOTAL = 1000 };
    uint8_t in[TOTAL], out[TOTAL + 64];
    for (int i = 0; i < TOTAL; i++) in[i] = (uint8_t)(rnd() >> 8);

    /* Cycle read maxima; every small read is bracketed by a draining read
     * of 300 so the backlog can never exceed ~200 bytes (< buffer size). */
    static const size_t maxes[] = { 300, 7, 300, 13, 300, 50, 300, 64 };
    size_t mi = 0, in_pos = 0, out_len = 0;

    while (in_pos < (size_t)TOTAL) {
        size_t chunk = 1u + (size_t)(rnd() % 100u); /* 1..100 */
        if (in_pos + chunk > (size_t)TOTAL) chunk = (size_t)TOTAL - in_pos;
        dma_put(&in[in_pos], chunk);
        in_pos += chunk;
        fire_idle_irq();

        size_t got = uart_rx_read(out + out_len, maxes[mi++ % 8]);
        if (uart_rx_overruns() != 0) {
            printf("FAIL t2 overrun at in_pos=%zu\n", in_pos);
            exit(1);
        }
        out_len += got;
    }

    /* Drain whatever is left. */
    while (uart_rx_available() > 0) {
        size_t got = uart_rx_read(out + out_len, 300);
        out_len += got;
    }

    if (out_len != (size_t)TOTAL) { printf("FAIL t2 length\n"); exit(1); }
    if (memcmp(out, in, TOTAL) != 0) { printf("FAIL t2 content\n"); exit(1); }
    if (uart_rx_overruns() != 0) { printf("FAIL t2 overruns\n"); exit(1); }
    printf("PASS test 2: 1000-byte wraparound stream matches\n");
}

/* ---------------------------------------------------------------- *
 * Test 3: exactly 128 bytes, no idle (HT interrupt only).
 * ---------------------------------------------------------------- */
static void test_ht_only(void)
{
    reset_sim();
    uint8_t in[128];
    for (size_t i = 0; i < sizeof(in); i++) in[i] = (uint8_t)i;

    dma_put(in, sizeof(in)); /* fires HT at byte 128, no TC, no idle */
    fire_dma_irq_if_pending();

    if (uart_rx_available() != 128) { printf("FAIL t3 available\n"); exit(1); }

    uint8_t out[128];
    size_t n = uart_rx_read(out, sizeof(out));
    if (n != 128 || memcmp(out, in, 128) != 0) {
        printf("FAIL t3 read\n"); exit(1);
    }
    printf("PASS test 3: 128 bytes via HT interrupt only\n");
}

/* ---------------------------------------------------------------- *
 * Test 4: overrun -- 300 bytes written without reading.
 * ---------------------------------------------------------------- */
static void test_overrun(void)
{
    reset_sim();
    uint8_t in[300];
    for (size_t i = 0; i < sizeof(in); i++) in[i] = (uint8_t)(i ^ 0x5A);

    dma_put(in, sizeof(in)); /* HT + TC fire inside */
    fire_idle_irq();         /* ISR notices the remaining 44 bytes */

    if (uart_rx_available() != 0) { printf("FAIL t4 available\n"); exit(1); }

    uint8_t out[32];
    size_t n = uart_rx_read(out, 8);
    if (n != 0) { printf("FAIL t4 read should drop\n"); exit(1); }
    if (uart_rx_overruns() != 1) { printf("FAIL t4 overrun count\n"); exit(1); }

    /* Further new data must read correctly after the resync. */
    uint8_t in2[10];
    for (size_t i = 0; i < sizeof(in2); i++) in2[i] = (uint8_t)(0xC0 + i);
    dma_put(in2, sizeof(in2));
    fire_idle_irq();

    if (uart_rx_available() != 10) { printf("FAIL t4b available\n"); exit(1); }
    size_t n2 = uart_rx_read(out, sizeof(in2));
    if (n2 != 10 || memcmp(out, in2, 10) != 0) {
        printf("FAIL t4b read\n"); exit(1);
    }
    if (uart_rx_overruns() != 1) { printf("FAIL t4b overruns\n"); exit(1); }
    printf("PASS test 4: overrun detected (count=1), stream resumes\n");
}

/* ---------------------------------------------------------------- *
 * Test 5: partial read -- 100 available, read max 30 -> 30, 70 left.
 * ---------------------------------------------------------------- */
static void test_partial(void)
{
    reset_sim();
    uint8_t in[100];
    for (size_t i = 0; i < sizeof(in); i++) in[i] = (uint8_t)(0x10 + i);

    dma_put(in, sizeof(in));
    fire_idle_irq();

    if (uart_rx_available() != 100) { printf("FAIL t5 avail\n"); exit(1); }

    uint8_t out[32];
    size_t n = uart_rx_read(out, 30);
    if (n != 30) { printf("FAIL t5 n\n"); exit(1); }
    if (memcmp(out, in, 30) != 0) { printf("FAIL t5 content\n"); exit(1); }
    if (uart_rx_available() != 70) { printf("FAIL t5 remaining\n"); exit(1); }
    printf("PASS test 5: partial read 30 of 100, 70 remain\n");
}

int main(void)
{
    test_simple();
    test_wraparound();
    test_ht_only();
    test_overrun();
    test_partial();
    printf("All tests passed.\n");
    return 0;
}