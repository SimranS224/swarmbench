"""Collect local Qwen decisions, or validate saved decisions entirely offline."""
import csv
import json
import math
import re
import sys
import time
from itertools import product
from pathlib import Path
from statistics import median
from urllib.request import Request, urlopen

MODEL = 'basecompute/Qwen3-4B-Instruct-2507'
ROOT = Path(__file__).resolve().parent
SHAPES = (48, 96)
SEEDS = range(901, 905)
REUSE = (1, 4, 32)
GRID = range(16)
ARMS = ('isolated', 'board', 'serial')


def load(rows, folder='raw', seeds=SEEDS, reuse_counts=REUSE, indices=GRID,
         offset=49152, step=12288):
    cells = {}
    positions = set()
    with (ROOT / folder / f'{rows}.csv').open() as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != 'seed,width,reuse,copies,round,position,kernel,us'.split(','):
            raise ValueError('bad header')
        for line in reader:
            seed, width, reuse, copies, rnd, pos = map(int, list(line.values())[:6])
            i, remainder = divmod(width * rows - offset, step)
            key = seed, reuse, i, rnd
            k, us = line['kernel'], float(line['us'])
            if (remainder or seed not in seeds or i not in indices or reuse not in reuse_counts
                    or copies != 2 or rnd not in range(10) or pos not in (0, 1)
                    or k not in ('tiled', 'dot') or not math.isfinite(us) or us <= 0
                    or (key, pos) in positions or (key, k) in cells):
                raise ValueError(line)
            positions.add((key, pos))
            cells[key, k] = us

    def times(rounds):
        return {(seed, b, i): tuple(median(cells[(seed, b, i, r), k] for r in rounds)
                                   for k in ('tiled', 'dot'))
                for seed, b, i in product(seeds, reuse_counts, indices)}
    return times(range(3)), times(range(3, 10))


def observations(probes, seed):
    return {b: {i: probes[seed, b, i] for i in range((seed + j) % 4, 16, 4)}
            for j, b in enumerate(REUSE)}


def prompt(known, target, arm, history):
    text = ['Select the faster CPU kernel for increasing matrix sizes indexed 0 to 15.',
            'Use expanded below index T and packed at T and above. T=16 means never packed.',
            'Each row gives reuse count then index:winner for four timings. E=expanded P=packed.',
            'Other reuse counts can have different thresholds. Estimate the switch between samples.']
    for b, samples in known.items():
        if arm != 'isolated' or target == b:
            text.append(f'Reuse {b} ' + ' '.join(f"{i}:{'P' if p < e else 'E'}" for i, (e, p) in samples.items()))
    if arm == 'serial' and history:
        text.append('Your earlier choices (reuse:T) ' + ' '.join(history))
    text.append(f'For reuse {target}, return T as one integer 0 to 16 only.')
    return '\n'.join(text)


def parse(answer):
    return int(answer) if re.fullmatch(r'(?:[0-9]|1[0-6])', answer.strip()) else None


SYSTEM = 'You are a kernel dispatch selector. Respond with one integer only. No reasoning or punctuation.'


def ask(text, system):
    body = dict(model=MODEL, temperature=0, max_tokens=8, stream=False,
                messages=([dict(role='system', content=system)] if system else []) +
                [dict(role='user', content=text)])
    req = Request('http://127.0.0.1:8453/v1/chat/completions', json.dumps(body).encode(),
                  {'Content-Type': 'application/json'})
    start = time.monotonic()
    with urlopen(req, timeout=120) as res:
        x = json.load(res)
    choice = x['choices'][0]
    return dict(model=x['model'], answer=choice['message']['content'], usage=x['usage'],
                finish=choice['finish_reason'], seconds=round(time.monotonic()-start, 3))


def decisions(collect=False, numeric=False):
    system = SYSTEM if numeric else None
    path = ROOT / ('numeric.jsonl' if numeric else 'responses.jsonl')
    found = {}
    if path.exists():
        for line in path.read_text().splitlines():
            rec = json.loads(line)
            key = tuple(rec['key'])
            if key in found:
                raise ValueError('duplicate response')
            found[key] = rec
    results = {}
    for rows in SHAPES:
        probes, _ = load(rows)
        for seed, arm in product(SEEDS, ARMS):
            known = observations(probes, seed)
            history = []
            for b in REUSE:
                key = rows, seed, arm, b
                text = prompt(known, b, arm, history)
                if key not in found and collect:
                    rec = dict(key=list(key), prompt=text, **ask(text, system))
                    if system:
                        rec["system"] = system
                    with path.open('a') as f:
                        print(json.dumps(rec), file=f)
                    found[key] = rec
                rec = found[key]
                if rec.get('system') != system or rec['prompt'] != text or rec['model'] != MODEL:
                    raise ValueError(f'wrong prompt or model at {key}')
                t = parse(rec['answer'])
                history.append(f"{b}:{t if t is not None else 'invalid'}")
                results[key] = rec
    if set(found) != set(results):
        raise ValueError('unexpected responses')
    return results


if __name__ == '__main__':
    print(len(decisions('--collect' in sys.argv, '--numeric' in sys.argv)), 'validated responses')
