"""Independent vertex checks of volume and timing constraints."""
import unittest,tempfile
from itertools import combinations,product
from fractions import Fraction as Q
from pathlib import Path
from analyze import HERE,records
import retention as r


def system_solution(matrix):
    """Small dense rational elimination, returning None if singular."""
    a = [list(map(Q,row)) for row in matrix]
    for k in range(len(a)):
        j = next((i for i in range(k,len(a)) if a[i][k]),None)
        if j is None:
            return None
        a[j],a[k] = a[k],a[j]
        a[k] = [x/a[k][k] for x in a[k]]
        for i in range(len(a)):
            if i!=k:
                a[i] = [u-a[i][k]*v for u,v in zip(a[i],a[k])]
    return [row[-1] for row in a]


def vertex(side,f,d):
    # Two optional cohorts, each with a separate admission in each occupation.
    n,m = side.mandatory
    (a,b,_),(x,y,_) = side.optional
    constraints = []
    for j in range(4):
        e = [int(k==j) for k in range(4)]
        constraints += [e+[1],[-v for v in e]+[0]]
    for sign in (1,-1):
        constraints += [[sign,-sign,0,0,d],[0,0,sign,-sign,d]]
    constraints += [[-a,0,-x,0,n-f*side.zero[0]],[0,-b,0,-y,m-f*side.zero[1]]]
    best = Q(0)
    for rows in combinations(constraints,4):
        sol = system_solution(rows)
        if sol is None or any(sum(u*v for u,v in zip(sol,h))>h[-1] for h in constraints):
            continue
        i,j,k,l = sol
        if m+b*j+y*l:
            best = max(best,(n+a*i+x*k)/(m+b*j+y*l))
    return best


class Volume(unittest.TestCase):
    def test_small(self):
        for target in [range(1,2),range(1,4)]:
            s = r.Side.build([11,3,7,2],[1,9,4,9],target,1)
            for f,d in [(Q(3,4),Q(1,4)),(Q(1),Q(1)),(Q(1,2),Q(0)),(Q(1),Q(1,10))]:
                self.assertEqual(vertex(s,f,d),Q(*s.best(f,d)))
        with self.assertRaises(ValueError):
            s.best(1,Q(10,9))
        self.assertEqual(s.best(0,1)[1]>0,True)

    def test_inverse_and_limits(self):
        shared = list(records(HERE/'bridge/common.csv'))
        free = list(records(HERE/'cohorts/assignment.csv'))
        prev = {}
        for row in records(HERE/'floors/volume.csv'):
            key = lambda s: tuple(s[k] for k in ('window','max_lag','weight'))
            idx = key(row)+(row['tv'],)
            a,b = map(float,(row['minimum'],row['maximum']))
            if idx in prev:
                x,y = prev[idx]
                self.assertTrue(x<=a<=b<=y)
            prev[idx] = a,b
            if float(row['floor']) or float(row['tv']) not in (0,1):
                continue
            table = shared if float(row['tv'])==0 else free
            item, = [v for v in table if key(v)==key(row) and float(v['q'])==1]
            s,t = ('free_min','free_max') if table is shared else ('minimum','maximum')
            self.assertEqual((float(item[s]),float(item[t])),(a,b))
        self.assertEqual(len(prev),154)

    def test_status(self):
        rows = list(records(HERE/'floors/separation.csv'))
        self.assertEqual(len(rows),204)
        for record in rows:
            if record['status']=='impossible':
                self.assertFalse(record['low'] or record['high'])
            else:
                self.assertTrue(0<=float(record['high'])-float(record['low'])<1e-5)
                if record['status']=='open':
                    self.assertEqual(float(record['floor']),0)
                    self.assertEqual(float(record['high']),0)
        with self.assertRaises(ValueError):
            r.prepare(None,'days',r.WINDOWS[0],6)

    def test_fresh(self):
        with tempfile.TemporaryDirectory() as tmp:
            r.run(Path(tmp))
            tables = lambda d: {p.name:p.read_bytes() for p in d.glob('*.csv')}
            self.assertEqual(tables(Path(tmp)),tables(HERE/'floors'))


if __name__=='__main__':
    unittest.main()
