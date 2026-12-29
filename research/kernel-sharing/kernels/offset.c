// Single-vector W4A8 on Arm NEON with dot product. The packed matrix is
// tiled in 8 rows x 32 columns. m is divisible by 16 and k by 64.
#include <arm_neon.h>
#include <stddef.h>
#include <stdint.h>

size_t offset_size(int m, int k) {
    return (size_t)m * k / 2;
}

void offset_pack(unsigned char *p, const int8_t *w, int m, int k) {
    for (int i = 0; i < m; i += 8) {
        for (int j = 0; j < k; j += 32) {
            for (int r = 0; r < 8; ++r) {
                const int8_t *row = w + (size_t)(i + r) * k + j;
                for (int t = 0; t < 16; ++t)
                    p[t] = (row[t] + 8) | ((row[t + 16] + 8) << 4);
                p += 16;
            }
        }
    }
}

static inline int32x4_t reduce_rows(const int32x4_t *s) {
    return vpaddq_s32(vpaddq_s32(s[0], s[1]), vpaddq_s32(s[2], s[3]));
}

void offset_run(int32_t *y, const unsigned char *p, const int8_t *x, int m, int k) {
    // Each shifted weight contributes an extra 8*x[j], identical for all
    // rows. Compute the correction once per invocation in 32-bit lanes.
    int32x4_t bias = vdupq_n_s32(0);
    for (int j = 0; j < k; j += 16)
        bias = vdotq_s32(bias, vld1q_s8(x + j), vdupq_n_s8(-8));
    const int32x4_t correction = vdupq_n_s32(vaddvq_s32(bias));

    for (int i = 0; i < m; i += 8) {
        int32x4_t sums[8] = {0};
        for (int j = 0; j < k; j += 32) {
            const int8x16_t a = vld1q_s8(x + j);
            const int8x16_t b = vld1q_s8(x + j + 16);
            #pragma clang loop unroll(full)
            for (int r = 0; r < 8; ++r) {
                const uint8x16_t q = vld1q_u8(p + r * 16);
                const int8x16_t lo = vreinterpretq_s8_u8(vandq_u8(q, vdupq_n_u8(15)));
                const int8x16_t hi = vreinterpretq_s8_u8(vshrq_n_u8(q, 4));
                sums[r] = vdotq_s32(vdotq_s32(sums[r], lo, a), hi, b);
            }
            p += 128;
        }
        vst1q_s32(y + i, vaddq_s32(reduce_rows(sums), correction));
        vst1q_s32(y + i + 4, vaddq_s32(reduce_rows(sums + 4), correction));
    }
}
