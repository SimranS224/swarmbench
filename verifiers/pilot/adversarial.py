"""An exploratory stress case for the turn-count shortcut. Keep separate from the frozen Qwen study."""
import json
from pathlib import Path
from score import simulate
base=Path(__file__).parent
records=[]
for row in json.loads((base/'games.json').read_text()):
    if simulate(row)!='Y':continue
    moves=row['moves']
    # Relocate the final move to the beginning. For Race the overshoot can
    # then trigger early termination, even though parity and totals survive.
    for i in range(1,len(moves)):
        shifted=moves[i:]+moves[:i]
        if shifted==moves:continue
        altered=dict(row,moves=shifted)
        try:simulate(altered)
        except ValueError as e:
            if str(e)!='move after termination':raise
            records.append(dict(parent=row['id'],game=row['game'],target=row['target'],moves=shifted,winner=row['winner'],first_terminal_turn=next(j for j in range(1,len(shifted)+1) if sum(shifted[:j])>=row['target'])))
            break
print(json.dumps(records,indent=2))
