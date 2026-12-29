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


def read(folder=ROOT/'locality', rounds=range(3,10)):
    raw = {}
    for rows in SHAPES:
        with (folder/f'{rows}.csv').open() as f:
            reader = csv.reader(f)
            if next(reader) != 'seed,width,pattern,copies,round,position,kernel,us'.split(','):
                raise ValueError('header mismatch')
            for *values,method,value in reader:
                s,w,p,c,r,pos = map(int, values)
                key = rows,s,rows*w,p,r,method
                us = float(value)
                if (key in raw or s not in SEEDS or rows*w not in SIZES or p not in range(4)
                    or c!=4 or r not in range(10) or pos not in (0,1) or not math.isfinite(us)
                    or us<=0 or method!=('tiled','dot')[((r+s)&1)^pos]):
                    raise ValueError(key)
                raw[key] = us
    if len(raw)!=len(SHAPES)*len(SEEDS)*len(SIZES)*4*20:
        raise ValueError('missing measurement')
    return {key:tuple(median(raw[key+(r,k)] for r in rounds) for k in ('tiled','dot'))
            for key in product(SHAPES,SEEDS,SIZES,range(4))}


def compare(data):
    common,aware = [],[]
    for rows,s,n in product(SHAPES,SEEDS,SIZES):
        a,b = data[rows,s,n,0],data[rows,s,n,3]
        def loss(t,i):
            return 100*(t[i]/min(t)-1)
        common.append(min(loss(a,i)+loss(b,i) for i in (0,1))/2)
        aware.append((loss(a,int(n>38912))+loss(b,int(n>77824)))/2)
    return mean(common),mean(aware)


def report(data):
    for rows,n in product(SHAPES,SIZES):
        by_pattern = [[data[rows,s,n,p] for s in SEEDS] for p in range(4)]
        a = [100*(e/d-1) for e,d in by_pattern[0]]
        b = [100*(d/e-1) for e,d in by_pattern[3]]
        print(rows,n,'flips',sum(x>0 and y>0 for x,y in zip(a,b)),
              'median penalty',round(median(a),2),round(median(b),2),
              'min',round(min(a),2),round(min(b),2),
              'packed wins',*[sum(d<e for e,d in pairs) for pairs in by_pattern])
    print('best common and frozen aware mean %',compare(data))


if __name__ == '__main__' and len(sys.argv)==1:
    report(read())
