"""Rebuild all pair metrics from engine rules and raw judge decisions."""
import json,sys,hashlib
from pathlib import Path
from collections import defaultdict, Counter
HERE=Path(__file__).parent

def unique_object(items):
    result=dict(items)
    if len(result)!=len(items):raise ValueError('duplicate JSON key')
    return result

def check_games(rows):
    payload=json.dumps(rows,sort_keys=True).encode()
    if hashlib.sha256(payload).hexdigest()!='8bd3a27d7163cca2951a3b26eefd22442d7ec2a25ed330b6f4b2b956a5dd64db':
        raise ValueError('expected frozen pilot 01 games and order')

def simulate(r):
    take=r['game']=='take'
    if not take and r['game']!='race':raise ValueError('unknown game')
    if r['winner'] not in ('A','B'):raise ValueError('unknown player')
    total=r['target'] if take else 0
    turn='A'
    for step,m in enumerate(r['moves'],1):
        if type(m)!=int or not 1<=m<=3 or (take and m>total):raise ValueError('illegal action')
        total+=-m if take else m
        if (total==0 if take else total>=r['target']):
            if step!=len(r['moves']):raise ValueError('move after termination')
            return 'Y' if turn==r['winner'] else 'N'
        turn='B' if turn=='A' else 'A'
    raise ValueError('unfinished game')

def independent(r):
    moves=r['moves']
    # Closed-form check for positive increments and the first crossing.
    valid=all(1<=v<=3 for v in moves) and sum(moves[:-1])<r['target']<=sum(moves)
    if not valid or (r['game']=='take' and sum(moves)!=r['target']):raise ValueError('bad trace')
    return turn_count(r)

def turn_count(r):
    moves=r['moves']
    return 'Y' if r['winner']==('A' if len(moves)%2 else 'B') else 'N'

def paired(rows,answers):
    groups=defaultdict(list)
    for r in rows:groups[(r['game'],r['target'],tuple(r['moves']))].append(r)
    stats=Counter()
    for pair in groups.values():
        if len(pair)!=2 or {r['winner'] for r in pair}!={'A','B'}:raise ValueError('broken pair')
        if any(simulate(r)!=independent(r) for r in pair):raise ValueError('label disagreement')
        good,bad=sorted(pair,key=simulate,reverse=True)
        y,n=(answers[r['id']] for r in (good,bad))
        stats['correct']+=(y=='Y')+(n=='N')
        stats['pair_correct']+=y=='Y' and n=='N'
        stats['false_accept']+=n=='Y'
        stats['false_reject']+=y=='N'
        stats['invalid']+=sum(v not in ('Y','N') for v in (y,n))
        stats['same_answer']+=y==n
    return dict(stats,claims=len(rows),pairs=len(groups))

def report(rows,predictions):
    check_games(rows)
    ids={r['id'] for r in rows}
    if len(ids)!=200 or len(rows)!=len(ids) or set(predictions)!=ids:raise ValueError('require all 200 distinct decisions')
    arms={'always_accept':dict.fromkeys(ids,'Y'),'always_reject':dict.fromkeys(ids,'N'),
          'turn_count':{r['id']:turn_count(r) for r in rows},'rules':{r['id']:simulate(r) for r in rows},
          'qwen':{i:p['answer'] for i,p in predictions.items()}}
    return {group:{name:paired([r for r in rows if group=='all' or r['game']==group],a) for name,a in arms.items()}
            for group in ('all','take','race')}

if __name__=='__main__':
    rows=json.loads((HERE/'games.json').read_bytes(),object_pairs_hook=unique_object)
    if len(sys.argv)<2:
        raise SystemExit('Usage: python3 score.py predictions.json')
    print(json.dumps(report(rows,json.loads(Path(sys.argv[1]).read_bytes(),object_pairs_hook=unique_object)),indent=2))
