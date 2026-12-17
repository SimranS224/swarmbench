"""Recompute each cell from the released selection and grade tables."""
import itertools,json
from pathlib import Path

def replay(data):
    output = {}
    for strategy, records in data['decisions'].items():
        cases = {}
        if len(records)!=16:
            raise ValueError('Incomplete round')
        for key,files in data['grades'].items():
            rows=[r for r in records if str(r['id'])==key]
            orders=sorted(tuple(r['order']) for r in rows)
            if orders!=list(itertools.permutations(range(len(files)))):
                raise ValueError('Missing or duplicate order')
            picks=[r['file'] for r in rows]
            if any(f not in files for f in picks):
                raise ValueError('Invalid file')
            cases[key]=dict(hits=sum(files[f] for f in picks),n=len(picks),
                            stable=len(set(picks))==1,solvable=any(files.values()))
        eligible=[c for c in cases.values() if c['solvable']]
        output[strategy]=dict(cases=cases, robust=sum(c['hits']==c['n'] for c in eligible),
            mean=sum(c['hits']/c['n'] for c in eligible)/len(eligible),
            stable=sum(c['stable'] for c in cases.values()))
    return output

if __name__=='__main__':
    data=json.loads((Path(__file__).parent/'docs/evidence.json').read_text())
    print(json.dumps(replay(data),indent=2))
