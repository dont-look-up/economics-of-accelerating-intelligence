"""Finite exhaustive checks for the follow-up and crosswalk to the frozen audit."""
import os
import random
import unittest
from pathlib import Path
from itertools import combinations, permutations, product
from inputs import ROOT, read, indexed
from analyze import load, units, XUNIT, YUNIT, CASES
from followup import joint,extensions


def possible(A,k):
    for selected in combinations(A,k):
        if all(A[i][1]>=A[j][0] for i in selected for j in A if j not in selected):
            yield set(selected)


def exhaustive(X,Y,k):
    losses=[len(a&b) for a,b in product(possible(X,k),possible(Y,k))]
    actual=joint(X,Y,k)
    assert min(losses)==actual['min'][0] and max(losses)==actual['max'][0]
    for value,u,v,P,Q in actual.values():
        assert set(P) in possible(X,k) and set(Q) in possible(Y,k)
        assert len(set(P)&set(Q))==value


def ext(file):
    return read(ROOT/'extension'/(file+'.csv'))


class Finite(unittest.TestCase):
    def test_all_binary_intervals(self):
        options=[(0,0),(0,1),(1,1)]
        for row in product(options,repeat=6):
            X=dict(enumerate(row[:3]))
            Y=dict(enumerate(row[3:]))
            for k in range(1,4):
                exhaustive(X,Y,k)
    def test_wide_and_degenerate(self):
        rng=random.Random(6147)
        for i in range(75):
            X,Y=[{i:tuple(sorted([rng.randrange(7),rng.randrange(7)])) for i in range(7)}
                 for _ in range(2)]
            for k in range(1,8):
                exhaustive(X,Y,k)
    def test_order_dynamic_program(self):
        rng=random.Random(8138)
        S=list(range(6))
        for trial in range(80):
            X={i:rng.randrange(5) for i in S}
            orders=[{i:j+1 for j,i in enumerate(rng.sample(S,len(S))) if rng.random()>.2}
                    for _ in range(trial%3+1)]
            precedes={(i,j) for i,j in permutations(S,2) if
                      all(i in c and j in c and c[i]<c[j] for c in orders)}
            costs=[]
            for p in permutations(S):
                if all(p.index(i)<p.index(j) for i,j in precedes):
                    costs.append(sum(X[i]>X[j] for i,j in combinations(p,2)))
            lo,hi=extensions(X,orders)[2:]
            self.assertEqual((min(costs),max(costs)),(lo[0],hi[0]))


class CrossChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=load(os.environ.get('WP01_GLOBAL'))[0]
        cls.S=sorted(i for i,r in cls.d.items() if r['core'] and r['q2_26'] is not None)
        cls.blind=(ROOT/'audit/before.txt').read_text().splitlines()
    def test_complete_tail(self):
        lines=[r.split() for r in self.blind if r.startswith('tail ')]
        rows=ext('tail')
        self.assertEqual(len(rows),107)
        self.assertEqual(len(lines),107)
        for l,r in zip(lines,rows):
            self.assertEqual(l[1:],[r[k] for k in ('k','overlap','minimum','maximum')])
    def test_intervals(self):
        primary=read(ROOT/'results/intervals.csv')[:5]
        rows=[r.split() for r in self.blind if r.startswith('boxes ')]
        self.assertEqual(len(rows),5)
        for raw,r in zip(rows,primary):
            self.assertEqual([r[k] for k in ['forced','removed','kept']],raw[9:12])
            self.assertAlmostEqual(float(r['min_y_radius']),float(raw[12]))
    def test_point_pairs(self):
        primary=read(ROOT/'results/comparisons.csv')[0]
        basic=next(r for r in self.blind if r.startswith('core n')).split()
        self.assertEqual([primary[k] for k in ['discordant','concordant','x_only_tie',
                                               'y_only_tie','both_tie']],basic[8:13])
        self.assertAlmostEqual(float(primary['rho']),float(basic[17]))
        self.assertAlmostEqual(float(primary['tau']),float(basic[18]))
        bands=ext('bands')
        self.assertEqual(sum(int(r['strict']) for r in bands),int(primary['strict']))
        self.assertEqual(sum(int(r['reversed']) for r in bands),int(primary['discordant']))
    def test_order_examples(self):
        work=indexed(read(ROOT/'data/work.csv'))
        v=indexed(read(ROOT/'data/layout.csv'))
        for r in ext('order_bounds'):
            names={i for i in work if work[i]['group']==r['group'] and self.d.get(i,{}).get('core')}
            for aim,col in [('minimum','order_min'),('maximum','order_max')]:
                arr=r[col].split()
                self.assertEqual(names,set(arr))
                self.assertEqual(len(names),len(arr))
                total=0
                for i,j in combinations(arr,2):
                    total+=self.d[i]['x']>self.d[j]['x']
                    if int(work[i]['b15'])<int(work[j]['b15']): continue
                    self.assertNotEqual(r['case'],'base')
                    a,b=work[i]['b14'],work[j]['b14']
                    if not a or not b or int(a)<int(b): continue
                    self.assertEqual(r['case'],'three')
                    a,b=v[i]['unique_within_roster_position'],v[j]['unique_within_roster_position']
                    self.assertTrue(not a or not b or int(a)<int(b))
                self.assertEqual(int(r[aim]),total)
    def test_three_way(self):
        tri=[r for r in ext('triangles') if not int(r['unflagged'])]
        joint=next(r for r in read(ROOT/'results/work.csv') if r['sample']=='common_ms'
                   and r['group']=='within_only')
        self.assertEqual(sum(int(r['pairs'])-int(r['tie']) for r in tri),int(joint['strict']))
        self.assertEqual(sum(int(r['exposure'])+int(r['ms']) for r in tri),int(joint['reversed']))
        self.assertEqual(sum(int(r['oecd'])+int(r['ms']) for r in tri),180)
    def test_all_selection_witnesses(self):
        table={(r['panel'],r['k']):r for r in ext('selection')}
        rows=ext('attaining')
        self.assertEqual(len(table)*2,len(rows))
        for r in rows:
            k=int(r['k'])
            fields=table[r['panel'],r['k']]
            X=set(r['x_set'].split())
            Y=set(r['y_set'].split())
            self.assertEqual((k,k),(len(X),len(Y)))
            self.assertEqual(len(X&Y),int(fields['lower' if r['goal']=='min' else 'upper']))
            t=int(r['x_threshold'])
            u=int(r['y_threshold'])
            if r['panel']=='union':
                ids={i for i,row in self.d.items() if row['core'] or row['q2_26'] is not None}
                dx=dy=0
                free=False
            else:
                ids=set(self.S)
                _,dx,dy,free=next(c for c in CASES if c[0]==r['panel'])
            self.assertTrue((X|Y)<=ids)
            for i in ids:
                q=self.d[i]
                if q['core']:
                    s=units(q['x'],XUNIT)
                    self.assertTrue(s+dx>=t if i in X else s-dx<=t)
                if q['q2_26'] is not None and not (q['marker'] and free):
                    s=units(q['q2_26'],YUNIT)
                    self.assertTrue(s+dy>=u if i in Y else s-dy<=u)



    def test_equal_denominator_benchmarks(self):
        for row in ext('head_to_head'):
            S=[i for i in self.S if self.d[i].get('gdppc') and self.d[i].get('wc')
               and not (self.d[i]['marker'] and int(row['unflagged']))]
            counts=[]
            for i,j in combinations(S,2):
                a,b=self.d[i],self.d[j]
                if int(row['within_income']) and a['income']!=b['income']:
                    continue
                X,Y,Z=[a[k]-b[k] for k in ['x','q2_26',row['selector']]]
                if X and Y and Z: counts.append((X*Y>0,Z*Y>0))
            self.assertEqual(len(counts),int(row['strict']))
            for category,result in [('x_only',(True,False)),('alternative_only',(False,True)),
                                    ('both',(True,True)),('neither',(False,False))]:
                self.assertEqual(counts.count(result),int(row[category]))

if __name__=='__main__':
    unittest.main()
