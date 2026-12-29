#define _POSIX_C_SOURCE 200809L
#include <arm_neon.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#define DECLARE(n) size_t n##_size(int,int); \
void n##_pack(unsigned char*,const int8_t*,int,int); \
void n##_run(int32_t*,const unsigned char*,const int8_t*,int,int)
DECLARE(dot);
DECLARE(offset);
DECLARE(lookup);

static size_t expanded_size(int m,int k){return (size_t)m*k;}
static void expanded_pack(unsigned char *p,const int8_t *w,int m,int k){
    memcpy(p,w,expanded_size(m,k));
}
// Same signed weights, one byte each. Four independent accumulators per row.
static void expanded_run(int32_t *y,const unsigned char *p,const int8_t *x,int m,int k){
    for(int i=0;i<m;i++){
        const int8_t *a=(const int8_t *)p+i*k;
        int32x4_t s0=vdupq_n_s32(0),s1=s0,s2=s0,s3=s0;
        for(int j=0;j<k;j+=64){
            s0=vdotq_s32(s0,vld1q_s8(a+j),vld1q_s8(x+j));
            s1=vdotq_s32(s1,vld1q_s8(a+j+16),vld1q_s8(x+j+16));
            s2=vdotq_s32(s2,vld1q_s8(a+j+32),vld1q_s8(x+j+32));
            s3=vdotq_s32(s3,vld1q_s8(a+j+48),vld1q_s8(x+j+48));
        }
        y[i]=vaddvq_s32(vaddq_s32(vaddq_s32(s0,s1),vaddq_s32(s2,s3)));
    }
}
static void tiled_pack(unsigned char *p,const int8_t *w,int m,int k){
    for(int i=0;i<m;i+=8)
        for(int j=0;j<k;j+=32)
            for(int r=0;r<8;r++,p+=32)
                memcpy(p,w+(i+r)*k+j,32);
}
static void tiled_run(int32_t *y,const unsigned char *p,const int8_t *x,int m,int k){
    for(int i=0;i<m;i+=8){
        int32x4_t s[8]={0};
        for(int j=0;j<k;j+=32,p+=256){
            int8x16_t a=vld1q_s8(x+j),b=vld1q_s8(x+j+16);
#pragma clang loop unroll(full)
            for(int r=0;r<8;r++){
                const int8_t *v=(const int8_t *)p+32*r;
                s[r]=vdotq_s32(vdotq_s32(s[r],vld1q_s8(v),a),vld1q_s8(v+16),b);
            }
        }
        for(int r=0;r<8;r+=4)
            vst1q_s32(y+i+r,vpaddq_s32(vpaddq_s32(s[r],s[r+1]),vpaddq_s32(s[r+2],s[r+3])));
    }
}
#define tiled_size expanded_size
typedef struct {
    const char *name;
    size_t (*size)(int,int);
    void (*pack)(unsigned char*,const int8_t*,int,int);
    void (*run)(int32_t*,const unsigned char*,const int8_t*,int,int);
    unsigned char *data;
} kernel;
#define ENTRY(n) {#n,n##_size,n##_pack,n##_run,NULL}
static kernel methods[]={ENTRY(expanded),ENTRY(tiled),ENTRY(dot),ENTRY(offset),ENTRY(lookup)};
static uint32_t rng;
static uint32_t draw(void){
    rng^=rng<<13; rng^=rng>>17; rng^=rng<<5;
    return rng;
}
static double now(void){
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC,&t);
    return t.tv_sec+1e-9*t.tv_nsec;
}
static void *alloc(size_t n){
    void *p=malloc(n);
    if(!p) abort();
    return p;
}
static void check(kernel *b,int32_t *y,const int32_t *ref,int m){
    for(int i=0;i<m;i++) if(y[i]!=ref[i]){
        fprintf(stderr,"%s row %d got %d expected %d\n",b->name,i,y[i],ref[i]);
        exit(1);
    }
}
static void test(int m,int k,int pattern,int rounds){
    size_t n=(size_t)m*k;
    int8_t *w=alloc(n),*x=alloc(k);
    int32_t *y=alloc(m*sizeof(*y)),*ref=alloc(m*sizeof(*ref));
    for(size_t i=0;i<n;i++)
        w[i]=pattern==1?-8:pattern==2?7:pattern==3?(i%2?7:-8):(int)(draw()%16)-8;
    for(int j=0;j<k;j++)
        x[j]=pattern==1?-128:pattern==2?127:pattern==3?(j%2?-128:127):pattern==4?0:(int)(draw()%256)-128;
    for(int i=0;i<m;i++){
        int64_t sum=0;
        for(int j=0;j<k;j++) sum+=(int64_t)w[i*k+j]*x[j];
        ref[i]=(int32_t)sum;
    }
    for(int a=0;a<5;a++){
        kernel *b=&methods[a];
        size_t bytes=b->size(m,k);
        if(bytes!=(a>=2?n/2:n)) abort();
        b->data=alloc(bytes);
        memset(b->data,0xa5,bytes);
        b->pack(b->data,w,m,k);
        memset(y,0xa5,m*sizeof(*y));
        b->run(y,b->data,x,m,k);
        check(b,y,ref,m);
    }
    free(w);
    for(int r=0;r<rounds;r++){
        int order[]={0,1,2,3,4};
        for(int i=4;i>0;i--){
            int j=draw()%(i+1),t=order[i];order[i]=order[j];order[j]=t;
        }
        for(int pos=0;pos<5;pos++){
            kernel *b=&methods[order[pos]];
            int reps=1+16777216/n;
            b->run(y,b->data,x,m,k);
            double start=now();
            for(int z=0;z<reps;z++) b->run(y,b->data,x,m,k);
            double us=(now()-start)*1e6/reps;
            check(b,y,ref,m);
            printf("%d,%d,%d,%d,%s,%d,%.6f\n",m,k,r,pos,b->name,reps,us);
        }
    }
    for(int a=0;a<5;a++) free(methods[a].data);
    free(x);free(y);free(ref);
}
int main(int argc,char **argv){
    rng=argc>1?atoi(argv[1]):41;
    if(!rng) return 2;
    for(int i=0;i<6;i++){
        test(16,64,i,0);
        test(48,192,i,0);
        test(32,8192,i,0);
    }
    if(argc<=1) return 0;
    puts("m,k,round,position,kernel,reps,us");
    int rows[]={32,256,1024,2048,4096,6144,8192,14336};
    for(int i=0;i<8;i++) test(rows[(atoi(argv[1])%2?i:7-i)],4096,0,15);
    return 0;
}
