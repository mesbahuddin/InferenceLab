#include <stdio.h>
#include <stdint.h>
#include <assert.h>
#include <stdlib.h>
#define SIZE 256U

static uint32_t mmar_abs = 0;       /* absolute DMA write pointer */
static uint32_t last_pos = 0;       /* last ISR position */
static uint32_t head_abs = 0;
static uint32_t tail_abs = 0;
static int dma_halted = 0;

static uint32_t rng = 7777;
static uint32_t randu() { rng = rng * 1664525u + 1013904223u; return rng >> 8; }

static void dma_write() { mmar_abs++; }

/* ISR: HT fires every 128 DMA bytes */
static void isr() {
    uint32_t pos = mmar_abs & (SIZE - 1U);
    uint32_t diff = (pos - last_pos) & (SIZE - 1U);
    last_pos = pos;
    head_abs += diff;
    uint32_t avail = head_abs - tail_abs;
    assert(avail < SIZE);
    if (avail >= SIZE - 8U) dma_halted = 1;
}

int main() {
    uint32_t since_isr = 0;
    for (long step = 0; step < 4000000L; step++) {
        /* DMA writes one byte (unless halted) */
        if (!dma_halted) {
            dma_write();
            if (++since_isr >= 128) { since_isr = 0; isr(); }
        }
        /* consumer: randomly drain */
        if (randu() % 3 == 0) {
            uint32_t avail = head_abs - tail_abs;
            assert(avail < SIZE);
            uint32_t n = randu() % (128 + 1);
            if (n > avail) n = avail;
            tail_abs += n;
            if (dma_halted) {
                avail = head_abs - tail_abs;
                if (avail < SIZE - 8U) dma_halted = 0;  /* restart */
            }
        }
        /* check: producer never overwrites unread data */
        uint32_t avail = head_abs - tail_abs;
        assert(avail < SIZE);
    }
    printf("OK: head=%u tail=%u avail=%u halted=%d\n", head_abs, tail_abs, head_abs - tail_abs, dma_halted);
    return 0;
}
