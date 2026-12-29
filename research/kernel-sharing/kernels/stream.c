// Hold work and shape fixed, varying only how many weight matrices we revisit.
#define main original_benchmark
#include "bench.c"
#undef main

static void pool(int count) {
    enum { m=32, k=4096, steps=1024 };
    const int n=m*k;
    int8_t *w=alloc(n*count),*x=alloc(k);
    int32_t *ref=alloc(count*m*sizeof(*ref)), *out=alloc(steps*m*sizeof(*out));
#ifdef DIFFERENT_WEIGHTS
    for(int i=0;i<n*count;i++) w[i]=(int)(draw()%16)-8;
#else
    for(int i=0;i<n;i++) w[i]=(int)(draw()%16)-8;
    for(int i=1;i<count;i++) memcpy(w+i*n,w,n);
#endif
    for(int j=0;j<k;j++) x[j]=(int)(draw()%256)-128;
    for(int i=0;i<m*count;i++){
        int64_t sum=0;
        for(int j=0;j<k;j++) sum+=(int64_t)w[i*k+j]*x[j];
        ref[i]=(int32_t)sum;
    }
    for(int a=1;a<=2;a++){
        kernel *b=&methods[a];
        b->data=alloc(count*b->size(m,k));
        for(int i=0;i<count;i++)
            b->pack(b->data+i*b->size(m,k),w+i*n,m,k);
    }
    free(w);
    for(int r=-1;r<15;r++){
        int first=draw()%2;
        for(int pos=0;pos<2;pos++){
            kernel *b=&methods[1+(first^pos)];
            size_t stride=b->size(m,k);
            double start=now();
            for(int i=0;i<steps;i++)
                b->run(out+i*m,b->data+(i&(count-1))*stride,x,m,k);
            double us=(now()-start)*1e6/steps;
            for(int i=0;i<steps;i++) check(b,out+i*m,ref+(i&(count-1))*m,m);
            if(r>=0) printf("%d,%d,%d,%s,%.6f\n",count,r,pos,b->name,us);
        }
    }
    free(methods[1].data);free(methods[2].data);
    free(ref);free(out);free(x);
}
int main(int argc,char **argv){
    if(argc!=2) return 2;
    rng=atoi(argv[1]);
    puts("matrices,round,position,kernel,us");
    int counts[]={1,2,4,16,64,128,256,512,1024};
    for(int i=0;i<9;i++){
#ifndef DIFFERENT_WEIGHTS
        rng=atoi(argv[1]);
#endif
        pool(counts[atoi(argv[1])%2?i:8-i]);
    }
    return 0;
}
