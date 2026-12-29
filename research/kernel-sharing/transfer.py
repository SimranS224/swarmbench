"""Compare frozen reuse rules with a hindsight size-only lower bound."""
from collections import Counter
from itertools import product
from statistics import mean
from run import GRID, REUSE, SEEDS, SHAPES, load
from score import excess

ROWS = (40, 80)
TRIALS = range(911, 915)
BURSTS = (1, 2, 4, 8, 16, 32, 64)
SIZES = range(18)


def learned():
    switches = {b: Counter() for b in REUSE}
    for rows in SHAPES:
        _, data = load(rows)
        for seed, b in product(SEEDS, REUSE):
            winners = [p < e for e, p in (data[seed, b, i] for i in GRID)]
            if winners != sorted(winners) or len(set(winners)) != 2:
                raise ValueError('expected one crossover on the pilot')
            switches[b][49152 + 12288*winners.index(True) - 6144] += 1
    modes = [switches[b].most_common(1)[0][0] for b in REUSE]
    if modes != [79872, 129024, 141312]:
        raise ValueError(modes)
    return modes[0], (modes[1]+modes[2])//2


def evaluate(bursts=BURSTS):
    switch, repeat = learned()
    scores = {}
    for rows in ROWS:
        _, times = load(rows, 'transfer', TRIALS, BURSTS, SIZES, 51200, 10240)
        for seed, i in product(TRIALS, SIZES):
            n = 51200 + 10240*i
            pairs = {b: times[seed, b, i] for b in bursts}
            best = min((False, True), key=lambda packed:
                       sum(excess(pair, packed) for pair in pairs.values()))
            for b, pair in pairs.items():
                choices = {'size only': best, 'one bit': n > (switch if b == 1 else repeat),
                           'footprint': n*(2 if b == 1 else 1) > 155648}
                scores[rows, seed, n, b] = {k: excess(pair, p) for k, p in choices.items()}
    return scores


def summary(data, name):
    losses = [v[name] for v in data.values()]
    return mean(losses), max(losses), sum(x > 0 for x in losses)


if __name__ == '__main__':
    data = evaluate()
    reduced = evaluate(tuple(b for b in BURSTS if b != 2))
    residual = sum(v["one bit"] for v in data.values())
    at_two = sum(v["one bit"] for (*_, b), v in data.items() if b == 2)
    print('Share of one-bit loss at reuse 2:', f'{100*at_two/residual:.2f}%' if residual else 'undefined')
    _, example = load(40, 'transfer', TRIALS, BURSTS, SIZES, 51200, 10240)
    for b in (1, 32):
        print('40 x 2560 expanded vs packed %, reuse', b,
              [round(100*(e/p-1), 2) for e, p in (example[s, b, 5] for s in TRIALS)])
    for name in ('size only', 'one bit', 'footprint'):
        print(name, 'mean, worst, misses', summary(data, name))
        for rows in ROWS:
            print(rows, [round(mean(v[name] for (r, s, _, _), v in data.items()
                                   if (r, s) == (rows, seed)), 3) for seed in TRIALS])
        print('by reuse', [round(mean(v[name] for (*_, b), v in data.items() if b == length), 3)
                           for length in BURSTS])
        print('excluding 2', round(summary(reduced, name)[0], 3))
