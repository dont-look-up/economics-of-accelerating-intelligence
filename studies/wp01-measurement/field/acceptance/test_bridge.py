import csv
from pathlib import Path
import unittest
from bridge import DATA, blend, bpo, execute, net


class Audit(unittest.TestCase):
    def test_trial(self):
        x=execute()["H02"]
        for field,target,tol in [("raw_reduction_pct",44.2,.05),("detection_ratio",1.29,.005),
                                 ("recall_ratio",1.08,.005),("ppv_ratio",1.19,.005)]:
            self.assertLess(abs(x[field]-target),tol)
        self.assertAlmostEqual(x['control_reads']/x['duration_break_even'],x['AI_reads'])

    def test_matched_time(self):
        for arm,x in bpo(DATA['H01']).items():
            s,es,d,ed=DATA['H01'][arm]
            self.assertAlmostEqual(net(s,d,x['break_even_min'],0),0)
            self.assertAlmostEqual(net(s,d,x['break_even_after_5min'],5),0)
            self.assertAlmostEqual(net(s,d,x['robust_radius_min'],0),
                                   1.96*(es/60+ed*x['robust_radius_min']))
            self.assertLess(x['repair30_review0']['outer95'][0],0)
            self.assertGreater(x['repair30_review0']['net_min'],0)
            self.assertLess(x['repair30_review5']['net_min'],0)

    def test_discard(self):
        x=execute()['H01']['GPT']
        self.assertAlmostEqual(1-x['discard_time_release_pct']/100,
                               x['control_correct_per_hour']/x['correct_per_hour'])

    def test_units_and_zero(self):
        self.assertAlmostEqual(60*net(60,.2,2,.5),60-.2*120-30)
        self.assertEqual(net(30,0,500,.5),0)
        self.assertEqual(blend(1,(1,1),(-1,2)),[1,1])
        self.assertEqual(blend(0,(1,1),(-1,2)),[-1,2])
        with self.assertRaises(ValueError):
            blend(1.1,(1,1),(-1,2))

    def test_ledger(self):
        with Path(__file__).with_name('evidence.csv').open() as f:
            rows=list(csv.DictReader(f))
        self.assertTrue(all(None not in row and all(row.values()) for row in rows))
        self.assertEqual(len(set(row['id'] for row in rows)),13)

    def test_physical(self):
        x=execute()['H04']
        self.assertAlmostEqual(x['layers_with'],25.5)
        self.assertAlmostEqual(x['layers_without'],17.6)
        self.assertAlmostEqual((1+x['full_output_pct']/100)*(1-x['implied_time_release_pct']/100),1)

if __name__ == '__main__':
    unittest.main()
