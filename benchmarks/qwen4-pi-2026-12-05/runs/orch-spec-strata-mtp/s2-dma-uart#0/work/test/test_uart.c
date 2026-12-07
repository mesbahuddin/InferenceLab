/* test/test_uart.c — host simulation test for answer.c.
 *
 * The driver's DMA buffer pointer (M0AR) is a real host address, so the
 * test can "be the DMA": write bytes into the buffer, advance NDTR the way
 * the hardware would, and raise the HISR flags the hardware would raise
 * (HT every 128 bytes, TC every 256) by calling the real ISR handler.
 */
#include "stm32f4xx.h"
#include <stdio.h>
#include <string.h>

/* Driver API (defined in answer.c). */
extern void    uart_rx_init(uint32_t baud);
extern size_t  uart_rx_available(void);
extern size_t  uart_rx_read(uint8_t *dst, size_t max);
extern uint32_t uart_rx_event_count(void);
extern size_t  uart_rx_overrun(void);
extern void    uart_rx_clear_overrun(void);
extern void    USART2_IRQHandler(void);
extern void    DMA1_Stream5_IRQHandler(void);

static int g_fail = 0;

#define CHECK(cond, ...) do {                                       \
    if (cond) { printf("  ok : "); printf(__VA_ARGS__); printf("\n"); } \
    else      { g_fail++; printf("  FAIL: "); printf(__VA_ARGS__); printf("\n"); } \
} while (0)

#define BUFSZ 256u

/* Absolute number of bytes the simulated DMA has produced since the last
 * uart_rx_init(); used to fire HT/TC at the right offsets. */
static uint32_t g_abs = 0;

static void reinit(void)
{
    uart_rx_init(115200);
    g_abs = 0;
}

/* Raise DMA flags and run the real handler, like hardware would. */
static void dma_fire(uint32_t flags)
{
    DMA1->HISR |= flags;
    DMA1_Stream5_IRQHandler();
}

/* Simulate the DMA writing `n` bytes at the current write position,
 * advancing NDTR exactly like hardware, then raising HT/TC for every
 * 128-byte boundary crossed — each checkpoint in its own handler call,
 * in chronological order, like hardware servicing interrupts as they
 * arrive.  Pass fold=1 instead to OR all pending flags into ONE handler
 * call (models ISR latency long enough to fold checkpoints).  Pass noirq=1
 * to move the hardware (buffer + NDTR) WITHOUT running any ISR — models
 * the "hardware wrapped, interrupt still pending/withheld" windows. */
static void dma_sim_write_f(const uint8_t *data, size_t n, int fold, int noirq)
{
    uint32_t wr = (BUFSZ - DMA1_Stream5->NDTR) & (BUFSZ - 1u);
    uint32_t flags = 0;
    uint32_t m;
    uint8_t *buf = (uint8_t *)(uintptr_t)DMA1_Stream5->M0AR;
    size_t i;

    for (i = 0; i < n; i++) {
        buf[wr] = data[i];
        wr = (wr + 1u) & (BUFSZ - 1u);
    }
    DMA1_Stream5->NDTR = wr ? (BUFSZ - wr) : BUFSZ;

    if (!noirq) {
        /* HT at every multiple of 128 absolute bytes, TC at multiples of 256. */
        m = ((g_abs / 128u) + 1u) * 128u;
        for (; m <= g_abs + (uint32_t)n; m += 128u) {
            if (fold) {
                flags |= ((m % 256u) == 0u) ? DMA_HISR_TCIF5 : DMA_HISR_HTIF5;
            } else {
                dma_fire(((m % 256u) == 0u) ? DMA_HISR_TCIF5 : DMA_HISR_HTIF5);
                DMA1->HISR = 0;           /* flag serviced and cleared */
            }
        }
        if (fold && flags != 0u) {
            dma_fire(flags);
            DMA1->HISR = 0;
        }
    }
    g_abs += (uint32_t)n;
}

#define dma_sim_write(data, n)    dma_sim_write_f((data), (n), 0, 0)
#define dma_sim_write_nf(data, n) dma_sim_write_f((data), (n), 0, 1)

