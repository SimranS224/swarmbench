"""Generate pairs with the same actions and opposite winner claims."""
import random, json, hashlib
from pathlib import Path
rng=random.Random(17122026)
out=Path(__file__).parent
rows=[]
# Collect equal counts of A and B wins, with no duplicate trails.
for game in ('take','race'):
    seen=set()
    for parity in (0,1):
        count=0
        while count<25:
            target=rng.randint(9,22)
            seq=[]
            left=target
            while left>0:
                v=rng.randint(1,min(3,left) if game=='take' else 3)
                seq.append(v)
                left-=v
            if (len(seq)-1)%2!=parity or tuple(seq) in seen:continue
            seen.add(tuple(seq))
            count+=1
            for winner in 'AB':
                row=dict(game=game,target=target,moves=seq,winner=winner)
                row['id']=hashlib.sha256(json.dumps(row,sort_keys=True).encode()).hexdigest()[:16]
                rows.append(row)
rng.shuffle(rows)
(out/'games.json').write_text(json.dumps(rows,indent=2)+'\n')
