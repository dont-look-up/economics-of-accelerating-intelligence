"""Cross-check displayed numbers against tables, including printed precision."""
import csv
from fractions import Fraction as R
from pathlib import Path
import unittest

from algebra import ZERO, K, ONE
from allocation import X, Y

ROOT=Path(__file__).resolve().parent
TEXT=(ROOT/'paper.tex').read_text(encoding='utf-8')
TABLES=TEXT.split(r'\captionof{table}')


def records(name):
    with (ROOT/name).open(encoding='utf-8',newline='') as fp:
        return list(csv.DictReader(fp))


def body(table):
    text=TABLES[table].split(r'\midrule',1)[1].split(r'\bottomrule',1)[0]
    text=text.replace(r'\addlinespace','').replace('$','')
    return [[s.strip() for s in r.split('&')] for r in text.split('\\\\') if '&' in r]


class Display(unittest.TestCase):
    def numbers(self,row,truth):
        self.assertEqual(len(row),len(truth))
        for x,y in zip(row,truth):
            x=x.strip('()')
            d=len(x.split('.',1)[1]) if '.' in x else 12
            self.assertLessEqual(abs(R(x)-R(y)),R(1,2*10**d)+R(1,10**11),
                                 msg=f'{x} disagrees with {y}')

    def test_numbers_and_claims(self):
        self.assertEqual(len(TABLES),10)
        self.assertEqual(len(records('claims.csv')),21)
        for i in range(1,21):
            self.assertEqual(TEXT.count(r'\id{'+str(i).zfill(2)+'}'),1)
        cases=[r for r in records('synthetic_frontier.csv') if r['smoothing']=='0']
        for row in body(3):
            d={r['scenario']:r for r in cases if R(row[0])==R(r['weight'])}
            self.numbers(row[1:],[d['full'][k] for k in ('u','regret','cash_regret','care_regret')]
                         +[d[k]['u'] for k in ('fast','spare')])
        for row,p in zip(body(4),(X,Y)):
            self.numbers(row[1:],[p(u) for u in (ZERO,K,ONE)])
        for row in body(5):
            r=next(r for r in records('results/local_slices.csv') if R(r['eta'])==R(row[0]))
            self.numbers(row[1:],[1-R(r['mass_care']),r['mass_care'],r['regret']])
        refs=('monthly_1','pool_1','rejected_twice_unit','loss_twice_unit',
              'access_interval','idle_unit','failed_unit')
        for row,key in zip(body(6),refs):
            r=next(r for r in records('results/scenarios.csv') if r['name']==key)
            self.numbers(row[1:],[r[k] for k in ('u','uniform','district')])
        for row,r in zip(body(7),records('results/incidence.csv')):
            self.numbers(row,[r['name'].split('_')[1]]+
                         [r[k] for k in ('u','uniform','worst_gain','best_state_oracle')])
        for i,r in enumerate(records('results/contrasts.csv')[:4]):
            self.numbers(body(8)[2*i][1:],[r[k] for k in ('care','cash','both',
                                                         'cash_minus_care','p_equal')])
            printed=records('published_cells.csv')[i]
            self.numbers(body(8)[2*i+1][1:4],[printed[k+'_se'] for k in ('care','cash','both')])


if __name__=='__main__':
    unittest.main()
