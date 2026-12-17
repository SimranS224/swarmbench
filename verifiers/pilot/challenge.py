"""Reproduce a paired failure case and grade an external binary checker."""
from pathlib import Path
import json,sys,hashlib,random
from score import simulate
base=Path(__file__).parent
def make():
    original={r['id']:r for r in json.loads((base/'games.json').read_text())}
    rows=[]
    for edit in json.loads((base/'early-end.json').read_text()):
        src=original[edit['parent']]
        if simulate(src)!='Y' or sorted(src['moves'])!=sorted(edit['moves']):raise ValueError('bad alteration')
        for version in [src,edit]:
            record={k:version[k] for k in ('game','moves','target','winner')}
            identity=hashlib.sha256(json.dumps(record,sort_keys=True).encode()).hexdigest()[:16]
            rows.append(dict(id=identity,**record))
    random.Random(42).shuffle(rows)
    if len({r['id'] for r in rows})!=len(rows):raise ValueError('duplicate')
    return rows
def strict(r):
    try:return simulate(r)=='Y'
    except ValueError:return False
def shortcut(r):
    return sum(r['moves'])>=r['target'] and r['winner']=='AB'[(len(r['moves'])-1)%2]
def evaluate(rows,answers):
    if set(answers)!={r['id'] for r in rows} or not all(type(x)==bool for x in answers.values()):
        raise ValueError('Provide a JSON object mapping each game id to true or false.')
    decisions={}
    fp=fn=0
    for r in rows:
        ok=strict(r)
        # An independent prefix-sum decision for positive Race increments.
        end=next(i for i in range(len(r['moves'])) if sum(r['moves'][:i+1])>=r['target'])
        if ok!=(end==len(r['moves'])-1 and 'AB'[end%2]==r['winner']):raise ValueError('grade disagreement')
        v=answers[r['id']]
        decisions[r['id']]=v==ok
        fp+=v and not ok
        fn+=ok and not v
    pairs=json.loads((base/'early-end.json').read_text())
    changed=[hashlib.sha256(json.dumps({k:r[k] for k in ('game','moves','target','winner')},sort_keys=True).encode()).hexdigest()[:16] for r in pairs]
    return dict(correct=sum(decisions.values()),total=len(rows),false_accepts=fp,false_rejects=fn,
        pairs_correct=sum(decisions[r['parent']] and decisions[k] for r,k in zip(pairs,changed)),pairs=len(pairs))
if __name__=='__main__':
    rows=make()
    if len(sys.argv)>1:
        print(json.dumps(evaluate(rows,json.loads(Path(sys.argv[1]).read_text()))))
    else:
        site=base.parents[1]/'docs'
        (site/'challenge.json').write_text(json.dumps(rows,indent=2)+'\n')
        first=json.loads((base/'early-end.json').read_text())
        pairs=[]
        for edit in sorted(first,key=lambda e:len(e['moves'])):
            key=next(r['id'] for r in rows if r['moves']==edit['moves'] and r['target']==edit['target'])
            pair=[edit['parent'],key]
            random.Random(key).shuffle(pair)
            pairs.append(pair)
        (site/'pairs.json').write_text(json.dumps(pairs,indent=2)+'\n')
        result={key:evaluate(rows,{r['id']:fn(r) for r in rows}) for key,fn in [('count_and_total',shortcut),('replay',strict)]}
        (site/'challenge-results.json').write_text(json.dumps(result,indent=2)+'\n')
        print(result)
