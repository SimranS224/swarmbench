import unittest
from statistics import mean
from run import ARMS, SHAPES, SEEDS, decisions, load, observations, parse, prompt
from score import evaluate, nearest
import transfer


class Replay(unittest.TestCase):
    def test_probe_budget_and_isolation(self):
        for rows in SHAPES:
            probes, _ = load(rows)
            for seed in SEEDS:
                board = observations(probes, seed)
                self.assertEqual([len(v) for v in board.values()], [4]*3)
                self.assertEqual(len(set().union(*board.values())), 12)
                for arm in ARMS:
                    text = prompt(board, 4, arm, ['1:2'])
                    self.assertEqual('Reuse 1 ' in text, arm != 'isolated')
                    self.assertEqual('1:2' in text, arm == 'serial')
                    self.assertIn('Reuse 4 ', text)

    def test_nonanswers_and_ties(self):
        for value in ['17', '1 or 2', '16.', '-1', '']:
            self.assertIsNone(parse(value))
        self.assertEqual(parse(' 0'), 0)
        self.assertEqual(parse('16'), 16)
        self.assertTrue(nearest({2: (1, 2), 0: (2, 1)}, 1))

    def test_recorded_scores(self):
        scores, logs = evaluate()
        self.assertTrue(all(len(d) == 288 for d in scores.values()))
        for arm in ARMS:
            self.assertEqual(scores['original '+arm], scores['local'])
        self.assertTrue(all(parse(r['answer']) is None for r in logs['original'].values()))
        self.assertTrue(all(parse(r['answer']) is not None for r in logs['numeric'].values()))
        self.assertAlmostEqual(mean(scores['numeric serial'].values()), 8.28, places=2)

    def test_oracle(self):
        self.assertEqual(transfer.learned(), (79872, 135168))
        for bursts in (transfer.BURSTS, (1,4,8,16,32,64)):
            scores = transfer.evaluate(bursts)
            self.assertEqual(len(scores), 144*len(bursts))
            for rows in transfer.ROWS:
                _, times = load(rows, 'transfer', transfer.TRIALS, transfer.BURSTS,
                                transfer.SIZES, 51200, 10240)
                for seed in transfer.TRIALS:
                    for i in transfer.SIZES:
                        pairs = [times[seed, b, i] for b in bursts]
                        cost = min(sum(max(a/b-1, 0) for a, b in pairs),
                                   sum(max(b/a-1, 0) for a, b in pairs))
                        actual = sum(scores[rows, seed, 51200+10240*i, b]['size only'] for b in bursts)
                        self.assertAlmostEqual(actual, 100*cost)


if __name__ == '__main__':
    unittest.main()