/* ---- race (a) injection hook ---------------------------------------------
 * Fired by the stub immediately before the driver's DMA1_Stream5->NDTR load
 * inside rx_unread() (the only stream access in that function).  It runs the
 * real TC ISR — g_laps++ — while deliberately LEAVING NDTR at its pre-wrap
 * value, so the driver observes exactly the sample pair the real
 * "TC preempts the consumer between the NDTR sample and the lap sample"
 * interleaving produces: stale offset + fresh lap count. */
static int g_race_a_isr_ran = 0;

static void race_a_hook(void)
{
    g_race_a_isr_ran = 1;
    DMA1->HISR = DMA_HISR_TCIF5;
    DMA1_Stream5_IRQHandler();
    DMA1->HISR = 0;
}

static uint32_t sim_wr(void)
{
    uint32_t ndtr = DMA1_Stream5->NDTR;
    if (ndtr == 0u) ndtr = BUFSZ;
    return (BUFSZ - ndtr) & (BUFSZ - 1u);
}

/* Byte pattern: byte number b (1-based, absolute stream position) has the
 * value 0x30 + b. */
static uint8_t pat(uint32_t b) { return (uint8_t)(0x30u + b); }
static void fill_from(uint8_t *p, uint32_t start, size_t n)
{
    size_t i;
    for (i = 0; i < n; i++) p[i] = pat(start + (uint32_t)i);
}

