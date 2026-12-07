/* Simulates a release build (configASSERT expands to nothing) WITHOUT
   editing board.h: pulled in via -include before answer.c is compiled.
   It includes board.h first, then re-defines configASSERT as empty.
   answer.c's own `#include "board.h"` is then a no-op (pragma once). */
#include "board.h"
#undef configASSERT
#define configASSERT(x) ((void)0)