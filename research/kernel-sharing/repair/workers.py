"""Decisions are numbers, never executable agent output."""
from pathlib import Path
from statistics import mean, median
import json
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from run import ask, load, MODEL
from transfer import ROWS, TRIALS, BURSTS, SIZES

ROLES = ('crossing','scaling','judge')
SYSTEM = 'You choose a kernel threshold. Output one integer between 70 and 155 in thousands of weights. Nothing else.'


def evidence():
    lines = ['CPU kernel timings, alternating matrices every two calls.',
             'Weight counts in thousands: 82 92 102 113 123 133 143.',
             'Positive means packed faster. Negative means expanded faster.']
    for r in ROWS:
        _, times = load(r, 'transfer', TRIALS, BURSTS, SIZES, 51200, 10240)
        row = []
        for i in range(3, 10):
            row.append(mean(100*(times[s, 2, i][0]/times[s, 2, i][1]-1) for s in TRIALS))
        lines.append(f'{r} rows, percent: ' + ' '.join(f'{x:+.1f}' for x in row))
    return '\n'.join(lines)


def number(rec):
    x = rec['answer'].strip()
    if re.fullmatch('[0-9]{2,3}', x) and 70 <= int(x) <= 155:
        return int(x)


def message(arm, role, rows, prior):
    instruction = {'crossing':'Estimate the zero crossing between measured points.',
                   'scaling':'Estimate how the crossing shifts as row count grows.',
                   'judge':'Minimize excess time by choosing a robust crossing.'}[role]
    text = evidence() + '\n' + instruction
    if prior:
        text += '\n' + ('Earlier estimates' if arm == 'solo' else 'Peer estimates') + ' in thousands: '
        text += ', '.join(str(number(p)) for p in prior)
    return text + f'\nFor {rows} rows choose the threshold above which to use packed. Output one integer in thousands only.'


def history(arm, role):
    if arm == 'solo':
        return ROLES[:ROLES.index(role)]
    if arm == 'shared' and role == 'judge':
        return ROLES[:2]
    return ()


def work(arm,role,folder,path,collect):
    if arm not in ('solo','shared','independent') or role not in ROLES:
        raise ValueError('unknown role')
    old = [json.loads((folder / (r+'.json')).read_text()) for r in history(arm,role)]
    output = {} if collect else json.loads(path.read_text())
    for rows in ('56','112'):
        text = message(arm,role,rows,[x[rows] for x in old])
        if collect:
            output[rows] = dict(prompt=text, system=SYSTEM, **ask(text,SYSTEM))
        rec = output[rows]
        if rec['prompt'] != text or rec['system'] != SYSTEM or rec['model'] != MODEL:
            raise ValueError('invalid input provenance')
    if collect:
        with path.open('x') as f:
            json.dump(output,f,indent=2)
    return output


def thresholds(folder):
    result = {}
    for arm in ('solo','independent','shared'):
        records = [work(arm,r,folder/arm,folder/arm/(r+'.json'),False) for r in ROLES]
        for rows in ('56','112'):
            proposals = [number(x[rows]) for x in records]
            valid = [v for v in proposals if v is not None]
            choice = proposals[-1] if arm != 'independent' else None
            result[arm,int(rows)] = 1000*(choice or median(valid)) if valid else 135168
    return result


if __name__ == '__main__':
    mode,arm,role,folder,path = sys.argv[1:]
    out = work(arm,role,Path(folder),Path(path),mode=='run')
    print(*(number(x) for x in out.values()))
