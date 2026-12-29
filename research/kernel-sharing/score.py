"""Replay recorded decisions without calling a model."""
from collections import defaultdict
from statistics import mean
from run import ARMS, GRID, REUSE, SEEDS, SHAPES, decisions, load, observations, parse


def excess(pair, packed):
    return 100 * (pair[int(packed)] / min(pair) - 1)


def nearest(samples, index):
    p = min(samples, key=lambda i: (abs(i-index), i))
    e, d = samples[p]
    return d < e


def fit(samples):
    costs = [sum(excess(pair, i >= t) for i, pair in samples.items()) for t in range(17)]
    best = [t for t, c in enumerate(costs) if c == min(costs)]
    return (best[0] + best[-1]) // 2


def evaluate():
    logs = {'original': decisions(), 'numeric': decisions(numeric=True)}
    losses = defaultdict(dict)
    for rows in SHAPES:
        probes, scoring = load(rows)
        for seed in SEEDS:
            data = observations(probes, seed)
            pooled = {i: pair for samples in data.values() for i, pair in samples.items()}
            for b, samples in data.items():
                boundary = fit(samples)
                for i in GRID:
                    if i in samples:
                        continue
                    local = nearest(samples, i)
                    choices = {'expanded': False, 'packed': True, 'local': local,
                               'pooled': nearest(pooled, i), 'fitted': i >= boundary,
                               'footprint': (49152+i*12288)*(2 if b == 1 else 1) > 155648}
                    for version, log in logs.items():
                        for arm in ARMS:
                            t = parse(log[rows, seed, arm, b]['answer'])
                            choices[version+' '+arm] = local if t is None else i >= t
                    for name, choice in choices.items():
                        losses[name][rows, seed, b, i] = excess(scoring[seed, b, i], choice)
    return losses, logs


def report():
    losses, logs = evaluate()
    print('policy              mean%    48     96   worst% misses   trial means (48 then 96 rows)')
    for name, data in losses.items():
        vals = list(data.values())
        trials = [mean(v for (r, s, _, _), v in data.items() if r == rows and s == seed)
                  for rows in SHAPES for seed in SEEDS]
        print(f'{name:18} {mean(vals):6.2f} {mean(trials[:4]):6.2f} {mean(trials[4:]):6.2f} '
              f'{max(vals):7.2f} {sum(x>0 for x in vals):4}/{len(vals)}',
              ' '.join(f'{x:.2f}' for x in trials))
    for version, log in logs.items():
        for arm in ARMS:
            records = [r for (_, _, a, _), r in log.items() if a == arm]
            print(version, arm, 'fallbacks', sum(parse(r['answer']) is None for r in records),
                  'tokens', sum(r['usage']['total_tokens'] for r in records))


if __name__ == '__main__':
    report()
