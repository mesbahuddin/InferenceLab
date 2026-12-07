/*
 * test/test_uart_rx.c - host-side test for answer.c.
 *
 * Builds answer.c directly (it is #included) against the mock CMSIS header
 * in test/, simulates the DMA writing bytes into the driver's buffer while
 * decrementing NDTR (reloading to 256 on wrap), raises the mocked DMA HT/TC
 * and USART IDLE/ORE flags and invokes the real IRQ handlers at the right
 * moments, then verifies via uart_rx_available()/uart_rx_read() that the
 * byte stream comes out exactly in order across many buffer wraps, with
 * varied read sizes (including reads that span the end of the buffer and
 * max == 0 reads).  A directed test additionally laps the consumer by
 * several full buffer sizes and verifies overflow detection/resync
 * (no stale bytes returned, overflow counter fires, stream continues).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "stm32f4xx.h"      /* mock CMSIS header (test/) */
#include "../answer.c"      /* driver under test        */

#define BUF UART_RX_BUF_SIZE

/* ------------------------------------------------- deterministic RNG */
static uint32_t rng_state = 0x12345678u;
static uint32_t rnd(void)
{
    rng_state ^= rng_state << 13;
    rng_state ^= rng_state >> 17;
    rng_state ^= rng_state << 5;
    return rng_state;
}

/* ------------------------------------------------- expected stream */
static uint8_t expect_byte(size_t i)
{
    return (uint8_t)(i * 31u + 7u);
}

/* ------------------------------------------------- bookkeeping */
static size_t produced_total;   /* bytes pushed by simulated DMA   */
static size_t consumed_total;   /* bytes returned by uart_rx_read  */
static int    failures;
static size_t reads_spanning_end;
static size_t max0_reads;
static size_t wrap_bytes_verified;   /* bytes streamed across the 2^32 wrap */

/* ------------------------------------------------- test seams
 * answer.c (built with -DUART_RX_TEST_HOOKS) calls these at two points:
 * right after the consumer took its snapshot of s_wr_pos, and after every
 * byte of the first copy loop of uart_rx_read().  Arming them lets the
 * test raise a simulated producer advance at exactly those points. */
static int  hook_snapshot_armed;
static size_t hook_snapshot_burst;
static int  hook_copy_armed;
static size_t hook_copy_burst;
static int  hook_copy_fired;

static void check(int cond, const char *what, int line)
{
    if (!cond) {
        failures++;
        if (failures <= 20) {
            printf("FAIL (line %d): %s\n", line, what);
        }
        if (failures > 200) {
            printf("too many failures, aborting\n");
            exit(2);
        }
    }
}
#define CHECK(c, w) check((c), (w), __LINE__)

/* ------------------------------------------------- DMA simulation */
/* Writes one byte where the DMA would write it, decrements NDTR and sets
 * the mocked HT/TC flags exactly like the hardware does. */
static void sim_dma_write_byte(uint8_t b)
{
    uint32_t ndtr = mock_dma1_stream5.NDTR;      /* in [1 .. 256] */
    uint32_t idx  = BUF - ndtr;                  /* DMA write position */
    s_rx_buf[idx] = b;

    if (ndtr == 1u) {
        /* last byte of the lap: TC flag, then NDTR reloads to 256 */
        mock_dma1_stream5.NDTR = BUF;
        mock_dma1.HISR |= DMA_HISR_TCIF5_Msk;
    } else {
        mock_dma1_stream5.NDTR = ndtr - 1u;
        if (ndtr - 1u == BUF / 2u) {
            mock_dma1.HISR |= DMA_HISR_HTIF5_Msk;
        }
    }
    produced_total++;
}

/* Deliver pending DMA interrupts to the real handler and emulate the
 * write-1-to-clear effect on the status register. */
static void pump_dma_irq(void)
{
    uint32_t any = DMA_HISR_TCIF5_Msk | DMA_HISR_HTIF5_Msk |
                   DMA_HISR_TEIF5_Msk | DMA_HISR_FEIF5_Msk |
                   DMA_HISR_DMEIF5_Msk;
    if (mock_dma1.HISR & any) {
        DMA1_Stream5_IRQHandler();
        mock_dma1.HISR &= ~any;   /* emulate W1C clearing */
        mock_dma1.HIFCR = 0u;
    }
}

/* Idle line: set IDLE in SR, run the USART ISR, emulate SR-then-DR clear. */
static void fire_idle(void)
{
    mock_usart2.SR |= USART_SR_IDLE_Msk;
    USART2_IRQHandler();
    mock_usart2.SR = 0u;          /* SR/DR read sequence cleared it */
}

/* Emulate the DMA writing `n` bytes while the real ISR handlers run:
 * NDTR advances (with reload + HT/TC flags) and the publisher counter
 * s_wr_pos is updated via the real IRQ handlers - i.e. exactly what
 * happens on real hardware between two consumer calls. */
static void simulate_producer_advance(size_t n)
{
    for (size_t k = 0; k < n; k++) {
        sim_dma_write_byte(expect_byte(produced_total));
        pump_dma_irq();                 /* HT/TC delivered, ISR publishes */
    }
    fire_idle();                        /* publish any unpublished tail  */
}

