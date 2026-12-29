"""Verify the full queue log and report paired time savings."""
from itertools import product
from pathlib import Path
import csv
import math
from statistics import median


def read(file):
    raw = {}
    with file.open() as f:
        rows = csv.reader(f)
        if next(rows)!=['rows','seed','policy','round','position','kernel','us']:
            raise ValueError('wrong columns')
        for *cols,kernel,value in rows:
            r,s,p,t,pos = map(int,cols)
            key = r,s,p,t,kernel
            if (key in raw or r not in (32,64) or s not in range(941,947) or p not in range(3)
                    or t not in range(10) or pos not in (0,1) or not math.isfinite(float(value))
                    or float(value)<=0 or kernel!=('tiled','dot')[((s+t)&1)^pos]):
                raise ValueError(key)
            raw[key] = float(value)
    if len(raw)!=720:
        raise ValueError('expected 720 measurements')
    return {(r,s,p):tuple(median(raw[r,s,p,t,k] for t in range(3,10)) for k in ('tiled','dot'))
            for r,s,p in product((32,64),range(941,947),range(3))}


def results(data,r):
    values = []
    for seed in range(941,947):
        a,b,c = (data[r,seed,p] for p in range(3))
        values.append((*a,*b,*c,100*(1-b[0]/a[1]),100*(1-b[0]/min(a)),
                       100*(1-min(c)/min(a))))
    return list(zip(*values))


if __name__=='__main__':
    data=read(Path(__file__).with_name('requests.csv'))
    for r in (32,64):
        print(r,'rows: expanded, packed (arrival, paired, grouped), paired vs packed, paired vs best arrival, best grouped vs best arrival')
        rows=results(data,r)
        for row in zip(*rows):
            print(*[round(x,4) for x in row])
        print('medians',*[round(median(v),4) for v in rows])
