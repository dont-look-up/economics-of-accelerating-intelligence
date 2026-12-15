"""Exact marker, sample and joint sensitivity diagnostics."""
import csv
import tempfile
from decimal import Decimal as D
from pathlib import Path
from unittest import TestCase
from imputation import compare
import figure_data as fig


class TestManuscript(TestCase):
    def test_prior(self):
        self.assertEqual(compare.compare().encode(),(fig.G/'imputation/overlap.csv').read_bytes())
        paths=fig.table('imputation/flags.csv')
        self.assertEqual([sum(len(r['codes_with_marker'].split()) for r in paths if r['page']==str(i))
                          for i in range(14,19)],[2,11,9,8,6])
        a=compare.get()
        self.assertEqual(set(a),{x['code'] for x in fig.table('data/frame.csv') if x['repeated']})
        m={x['code']:x['bin'] for x in fig.table('results/members.csv')}
        self.assertEqual([sum(m.get(k)==v for k in a) for v in ['low','high','middle',None]],[26,1,6,3])
        self.assertEqual({k for k,v in a.items() if v==D('6.37')},
                         set('BDI ERI ETH SDN SOM SSD TZA UGA'.split()))

    def test_joint(self):
        cases=fig.table('display/joint.csv')
        self.assertEqual(len(cases),16)
        for x in cases:
            radius=(D(x['maximum'])-D(x['minimum']))/2
            policy=next(r for r in fig.table('disclosure/robust.csv')
                        if (r['target'],r['mode'],r['budget'])==(x['target'],x['mode'],'0'))
            self.assertLess(abs(radius-2*(D(x['e1'])+D(x['e2']))-D(policy['diameter'])/2),D('1e-9'))
            self.assertLess(abs(D(x['maximum'])+D(x['minimum'])-2*D(x['mid'])),D('1e-9'))
        peak=[x for x in cases if (x['target'],x['mode'])==('age','hidden')]
        self.assertEqual([D(x['minimum'])>0 for x in peak],[True,True,False,False])

    def test_figures(self):
        with tempfile.TemporaryDirectory() as t:
            fig.run(Path(t))
            files={p.name:p.read_bytes() for p in Path(t).iterdir()}
            expected={p.name:p.read_bytes() for p in (fig.G/'display').glob('*.csv')}
            self.assertEqual(files,expected)
