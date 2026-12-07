#include "board.h"
uint32_t a; uint64_t b; int16_t c; size_t d;
char *t_u32 = (char*)sizeof(a);
void g(uint32_t x){ printf("%u\n", x); }
void h(uint32_t x){ printf("%lu\n", x); }
void i(uint64_t x){ printf("%llu\n", x); }
void j(uint64_t x){ printf("%lu\n", x); }
void k(size_t x){ printf("%zu\n", x); }
void m(int16_t x){ printf("%hd\n", x); }