void rx_test_hook_snapshot(void)
{
    if (hook_snapshot_armed) {
        hook_snapshot_armed = 0;
        simulate_producer_advance(hook_snapshot_burst);
    }
}

void rx_test_hook_copy(void)
{
    if (hook_copy_armed && !hook_copy_fired) {
        hook_copy_fired = 1;
        simulate_producer_advance(hook_copy_burst);
    }
}

/* ------------------------------------------------- consumer side */
static uint8_t rbuf[1024];

/* returns 0 if the read check failed */
static int do_read(size_t max, const char *tag)
{
    /* The driver publishes data only when an IRQ runs; bytes written by
     * the DMA within the current lap are not visible yet.  So the correct
     * expectation is available == published (s_wr_pos) - consumed.
     * Both sides are truncated to 32 bits first: consumed_total is an
     * ABSOLUTE 64-bit byte count and keeps growing past 2^32 in the
     * counter-wrap tests, while the driver's counters wrap - the
     * 32-bit unsigned difference is the correct "distance" in both
     * regimes (the test invariant keeps it < 256). */
    size_t avail = uart_rx_available();
    size_t expected = (size_t)((uint32_t)s_wr_pos - (uint32_t)consumed_total);
    if (avail != expected) {
        if (failures <= 20) {
            printf("FAIL: %s: available=%zu expected=%zu\n", tag, avail,
                   expected);
        }
        failures++;
        return 0;
    }
    CHECK(avail <= BUF, "consumer lapped by producer (overflow!)");

    size_t start_idx = consumed_total & (BUF - 1u);
    size_t want = (max < avail) ? max : avail;
    size_t n = uart_rx_read(rbuf, max);

    if (n != want) {
        if (failures <= 20) {
            printf("FAIL: %s: read returned %zu, expected %zu\n", tag, n, want);
        }
        failures++;
        return 0;
    }
    if (max == 0u) {
        max0_reads++;
    }
    for (size_t i = 0; i < n; i++) {
        if (rbuf[i] != expect_byte(consumed_total + i)) {
            if (failures <= 20) {
                printf("FAIL: %s: byte %zu mismatch (got 0x%02x want 0x%02x)\n",
                       tag, i, rbuf[i], expect_byte(consumed_total + i));
            }
            failures++;
            return 0;
        }
    }
    if (n > 0 && start_idx + n > BUF) {
        reads_spanning_end++;   /* this read wrapped around the buffer end */
    }
    consumed_total += n;
    return 1;
}

/* ------------------------------------------------- init verification */
static void check_init(void)
{
    uart_rx_init(115200u, 5u, 6u);

    CHECK(mock_dma1_stream5.NDTR == BUF, "NDTR programmed to 256");
    CHECK(mock_dma1_stream5.PAR == (uint32_t)(uintptr_t)&mock_usart2.DR,
          "PAR = &USART2->DR");
    CHECK(mock_dma1_stream5.M0AR == (uint32_t)(uintptr_t)s_rx_buf,
          "M0AR = rx buffer");
    CHECK((mock_dma1_stream5.CR & DMA_SxCR_CHSEL_Msk) ==
          DMA_SxCR_CHSEL_2, "channel 4 selected");
    CHECK((mock_dma1_stream5.CR & (DMA_SxCR_PSIZE_Msk | DMA_SxCR_MSIZE_Msk))
          == (DMA_SxCR_PSIZE_0 | DMA_SxCR_MSIZE_0), "byte sizes");
    CHECK(mock_dma1_stream5.CR & DMA_SxCR_MINC, "MINC set");
    CHECK((mock_dma1_stream5.CR & 0x200u) == 0u, "PINC clear (P2M)");
    CHECK(mock_dma1_stream5.CR & DMA_SxCR_CIRC, "circular mode");
    CHECK(mock_dma1_stream5.CR & (DMA_SxCR_TCIE | DMA_SxCR_HTIE |
                                  DMA_SxCR_TEIE), "TC/HT/TE IRQ enabled");
    CHECK(mock_dma1_stream5.CR & DMA_SxCR_EN_Msk, "stream enabled");
    CHECK(mock_dma1.HISR == 0u, "DMA flags cleared before NVIC enable");
    CHECK(mock_nvic_enabled[DMA1_Stream5_IRQn] == 1, "DMA NVIC enabled");
    CHECK(mock_nvic_enabled[USART2_IRQn] == 1, "USART NVIC enabled");

    CHECK(mock_usart2.CR1 & USART_CR1_RE_Msk, "RE set");
    CHECK(mock_usart2.CR1 & USART_CR1_IDLEIE_Msk, "IDLEIE set");
    CHECK(mock_usart2.CR1 & USART_CR1_UE_Msk, "UE set");
    CHECK(mock_usart2.CR3 & USART_CR3_DMAR_Msk, "DMAR set");
    CHECK(mock_usart2.BRR == ((16000000u + 57600u) / 115200u),
          "BRR = round(fclk/baud)");
    /* RM0090 MODER: 01b = general-purpose OUTPUT, 10b = ALTERNATE
     * function.  Expecting 01b here would NOT catch a driver that leaves
     * PA3 as a plain output (the original bug). */
    CHECK((mock_gpioa.MODER & GPIO_MODER_MODER3_Msk) ==
          (2u << GPIO_MODER_MODER3_Pos), "PA3 MODER = 10b (alternate function, not 01b output)");
    CHECK((mock_gpioa.AFR[0] & GPIO_AFRL_AFSEL3_Msk) ==
          (7u << GPIO_AFRL_AFSEL3_Pos), "PA3 AF7");
}

