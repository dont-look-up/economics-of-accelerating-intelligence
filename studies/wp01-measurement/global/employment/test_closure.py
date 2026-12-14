"""Independent checks on the source definitions, rounding and joint displays."""
import importlib.util
import itertools
import unittest
from fractions import Fraction as F
from pathlib import Path

spec = importlib.util.spec_from_file_location('wp01_employment_checks', Path(__file__).with_name('weights.py'))
w = importlib.util.module_from_spec(spec)
spec.loader.exec_module(w)


class TestClosure(unittest.TestCase):
    def test_samples_and_displayed_margins(self):
        data, geo, groups, known, frame = w.inputs()
        matched = sorted((k for k, r in frame.items() if r['label'] and r['gdp'] and r['population']),
                         key=lambda k: (F(frame[k]['gdp']) / F(frame[k]['population']), k))
        self.assertEqual(groups['matched'], set(matched))
        self.assertEqual(groups['low'], set(matched[:35]))
        self.assertEqual(groups['high'], set(matched[-35:]))
        self.assertEqual([frame[k]['repeated'] for k in ['AFG','SDN','CAF']], ['C1','C2','C3'])
        self.assertEqual(sum(bool(frame[k]['repeated']) for k in groups['low']), 26)
        self.assertEqual(sum(data[k] for k in geo)-data['X01'], -1)
        self.assertEqual(data['X01'], 3570841082)
        self.assertEqual(sum(known.values()), 3501004580)
        coverage = w.read(w.G/'results/coverage.csv')
        for name, keys in groups.items():
            sample = {'matched': 'frame', 'labels': 'all_labels'}.get(name, name)
            row, = [r for r in coverage if r['sample'] == sample and r['mass'] == 'employment']
            mass = sum(known.get(i, 0) for i in keys)
            self.assertEqual(int(row['observed']), len(keys & known.keys()))
            self.assertEqual(F(row['amount']), mass)
            self.assertAlmostEqual(float(row['share_pct']), 100*mass/data['X01'], places=9)

    def test_joint_rounding_feasible(self):
        """One set of latent levels satisfies all margins for every crossed vertex."""
        data, geo, _, known, f = w.inputs()
        _, cases, *_ = w.restrictions()
        known = {i: F(n) for i, n in known.items()}
        complete = [j for j, codes in geo.items() if set(codes) <= known.keys()]
        self.assertEqual(len(complete), 11)
        # Reconcile complete rows exactly. The displayed differences sum to +4.
        for j in complete:
            residual = data[j] - sum(known[i] for i in geo[j])
            for i in geo[j]:
                known[i] += F(residual, len(geo[j]))
        self.assertEqual(sum(known.values()), 3501004584)
        # The 20 published regional rows sum to X01 - 1. Raise four by 1/4 each.
        for i in ['BHS', 'HKG', 'BRN', 'FJI']:
            known[i] += F(1, 4)
        self.assertTrue(all(abs(n-data[k]) < F(1,2) for k, n in known.items()))
        blocks = {('X10',): ('', 'X11', 'X12', ''),
                  ('X17','X18','X19','X20'): ('X14', 'X15', 'X16', ''),
                  ('X36',): ('X94', 'X37', 'X38', 'X39')}
        order = ['Low income', 'Lower middle income', 'Upper middle income', 'High income']
        for case in ('geography', 'crossed'):
            for v in w.vertices(cases[case]):
                m = known | v
                self.assertEqual(sum(m.values()), data['X01'])
                for j, codes in geo.items():
                    self.assertLess(abs(sum(m.get(i, 0) for i in codes)-data[j]), F(1, 2))
                if case == 'crossed':
                    for regions, ids in blocks.items():
                        for level, key in zip(order, ids):
                            if key:
                                codes = [i for j in regions for i in geo[j] if
                                         ('Lower middle income' if i == 'ESH' else
                                          f[i]['wdi_income_group']) == level]
                                self.assertEqual(sum(m.get(i, 0) for i in codes), data[key])

    def test_spreads_and_precision(self):
        frame = w.inputs()[-1]
        for panel in (frame, w.report_version(frame)):
            changes = [F(row['q2_26'])-F(row['q1_26']) for row in panel.values() if row['label']]
            self.assertEqual((min(changes), max(changes)), (F(-1,10), F(35,10)))
            self.assertTrue(all(F('0.05') < F(row[t]) < F('99.95') for row in panel.values()
                                if row['label'] for t in ['q1_26','q2_26']))
        self.assertLess(2 * 3.6 * 200 / 500000000, .000003)

    def test_display_errors_and_source_variants(self):
        # Directly enumerate all sixteen sign combinations of the four tail means.
        _, cases, groups, known, _, frame = w.restrictions()
        sensitivity = w.read(w.HERE/'sensitivity.csv')
        self.assertEqual(len(sensitivity), 72)
        for version in ('csv', 'pdf'):
            f = frame if version == 'csv' else w.report_version(frame)
            for case, blocks in {'equal': [], **cases}.items():
                for radius in ('0.00','0.05'):
                    by_metric = {'gap_change_pp': [], 'ratio_change_pct': []}
                    for v in w.vertices(blocks):
                        m = dict.fromkeys(groups['labels'], 1) if case == 'equal' else known | v
                        def mean(sample, col):
                            keys = sorted(groups[sample])
                            return sum(m.get(k,0)*float(f[k][col]) for k in keys)/sum(m.get(k,0) for k in keys)
                        x = [mean(s,t) for t in ['q1_26','q2_26'] for s in ['low','high']]
                        for signs in itertools.product((-1,1), repeat=4):
                            a,b,c,d = [y+z*float(radius) for y,z in zip(x,signs)]
                            by_metric['gap_change_pp'].append((d-c)-(b-a))
                            by_metric['ratio_change_pct'].append(100*((d/c)/(b/a)-1))
                    for metric, val in by_metric.items():
                        row, = [r for r in sensitivity if (r['source'], r['case'], r['radius_pp'],
                                                           r['metric']) == (version,case,radius,metric)]
                        self.assertAlmostEqual(min(val),float(row['min']),places=9)
                        self.assertAlmostEqual(max(val),float(row['max']),places=9)
                        if metric == 'gap_change_pp':
                            self.assertGreater(min(val), 0)
                        else:
                            self.assertGreater(max(val), 0)
                            self.assertEqual(min(val)<0, radius=='0.05')


if __name__ == '__main__':
    unittest.main()
