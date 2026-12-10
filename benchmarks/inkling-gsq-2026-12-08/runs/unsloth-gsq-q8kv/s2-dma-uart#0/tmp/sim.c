#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <assert.h>
#include <stdint.h>
#define SIZE 256U
static uint8_t buf[SIZE];
static uint32_t head_pos = 0, tail_pos = 0;
static int dma_halted = 0;
static uint32_t mmar;          /* emulated DMA memory address */
static uint32_t rng = 12345;
static uint32_t randu() { rng = rng*1664525u + 1013904223u; return rng >> 8; }

/* emulate the DMA hardware + ISR */
static void dma_sync_head() {
    uint32_t pos = (mmar - (uint32_t)buf) & (SIZE - 1U);
    head_pos = pos;
    uint32_t avail = (pos - tail_pos) & (SIZE - 1U);
    if (avail >= SIZE - 8U) dma_halted = 1;
}
static void dma_restart() { dma_halted = 0; }

/* one byte written by DMA */
static void dma_write_byte() {
    buf[mmar % SIZE] = (uint8_t)(randu() & 0xff);
    mmar = (mmar + 1U) % SIZE;   /* mod circular wrap */
}

int main() {
    uint32_t mmar_raw = 0;      /* emulated addr relative to buf */
    uint32_t tail_abs = 0, head_abs_total = 0;
    /* init state */
    head_pos = 0; tail_pos = 0; dma_halted = 0; mmar = (uint32_t)buf + 0;

    uint32_t total_written = 0;
    /* consumer-driven loop; emulate ISRs firing every 128 or 256 DMA bytes */
    int last_isr_at = 0;

    for (int step = 0; step < 200000; step++) {
        /* fill DMA until next ISR boundary */
        while (1) {
            if (dma_halted) break;
            dma_write_byte();
            total_written++;
            /* ISR every 128 bytes (HT) */
            if (total_written % 128 == 0) {
                /* ISR: emulate pos from mmar */
                mmar_raw = (mmar - (uint32_t)buf);
                dma_sync_head();
                /* invariant: never overwrite unread data */
                uint32_t h = head_pos, t = tail_pos;
                uint32_t avail = (h - t) & (SIZE - 1U);
                assert(avail < SIZE - 7U);
                mmar = (uint32_t)buf + (total_written & (SIZE-1U));
                break;
            }
            if (total_written % 256 == 0) {
                dma_sync_head();
                mmar = (uint32_t)buf + (total_written & (SIZE-1U));
                break;
            }
        }
        /* sleep/consumer: randomly read */
        if (randu() % 3 == 0) {
            /* consumer reads some bytes */
            uint32_t h = head_pos, t = tail_pos;
            uint32_t avail = (h - t) & (SIZE - 1U);
            uint32_t max = randu() % (SIZE/2 + 1);
            uint32_t n = avail < max ? avail : max;
            /* check buffer contents before read */
            for (uint32_t i = 0; i < n; ++i) {
                uint32_t idx = (t + i) & (SIZE - 1U);
                assert(idx == (total_written - avail + i) & (SIZE - 1U));
            }
            tail_pos = (t + n) & (SIZE - 1U);
            if (dma_halted && (head_pos - tail_pos) & (SIZE - 1U) < SIZE - 8U)
                dma_restart();
        }
        /* wrap emulate: DMA stops when halted */
        if (dma_halted && randu() % 10 == 0) {
            /* consumer drains more */
            uint32_t h = head_pos, t = tail_pos;
            uint32_t avail = (h - t) & (SIZE - 1U);
            tail_pos = (t + avail) & (SIZE - 1U);
            dma_restart();
        }
    }
    printf("simulation OK: written=%u head=%u tail=%u halted=%d\n",
           total_written, head_pos, tail_pos, dma_halted);
    return 0;
}