/* ------------------------------------------------- randomized soak */
static void soak_test(const char *tag)
{
    for (int round = 0; round < 400; round++) {
        size_t burst = 1u + (rnd() % 300u);     /* 1..300 bytes/burst */
        for (size_t k = 0; k < burst; k++) {
            sim_dma_write_byte(expect_byte(produced_total));
            pump_dma_irq();                     /* HT/TC fire in order */
            if ((rnd() % 5u) == 0u) {
                do_read(rnd() % 60u, tag);      /* small read mid-burst */
            }
            /* test-harness invariant: never let the consumer fall a full
             * buffer behind the LIVE DMA position (measured by
             * produced_total, not the published counter - the DMA may be
             * ahead of s_wr_pos with unpublished bytes); falling behind
             * that far would be a documented driver limitation, not
             * something we want to test here) */
            if ((size_t)(produced_total - consumed_total) > 150u) {
                do_read(1u + (rnd() % 50u), tag);
            }
        }
        fire_idle();                            /* end of burst */
        if ((rnd() % 4u) == 0u) {               /* occasional overrun */
            mock_usart2.SR = USART_SR_ORE_Msk | USART_SR_IDLE_Msk;
            USART2_IRQHandler();
            mock_usart2.SR = 0u;
            CHECK(produced_total - consumed_total <= BUF,
                  "no overflow after ORE");
        }
        if ((rnd() % 17u) == 0u) {              /* occasional DMA error */
            mock_dma1.HISR |= DMA_HISR_TEIF5_Msk;
            pump_dma_irq();
            CHECK((mock_dma1.HISR & DMA_HISR_TEIF5_Msk) == 0u,
                  "TEIF cleared by handler");
        }
        do_read(rnd() % 300u, tag);             /* large read incl. wrap */
    }
    fire_idle();
    do_read((size_t)-1, tag);                   /* drain everything */
    CHECK(consumed_total == produced_total, "stream fully consumed");
}

/* ------------------------------------------------- directed edge cases */
static void drain_all(void)
{
    int guard = 0;
    while (uart_rx_available() > 0u && guard++ < 4096) {
        if (!do_read(64u, "drain")) {
            break;                              /* check failed: stop */
        }
    }
}

/* Reset driver + hardware state so that the consumer/producer counters
 * both equal `pos` and the DMA write index is (pos & 255).  Legal here
 * because the test acts as the single consumer context. */
static void align(uint32_t pos)
{
    drain_all();
    s_rd_pos = pos;
    s_wr_pos = pos;
    produced_total = consumed_total = pos;
    mock_dma1_stream5.NDTR = BUF - (pos & (BUF - 1u));
    mock_dma1.HISR = 0u;
    mock_usart2.SR = 0u;
}

static void directed_tests(void)
{
    /* 1. max == 0 must be a no-op even with data pending */
    sim_dma_write_byte(expect_byte(produced_total));
    fire_idle();
    size_t before = consumed_total;
    CHECK(uart_rx_read(rbuf, 0) == 0u, "max=0 returns 0");
    CHECK(consumed_total == before, "max=0 does not move read index");
    do_read(1u, "after max=0");

    /* 2. read spanning the buffer end, forced alignment */
    align(250u);                                /* index 250..255 first */
    for (size_t i = 0; i < 250u; i++) {
        sim_dma_write_byte(expect_byte(produced_total));
        pump_dma_irq();
    }
    fire_idle();
    do_read(300u, "250B read");                 /* wraps 250->255->0..243 */

    for (size_t i = 0; i < 200u; i++) {         /* next 200 bytes */
        sim_dma_write_byte(expect_byte(produced_total));
        pump_dma_irq();
    }
    fire_idle();
    do_read(100u, "wrap read #1");              /* spans the end again */
    do_read(100u, "wrap read #2");
    CHECK(reads_spanning_end >= 2u, "tested reads spanning buffer end");

    /* 3. NDTR reload case: position exactly at buffer size.  When the
     *    lap completes, the DMA's in-flight write already targets index
     *    0 - i.e. position 0 is being overwritten at that very instant -
     *    so the driver conservatively exposes only the newest 255 bytes
     *    and counts the borderline byte as lost. */
    align(0u);
    {
        uint32_t ov0 = uart_rx_overflow_count();
        for (size_t i = 0; i < 256u; i++) {         /* TC fires on last byte */
            sim_dma_write_byte(expect_byte(produced_total));
            pump_dma_irq();
        }
        CHECK(mock_dma1_stream5.NDTR == BUF, "NDTR reloaded to 256");
        CHECK(uart_rx_available() == BUF - 1u,
              "conservative 255 available at the lap boundary");
        CHECK(uart_rx_overflow_count() == ov0 + 1u,
              "lap-boundary byte counted as lost");
        size_t n = uart_rx_read(rbuf, 256u);        /* wraps exactly once */
        CHECK(n == BUF - 1u, "read the 255 intact bytes");
        for (size_t i = 0; i < n; i++) {
            CHECK(rbuf[i] == expect_byte(1u + i), "lap-boundary content");
        }
        consumed_total = 256u;      /* positions 1..255 served; 0 lost */
        CHECK(uart_rx_available() == 0u, "empty after full read");
    }
    /* 4. read larger than available is clamped */
    for (size_t i = 0; i < 7u; i++) {
        sim_dma_write_byte(expect_byte(produced_total));
        pump_dma_irq();
    }
    fire_idle();
    CHECK(uart_rx_read(rbuf, 1000u) == 7u, "read clamped to available");
    /* 5. data published only by DMA interrupts: partial lap with no
     *    HT/TC yet must still be delivered by the IDLE interrupt */
    align(3u);
    for (size_t i = 0; i < 37u; i++) {
        sim_dma_write_byte(expect_byte(produced_total));
    }
    CHECK(mock_dma1.HISR == 0u, "no DMA flag yet (37 < 128 bytes)");
    CHECK(uart_rx_available() == 0u, "nothing published before IDLE");
    fire_idle();
    CHECK(uart_rx_available() == 37u, "IDLE published the partial lap");
    do_read(37u, "partial lap read");

    /* 6. many consecutive full laps, with reads inside each lap so the
     *    consumer never falls a full buffer behind */
    for (size_t lap = 0; lap < 5u; lap++) {
        for (size_t i = 0; i < 128u; i++) {
            sim_dma_write_byte(expect_byte(produced_total));
            pump_dma_irq();
        }
        do_read(150u + lap, "multi-lap first half");
        for (size_t i = 0; i < 128u; i++) {
            sim_dma_write_byte(expect_byte(produced_total));
            pump_dma_irq();
        }
        do_read(150u + lap, "multi-lap second half");
    }
    fire_idle();      /* publish the tail of the last (partial) lap */
    drain_all();
    CHECK(consumed_total == produced_total, "multi-lap stream intact");
}

