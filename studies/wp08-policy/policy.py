"""WP08. Synthetic policy stress tests. Python 3.10+ standard library."""
from dataclasses import dataclass
from itertools import combinations, product
from pathlib import Path
import csv
import math
import sys
import unittest

H, Q, EU, ET = 12, .25, .98, .90
RULES = {'accurate':(.95,.02),'noisy':(.65,.15),'perverse':(.25,.35)}


@dataclass(frozen=True)
class Case:
    rule: str
    delay: int
    collection: float

    @property
    def name(self):
        return f'{self.rule}-{self.delay}-{self.collection:g}'

    def inputs(self):
        s,f = RULES[self.rule]
        revenue = .2*self.collection
        assert 0 <= self.delay < H and 0 < self.collection <= 1
        return s, s*Q+f*(1-Q), revenue

    def params(self):
        s,m,r = self.inputs()
        return r*EU, r*ET*H/((H-self.delay)*m), (H-self.delay)*Q*s

    def loss(self,u):
        U,T,w = self.params()
        return (Q*H-w)*(1-u*U)+w*max(0,1-u*U-(1-u)*T)

    def simulate(self,u):
        s,m,r = self.inputs()
        stock = loss = 0.
        for t in range(H):
            stock += r
            universal = u*r
            screened = (1-u)*r*H/(H-self.delay) if t >= self.delay else 0.
            cost = universal*(1-EU)+screened*(1-ET)
            first, second = universal*EU, screened*ET/m
            stock -= cost+first+second*m
            assert stock >= -1e-10
            loss += Q*((1-s)*max(0,1-first)+s*max(0,1-first-second))
        assert abs(stock) < 1e-10
        return loss

    def kink(self):
        U,T,w = self.params()
        return (T-1)/(T-U) if T>1 else 0.


ALL = [Case(*x) for x in product(RULES,[0,3,9],[.4,1.])]
SETS = {
    'full':ALL,
    'accurate':[z for z in ALL if z.rule=='accurate'],
    'exclude_perverse':[z for z in ALL if z.rule!='perverse'],
    'immediate':[z for z in ALL if not z.delay],
    'low_revenue':[z for z in ALL if z.collection==.4],
    'floor':ALL, 'proportional':ALL,
}


def problem(name):
    cases = SETS[name]
    lo = max(.04/z.params()[0] for z in cases) if name=='floor' else 0.
    if lo > 1:
        raise ValueError('infeasible minimum payment')
    knots = sorted({lo,1.,*(max(lo,z.kink()) for z in cases)})
    oracle = {z:min(z.loss(u) for u in knots) for z in cases}

    def regret(z,u):
        return (z.loss(u)-oracle[z])/(oracle[z] if name=='proportional' else 1)

    def score(u):
        return max(regret(z,u) for z in cases)
    return knots,oracle,regret,score


def solve(name):
    knots,oracle,regret,score = problem(name)
    candidates = set(knots)
    for left,right in zip(knots,knots[1:]):
        for i,j in combinations(oracle,2):
            a = regret(i,left)-regret(j,left)
            b = regret(i,right)-regret(j,right)
            if a*b < 0:
                candidates.add(left+(right-left)*a/(a-b))
    u = min(candidates,key=lambda x:(score(x),x))
    binding = '|'.join(z.name for z in oracle if abs(regret(z,u)-score(u))<1e-10)
    return u,score(u),score(knots[0]),score(1.),binding


def rows():
    yield ('design','uniform_share','max_regret','min_uniform_regret','all_uniform_regret','worst_states')
    for name in SETS:
        yield (name,*solve(name))


def detail():
    yield ('state','U','T','active_weight','screened_only','uniform_only','oracle_loss','chosen_loss','regret')
    u = solve('full')[0]
    _,oracle,regret,_ = problem('full')
    for z in ALL:
        yield (z.name,*z.params(),z.loss(0),z.loss(1),oracle[z],z.loss(u),regret(z,u))


class Test(unittest.TestCase):
    def test_budget(self):
        for name,cases in SETS.items():
            for z in cases:
                for u in (0.,z.kink(),solve(name)[0],1.):
                    self.assertAlmostEqual(z.loss(u),z.simulate(u),places=10)

    def test_grid(self):
        for name in SETS:
            knots,oracle,regret,score = problem(name)
            u,r,*_ = solve(name)
            grid = [i/1000 for i in range(math.ceil(knots[0]*1000),1001)]
            grid_min = min(map(score,grid))
            self.assertGreaterEqual(grid_min+1e-12,r)
            self.assertLessEqual(grid_min-r,.001*Q*H*(.2*EU+max(z.params()[1] for z in oracle))
                                 / (min(oracle.values()) if name=='proportional' else 1)+1e-12)
            test_u = math.ceil(u*1000)/1000
            direct = max((z.simulate(test_u)-v)/(v if name=='proportional' else 1)
                         for z,v in oracle.items())
            self.assertLess(abs(direct-score(test_u)),1e-5)

    def test_floor(self):
        self.assertTrue(all(solve('floor')[0]*z.params()[0]>=.04-1e-10 for z in ALL))


if __name__ == '__main__':
    for filename,gen in [('synthetic_regret.csv',rows),('synthetic_losses.csv',detail)]:
        path = Path(__file__).with_name(filename)
        expected = [[f'{v:.9f}' if isinstance(v,float) else str(v) for v in row] for row in gen()]
        if sys.argv[1:]==['--write']:
            with path.open('w',newline='') as stream:
                csv.writer(stream,lineterminator='\n').writerows(expected)
        with path.open() as stream:
            if list(csv.reader(stream)) != expected:
                raise ValueError(filename)
    unittest.main(argv=[sys.argv[0]],verbosity=2)
