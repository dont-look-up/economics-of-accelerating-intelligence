"""Offline regression and adversarial checks. Python 3.10+, standard library."""
import hashlib
import itertools
import json
import unittest
from fractions import Fraction as Q
import calculate as m
import independent as check


class Review(unittest.TestCase):
    def test_locks_and_inputs(self):
        for name in ['REVIEW.sha256','BENCHMARK.sha256']:
            for line in (m.ROOT/name).read_text().splitlines():
                digest, file = line.split()
                self.assertEqual(hashlib.sha256((m.ROOT/file).read_bytes()).hexdigest(), digest)
        files = m.read('legacy-files.csv')
        self.assertEqual(len(files),11)
        for row in files:
            if row['byte_copy']:
                raw = (m.ROOT/row['byte_copy']).read_bytes()
                self.assertEqual(hashlib.sha256(raw).hexdigest(),row['prior_sha256'])
        self.assertEqual(json.loads((m.ROOT/'independent.json').read_bytes()),json.loads(json.dumps(check.run())))

    def test_unchanged_outputs(self):
        files = m.outputs()
        for name,raw in files.items():
            self.assertEqual((m.ROOT/name).read_bytes(),raw,name)
        for name,n in [('stock.csv',72),('shock.csv',144),('crossings.csv',6),('payments.csv',3)]:
            self.assertEqual(files[name],(m.ROOT/('inherited-'+name)).read_bytes())
            self.assertEqual(len(m.read(name)),n)
        self.assertEqual(len(m.read('selection.csv')),264)
        self.assertEqual(len(m.read('stock-stress.csv')),216)

    def test_original_population_range(self):
        # Additional audit after reading the old test range, kept out of the locked run.
        self.assertEqual(check.exhaustive(19),
                         dict(n_max=19,integer_tables=19112,support_comparisons=9120))
        self.assertEqual(sum(int(r['rupees']) for r in m.read('inherited-india.csv')),52617315)
        for n in range(2,20):
            for a,b in itertools.product(range(1,n),repeat=2):
                f,e = Q(a,n),Q(b,n)
                for k in m.K:
                    lo,hi=m.bounds(f,e,k)
                    possible=[j for j in range(b+1) if 0<=j<=a and b-j<=n-a
                              and (k is None or (j*(n-a)<=k*(b-j)*a and (b-j)*a<=k*j*(n-a)))]
                    self.assertEqual(possible,[j for j in range(b+1) if lo*b<=j<=hi*b])
                    if k is None:
                        self.assertEqual(m.missed(f,f,e),(1-hi,1-lo))
                    elif k==1:
                        self.assertEqual((lo,hi),(f,f))

    def test_stock(self):
        for row in m.stock_rows():
            area, a, d, mode, lo, hi, b0, b1, half = row
            self.assertEqual(lo,check.uncovered(b1,a)[0])
            self.assertEqual(hi,check.uncovered(b0,a)[1])
            self.assertEqual(half=='yes',b1<=a/2)
            for bound,b in ((lo,b1),(hi,b0)):
                j = a*(1-bound)
                cells = (j,a-j,b-j,1-a-b+j)
                self.assertEqual(sum(cells),1)
                self.assertGreaterEqual(min(cells),0)
        self.assertEqual(m.missed(Q('.1'),Q('.1'),Q('.1')),(0,1))
        self.assertEqual(m.missed(Q('.9'),Q('.9'),Q('.4')),(0,Q('.25')))
        limits={r[3]:r[4] for r in m.stock_rows()
                if r[0]=='Sub-Saharan Africa' and r[1]==Q('.10') and r[2]==m.EPS}
        self.assertEqual(limits['true_120_reported'],Q('.502'))
        self.assertEqual(limits['reported_80_true'],Q('.48125'))
        self.assertEqual(limits['aligned'],limits['up_to20'])
        self.assertGreater(limits['exact20'],limits['up_to20'])

    def test_all_shocks(self):
        for row in m.shocks():
            _, _, e, d, k, lo, hi, rl, rh, cl, ch, gl, gh, gp, f = row[:15]
            k = None if k=='free' else k
            self.assertEqual(lo,check.endpoint(f-d,e,k)[0])
            self.assertEqual(hi,check.endpoint(f+d,e,k)[1])
            self.assertLessEqual(lo,f)
            self.assertGreaterEqual(hi,f)
            for fold,z,r,c,gap in [(f-d,lo,rl,cl,gh),(f+d,hi,rh,ch,gl)]:
                pf,pi = z*e/fold,(1-z)*e/(1-fold)
                self.assertLessEqual(max(pf,pi),1)
                self.assertGreaterEqual(min(pf,pi),0)
                if k:
                    self.assertTrue(pf<=k*pi and pi<=k*pf)
                self.assertEqual((r,gap),(check.delivery(z)[0],check.delivery(z)[2]))
                self.assertEqual(m.HF*r,c)
            self.assertEqual(gp,Q(2,3))
            for i,t in enumerate(m.TIES.values()):
                p = row[15+i]
                self.assertEqual(p*f/(p*f+1-f),t)
                sign = row[18+i]
                self.assertEqual(sign in ('both','tie','above_or_tie','below_or_tie'),lo<=t<=hi)
                self.assertEqual(sign=='below',hi<t)
                self.assertEqual(sign=='above',lo>t)
                if d==0:
                    allowed = t*e<=f and (1-t)*e<=1-f and (k is None or 1<=k*p<=k*k)
                    self.assertEqual(lo<=t<=hi,allowed)

    def test_vintage_and_classification(self):
        a=m.old_inputs()
        b=m.revised()
        self.assertEqual(set(a)-{'World'},set(b))
        self.assertEqual(set(a),{r['area'] for r in m.read('availability.csv')})
        se='Northern, Southern and Western Europe'
        e=Q('.10')
        self.assertEqual(m.bounds(a[se][1],e,None)[0]*m.A,Q('.112'))
        self.assertEqual(m.bounds(b[se],e,None)[0]*m.A,Q('.504'))
        self.assertEqual(m.interval(b[se],e,m.EPS,None)[0]*m.A,Q('.5'))
        sa='Southern Asia'
        self.assertLess(m.bounds(a[sa][1],e,10)[1]*m.A,m.B)
        self.assertGreater(m.bounds(b[sa],e,10)[1]*m.A,m.B)
        for f in (a['Sub-Saharan Africa'][1],b['Sub-Saharan Africa']):
            self.assertLess(m.bounds(f,Q('.25'),None)[1],m.TIES['reach'])

    def test_weight_check(self):
        rows=m.read('vintage.csv')
        broad=[r for r in rows if r['role']=='region']
        self.assertEqual({x['area'] for x in broad},{'Africa','Americas','Arab States',
                         'Asia and the Pacific','Europe and Central Asia'})
        self.assertEqual(len(rows),10)
        n,t,p,lo,hi,s,coverage=m.combine()
        self.assertEqual((n,t,s),(Q('3562.4'),Q('2058.6875'),Q('1980.3')))
        self.assertEqual(t/n,p)
        self.assertEqual(s/n,coverage)
        self.assertTrue(lo<Q('.578')<hi)
        rates=[Q(r['informal_2024_pct'])/100 for r in broad]
        mass=[Q(r['employment_2024_million']) for r in broad]
        vals=[]
        for signs in itertools.product([-1,1],repeat=10):
            weights=[z+Q(d,20) for z,d in zip(mass,signs[:5])]
            iw=sum(w*(r+d*m.EPS) for w,r,d in zip(weights,rates,signs[5:]))
            vals.append(iw/sum(weights))
        self.assertEqual((min(vals),max(vals)),(lo,hi))

    def test_cash_budget(self):
        for e,x,h,c in itertools.product(m.SIZES,[Q(i,100) for i in range(101)],
                                         (m.HF,m.HP),(0,m.C,Q(2))):
            y,w,l,p,a,r=m.finances(x,h,c,e)
            self.assertEqual(l,p+a+r)
            self.assertEqual(x*w,y)
            self.assertLessEqual(w,1)
            self.assertGreaterEqual(min(y,w,l,p,a,r),0)
            self.assertTrue(w==1 or r==0 or x==0)
        cases={(r[0],r[1]):r[5] for r in m.budget_rows()}
        self.assertGreater(cases['benchmark','F'],cases['benchmark','P'])
        self.assertLess(cases['wider','F'],cases['wider','P'])
        for v in ('price_parity','budget_tie'):
            self.assertEqual(cases[v,'F'],cases[v,'P'])

    def test_signs_and_ties(self):
        self.assertEqual(list(m.TIES.values()),[Q(5,8),Q(5,7),Q(5,12)])
        for x in [Q(i,840) for i in range(841)]:
            f=m.pay(m.A*x,m.HF)
            p=m.pay(m.B,m.HP)
            for difference, t in zip((f[0]-p[0],f[1]-p[1],p[2]-f[2]),m.TIES.values()):
                self.assertEqual(difference>0,x>t)
                self.assertEqual(difference==0,x==t)
            self.assertEqual((f[0]-p[0])*(p[2]-f[2])<0,Q(5,12)<x<Q(5,8))

    def test_admitted_claims(self):
        data=list(m.comparators())
        self.assertEqual([r[2] for r in data],[0,0,0])
        self.assertEqual([r[-1] for r in data],['yes','no','yes'])
        self.assertEqual([r[-2] for r in data],[-12272,87728,8672])
        self.assertEqual([round(x) for _,x in m.india()],[14808,13756,10826])

    def test_histories(self):
        u,v=check.histories()
        self.assertEqual(u['new_paid_immediately'],10)
        self.assertEqual(v['new_paid_immediately'],0)
        for field in ('unemployed','recipients','target_unemployed','target_recipients',
                      'annual_distinct_recipients','annual_entering'):
            self.assertEqual(u[field],v[field])
        # Third history keeps 1 of every 10 paid throughout a ten-month spell.
        # Each of the ten concurrent cohorts pays a different index modulo 10.
        recorded=set()
        for t in range(12):
            paid={(a,a%10) for a in range(t-9,t+1)}
            self.assertEqual(len([a for a,i in paid if i==0]),1)
            self.assertEqual(len(paid),10)
            recorded|=paid
        self.assertEqual(len(recorded),21)

    def test_bad_inputs(self):
        self.assertEqual(m.bounds(Q(1),Q('.6'),None),(1,1))
        self.assertEqual(m.bounds(Q(0),Q('.7'),None),(0,0))
        for method, params in [(m.bounds,(0,1,3)),(m.bounds,(1,0,None)),
                               (m.bounds,(Q('.2'),Q('.1'),0)),(m.missed,(Q('.6'),Q('.1'),1)),
                               (m.missed,(0,1,0)),(m.critical,(1,1)),(m.pay,(1,1,-1))]:
            self.assertRaises(ValueError,method,*params)

    def test_claim_ledger(self):
        claimed = m.read('claims.csv')
        self.assertEqual(len(claimed),17)
        evidence=(m.ROOT/'sources.md').read_text(encoding='utf-8')
        for row in claimed:
            self.assertTrue((m.ROOT/row['audit_file']).is_file())
            self.assertTrue(row['limiting_condition'])
            for key in row['source_keys'].split():
                if key!='constructed':
                    self.assertIn(key,evidence)

    def test_screen(self):
        queries = m.read('searches.csv')
        hits = m.read('search-hits.csv')
        self.assertEqual(len(queries),42)
        self.assertEqual(len(hits),169)
        self.assertEqual(len({h['canonical_url'] for h in hits}),105)
        for row in queries:
            ranks = [int(h['rank']) for h in hits if h['search']==row['id']]
            self.assertEqual(ranks,list(range(1,int(row['returned'])+1)))


if __name__ == '__main__':
    unittest.main(verbosity=2)
