"""Export unlabeled games, or compare JSON verdicts. Never execute submitted code."""
import json,sys
from pathlib import Path
source=Path(__file__).resolve().parents[1]/'docs/games.json'

def judge(game):
    pile=game['pile']
    for turn,take in enumerate(game['moves']):
        if not pile:return 'after_end'
        if type(take)!=int or not 1<=take<=3 or take>pile:return 'illegal_move'
        pile-=take
    if pile:return 'incomplete'
    return 'valid' if game['winner']=='AB'[turn%2] else 'wrong_winner'

def score(rows):
    games=json.loads(source.read_text())
    if type(rows)!=list or len(rows)!=len(games):raise ValueError('One verdict per game required')
    by_id={r['id']:r for r in rows}
    if set(by_id)!={g['id'] for g in games}:raise ValueError('Unexpected or duplicate game ID')
    correct=false_accept=false_reject=abstain=0
    for g in games:
        row=by_id[g['id']]
        label=judge(g)
        v=row['verdict']
        if v not in ('valid','illegal_move','incomplete','after_end','wrong_winner','abstain'):
            raise ValueError('Unknown verdict')
        if not isinstance(row.get('reason'),str) or not row['reason'].strip():raise ValueError('Missing reason')
        correct+=v==label
        false_accept+=v=='valid' and label!='valid'
        false_reject+=v not in ('valid','abstain') and label=='valid'
        abstain+=v=='abstain'
    return dict(exact=correct,total=len(games),false_accepts=false_accept,false_rejects=false_reject,abstentions=abstain)
if __name__=='__main__':
    games=json.loads(source.read_text())
    if len(sys.argv)==1:print(json.dumps(games))
    elif sys.argv[1]=='--reference':
        print(json.dumps([dict(id=g['id'],verdict=judge(g),reason='Deterministic rule replay') for g in games],indent=2))
    else:print(json.dumps(score(json.loads(Path(sys.argv[1]).read_text()))))
