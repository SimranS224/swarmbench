"""Rebuild the timing loop from pinned local sources. macOS Apple Silicon."""
from pathlib import Path
import random
import subprocess
import tempfile
import sys

ROOT = Path(__file__).resolve().parent
SRC = ROOT.parent / 'kernels'
PATTERNS = ['0011'*4, '01000111'*2, '0101010000011111']
ROWS = (56,112)
SEEDS = range(921,925)
GRID = range(11,22)


def source(rows):
    for p in PATTERNS:
        assert len(p)==16 and p.count('1')==8
        assert sum(a!=b for a,b in zip(p,p[1:]))==7
    program = (SRC/'stream.c').read_text().split('int main(')[0]
    program = program.replace('pool(int count)', 'pool(int count,int k,int pattern,int seed)')
    program = program.replace('m=32, k=4096, steps=1024', f'm={rows}, steps=2048')
    program = program.replace('r<15','r<10')
    program = program.replace('const int n=m*k;', '''const int n=m*k;
    const char *traces[] = {"%s","%s","%s"};
    unsigned char idx[16];
    for (int i=0;i<16;i++) idx[i]=traces[pattern][i]-'0';''' % tuple(PATTERNS))
    assert program.count('(i&(count-1))') == 2
    program = program.replace('(i&(count-1))','idx[i&15]')
    program = program.replace('printf("%d,%d,%d,%s,%.6f\\n",count,',
                              'printf("%d,%d,%d,%d,%d,%d,%s,%.6f\\n",seed,k,pattern,count,')
    return program + r"""
int main(void){
    int seed,k,p;
    puts("seed,width,pattern,copies,round,position,kernel,us");
    while(scanf("%d%d%d",&seed,&k,&p)==3){
        if(k<64 || k>8192 || k%64 || p<0 || p>2)return 2;
        rng=seed;
        pool(2,k,p,seed);
    }
    return 0;
}
"""


def measure(out):
    out.mkdir()
    with tempfile.TemporaryDirectory() as d:
        c,exe = Path(d)/'test.c',Path(d)/'bench'
        for rows in ROWS:
            c.write_text(source(rows))
            subprocess.run(['clang','-I',SRC,'-DDIFFERENT_WEIGHTS','-mcpu=native','-std=c11',
                            '-Wall','-Wextra','-Werror','-O3',c,SRC/'dot.c',SRC/'offset.c',
                            SRC/'lookup.c','-o',exe],check=True)
            trials = []
            for s in SEEDS:
                cells = [(s,7168*j//rows,b) for j in GRID for b in range(3)]
                random.Random(s+rows).shuffle(cells)
                trials.extend(cells)
            batch = ''.join('%d %d %d\n' % x for x in trials)
            with (out/f'{rows}.partial').open('x') as f:
                subprocess.run([exe],input=batch,text=True,stdout=f,check=True)
            (out/f'{rows}.partial').rename(out/f'{rows}.csv')


if __name__ == '__main__':
    measure(Path(sys.argv[1]))
