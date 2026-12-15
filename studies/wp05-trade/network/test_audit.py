"""Independent checks of published cells, interval witnesses and full offline replay."""
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
from shutil import copyfile
from subprocess import run
from tempfile import TemporaryDirectory
import sys
import unittest

from network import read, BASE

OUTPUTS = (
    'affiliate_derived', 'bounds', 'growth', 'ledger', 'sensitivity', 'coverage',
    'affiliate_comparison', 'currency_check', 'diagnostics', 'witnesses',
    'frontier', 'fee_limits', 'us_share', 'adoption',
)
INPUTS = ('margins.csv', 'affiliate.csv', 'affiliate_prior.csv', 'supplement.csv')
D = (1057968,300642,597337)
B = 494658
T = sum(D)
# Reconstruct extrema by pinning two independent capacity constraints.
def vertices(c):
    cap = [v*c/B for v in D]
    for i,j in combinations(range(3),2):
        k=3-i-j
        for a,b in product((F(0),cap[i]),(F(0),cap[j])):
            if 0<=1-a-b<=cap[k]:
                s=[F(0)]*3
                s[i],s[j],s[k]=a,b,1-a-b
                yield s

def volume(demand,s):
    u,k,r=s
    if demand=='diffusion':
        return (125*u+120*k+115*r)/100
    assert demand=='dominance'
    return (65*u+110*k+130*r)/100

class Audit(unittest.TestCase):
    def close(self,x,y,eps=F(6,10**9)):
        self.assertLessEqual(abs(F(x)-F(y)),eps)

    def test_replay_in_clean_directory(self):
        with TemporaryDirectory() as tmp:
            for file in INPUTS+('network.py','audit.py'):
                copyfile(BASE/file,Path(tmp)/file)
            for script in ('network.py','audit.py'):
                run([sys.executable,'-B',script],cwd=tmp,check=True)
            for stem in OUTPUTS:
                file=stem+'.csv'
                self.assertEqual((BASE/file).read_bytes(),(Path(tmp)/file).read_bytes(),file)

    def test_two_by_two(self):
        rows=read('witnesses.csv')
        self.assertEqual(len(rows),12)
        source={r['period']:r for r in read('margins.csv') if r['unit']=='INR_crore'}
        for r in rows:
            s=source[r['period']]
            g,h,k,l=[F(r[j]) for j in ('group_yes','group_no','rest_yes','rest_no')]
            self.assertGreaterEqual(min(g,h,k,l),0)
            self.assertEqual(g+h,F(s['US'])+F(s['UK']))
            self.assertEqual(g+k,F(s[r['classification']]))
            self.assertEqual(g+h+k+l,F(s['total']))
        for r in read('bounds.csv'):
            if r['buyer']!='combined' or r['unit']!='INR_crore' or '+' in r['classification']:
                continue
            for name,col in [('lower','min_change'),('upper','max_change')]:
                a,b=[F(t['group_yes']) for t in rows if t['classification']==r['classification']
                     and t['change']==name]
                self.assertEqual(b-a,F(r[col]))

    def test_currency_and_reporting(self):
        rows=read('diagnostics.csv')
        self.assertEqual(F(rows[0]['floor_USD_bn']),F(-51,10))
        self.assertEqual(F(rows[1]['floor_USD_bn']),F(-48,10))
        for r in rows:
            self.assertGreater(F(r['rounded_INR_lower']),0)
            self.assertLess(F(r['rounded_USD_upper']),0)
            self.assertLess(F(r['fx_break_pct']),F(r['implied_fx_change_pct']))
        self.assertEqual([r['feasible'] for r in read('currency_check.csv')],
                         ['1','0','1','1','1','0'])
        self.assertEqual(1551684-(1403928+2190+143923),1643)
        self.assertEqual([F(r['reported_activity_less_modes']) for r in read('coverage.csv')],[1643,0])
        self.assertEqual(32985-468,32517)
        self.assertEqual(63772-33012,30760)
        self.assertLess(23305,25175)
        self.assertGreater(F(23305,33012),F(25175,63772))

    def test_grid(self):
        grid=read('sensitivity.csv')
        self.assertEqual(len(grid),288)
        self.assertEqual(len({tuple(r.values())[:6] for r in grid}),288)
        for r in grid:
            c,mu,a,f=map(F,(r['cap'],r['margin'],r['owner'],r['fee']))
            q=[volume(r['demand'],s) for s in vertices(c)]
            v=dict(lo=min(q),hi=max(q),common=volume(r['demand'],[F(j,T) for j in D]))[r['sort']]
            self.close(r['order_factor'],v)
            self.close(r['delta_wages'],42*v-60)
            self.close(r['delta_gross'],95*v-100)
            # Rebuild net change from buyer payments less non-resident claims.
            def net(t):
                return (95-10-(1-a)*(43-f)-f*(1-mu*t))*v - (100-10-(1-a)*30)
            self.close(r['resident_theta0'],net(0))
            self.close(r['resident_theta1'],net(1))
            self.close(r['break_even_theta'],-net(0)/(net(1)-net(0)))

    def test_exact_piecewise_plot(self):
        plot=read('frontier.csv')
        self.assertEqual(len(plot),8)
        for i in range(26,101):
            a,b=next((x,y) for x,y in zip(plot,plot[1:]) if F(x['cap_pct'])<=i<=F(y['cap_pct']))
            w=(i-F(a['cap_pct']))/(F(b['cap_pct'])-F(a['cap_pct']))
            for letter,name in [('A','diffusion'),('B','dominance')]:
                vs=[77*volume(name,s)-90 for s in vertices(F(i,100))]
                for suffix,fn in [('low',min),('high',max)]:
                    k=letter+'_'+suffix
                    self.close((1-w)*F(a[k])+w*F(b[k]),fn(vs),F(3,10**8))

    def test_adoption(self):
        for r in read('adoption.csv'):
            q, f = F(r['order_factor']), F(r['fee'])
            self.close((95-42-10-f)*q,F(r['export_profit']),F(2,10**7))
            self.close(F(r['export_profit'])/30,F(r['break_even_manual_volume']),F(1,10**8))
            if f==20:
                self.assertEqual(r['adopt_at_old_profit'],'0')
            elif r['demand']=='diffusion':
                self.assertEqual(r['adopt_at_old_profit'],'1')
        self.assertLess(F(130,100)*23,30)
        self.assertGreater(F(115,100)*35,30)

    def test_fee_and_us_share_roots(self):
        for r in read('fee_limits.csv'):
            a,mu,t=map(F,(r['owner'],r['margin'],r['theta']))
            q=volume(r['demand'],[F(v,T) for v in D])
            f=F(r['critical_fee'])
            self.close(q*(42+a*(43-f)+mu*t*f),60+30*a,F(1,10**8))
            self.assertEqual('below' if a>mu*t else 'above',r['strict_gain_if'])
        for r in read('us_share.csv'):
            u=F(r['us_share_pct'])/100
            for k,col in [(F(0),'delta_high'),(min(F(D[1],B),1-u),'delta_low')]:
                self.close(r[col],77*volume('dominance',(u,k,1-u-k))-90,F(1,10**8))
        self.assertEqual(F(read('us_share.csv')[1]['delta_low']),0)
        self.assertEqual(F(read('us_share.csv')[2]['delta_high']),0)

if __name__=='__main__':
    unittest.main()
