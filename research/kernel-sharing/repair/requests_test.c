// A window contains sixteen arrivals for each of four matrices.
// An entry maps execution position to original request ID in that window.
#define main unused_benchmark
#include "bench.c"
#undef main

static void batch(int m, int seed, int policy) {
    enum { steps=2048, n=57344 };
    const int k=n/m;
    const int orders[3][4]={{0,1,2,3},{0,2,1,3},{0,3,1,2}};
    const int *order=orders[(seed-941)%3];
    int used[4]={0}, schedule[64];
    for(int i=0;i<64;i++) {
        int slot = policy==0 ? i%4 : policy==1 ? (i%2+2*(i/32)) : i/16;
        schedule[i]=4*used[slot]++ + slot;
    }
    for(int i=0;i<4;i++) if(used[i]!=16) abort();
    rng=seed;
    int8_t *w=alloc(4*n), *x=alloc(k*steps);
    int32_t *ref=alloc(m*steps*sizeof(*ref)), *out=alloc(m*steps*sizeof(*out));
    for(int i=0;i<4*n;i++) w[i]=(int)(draw()%16)-8;
    for(int i=0;i<k*steps;i++) x[i]=(int)(draw()%256)-128;
    for(int q=0;q<steps;q++) {
        for(int i=0;i<m;i++){
            int64_t sum=0;
            const int8_t *row=w+order[q%4]*n+i*k;
            for(int j=0;j<k;j++) sum+=(int64_t)row[j]*x[q*k+j];
            ref[q*m+i]=(int32_t)sum;
        }
    }
    for(int a=1;a<=2;a++){
        kernel *b=&methods[a];
        b->data=alloc(4*b->size(m,k));
        for(int i=0;i<4;i++) b->pack(b->data+i*b->size(m,k),w+i*n,m,k);
    }
    free(w);
    for(int r=-1;r<10;r++){
        for(int pos=0;pos<2;pos++){
            kernel *b=&methods[1+(((seed+r)&1)^pos)];
            size_t stride=b->size(m,k);
            memset(out,0x7f,m*steps*sizeof(*out));
            double start=now();
            for(int i=0;i<steps;i++){
                int q=(i&~63)+schedule[i&63];
                b->run(out+q*m,b->data+order[q&3]*stride,x+q*k,m,k);
            }
            double us=(now()-start)*1e6/steps;
            for(int i=0;i<steps;i++) check(b,out+i*m,ref+i*m,m);
            if(r>=0) printf("%d,%d,%d,%d,%d,%s,%.6f\n",m,seed,policy,r,pos,b->name,us);
        }
    }
    free(methods[1].data);free(methods[2].data);
    free(ref);free(out);free(x);
}

int main(void){
    const int orders[6][3]={{0,1,2},{1,2,0},{2,0,1},{2,1,0},{0,2,1},{1,0,2}};
    puts("rows,seed,policy,round,position,kernel,us");
    for(int i=0;i<6;i++)
        for(int j=0;j<2;j++)
            for(int p=0;p<3;p++)
                batch(((i+j)&1)?32:64,941+i,orders[i][p]);
    return 0;
}
