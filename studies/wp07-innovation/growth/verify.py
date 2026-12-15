"""WP07-D. Read-only replay by default. --write rebuilds integrated extension outputs."""
import argparse
import csv
from dataclasses import replace
from decimal import Decimal as D
from math import exp, inf, log
import subprocess
import sys
import unittest

import audit
from dictionary import dictionary
import finance
import mixture
import milestones
import near
import outputs
from outputs import BASE
import vintage


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=outputs.all_tables()

    def test_grid_inventory(self):
        self.assertEqual({k:len(v) for k,v in self.data.items()},
                         dict(thresholds=12,euler=4,local=39,local_rk=3,detection=18,
                              mixture=24,critical=4,finance=8,finance_checks=9,duration=12,
                              timing=81,finance_bounds=8,milestones=20))

    def test_alignment(self):
        for L in (1,2,3):
            for n in (1,12,48):
                m=vintage.Model(1.,inf,2,L,1.)
                for T in (1,L,L+1):
                    x,K=vintage.solve(m,n,T)
                    H=outputs.delayed_threshold(m,x,n)
                    self.assertEqual(H,x[max(0,T-L)*n])
                    self.assertAlmostEqual(H,1+.2*max(0,T-L),places=10)
                    self.assertEqual((x,K),vintage.solve(replace(m,F=H),n,T))

    def test_thresholds(self):
        for r in self.data['thresholds']:
            self.assertLess(r['H'],r['U'])
            for tag in ('equal','twice','terminal'):
                for var in ('x','K'):
                    self.assertEqual(r[tag+'_'+var],0.)
            self.assertGreater(r['twice_smooth'],r['terminal_smooth'])
        for key,value in [('twice',.003347096221588268),('terminal',.002596461933111448)]:
            self.assertLess(abs(max(r[key+'_smooth'] for r in self.data['thresholds'])-value),.00001)
        self.assertLess(max(r['abs_log_difference'] for r in self.data['euler']),.01)

    def test_edge_and_first_stage(self):
        m=vintage.Model(1.,1.,2,2,1.,k=.08,h=.2)
        x,K=vintage.solve(m,n=48,T=2)
        self.assertAlmostEqual(x[-1],1+.08*2,places=11)
        self.assertNotAlmostEqual(x[-1],1+.2*2,places=4)
        for F in (1,2,inf):
            x,K=vintage.solve(replace(m,q=0.,F=F,k=.4))
            self.assertTrue(all(v==1 for v in K))
            self.assertAlmostEqual(x[-1],6.,places=10)

    def test_comparison(self):
        for h in (.2,2.):
            m=vintage.Model(1.,1.,2,2,1.,h=h,p=2.)
            pairs=[vintage.solve(replace(m,F=F),256,3) for F in (1.,1.05,1.1,inf)]
            for (x,K),(y,J) in zip(pairs,pairs[1:]):
                for a,b in ((x,y),(K,J)):
                    gap=[j-i for i,j in zip(a,b,strict=True)]
                    self.assertTrue(all(j>=i-1e-12 for i,j in zip(gap,gap[1:])))
                self.assertLess(K[-1],J[-1])
                if h==2.:
                    self.assertEqual(x,y)
                else:
                    self.assertLess(x[-1],y[-1])

    def test_loss_and_quadrature(self):
        for r in self.data['local']:
            if r['case']=='proposal':
                self.assertEqual(r['loss_x'],0)
            if r['j']!=12:
                continue
            for var,power in [('K',2),('x',3 if r['case']=='capacity' else 4)]:
                if var=='x' and r['case']=='proposal':
                    continue
                self.assertLess(abs(r['ratio_'+var]-1),D('.001'))
                self.assertLess(abs(r['order_'+var]-power),D('.002'))
        for r in self.data['local_rk']:
            self.assertLess(max(r['err_K'],r['err_x']),.00001)

    def test_interval_overlap(self):
        for r in self.data['detection']:
            d=r['deficit_at_overlap']
            v=r['feasible_max_deficit']
            key='loss_'+r['measurement']
            if d is None:
                self.assertEqual((r['case'],r['measurement']),('proposal','x'))
                self.assertLessEqual(near.exact(r['case'],v)[key],2*r['bound'])
                continue
            self.assertLess(d,v)
            self.assertGreater(d,0)
            self.assertLess(abs(near.exact(r['case'],d)[key]/(2*r['bound'])-1),D('1e-15'))

    def test_first_passages(self):
        path=mixture.integrate(mixture.Site(.75,1.,0.),256,T=6,stop=False)
        self.assertAlmostEqual(mixture.hitting_time(path,0),5.,places=10)
        self.assertIsNone(mixture.hitting_time(path,1))
        for state in ('mixture','finance'):
            for row in self.data[state]:
                self.assertLess(row['log_refinement'],.0001)
                for origin in mixture.STARTS:
                    H=row[f'H{origin}']
                    if H is None:
                        self.assertEqual(row['end'],55)
                        continue
                    self.assertLessEqual(origin+H,row['end']+1e-12)
                    self.assertLess(row[f'diff{origin}'],.001)

    def test_mixture(self):
        for row in self.data['mixture']:
            self.assertAlmostEqual(row['mean'],2.)
            if row['w']==0:
                m=vintage.Model(row['q'],row['F'],1,2,1.)
                x=vintage.solve(m)[0][-1]
                self.assertLess(abs(log(x/row['x25'])),.001)
        prev=0
        for r in self.data['critical']:
            self.assertLess(r['error'],.00001)
            self.assertLess(r['max_relative'],.00001)
            self.assertGreater(r['r'],prev)
            prev=r['r']
            m=mixture.Site(1.,inf,r['w'])
            self.assertAlmostEqual(prev*(prev+1),.2*sum(v*exp(-prev*j) for j,v in m.mix))
            if not r['w']:
                self.assertAlmostEqual(prev,vintage.root(vintage.Model(1.,inf,1,2,1.)))

    def test_late_slack(self):
        # Ex post diagnostic. The proposal flow initially binds and eventually stops binding.
        m=vintage.Model(1.,inf,1,2,1.,k=.07)
        n=256
        x,K=vintage.solve(m,n=n,T=150)
        self.assertLess(m.k,m.h)
        start=50*n
        r=vintage.root(m)
        lower=(m.h*exp(m.p*m.h*m.tau)/m.k)**(1/(m.p-1))
        self.assertGreater(x[start],lower)
        X=[v*exp(-r*j/n) for j,v in enumerate(x)]
        Y=[v*exp(-r*j/n)*m.h/r for j,v in enumerate(K)]
        left=start-n*m.L
        integral=(sum(X[left+1:start])+.5*(X[left]+X[start]))/n
        C=(X[start]/r+Y[start]/(m.mu+r)+integral)/(1/r+1/(m.mu+r)+m.L)
        self.assertLess(max(abs(X[-1]/C-1),abs(Y[-1]/C-1)),1e-5)

    def test_spending(self):
        for row in self.data['finance_checks']:
            if row['statistic']=='log_slope':
                self.assertLess(row['abs_error'],.0001)
            if row['statistic']=='slope':
                self.assertLess(abs(row['rel_error']),.01)
        ref=vintage.solve(vintage.Model(1.25,inf,1,2,1.))[0][-1]
        self.assertLess(abs(log(self.data['finance'][0]['x25']/ref)),.001)
        for row,b in zip(self.data['finance'],self.data['finance_bounds'],strict=True):
            for v in ('beta','rho'):
                self.assertEqual(row[v],b[v])
            for origin in mixture.STARTS:
                v=f'H{origin}'
                self.assertLessEqual(b['lower_'+v],row[v])
                self.assertLessEqual(row[v],b['upper_'+v])
            for v in ('x','K'):
                self.assertLessEqual(b['lower_'+v]-1e-10,row[v+'25'])
                self.assertLessEqual(row[v+'25'],b['upper_'+v]+1e-10)

    def test_review_workload(self):
        for row in self.data['milestones']:
            self.assertLess(row['max_refinement'],.001)
            self.assertEqual(row['changed_deadline'],0)
        for t,total,terminal in [([0,4,8,12,16],0,0),([0,2,4,10,16],8,0),([0,6,12,14,16],2,4)]:
            waits,_=milestones.workload(t,4.)
            self.assertEqual(sum(waits[:-1]),total)
            self.assertEqual(waits[-1],terminal)
        self.assertRaises(ValueError,milestones.workload,[0.,1.,1.],3.)

    def test_invalid(self):
        for w in (-.1,.6,float('nan')):
            self.assertRaises(ValueError,mixture.Site,1.,inf,w)
        for kwargs in (dict(beta=1.1),dict(beta=-.1),dict(beta=.1,rho=-.2),
                       dict(beta=.2,tau=0),dict(beta=.2,L=1.5)):
            self.assertRaises(ValueError,finance.Budget,**kwargs)
        m=mixture.Site(1.,inf,0.)
        self.assertRaises(ValueError,mixture.rate,replace(m,F=1))
        self.assertRaises(ValueError,mixture.intensity,replace(m,k=.01),.1)
        self.assertRaises(ValueError,mixture.integrate,m,n=0)
        self.assertRaises(ValueError,finance.integrate,finance.Budget(.1),n=-1)
        self.assertRaises(ValueError,near.exact,'capacity',D('.21'))
        self.assertRaises(ValueError,near.exact,'proposal',D('0'))
        path=mixture.integrate(m,128,1)
        for t in (-1,.01,2):
            self.assertRaises(ValueError,mixture.hitting_time,path,t)

    def test_sources(self):
        def read(name):
            with (BASE/name).open() as f:
                return list(csv.DictReader(f,delimiter='\t'))
        q=read('search-update.tsv')
        cards=read('screens.tsv')
        self.assertEqual((len(q),len(cards)),(30,269))
        extra=read('supplement.tsv')
        hits=read('supplement-cards.tsv')
        self.assertEqual((len(extra),len(hits)),(5,50))
        for r in extra:
            self.assertEqual(sum(c['id']==r['id'] for c in hits),int(r['cards']))
        for r in q:
            results=[c for c in cards if c['id']==r['id']]
            self.assertEqual(len(results),int(r['cards']))
            self.assertEqual(sum(bool(c['repeat_of']) for c in results),int(r['normalized_repeats_so_far']))
        self.assertEqual(sum(bool(c['repeat_of']) for c in cards),32)
        seen={}
        for card in cards:
            address=card['address_sha256']
            self.assertEqual(card['repeat_of'],seen.get(address,''))
            seen.setdefault(address,card['id']+'_'+card['rank'])
        self.assertEqual(len(seen),237)
        self.assertEqual(len({c['address_sha256'] for c in hits}),46)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true',help='refresh integrated outputs only')
    args=parser.parse_args()
    if not __debug__:
        raise SystemExit('Use Python without -O for reviewer assertions')
    print('Archived files and design hashes verified',audit.prior_files(),flush=True)
    for script in ('vintage.py','figure.py'):
        subprocess.run([sys.executable,'-B',script],cwd=BASE,check=True)
    print(audit.review(),end='',flush=True)
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(Checks)
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        raise SystemExit(1)
    files=outputs.artifacts(Checks.data)
    files['dictionary.tsv']=dictionary(files)
    for name,body in files.items():
        path=BASE/name
        if args.write:
            path.parent.mkdir(exist_ok=True)
            path.write_text(body)
        audit.compare(path,body)
    print('Verified integrated outputs',len(files))
    for name,rows in Checks.data.items():
        print(name,len(rows),'rows')
    print('Largest log width, spending bounds',max(r['width_log'] for r in Checks.data['finance_bounds']))


if __name__=='__main__':
    main()
