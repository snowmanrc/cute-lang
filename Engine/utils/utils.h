#ifndef CUTE_UTILS_H
#define CUTE_UTILS_H

#include "common/config.h"

#include <stdio.h>
#include <stdint.h>
#include <stdbool.h>

// format function wrapping around libc's snprintf
int ct_utils_format(char* buffer, size_t size, const char* format, ...);

// bitmap: an array of uint8_t, n: number of uints in that array, i: index of the bit.
static inline bool 
ct_utils_is_bit_set(uint8_t* bitmap, uint32_t n, uint32_t i) {
    CT_ASSERT(i < n * 8, "cute: bit index out of range of bitmap\n");
    return (bitmap[i / 8] & (1ULL << (i % 8))) != 0;
}

// bitmap: an array of uint64_t, n: number of uints in that array, i: index of the bit.
static inline void 
ct_utils_set_bit(uint8_t* bitmap, uint32_t n, uint32_t i) {
    CT_ASSERT(i < n * 8, "cute: bit index out of range of bitmap\n");
    bitmap[i / 8] |= (1ULL << (i % 8));
}

// bitmap: an array of uint64_t, n: number of uints in that array, i: index of the bit.
static inline void 
ct_utils_clear_bit(uint8_t* bitmap, uint32_t n, uint32_t i) {
    CT_ASSERT(i < n * 8, "cute: bit index out of range of bitmap\n");
    bitmap[i / 8] &= ~(1ULL << (i % 8));
}

#endif // CUTE_UTILS_H