/* ------------------------------------------------- overflow / resync */
/*
 * Consumer takes 100 bytes, then stops reading while the producer runs
 * several full laps (800 more bytes).  Requirements checked:
 *   - uart_rx_available() never reports more than the buffer can hold;
 *   - the overflow indication fires exactly once;
 *   - no stale/lapped bytes are returned: the bytes served after the
 *     resync are exactly the newest 256 (positions 644..899);
 *   - the stream continues correctly afterwards.
 * With the old (pre-fix) driver this test fails immediately: available
 * would report 800 and the read would hand out lapped bytes 100..355.
 */
static void overflow_test(void)
{
    uart_rx_init(115200u, 5u, 6u);
    produced_total = consumed_total = 0;
    CHECK(uart_rx_overflow_count() == 0u, "overflow counter reset by init");

    /* consumer happily takes the first 100 bytes */
    for (size_t i = 0; i < 100u; i++) {
        sim_dma_write_byte(expect_byte(produced_total));
        pump_dma_irq();
    }
    fire_idle();
    CHECK(uart_rx_available() == 100u, "100 bytes available");
    CHECK(uart_rx_read(rbuf, 100u) == 100u, "read the first 100 bytes");
    for (size_t i = 0; i < 100u; i++) {
        CHECK(rbuf[i] == expect_byte(i), "first-100 byte content");
    }
    consumed_total = 100u;

    /* consumer STOPS; producer laps it by >3 full buffers (800 bytes) */
    for (size_t i = 0; i < 800u; i++) {
        sim_dma_write_byte(expect_byte(produced_total));
        pump_dma_irq();                     /* HT/TC keep firing */
    }
    fire_idle();
    CHECK(produced_total == 900u, "900 bytes produced in total");
    CHECK(s_wr_pos == 900u, "producer counter published 900");

    /* available must never exceed what the buffer can hold; with the
     * live-position check and the conservative one-byte margin the
     * resync exposes the newest 255 bytes [645, 900) */
    size_t avail = uart_rx_available();
    CHECK(avail <= BUF, "available capped at 256 after lapping");
    CHECK(avail == 255u, "resync exposes the newest 255 intact bytes");
    CHECK(uart_rx_overflow_count() == 1u, "overflow indication fired once");

    /* the served bytes must be the valid newest window 645..899, never
     * the lapped bytes 100..644 */
    size_t n = uart_rx_read(rbuf, 400u);
    CHECK(n == 255u, "read serves 255 valid bytes after resync");
    for (size_t i = 0; i < n; i++) {
        if (rbuf[i] != expect_byte(645u + i)) {
            CHECK(0, "stale/lapped byte returned after overflow!");
            break;
        }
    }
    CHECK(uart_rx_overflow_count() == 1u, "overflow counted once, not repeatedly");
    CHECK(uart_rx_available() == 0u, "buffer empty after resync read");

    /* stream must continue correctly from here (positions 100..643 lost) */
    for (size_t i = 0; i < 50u; i++) {
        sim_dma_write_byte(expect_byte(produced_total));
        pump_dma_irq();
    }
    fire_idle();
    CHECK(uart_rx_available() == 50u, "50 fresh bytes after lapse");
    n = uart_rx_read(rbuf, 50u);
    CHECK(n == 50u, "read the 50 fresh bytes");
    for (size_t i = 0; i < n; i++) {
        CHECK(rbuf[i] == expect_byte(900u + i), "post-lapse byte content");
    }
    CHECK(uart_rx_overflow_count() == 1u, "no new overflow from clean traffic");
}

