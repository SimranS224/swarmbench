// Exact bit-plane lookup for signed W4 x A8, inspired by T-MAC.
// Contract: m is a multiple of 16, k is a multiple of 64 in [64,8192].
#include <arm_neon.h>
#include <stddef.h>
#include <stdint.h>

size_t lookup_size(int m, int k) {
    return (size_t)m * k / 2;
}

// Each nibble selects a subset of four consecutive activations. One
// 32-byte block encodes all four bit planes for 16 output rows.
void lookup_pack(unsigned char *p, const int8_t *w, int m, int k) {
    for (int i = 0; i < m; i += 16) {
        for (int j = 0; j < k; j += 4, p += 32) {
            for (int r = 0; r < 16; ++r) {
                const int8_t *row = w + (size_t)(i+r)*k + j;
                unsigned planes = 0;
                for (int c = 0; c < 4; ++c) {
                    unsigned v = (unsigned)row[c] & 15;
                    planes |= ((v & 1) | ((v & 2) << 3) | ((v & 4) << 6) | ((v & 8) << 9)) << c;
                }
                p[r] = (uint8_t)planes;
                p[r+16] = (uint8_t)(planes >> 8);
            }
        }
    }
}

typedef struct { uint8x16_t lo, hi; } Table;
typedef struct { int16x8_t a, b; } Partial;

static inline Table subsets(const int8_t *x) {
    const int16x8_t bits0 = {0,-1,0,-1,0,-1,0,-1};
    const int16x8_t bits1 = {0,0,-1,-1,0,0,-1,-1};
    const int16x8_t bits2 = {0,0,0,0,-1,-1,-1,-1};
    int16x8_t first = vaddq_s16(vandq_s16(vdupq_n_s16(x[0]), bits0),
                                vandq_s16(vdupq_n_s16(x[1]), bits1));
    first = vaddq_s16(first, vandq_s16(vdupq_n_s16(x[2]), bits2));
    int16x8_t last = vaddq_s16(first, vdupq_n_s16(x[3]));
    uint8x16_t a = vreinterpretq_u8_s16(first), b = vreinterpretq_u8_s16(last);
    return (Table){vuzp1q_u8(a,b), vuzp2q_u8(a,b)};
}

static inline Partial add_subset(Partial s, Table t, uint8x16_t idx) {
    uint8x16_t lo = vqtbl1q_u8(t.lo, idx), hi = vqtbl1q_u8(t.hi, idx);
    s.a = vaddq_s16(s.a, vreinterpretq_s16_u8(vzip1q_u8(lo,hi)));
    s.b = vaddq_s16(s.b, vreinterpretq_s16_u8(vzip2q_u8(lo,hi)));
    return s;
}

static inline int32x4_t merge_planes(int16x4_t a, int16x4_t b, int16x4_t c, int16x4_t d) {
    int32x4_t low = vaddq_s32(vmovl_s16(a), vshll_n_s16(b,1));
    int32x4_t high = vsubq_s32(vshll_n_s16(c,2), vshll_n_s16(d,3));
    return vaddq_s32(low, high);
}

void lookup_run(int32_t *y, const unsigned char *p, const int8_t *x, int m, int k) {
    Table tables[8192/4];
    for (int j = 0; j < k/4; ++j)
        tables[j] = subsets(x + 4*j);

    for (int i = 0; i < m; i += 16) {
        int32x4_t y0 = {0}, y1 = {0}, y2 = {0}, y3 = {0};
        // A sum of 256 signed bytes fits exactly in an int16 lane.
        for (int j = 0; j < k/4; j += 64) {
            Partial a = {0}, b = {0}, c = {0}, d = {0};
            int end = j+64 < k/4 ? j+64 : k/4;
            for (int g = j; g < end; ++g, p += 32) {
                uint8x16_t ab = vld1q_u8(p), cd = vld1q_u8(p+16);
                a = add_subset(a, tables[g], vandq_u8(ab, vdupq_n_u8(15)));
                b = add_subset(b, tables[g], vshrq_n_u8(ab,4));
                c = add_subset(c, tables[g], vandq_u8(cd, vdupq_n_u8(15)));
                d = add_subset(d, tables[g], vshrq_n_u8(cd,4));
            }
            y0 += merge_planes(vget_low_s16(a.a), vget_low_s16(b.a), vget_low_s16(c.a), vget_low_s16(d.a));
            y1 += merge_planes(vget_high_s16(a.a), vget_high_s16(b.a), vget_high_s16(c.a), vget_high_s16(d.a));
            y2 += merge_planes(vget_low_s16(a.b), vget_low_s16(b.b), vget_low_s16(c.b), vget_low_s16(d.b));
            y3 += merge_planes(vget_high_s16(a.b), vget_high_s16(b.b), vget_high_s16(c.b), vget_high_s16(d.b));
        }
        vst1q_s32(y+i, y0);
        vst1q_s32(y+i+4, y1);
        vst1q_s32(y+i+8, y2);
        vst1q_s32(y+i+12, y3);
    }
}