int main(void)
{
    uint8_t data[512], out[BUFSZ];   /* data big enough for >1-lap bursts */
    size_t i;

    setvbuf(stdout, NULL, _IONBF, 0);

    /* ---- 0. init checks ------------------------------------------------ */
    printf("[init] registers configured as expected\n");
    reinit();
    CHECK(DMA1_Stream5->NDTR == BUFSZ, "NDTR = 256 after init (%u)",
          (unsigned)DMA1_Stream5->NDTR);
    CHECK((DMA1_Stream5->CR & DMA_SxCR_EN) != 0, "stream enabled");
    CHECK((DMA1_Stream5->CR & DMA_SxCR_CIRC) != 0, "circular mode");
    CHECK((DMA1_Stream5->CR & DMA_SxCR_MINC) != 0, "memory increment");
    CHECK((DMA1_Stream5->CR & DMA_SxCR_PINC) == 0, "peripheral increment off");
    CHECK(((DMA1_Stream5->CR & DMA_SxCR_CHSEL_Msk) >> DMA_SxCR_CHSEL_Pos) == 4,
          "CHSEL = 4 (Channel 4 = USART2_RX)");
    CHECK((DMA1_Stream5->CR & DMA_SxCR_HTIE) != 0, "HT interrupt enabled");
    CHECK((DMA1_Stream5->CR & DMA_SxCR_TCIE) != 0, "TC interrupt enabled");
    CHECK(DMA1_Stream5->PAR == (uintptr_t)&USART2->DR,
          "PAR = &USART2->DR (%p)", (void *)(uintptr_t)DMA1_Stream5->PAR);
    CHECK((USART2->CR1 & (USART_CR1_RE | USART_CR1_UE | USART_CR1_IDLEIE)) ==
          (USART_CR1_RE | USART_CR1_UE | USART_CR1_IDLEIE),
          "USART RE|UE|IDLEIE set");
    CHECK((USART2->CR3 & USART_CR3_DMAR) != 0, "CR3 DMAR set");
    CHECK((USART2->CR3 & USART_CR3_EIE) != 0, "CR3 EIE set (error IRQs)");
    CHECK(USART2->BRR == (16000000u + 115200u / 2) / 115200u,
          "BRR for 115200 @ 16 MHz = %u", (unsigned)USART2->BRR);
    CHECK(uart_rx_available() == 0, "empty after init");
    CHECK(uart_rx_event_count() == 0, "no events after init");
    CHECK(uart_rx_overrun() == 0, "no overrun after init");

    /* ---- 1. simple read + partial reads with small max ---------------- */
    printf("[simple] 5 bytes, partial reads\n");
    fill_from(data, 1, 5);
    dma_sim_write(data, 5);
    CHECK(uart_rx_available() == 5, "available == 5 (%u)",
          (unsigned)uart_rx_available());
    CHECK(uart_rx_read(out, 3) == 3, "read 3");
    CHECK(memcmp(out, data, 3) == 0, "first 3 bytes exact");
    CHECK(uart_rx_read(out, 10) == 2, "read clamps max=10 -> 2");
    CHECK(memcmp(out, data + 3, 2) == 0, "last 2 bytes exact");
    CHECK(uart_rx_read(out, 4) == 0, "read on empty returns 0");

    /* ---- 2. wraparound: data crosses the buffer end ------------------- */
    printf("[wrap] 20 bytes starting at offset 250 (spans end)\n");
    reinit();
    fill_from(data, 1, 250);
    dma_sim_write(data, 250);              /* advance write pos to 250 */
    CHECK(uart_rx_read(out, 250) == 250, "drain 250 bytes to reach offset 250");
    fill_from(data, 251, 20);              /* wraps 250..255, 0..13 */
    dma_sim_write(data, 20);               /* TC fires at abs 256 */
    CHECK(sim_wr() == 14, "write pos wrapped to 14 (%u)",
          (unsigned)sim_wr());
    CHECK(uart_rx_available() == 20, "available == 20 across wrap (%u)",
          (unsigned)uart_rx_available());
    CHECK(uart_rx_read(out, 12) == 12, "read first 12 (spans end)");
    CHECK(memcmp(out, data, 12) == 0, "bytes 0..11 exact");
    CHECK(uart_rx_read(out, 8) == 8, "read remaining 8");
    CHECK(memcmp(out, data + 12, 8) == 0, "bytes 12..19 exact");
    CHECK(uart_rx_available() == 0, "drained");
    CHECK(uart_rx_overrun() == 0, "no overrun during healthy wrap");

    /* ---- 3. wraparound with many small partial reads ------------------ */
    printf("[wrap-small] 50 bytes read 7 at a time across the wrap\n");
    reinit();
    fill_from(data, 1, 206);
    dma_sim_write(data, 206);              /* write pos -> 206 */
    CHECK(uart_rx_read(out, 206) == 206, "drain prefix (backlog stays < 256)");
    fill_from(data, 207, 50);              /* burst wrapping 206..255, 0..49 */
    dma_sim_write(data, 50);               /* TC fires at abs 256 */
    {
        size_t got = 0;
        while (uart_rx_available() > 0 && got < sizeof(out)) {
            size_t n = uart_rx_read(out + got, 7);   /* small max reads */
            if (n == 0) break;
            got += n;
        }
        CHECK(got == 50, "recovered all 50 bytes (got %u)", (unsigned)got);
        for (i = 0; i < got; i++) {
            if (out[i] != pat(207 + (uint32_t)i)) { g_fail++;
                printf("  FAIL: byte %u wrong\n", (unsigned)i); break; }
        }
        CHECK(got == 50, "byte sequence exact incl. wrap");
    }

    /* ---- 4. NDTR edge cases ------------------------------------------- */
    printf("[edge] NDTR == 0 and NDTR == 256\n");
    reinit();
    DMA1_Stream5->NDTR = 0u;               /* transient 0 -> wr == 0 */
    CHECK(uart_rx_available() == 0, "NDTR=0 at rd=0 -> empty (conservative)");
    fill_from(data, 1, 6);
    dma_sim_write(data, 6);                /* NDTR=250, wr=6 */
    CHECK(uart_rx_available() == 6, "available == 6 after NDTR=250");
    DMA1_Stream5->NDTR = BUFSZ;            /* wr forced back to 0 */
    CHECK(uart_rx_available() == 0, "NDTR=256 with rd=6 -> 0 (rd ahead)");
    CHECK(uart_rx_read(out, 4) == 0, "nothing returned in ambiguous state");

    /* ---- 5. exactly 256 pending: reported as 256, not lost ------------ */
    printf("[full256] exactly 256 pending is reported as 256\n");
    reinit();
    fill_from(data, 1, 256);
    dma_sim_write(data, 256);              /* TC fires: lap 1 complete */
    CHECK(uart_rx_overrun() == 0, "exactly-256 is NOT an overrun");
    CHECK(uart_rx_available() == 256, "available == 256 (not 0!) (%u)",
          (unsigned)uart_rx_available());
    CHECK(uart_rx_read(out, 256) == 256, "read all 256");
    CHECK(memcmp(out, data, 256) == 0, "all 256 bytes exact");
    CHECK(uart_rx_available() == 0, "drained");
    CHECK(uart_rx_overrun() == 0, "still no overrun");

    /* ---- 6. overrun: consumer falls > 256 behind ---------------------- */
    printf("[overrun] producer laps the consumer (512+ produced, none read)\n");
    reinit();
    fill_from(data, 1, 256);
    dma_sim_write(data, 256);              /* TC: produced=256, u=256, ok */
    CHECK(uart_rx_overrun() == 0, "first lap alone: no overrun yet");
    fill_from(data, 257, 384);
    dma_sim_write(data, 384);              /* produced=640: HT@384,TC@512,HT@640 */
    CHECK(uart_rx_overrun() == 1, "3 ISR overrun events coalesce to one "
          "boolean indication (%u)", (unsigned)uart_rx_overrun());
    uart_rx_clear_overrun();
    CHECK(uart_rx_overrun() == 0, "clear acknowledges all");
    CHECK(uart_rx_available() == 256, "buffer holds newest 256 bytes");
    CHECK(uart_rx_read(out, 256) == 256, "read the 256 survivors");
    /* Survivors are bytes 385..640, sitting at offsets 128..255,0..127. */
    for (i = 0; i < 256; i++) {
        if (out[i] != pat(385u + (uint32_t)i)) { g_fail++;
            printf("  FAIL: survivor byte %u wrong\n", (unsigned)i); break; }
    }
    CHECK(1, "survivor bytes exact (resync kept stream aligned)");
    CHECK(uart_rx_available() == 0, "stream aligned after resync");
    CHECK(uart_rx_overrun() == 1, "read() latched its own overrun indication");
    uart_rx_clear_overrun();
    CHECK(uart_rx_overrun() == 0, "cleared again");

    /* ---- 7. partial overrun with mid-stream resync -------------------- */
    printf("[overrun-partial] consumer 100 behind, then lapped\n");
    reinit();
    fill_from(data, 1, 200);
    dma_sim_write(data, 200);              /* HT@128: no flag (u=128) */
    CHECK(uart_rx_read(out, 100) == 100, "consumer reads 100 of 200");
    fill_from(data, 201, 300);
    dma_sim_write(data, 300);              /* produced=500: TC@256, HT@384 */
    CHECK(uart_rx_overrun() == 1, "ISR caught the overrun (HT@384)");
    CHECK(uart_rx_available() == 256, "available clamped to 256");
    CHECK(uart_rx_read(out, 256) == 256, "read survivors");
    /* Survivors: bytes 245..500 at offsets 244..255,0..243. */
    for (i = 0; i < 256; i++) {
        if (out[i] != pat(245u + (uint32_t)i)) { g_fail++;
            printf("  FAIL: survivor byte %u wrong\n", (unsigned)i); break; }
    }
    CHECK(1, "survivor bytes exact after mid-stream resync");
    CHECK(uart_rx_available() == 0, "stream aligned");
    CHECK(uart_rx_overrun() == 1, "ISR event + read() sticky flag collapse "
          "to ONE boolean indication (%u)", (unsigned)uart_rx_overrun());

    /* ---- 8. DMA ISR reads HISR (status) and clears via HIFCR ---------- */
    printf("[isr] DMA handler: status from HISR, clear via HIFCR\n");
    reinit();
    {
        uint32_t set = DMA_HISR_TCIF5 | DMA_HISR_HTIF5 |
                       DMA_HISR_DMEIF5 | DMA_HISR_TEIF5 | DMA_LISR_TCIF1;
        uint32_t want = DMA_HISR_TCIF5 | DMA_HISR_HTIF5 |
                        DMA_HISR_DMEIF5 | DMA_HISR_TEIF5;
        uint32_t e0 = uart_rx_event_count();
        DMA1->HIFCR = 0;
        DMA1->HISR = set;
        DMA1_Stream5_IRQHandler();
        CHECK(DMA1->HIFCR == want,
              "wrote exactly the stream-5 clear mask to HIFCR (%08X)",
              (unsigned)DMA1->HIFCR);
        CHECK(DMA1->HISR == set, "HISR left untouched (read-only status)");
        CHECK(uart_rx_event_count() == e0 + 2,
              "HT+TC raised 2 new-data notifications");
        /* No flags pending -> handler must not write HIFCR at all. */
        DMA1->HISR = 0;
        DMA1->HIFCR = 0;
        DMA1_Stream5_IRQHandler();
        CHECK(DMA1->HIFCR == 0, "no HIFCR write when nothing is pending");
    }

    /* ---- 9. USART ISR: IDLE notification + error clear sequence -------- */
    printf("[isr] USART handler: IDLE notification, SR/DR clear sequence\n");
    reinit();
    {
        uint32_t e0 = uart_rx_event_count();
        USART2->SR = USART_SR_IDLE | USART_SR_ORE;
        USART2->DR = 0x42;                 /* dummy read target */
        USART2_IRQHandler();              /* SR-then-DR clear sequence */
        CHECK(uart_rx_event_count() == e0 + 1, "IDLE raised 1 notification");
        CHECK(uart_rx_available() == 0, "no phantom data from IDLE handler");
        USART2->SR = 0;
        USART2_IRQHandler();              /* nothing pending */
        CHECK(uart_rx_event_count() == e0 + 1, "no event when SR clean");
    }

    /* ---- 10. race (a): TC ISR preempts the consumer BETWEEN its NDTR
     *          sample and its lap sample -------------------------------
     * Deterministic injection via the stub hook (see race_a_hook above):
     * the TC ISR runs at the driver's NDTR load while NDTR still shows the
     * pre-wrap offset 250, so an NDTR-first driver combines stale offset
     * 250 with the fresh lap count: produced = 506 instead of 250.
     *
     * The race call is uart_rx_read() itself.  With 200 bytes already
     * consumed, the over-estimate (306 "unread") crosses the overrun
     * threshold, so against an NDTR-first sampling order this test FAILS
     * on every symptom: read() returns 256 bytes instead of the 50 that
     * exist, hands out the never-written slots at offsets 250..255 plus
     * already-consumed bytes, and flags a false overrun.
     *
     * A lap-first driver loads g_laps BEFORE the hook fires, so it sees
     * produced = 250, returns exactly bytes 201..250 (50 bytes),
     * and flags nothing.  After the call the hardware completes the lap
     * (bytes 251..256 land, NDTR reloads — physically consistent state:
     * TC implies the wrap already happened); the stream then drains
     * exactly and aligned. */
    printf("[race-a] TC ISR between the NDTR and lap samples\n");
    reinit();
    fill_from(data, 1, 250);
    dma_sim_write(data, 250);            /* offsets 0..249, NDTR=6, no TC yet */
    CHECK(uart_rx_read(out, 200) == 200, "consume bytes 1..200 normally");
    CHECK(memcmp(out, data, 200) == 0, "bytes 1..200 exact");
    g_race_a_isr_ran = 0;
    stub_set_stream_hook(race_a_hook);
    {
        size_t n = uart_rx_read(out, 300);  /* hook fires on the NDTR load */
        CHECK(g_race_a_isr_ran, "TC ISR ran inside the sampling window");
        CHECK(n == 50, "read returns exactly the 50 unread bytes (got %u)",
              (unsigned)n);
        CHECK(memcmp(out, data + 200, 50) == 0,
              "bytes 201..250 exact, no unwritten slots");
        CHECK(uart_rx_overrun() == 0, "no false overrun (%u)",
              (unsigned)uart_rx_overrun());
    }
    /* Complete the hardware story: the last 6 bytes of lap 1 land and NDTR
     * reloads (no second TC — the ISR already accounted the boundary).
     * State is now exact: g_laps=1, 256 bytes produced, 250 consumed. */
    fill_from(data + 250, 251, 6);      /* data[250..255] = bytes 251..256 */
    dma_sim_write_nf(data + 250, 6);    /* offsets 250..255, NDTR -> 256 */
    CHECK(uart_rx_overrun() == 0, "still no overrun after the lap completes");
    CHECK(uart_rx_available() == 6, "6 bytes left in the lap (got %u)",
          (unsigned)uart_rx_available());
    CHECK(uart_rx_read(out, 6) == 6, "read the remaining 6");
    CHECK(memcmp(out, data + 250, 6) == 0, "bytes 251..256 exact");
    CHECK(uart_rx_overrun() == 0, "no overrun after the full read");
    CHECK(uart_rx_available() == 0, "stream drained and aligned");

    /* ---- 11. race (b): DMA has WRAPPED but the TC ISR has not run ------
     * The hardware reloaded NDTR (TC flag pending in HISR) but the ISR is
     * still pending — the consumer calls available()/read() in that window.
     * The lap counter is one lap stale, so the consumer must UNDER-report
     * conservatively (clamped at 0 — never negative, never garbage, never a
     * false overrun), then recover the exact byte sequence once the ISR is
     * serviced. */
    printf("[race-b] wrapped, TC ISR still pending\n");
    reinit();
    fill_from(data, 1, 256);
    dma_sim_write_nf(data, 256);        /* hardware wraps, NDTR -> 256 */
    DMA1->HISR |= DMA_HISR_TCIF5;       /* TC pending, ISR NOT serviced */
    CHECK(sim_wr() == 0, "hardware wrapped to offset 0");
    CHECK(uart_rx_available() == 0,
          "window: reports 0 (conservative), not garbage (%u)",
          (unsigned)uart_rx_available());
    CHECK(uart_rx_overrun() == 0, "window: no false overrun");
    CHECK(uart_rx_read(out, 64) == 0, "window: read returns nothing");
    CHECK(uart_rx_available() == 0, "window: still 0 on re-check");
    dma_fire(DMA_HISR_TCIF5);           /* ISR now services the pending TC */
    DMA1->HISR = 0;
    CHECK(uart_rx_overrun() == 0, "TC checkpoint: 256 pending is not an overrun");
    CHECK(uart_rx_available() == 256, "after TC service: 256 available (%u)",
          (unsigned)uart_rx_available());
    CHECK(uart_rx_read(out, 256) == 256, "read all 256");
    CHECK(memcmp(out, data, 256) == 0, "bytes 1..256 exact");
    CHECK(uart_rx_overrun() == 0, "still no overrun");

    /* ...and the same window with a non-zero consumer position: the stale
     * lap count must not produce a negative/garbage count either. */
    reinit();
    fill_from(data, 1, 100);
    dma_sim_write_nf(data, 100);
    CHECK(uart_rx_read(out, 100) == 100, "drain the first 100 bytes");
    fill_from(data + 100, 101, 156);    /* data[100..255] = bytes 101..256 */
    dma_sim_write_nf(data + 100, 156);  /* offsets 100..255, wrap, TC pending */
    DMA1->HISR |= DMA_HISR_TCIF5;
    CHECK(uart_rx_available() == 0,
          "window with 100 consumed: 0, not negative (%u)",
          (unsigned)uart_rx_available());
    CHECK(uart_rx_overrun() == 0, "window: no false overrun (%u)",
          (unsigned)uart_rx_overrun());
    dma_fire(DMA_HISR_TCIF5);
    DMA1->HISR = 0;
    CHECK(uart_rx_available() == 156, "after TC service: 156 (%u)",
          (unsigned)uart_rx_available());
    CHECK(uart_rx_read(out, 156) == 156, "read 156");
    CHECK(memcmp(out, data + 100, 156) == 0, "bytes 101..256 exact");
    CHECK(uart_rx_overrun() == 0, "no overrun (%u)",
          (unsigned)uart_rx_overrun());

    printf(g_fail ? "\nRESULT: %d FAILURE(S)\n" : "\nRESULT: ALL TESTS PASSED\n",
           g_fail);
    return g_fail ? 1 : 0;
}