/* ------------------------------------------------- single-snapshot test
 * Problem: uart_rx_available()/uart_rx_read() must work from ONE
 * consistent producer snapshot.  The hook fires right after the consumer
 * took its snapshot of s_wr_pos and advances the producer by a full
 * buffer (300 bytes) before the function computes `available`.  A driver
 * that loads s_wr_pos a second time (or recomputes availability from a
 * torn view) reports > 256 here; a correct driver returns the snapshot-
 * based 200. */
static void snapshot_interleaving_test(void)
{
    uart_rx_init(115200u, 5u, 6u);
    produced_total = consumed_total = 0;

    for (size_t i = 0; i < 100u; i++) {      /* 100 bytes, consumed */
        sim_dma_write_byte(expect_byte(produced_total));
        pump_dma_irq();
    }
    fire_idle();
    CHECK(uart_rx_read(rbuf, 100u) == 100u, "snapshot: first 100 read");
    consumed_total = 100u;

    for (size_t i = 0; i < 200u; i++) {      /* 200 more, published */
        sim_dma_write_byte(expect_byte(produced_total));
        pump_dma_irq();
    }
    fire_idle();
    CHECK(s_wr_pos == 300u, "snapshot: 300 published");

    /* producer advance (300 bytes) lands INSIDE uart_rx_available(),
     * right after the snapshot */
    hook_snapshot_armed = 1;
    hook_snapshot_burst = 300u;
    size_t avail = uart_rx_available();
    CHECK(s_wr_pos == 600u, "snapshot: hook really advanced producer");
    CHECK(avail <= BUF, "available() <= 256 despite mid-call producer advance");
    CHECK(avail == 200u,
          "available() computed from the single snapshot (200), not 500");

    /* same interleaving inside uart_rx_read(), in a fresh non-lapped
     * state: snapshot says 100 available; the hook advances the producer
     * by 50 mid-call.  A single-snapshot driver serves exactly 100;
     * one that reloads s_wr_pos serves 150 (inconsistent view). */
    uart_rx_init(115200u, 5u, 6u);
    produced_total = consumed_total = 0;
    for (size_t i = 0; i < 100u; i++) {
        sim_dma_write_byte(expect_byte(produced_total));
        pump_dma_irq();
    }
    fire_idle();
    CHECK(uart_rx_read(rbuf, 100u) == 100u, "snapshot2: first 100 read");
    consumed_total = 100u;
    for (size_t i = 0; i < 100u; i++) {
        sim_dma_write_byte(expect_byte(produced_total));
        pump_dma_irq();
    }
    fire_idle();
    CHECK(s_wr_pos == 200u, "snapshot2: 200 published");

    hook_snapshot_armed = 1;
    hook_snapshot_burst = 50u;
    size_t n = uart_rx_read(rbuf, 400u);
    CHECK(n <= BUF, "read() <= 256 with mid-call producer advance");
    CHECK(n == 100u,
          "read() served exactly the single snapshot window (100)");
    for (size_t i = 0; i < n; i++) {
        if (rbuf[i] != expect_byte(100u + i)) {
            CHECK(0, "snapshot: read() returned wrong byte!");
            break;
        }
    }
    consumed_total += n;
    CHECK(uart_rx_overflow_count() == 0u, "snapshot: no spurious overflow");
}

/* ------------------------------------------------- unpublished-DMA test
 * Problem: the resync window must account for the DMA's LIVE position,
 * not just the last published one.  The mock DMA writes 200 bytes past
 * the published position WITHOUT any ISR being delivered yet (HT/TC
 * flags are pending but undelivered - exactly the state real hardware
 * reaches between HT/TC interrupts and with IDLE-only traffic).  The
 * consumer still holds 0 unread... here rd=0 with 250 published bytes:
 * published-available is 250 (<= 256, 'no lapse' by the old check), but
 * the DMA's live position is 450, so bytes [0, 195) are ALREADY
 * overwritten.  Only [195, 250) may be served. */
