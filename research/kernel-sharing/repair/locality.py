"""Four-buffer tests. Reuse the exact timing and verification code in measure.py."""
from pathlib import Path
from itertools import product
from statistics import median, mean
import csv
import math
import random
import subprocess
import sys
import tempfile
from measure import ROOT, SRC, source

SHAPES = (32,64)
SEEDS = range(931,937)
BLOCKS = (1,2,4,16)
SIZES = range(32768,98305,8192)
PAIRINGS = ('0123','0213','0312')


def pattern(block, order):
    a,b,c,d = order
    indices = ((a+b)*block+(c+d)*block)*(16//block)
    assert len(indices)==64 and all(indices.count(x)==16 for x in '0123')
    assert all(indices[i]!=indices[i-1] for i in range(64))
    return indices


def build(rows):
    text = source(rows)
    a,b = text.index('const char *traces'),text.index('int8_t *w=')
    strings = ',\n'.join('"'+pattern(k,o)+'"' for o,k in product(PAIRINGS,BLOCKS))
    text = text[:a]+'''const char *traces[] = {'''+strings+'''};
    unsigned char idx[64];
    for(int i=0;i<64;i++) idx[i]=traces[((seed-931)/2)*4+pattern][i]-'0';
    '''+text[b:]
    return (text.replace('idx[i&15]', 'idx[i&63]').replace('pool(2,k,p,seed)','pool(4,k,p,seed)')
            .replace('p>2','p>3 || seed<931 || seed>936')
            .replace('int first=draw()%2;', 'int first=(r+seed)&1;'))


def collect(out):
    out.mkdir()
    with tempfile.TemporaryDirectory() as d:
        c,exe = Path(d)/'trace.c',Path(d)/'trace'
        for rows in SHAPES:
            c.write_text(build(rows))
            subprocess.run(['clang','-I',SRC,'-DDIFFERENT_WEIGHTS','-mcpu=native','-std=c11',
                            '-Wall','-Wextra','-Werror','-O3',c,SRC/'dot.c',SRC/'offset.c',
                            SRC/'lookup.c','-o',exe],check=True)
            tasks = []
            for seed in SEEDS:
                cells = list(product(SIZES,range(4)))
                random.Random(rows+(seed-931)//2).shuffle(cells)
                if seed%2==0:
                    cells.reverse()
                tasks += [(seed,n//rows,p) for n,p in cells]
            with (out/f'{rows}.partial').open('x') as f:
                subprocess.run([exe],input=''.join('%d %d %d\n'%x for x in tasks),
                               text=True,stdout=f,check=True)
            (out/f'{rows}.partial').rename(out/f'{rows}.csv')


if __name__ == '__main__' and len(sys.argv)==2:
    collect(Path(sys.argv[1]))
