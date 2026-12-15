from relief import *
import unittest


class Certificates(unittest.TestCase):
    def test_bounds(self):
        with (BASE/'synthetic_district.csv').open() as f:
            rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),8)
        knots=[0,max(z.knot(False) for z in states()),1]
        for row in rows:
            s,w=bool(int(row['smooth'])),float(row['weight'])
            x=[float(row[k]) for k in ('cash','knot','care')]
            assert min(x)>=0 and abs(sum(x)-1)<1e-10
            pay=[]
            for z in states():
                vals=[z.gain(u,w,s) for u in knots]
                pay.append([max(vals)-v for v in vals])
            primal=max(sum(a*b for a,b in zip(x,r)) for r in pay)
            y=[float(row['prob'+str(j)]) for j in (1,2,3)]
            ix=[int(row['state'+str(j)]) for j in (1,2,3)]
            assert min(y)>=0 and abs(sum(y)-1)<1e-10
            dual=min(sum(prob*pay[i][j] for i,prob in zip(ix,y)) for j in range(3))
            self.assertAlmostEqual(primal,dual,9)
            self.assertAlmostEqual(dual,float(row['worst']),9)
            self.assertLessEqual(primal,solve(states(),w,s)['regret']+1e-10)
