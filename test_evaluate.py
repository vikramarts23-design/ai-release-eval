import unittest
from evaluate import evaluate

def batch(n=30):
    return [dict(id=str(i), relevant=['a'],baseline=['a'],candidate=['a'],candidate_ms=80)
            for i in range(n)]

class ReleaseTests(unittest.TestCase):
    def test_equal(self):
        self.assertEqual(evaluate(batch())['decision'],'pass')

    def test_small_sample(self):
        self.assertEqual(evaluate(batch(5))['decision'],'review')

    def test_regression(self):
        rows = batch()
        for row in rows:
            row['candidate'] = ['b','a']
        report = evaluate(rows,k=1)
        self.assertEqual(report['decision'],'hold')
        self.assertEqual(report['ci95'],[-1,-1])

    def test_p95(self):
        rows = batch(20)
        rows[-1]['candidate_ms'] = 900
        self.assertEqual(evaluate(rows)['candidate_p95_ms'],80)
        rows[-2]['candidate_ms'] = 600
        self.assertEqual(evaluate(rows)['decision'],'hold')

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            evaluate(batch(1)*2)

    def test_invalid_latency(self):
        with self.assertRaises(ValueError):
            evaluate([dict(batch(1)[0],candidate_ms=float('nan'))])

    def test_reproducible(self):
        rows = batch()
        rows[0]['candidate'] = []
        self.assertEqual(evaluate(rows),evaluate(rows))
