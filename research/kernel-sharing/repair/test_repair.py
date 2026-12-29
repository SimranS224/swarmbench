import unittest
from statistics import mean, median
import evaluate
import locality
import queue_score
from measure import ROOT
from workers import thresholds


class Study(unittest.TestCase):
    def test_roles(self):
        values = thresholds(ROOT/'runs')
        self.assertEqual(len(values), 6)
        for arm in ['shared','independent']:
            self.assertEqual([values[arm,r] for r in (56,112)], [113000,113000])
            log = (ROOT/'runs'/arm/'reviews.txt').read_text().splitlines()
            self.assertEqual(len(log),4)
            self.assertTrue(log[-1].startswith('Four replicas agreed on sha256:'))
            self.assertTrue(all(x.endswith(' accept') for x in log[:-1]))

    def test_heldout(self):
        data,_,times = evaluate.evaluate()
        held = [v for (*_,seen),v in data.items() if not seen]
        self.assertEqual(len(held),64)
        self.assertTrue(all(v['fixed']==v['shared']==v['independent'] for v in held))
        self.assertAlmostEqual(mean(v['solo'] for v in held),0.303,places=3)
        self.assertFalse(list(evaluate.reversals(times)))

    def test_pattern(self):
        for order in locality.PAIRINGS:
            for block in locality.BLOCKS:
                p = locality.pattern(block,order)
                self.assertEqual([p.count(x) for x in order],[16]*4)
                self.assertTrue(all(x!=y for x,y in zip(p,p[1:]+p[:1])))
        data = locality.read()
        for rows in locality.SHAPES:
            for s in locality.SEEDS:
                e,d = data[rows,s,57344,0]
                self.assertGreater(e/d,1.02)
                e,d = data[rows,s,57344,3]
                self.assertGreater(d/e,1.02)
        common,aware = locality.compare(data)
        self.assertAlmostEqual(common,2.760,places=3)
        self.assertAlmostEqual(aware,0.493,places=3)

    def test_queues(self):
        data=queue_score.read(ROOT/'requests.csv')
        for rows,pair,group in [(32,11.9,17.5),(64,15.4,19.0)]:
            trials = queue_score.results(data,rows)
            for a,b,c,d,e,f,*_ in zip(*trials):
                self.assertTrue(e<c<b<a and c<d and e<f)
            self.assertAlmostEqual(median(trials[7]),pair,places=1)
            self.assertAlmostEqual(median(trials[8]),group,places=1)