static void unpublished_dma_test(void)
{
    uart_rx_init(115200u, 5u, 6u);
    produced_total = consumed_total = 0;

    for (size_t i = 0; i < 250u; i++) {      /* burst 1: 250 bytes */
        sim_dma_write_byte(expect_byte(produced_total));
        pump_dma_irq();
    }
    fire_idle();                             /* publish up to 250 */
    CHECK(s_wr_pos == 250u, "unpublished: 250 published");

    /* burst 2: 200 bytes written by the DMA, NOT yet published
     * (flags pending, ISR not run).  DMA is now at position 450. */
    for (size_t i = 0; i < 200u; i++) {
        sim_dma_write_byte(expect_byte(produced_total));
        /* deliberately NO pump_dma_irq(), NO idle */
    }
    CHECK(produced_total == 450u, "unpublished: DMA at 450");
    CHECK(s_wr_pos == 250u, "unpublished: still only 250 published");

    /* rd = 0.  Live DMA position 450 => positions <= 450-256 = 194 are
     * already overwritten; only [195, 250) is intact. */
    CHECK(uart_rx_overflow_count() == 0u, "unpublished: counter starts 0");
    size_t avail = uart_rx_available();
    CHECK(avail == 55u,
          "only the intact window [195,250) counts as available");
    CHECK(uart_rx_overflow_count() == 1u,
          "lapse detected via live DMA position, not just published one");

    size_t n = uart_rx_read(rbuf, 1000u);
    CHECK(n == 55u, "read serves exactly the 55 intact bytes");
    for (size_t i = 0; i < n; i++) {
        if (rbuf[i] != expect_byte(195u + i)) {
            CHECK(0, "overwritten byte returned while DMA unpublished!");
            break;
        }
    }
    consumed_total = 250u;   /* positions 195..249 handed out */

    /* now deliver the pending interrupts: the publisher catches up and
     * the stream must continue cleanly (positions 250..449, rd=250 now,
     * intact window [250,450) = 200 bytes). */
    pump_dma_irq();
    CHECK(s_wr_pos == 450u, "publisher caught up to 450");
    CHECK(uart_rx_available() == 200u, "intact window [250,450) = 200 bytes");
    n = uart_rx_read(rbuf, 1000u);
    CHECK(n == 200u, "read the remaining intact bytes");
    for (size_t i = 0; i < n; i++) {
        if (rbuf[i] != expect_byte(250u + i)) {
            CHECK(0, "post-catchup byte wrong!");
            break;
        }
    }
    consumed_total = 450u;
    CHECK(uart_rx_overflow_count() == 1u, "no further overflow from clean state");
}

/* ------------------------------------------------- mid-copy overwrite test
 * Problem: a lapse that happens WHILE uart_rx_read() is copying must be
 * DETECTED and reported, not silently returned as good data.  The copy
 * hook makes the DMA write a full 256-byte buffer (and publish it) after
 * the first byte has been copied, overwriting bytes that are mid-copy. */
static void mid_copy_test(void)
{
    uart_rx_init(115200u, 5u, 6u);
    produced_total = consumed_total = 0;

    for (size_t i = 0; i < 200u; i++) {      /* 200 published, rd = 0 */
        sim_dma_write_byte(expect_byte(produced_total));
        pump_dma_irq();
    }
    fire_idle();
    CHECK(s_wr_pos == 200u, "mid-copy: 200 published");
    CHECK(uart_rx_available() == 200u, "mid-copy: 200 available");

    /* mid-copy the DMA writes 256 bytes and publishes: live position
     * becomes 456 >= rd+256, so part of the window being copied is
     * overwritten DURING the copy. */
    hook_copy_armed = 1;
    hook_copy_fired = 0;
    hook_copy_burst = 256u;
    size_t n = uart_rx_read(rbuf, 200u);
    CHECK(hook_copy_fired, "mid-copy: hook actually fired during copy");
    CHECK(uart_rx_overflow_count() == 1u,
          "mid-copy overwrite DETECTED via overflow counter");
    CHECK(n == 200u, "mid-copy: all snapshot bytes copied");
    /* after detection the read index must be resynchronised so that no
     * subsequent call can serve the suspect/overwritten region */
    CHECK(s_rd_pos >= 201u,
          "read index resynchronised past the overwritten region");
    consumed_total = 200u;

    /* stream continues cleanly from the resynchronised position:
     * 30 more bytes -> 285 unread > 255, so the driver laps AGAIN (the
     * consumer really did fall too far behind) and resyncs to the newest
     * 255 bytes [231, 486). */
    for (size_t i = 0; i < 30u; i++) {
        sim_dma_write_byte(expect_byte(produced_total));
        pump_dma_irq();
    }
    fire_idle();
    size_t avail2 = uart_rx_available();
    CHECK(avail2 == 255u, "second lapse resynced to newest 255 bytes");
    CHECK(uart_rx_overflow_count() == 2u, "second lapse counted once");
    size_t n2 = uart_rx_read(rbuf, 1000u);
    CHECK(n2 == 255u, "read the 255 intact bytes");
    for (size_t i = 0; i < n2; i++) {
        if (rbuf[i] != expect_byte(231u + i)) {
            CHECK(0, "post-resync byte wrong!");
            break;
        }
    }
    consumed_total = 486u;
    CHECK(consumed_total == produced_total, "mid-copy: stream consistent");
}

/* ------------------------------------------------- 2^32 counter-wrap tests
 * LIMITATIONS item 5 claims the 32-bit counter wrap is benign; at
 * 1 Mbaud the boundary is reached after ~12 hours of traffic, so it is
 * exercised here for real: rx_test_set_counters() places the driver
 * (counters AND NDTR) just below 2^32, then data is streamed across the
 * boundary with mixed read sizes - including reads that span BOTH the
 * 256-byte buffer end and the counter wrap - and the overflow,
 * resync and mid-copy scenarios are repeated across the wrap.
 * Against the old magnitude comparisons (`wr > s_rd_pos`, `safe >
 * s_rd_pos`) these tests fail: availability collapses to 0 right after
 * the counters wrap, the resync target is never applied, and lapped
 * bytes would be served. */

