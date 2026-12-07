#include "board.h"
void g(unsigned long x){ printf("%lu\n", x); }
void h(unsigned long long x){ printf("%llu\n", x); }
void k(size_t x){ printf("%zu\n", x); }
void m(int16_t x){ printf("%hd\n", x); }
void n(void){ printf("%lu %llu %zu %hd\n", (unsigned long)5u, (unsigned long long)7u, (size_t)3u, (int16_t)-2); }
