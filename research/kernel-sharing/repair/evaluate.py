"""Offline scoring. Pattern 0 is AABB. The alternative traces never enter calibration."""
import csv
from itertools import product
from statistics import mean, median
from math import isfinite
from measure import GRID, ROWS, SEEDS, ROOT, PATTERNS
from workers import thresholds
from score import excess


def read(folder):
    records = {}
    positions = set()
    for rows in ROWS:
        with (folder/f'{rows}.csv').open() as f:
            reader = csv.reader(f)
            if next(reader) != 'seed,width,pattern,copies,round,position,kernel,us'.split(','):
                raise ValueError('bad header')
            for *values, kernel, val in reader:
                s,k,p,c,r,pos = map(int,values)
                j,remainder = divmod(k*rows,7168)
                key = rows,s,j,p,r
                us = float(val)
                if (remainder or j not in GRID or s not in SEEDS or p not in range(3) or c!=2
                    or r not in range(10) or pos not in (0,1) or kernel not in ('dot','tiled')
                    or not isfinite(us) or us<=0 or (key,pos) in positions or (key,kernel) in records):
                    raise ValueError(key)
                positions.add((key,pos))
                records[key,kernel] = us
    def times(rounds):
        return {key:tuple(median(records[key+(r,),kernel] for r in rounds)
                          for kernel in ('tiled','dot'))
                for key in product(ROWS, SEEDS, GRID, range(3))}
    return times(range(3)),times(range(3,10)),records


def calibrate(probe):
    lo,hi = 12,19
    while lo < hi:
        mid = (lo+hi)//2
        e,p = probe(mid)
        if p < e:
            hi = mid
        else:
            lo = mid+1
    return lo


def evaluate(folder=ROOT/'timings'):
    probes,scores,raw = read(folder)
    choices = thresholds(ROOT/'runs')
    results, costs = {}, {}
    for rows,s in product(ROWS, SEEDS):
        spent = []
        def probe(j):
            if j in spent or len(spent)>=3:
                raise ValueError('invalid probe budget')
            spent.append(j)
            return probes[rows,s,j,0]
        first = calibrate(probe)
        costs[rows,s] = sum(raw[(rows,s,j,0,r),k] for j in spent for r in range(3)
                            for k in ('tiled','dot'))*2048/1000
        cutoffs = {'old':135168, 'fixed':102400, 'fitted':97280,
                   'shape':87040+256*min(rows,80), 'calibrate':7168*(first-1)}
        cutoffs.update({arm:v for (arm,r),v in choices.items() if r==rows})
        for j in GRID:
            pair = scores[rows,s,j,0]
            results[rows,s,j,j in spent] = {k:excess(pair,7168*j>t) for k,t in cutoffs.items()}
    return results,costs,scores


def reversals(scores):
    for rows,j,p in product(ROWS, GRID, (1,2)):
        def margins(trace):
            return [100*(e/d-1) for e,d in (scores[rows,s,j,trace] for s in SEEDS)]
        a,b = margins(0),margins(p)
        if min(a)>0>max(b) or min(b)>0>max(a):
            yield rows,j,p,a,b


if __name__ == '__main__':
    results,costs,scores = evaluate()
    print('policy       no-probe   56    112    worst    all   misses')
    for name in next(iter(results.values())):
        held = [v[name] for (*_,seen),v in results.items() if not seen]
        byrow = [mean(v[name] for (r,_,_,seen),v in results.items() if not seen and r==rows)
                 for rows in ROWS]
        print(f'{name:12}',*(f'{n:6.3f}' for n in [mean(held),*byrow,max(held),
                                                   mean(v[name] for v in results.values())]),
              sum(v>0 for v in held),len(held))
    print('Mean timed probe cost (ms)',mean(costs.values()))
    for r,j,p,a,b in reversals(scores):
        print('reversal',r,7168*j//r,p,*(round(x,2) for x in (min(a),max(a),min(b),max(b))))