/* stream a clean multi-lap run across the 2^32 boundary */
static void counter_wrap_test(void)
{
    const uint32_t WRAP = 0xFFFFFEF0u;   /* 2^32 - 272; index 240 */
    uart_rx_init(115200u, 5u, 6u);
    produced_total = consumed_total = (size_t)WRAP;
    rx_test_set_counters(WRAP);
    CHECK(mock_dma1_stream5.NDTR == BUF - 240u,
          "wrap: NDTR matches the placed counters");
    CHECK(uart_rx_available() == 0u, "wrap: empty at setup");
    CHECK(uart_rx_overflow_count() == 0u, "wrap: overflow counter reset");

    /* 100 bytes first (indices 240..255,0..83): the first read already
     * spans the buffer end. */
    for (size_t i = 0; i < 100u; i++) {
        sim_dma_write_byte(expect_byte(produced_total));
        pump_dma_irq();
    }
    fire_idle();
    CHECK(uart_rx_available() == 100u, "wrap: 100 available before wrap");
    if (!do_read(100u, "wrap: first 100")) {
        return;
    }

    /* 200 more: the published counter crosses 2^32 here.  Read them all
     * in ONE call: the window [WRAP+100, WRAP+300) spans BOTH the
     * buffer end (index 255 at WRAP+271) and the counter wrap itself
     * (WRAP+256 == 0x100000000). */
    for (size_t i = 0; i < 200u; i++) {
        sim_dma_write_byte(expect_byte(produced_total));
        pump_dma_irq();
    }
    fire_idle();
    CHECK(s_wr_pos == (uint32_t)((size_t)WRAP + 300u),
          "wrap: publisher crossed 2^32 correctly");
    CHECK(uart_rx_available() == 200u,
          "wrap: 200 available across the 2^32 boundary");
    if (!do_read(200u, "wrap: end+counter-crossing read")) {
        return;
    }
    CHECK(reads_spanning_end >= 1u, "wrap: a read spanned the buffer end");

    /* several more laps across the wrap, mixed read sizes */
    for (size_t lap = 0; lap < 3u; lap++) {
        for (size_t i = 0; i < 512u; i++) {
            sim_dma_write_byte(expect_byte(produced_total));
            pump_dma_irq();
            if ((i % 53u) == 0u) {
                do_read(1u + (rnd() % 120u), "wrap soak");
            }
            if ((size_t)(produced_total - consumed_total) > 150u) {
                do_read(1u + (rnd() % 60u), "wrap soak drain");
            }
        }
        fire_idle();
        do_read(rnd() % 512u, "wrap lap read");
    }
    drain_all();
    CHECK(consumed_total == produced_total,
          "wrap: full stream consumed across 2^32");
    CHECK(uart_rx_overflow_count() == 0u,
          "wrap: NO spurious overflow from clean wrap traffic");
    wrap_bytes_verified += consumed_total - (size_t)WRAP;
}

/* overflow + resync scenario, lapping ACROSS the 2^32 boundary */
static void counter_wrap_overflow_test(void)
{
    const uint32_t WRAP = 0xFFFFFF90u;   /* 2^32 - 112 */
    uart_rx_init(115200u, 5u, 6u);
    produced_total = consumed_total = (size_t)WRAP;
    rx_test_set_counters(WRAP);

    /* consumer takes the first 50 bytes */
    for (size_t i = 0; i < 50u; i++) {
        sim_dma_write_byte(expect_byte(produced_total));
        pump_dma_irq();
    }
    fire_idle();
    CHECK(uart_rx_available() == 50u, "wrap-ovf: 50 available");
    size_t n = uart_rx_read(rbuf, 50u);
    CHECK(n == 50u, "wrap-ovf: read the first 50 bytes");
    for (size_t i = 0; i < n; i++) {
        if (rbuf[i] != expect_byte((size_t)WRAP + i)) {
            CHECK(0, "wrap-ovf: wrong byte before lapse");
            break;
        }
    }
    consumed_total = (size_t)WRAP + 50u;

    /* consumer STOPS; producer laps it by 800 bytes ACROSS 2^32 */
    for (size_t i = 0; i < 800u; i++) {
        sim_dma_write_byte(expect_byte(produced_total));
        pump_dma_irq();
    }
    fire_idle();
    CHECK(s_wr_pos == (uint32_t)((size_t)WRAP + 850u),
          "wrap-ovf: publisher crossed 2^32 during the lapse");

    size_t avail = uart_rx_available();
    CHECK(avail == 255u,
          "wrap-ovf: resync across 2^32 exposes newest 255 bytes");
    CHECK(uart_rx_overflow_count() == 1u, "wrap-ovf: overflow counted once");

    /* served bytes must be the intact window [WRAP+595, WRAP+850),
     * never the lapped bytes */
    n = uart_rx_read(rbuf, 400u);
    CHECK(n == 255u, "wrap-ovf: read serves 255 valid bytes after resync");
    for (size_t i = 0; i < n; i++) {
        if (rbuf[i] != expect_byte((size_t)WRAP + 595u + i)) {
            CHECK(0, "wrap-ovf: stale/lapped byte returned after overflow!");
            break;
        }
    }
    consumed_total = (size_t)WRAP + 850u;
    CHECK(uart_rx_overflow_count() == 1u, "wrap-ovf: counted once, not twice");
    CHECK(uart_rx_available() == 0u, "wrap-ovf: empty after resync read");

    /* stream continues cleanly from here */
    for (size_t i = 0; i < 30u; i++) {
        sim_dma_write_byte(expect_byte(produced_total));
        pump_dma_irq();
    }
    fire_idle();
    CHECK(uart_rx_available() == 30u, "wrap-ovf: 30 fresh bytes after lapse");
    n = uart_rx_read(rbuf, 30u);
    CHECK(n == 30u, "wrap-ovf: read the 30 fresh bytes");
    for (size_t i = 0; i < n; i++) {
        if (rbuf[i] != expect_byte((size_t)WRAP + 850u + i)) {
            CHECK(0, "wrap-ovf: post-lapse byte wrong");
            break;
        }
    }
    consumed_total = (size_t)WRAP + 880u;
    CHECK(uart_rx_overflow_count() == 1u,
          "wrap-ovf: no new overflow from clean traffic");
    wrap_bytes_verified += consumed_total - (size_t)WRAP;
}

