// Apple Silicon NEON SDOT. Rows in groups of 16, columns in groups of 64.
// Each 128-byte panel holds eight rows of 32 weights, one vector per row.
#include <arm_neon.h>
#include <stddef.h>
#include <stdint.h>

size_t dot_size(int m, int k) {
    return (size_t)m * k / 2;
}

void dot_pack(unsigned char *p, const int8_t *w, int m, int k) {
    for (int i = 0; i < m; i += 8) {
        for (int j = 0; j < k; j += 32) {
            for (int r = 0; r < 8; ++r) {
                const uint8_t *row = (const uint8_t *)(w + (size_t)(i + r) * k + j);
                uint8x16_t lo = vandq_u8(vld1q_u8(row), vdupq_n_u8(15));
                uint8x16_t hi = vshlq_n_u8(vld1q_u8(row + 16), 4);
                vst1q_u8(p, vorrq_u8(lo, hi));
                p += 16;
            }
        }
    }
}

// Reduce four rows at once. Keeping both nibbles in the high half of
// signed bytes scales every term by 16. Even the worst-case sum fits
// int32 (8192 * 8 * 128 * 16), so a final right shift is exact.
static inline int32x4_t finish_rows(int32x4_t a, int32x4_t b,
                                    int32x4_t c, int32x4_t d) {
    return vshrq_n_s32(vpaddq_s32(vpaddq_s32(a, b), vpaddq_s32(c, d)), 4);
}

void dot_run(int32_t *y, const unsigned char *p, const int8_t *x, int m, int k) {
    for (int i = 0; i < m; i += 8) {
        int32x4_t acc[8] = {0};
        for (int j = 0; j < k; j += 32) {
            int8x16_t a = vld1q_s8(x + j);
            int8x16_t b = vld1q_s8(x + j + 16);
#pragma clang loop unroll(full)
            for (int r = 0; r < 8; ++r) {
                uint8x16_t v = vld1q_u8(p + 16 * r);
                int8x16_t lo = vreinterpretq_s8_u8(vshlq_n_u8(v, 4));
                int8x16_t hi = vreinterpretq_s8_u8(vandq_u8(v, vdupq_n_u8(240)));
                acc[r] = vdotq_s32(vdotq_s32(acc[r], lo, a), hi, b);
            }
            p += 128;
        }
        vst1q_s32(y + i, finish_rows(acc[0], acc[1], acc[2], acc[3]));
        vst1q_s32(y + i + 4, finish_rows(acc[4], acc[5], acc[6], acc[7]));
    }
}