/* mid-copy lapse DETECTION across the 2^32 boundary: the resync target
 * (hw - 255) lands ABOVE s_rd_pos in the modular sense but BELOW it as
 * an unsigned magnitude once the counters wrap - the old `safe >
 * s_rd_pos` test would silently skip the resync. */
static void counter_wrap_mid_copy_test(void)
{
    const uint32_t WRAP = 0xFFFFFF00u;   /* 2^32 - 256; index 0 */
    uart_rx_init(115200u, 5u, 6u);
    produced_total = consumed_total = (size_t)WRAP;
    rx_test_set_counters(WRAP);

    /* 200 published bytes; rd = WRAP, index 0 */
    for (size_t i = 0; i < 200u; i++) {
        sim_dma_write_byte(expect_byte(produced_total));
        pump_dma_irq();
    }
    fire_idle();
    CHECK(uart_rx_available() == 200u, "wrap-mc: 200 available");

    /* mid-copy the DMA writes 768 more bytes (3 laps) and publishes:
     * live position WRAP+968 (wrapped), safe = hw-255 = WRAP+713 which
     * wraps to a SMALL value while s_rd_pos = WRAP+200 is still a LARGE
     * pre-wrap value -> the modular comparison must still resync. */
    hook_copy_armed = 1;
    hook_copy_fired = 0;
    hook_copy_burst = 768u;
    size_t n = uart_rx_read(rbuf, 200u);
    CHECK(hook_copy_fired, "wrap-mc: hook fired during copy");
    CHECK(uart_rx_overflow_count() == 1u,
          "wrap-mc: mid-copy lapse DETECTED across 2^32");
    CHECK(n == 200u, "wrap-mc: all snapshot bytes copied");
    CHECK(s_rd_pos == (uint32_t)((size_t)WRAP + 713u),
          "wrap-mc: read index resynced to hw-255 across the wrap");
    consumed_total = (size_t)WRAP + 713u;   /* WRAP..+712 lost/void */

    /* the intact window [WRAP+713, WRAP+968) must be servable, with the
     * exact right content, and no further overflow */
    CHECK(uart_rx_available() == 255u, "wrap-mc: 255 intact bytes after resync");
    n = uart_rx_read(rbuf, 1000u);
    CHECK(n == 255u, "wrap-mc: read the 255 intact bytes");
    for (size_t i = 0; i < n; i++) {
        if (rbuf[i] != expect_byte((size_t)WRAP + 713u + i)) {
            CHECK(0, "wrap-mc: post-resync byte wrong!");
            break;
        }
    }
    consumed_total = (size_t)WRAP + 968u;
    CHECK(consumed_total == produced_total, "wrap-mc: stream consistent");
    CHECK(uart_rx_overflow_count() == 1u, "wrap-mc: no further overflow");
    wrap_bytes_verified += consumed_total - (size_t)WRAP;
}

/* ------------------------------------------------- main */
int main(void)
{
    check_init();
    soak_test("soak");
    overflow_test();
    snapshot_interleaving_test();
    unpublished_dma_test();
    mid_copy_test();
    counter_wrap_test();
    counter_wrap_overflow_test();
    counter_wrap_mid_copy_test();

    /* fresh process state: re-init resets indices; re-run directed tests
     * for several RNG states */
    for (uint32_t seed = 1u; seed <= 8u; seed++) {
        rng_state = seed * 2654435761u | 1u;
        produced_total = consumed_total = 0;
        uart_rx_init(115200u, 5u, 6u);
        directed_tests();
        soak_test("soak2");
    }

    if (failures == 0) {
        printf("PASS: all tests OK "
               "(%zu bytes verified, %zu more across the 2^32 counter wrap, "
               "%zu reads spanned buffer end, "
               "%zu zero-length reads, overflow/resync verified)\n",
               consumed_total, wrap_bytes_verified,
               reads_spanning_end, max0_reads);
        return 0;
    }
    printf("FAILURES: %d\n", failures);
    return 1;
}