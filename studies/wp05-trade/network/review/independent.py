"""Stand-alone exact T3 verifier. Reads only the four source extracts."""
import argparse
import csv
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from math import sqrt
from pathlib import Path

HASHES = {
    'margins': '1b903ca7e4dad3a9d9e21624dfe90afc76fb65955ba2ea9ef338f50a9d855ab7',
    'affiliate': '275a490652443cb8ff0a6d0a32d436bb15ccbdf735be5c780a1ade4bb637697b',
    'affiliate_prior': '21e36e5f44a4589d50daf588e0631b2f157838618d9c7cf0bdbf2683e2608d63',
    'supplement': '8f3c9da566de2e403aebfcd76225ee974e976ffb1eb7393aa4cad523975c72d2',
}
PATTERNS = {'expansion':(F('1.25'),F('1.20'),F('1.15')),
            'diversion':(F('.65'),F('1.10'),F('1.30'))}


def get_path():
    p = argparse.ArgumentParser()
    p.add_argument('base',type=Path,nargs='?')
    base = p.parse_args().base
    if base is not None:
        return base
    return next(x for x in Path(__file__).resolve().parents if (x/'margins.csv').exists())


def get(base, key):
    p = base / (key+'.csv')
    assert sha256(p.read_bytes()).hexdigest() == HASHES[key],key
    with p.open(encoding='utf-8',newline='') as f:
        return [{k:v if k in ('host','period','unit') else F(v)
                 for k,v in r.items()} for r in csv.DictReader(f)]


def data(base):
    raw=get(base,'margins')
    return {u:[r for r in raw if r['unit']==u] for u in ('INR_crore','USD_bn')}


def partition(r):
    t,a,b,c,d,e,f=(r[k] for k in ('total','US','UK','computer','BPO','mode1','offsite'))
    blocks=((a,b,t-a-b),(c,d,t-c-d),(e,f-e,t-f))
    assert all(min(j)>0 and sum(j)==t for j in blocks)
    return blocks


# Target subsets in destination, activity and delivery partitions.
ALL=(0,1,2)
TARGETS={
    'US-BPO':((0,),(1,),ALL), 'UK-BPO':((1,),(1,),ALL),
    'rest-BPO':((2,),(1,),ALL), 'both-BPO':((0,1),(1,),ALL),
    'US-offsite':((0,),ALL,(0,1)), 'both-offsite':((0,1),ALL,(0,1)),
    'both-computer-offsite':((0,1),(0,),(0,1)),
    'both-M1':((0,1),ALL,(0,)), 'US-M1':((0,),ALL,(0,)),
    'both-computer':((0,1),(0,),ALL)
}


def witness(r,subsets,lower):
    """Put complement arcs end to end (min) or at a common origin (max).
    Split all arcs respecting finer displayed margins. No LP library required.
    """
    t=r['total']
    blocks=partition(r)
    offset=0
    breaks={F(0),t}
    segments=[]
    for block,s in zip(blocks,subsets):
        # Unselected members first. Everything wraps on a circle of length t.
        line=[]
        x=offset
        for i in sorted(ALL,key=lambda i:i in s):
            line.append((i,x,block[i]))
            x=(x+block[i])%t
            breaks.add(x)
        segments.append(line)
        if lower:
            offset=(offset+sum(block[j] for j in ALL if j not in s))%t
    table={index:F(0) for index in product(ALL,repeat=3)}
    pts=sorted(breaks)
    for a,b in zip(pts,pts[1:]):
        index=tuple(next(i for i,start,m in line if (a-start)%t<m) for line in segments)
        table[index]+=b-a
    for dim,block in enumerate(blocks):
        for i,x in enumerate(block):
            assert sum(v for k,v in table.items() if k[dim]==i)==x
    assert min(table.values())>=0
    value=sum(table[idx] for idx in product(*subsets))
    sums=[sum(block[i] for i in s) for block,s in zip(blocks,subsets)]
    assert value==(max(0,sum(sums)-2*t) if lower else min(sums))
    return value,table


def ranges(pair):
    for name,sets in TARGETS.items():
        (a,b),(c,d)=[tuple(witness(y,sets,lower)[0] for lower in (True,False)) for y in pair]
        yield name, ((a,b),(c,d),(c-b,d-a))


def vertices(r,k):
    # Shares of aggregate BPO. Intersect six box faces with x+y+z = 1.
    dest=partition(r)[0]
    maxima=[k*d/r['BPO'] for d in dest]
    result=set()
    for j in ALL:
        a,b=(j+1)%3,(j+2)%3
        for ya,yb in product((F(0),maxima[a]),(F(0),maxima[b])):
            x=[F(0)]*3
            x[a],x[b]=ya,yb
            x[j]=1-ya-yb
            if 0<=x[j]<=maxima[j]:
                assert sum(x)==1 and all(x[i]*r['BPO']<=k*dest[i] for i in ALL)
                result.add(tuple(x))
    assert bool(result)==(k>=r['BPO']/r['total'])
    return sorted(result)


def quantity(x,pattern):
    return sum(a*b for a,b in zip(x,PATTERNS[pattern]))


def receipts(q,fee,d,mu,theta):
    """Compute residual from buyer bill net of nonresident factor receipts."""
    firm_margin=F('.43')-fee
    nonresident=F('.10')+(1-d)*firm_margin+fee*(1-mu*theta)
    baseline=1-F('.10')-(1-d)*F('.30')
    resident=q*(F('.95')-nonresident)
    assert resident==q*(F('.42')+d*firm_margin+theta*mu*fee)
    return 100*(resident-baseline)


def qlimits(r,k,pattern):
    levels=[quantity(x,pattern) for x in vertices(r,k)]
    return min(levels),max(levels)


def adoption(q,fee,m=F(1),internal=F(0),mu=F('.60')):
    # A domestic exporter can privately internalize a fraction of license margin.
    return q*(F('.43')-fee+internal*mu*fee)>m*F('.30')


def fmt(xs):
    return ', '.join(f'{float(x):.8f}' for x in xs)


def run(base):
    series=data(base)
    rup=series['INR_crore']
    usd=series['USD_bn']
    for i,sup in enumerate(get(base,'supplement')):
        r=rup[i]
        a=get(base,('affiliate_prior','affiliate')[i])
        assert r['period']==sup['period']==usd[i]['period']
        assert r['mode1']+sup['final_m2']==r['offsite']
        assert r['offsite']+sup['final_m4']==r['total']
        assert r['total']+sup['final_m3']==sup['final_with_m3']
        assert r['computer']+r['BPO']+sup['engineering']==r['total']
        assert a[-1]['local']==sup['final_m3']
        for f in ('local','reverse_to_India'):
            assert a[-1][f]>=a[0][f]+a[1][f]
        assert sum(sup['reported_m'+str(j)] for j in [1,2,4])+sup['final_m3']==sup['reported_with_m3']
        discrepancy=r['respondent_total']+sup['final_m3']-sup['reported_with_m3']
        assert discrepancy==(1643,0)[i]
        print(r['period'],'report discrepancy, Mode 4 residual, respondent % of contacts,',
              'respondent % of total, BPO respondent % of final')
        print(fmt((discrepancy,sup['final_m4']-sup['reported_m4'],
                   100*sup['respondents']/sup['contacted'],100*r['respondent_total']/r['total'],
                   100*r['respondent_bpo']/r['BPO'])))
        em=F(1,2)
        ed=F(1,20)
        keys=[k for k in r if k not in ('period','unit')]
        lo,ko=max(((r[k]-em)/(100*(usd[i][k]+ed)),k) for k in keys)
        hi,ki=min(((r[k]+em)/(100*(usd[i][k]-ed)),k) for k in keys)
        print('FX intersection test', ko,ki,fmt((lo,hi)),lo<=hi)
    for unit,pair in series.items():
        for name,sets in ranges(pair):
            print(unit,name,fmt(sets[-1]))
    a,b,c=dict(ranges(rup))['both-M1']
    assert c[0]==8300
    # Centers as reported. The condition to preserve a positive USD sign
    # is mapped using independently published annual INR/USD summaries.
    r0,r1=F('84.6'),F('88.3')
    de=F('.05')
    print('INR nominal extremal growth % and break-even deflator ratio',
          fmt((100*c[0]/a[1],b[0]/a[1])))
    print('Annual FX sensitivity, floor and upper in USD bn, over rounded annual rates',
          fmt((b[0]/(100*(r1+de))-a[1]/(100*(r0-de)),
               b[1]/(100*(r1-de))-a[0]/(100*(r0+de)))))
    print('Related-party increment needed to erase lower bound, in % of new joint lower bound',
          fmt((100*c[0]/b[0],)))
    # Inflation/valuation sensitivities refer to a common bilateral deflator only.
    r=rup[1]
    x=tuple(v/r['total'] for v in partition(r)[0])
    k0=r['BPO']/r['total']
    assert vertices(r,k0)==[x] and not vertices(r,k0-F('.001'))
    for k in (F('.30'),F('.40'),F('.60'),F(1)):
        for pat in PATTERNS:
            qs=qlimits(r,k,pat)
            print('Quantity',pat,str(k),fmt(qs))
            assert all(not adoption(q,F('.20')) for q in qs)
            assert max(qs)*F('.42')<F('.60')
    qs=qlimits(r,1,'expansion')
    fee=F('.20')
    mu=F('.60')
    lam=F('.30')
    assert all(adoption(q,fee,internal=lam) for q in qs)
    assert all(receipts(q,fee,1,mu,lam)<0 for q in qs)
    print('Internalization test all-expansion resident change for 30% shared margin',
          fmt(receipts(q,fee,1,mu,lam) for q in qs))
    print('Internalization test all-expansion consolidated incremental profit for 30% shared margin',
          fmt(100*(q*(F('.43')-fee+lam*mu*fee)-F('.30')) for q in qs))
    q=quantity(x,'expansion')
    assert adoption(q,fee,internal=lam) and not adoption(q,fee,internal=0)
    assert receipts(q,fee,1,mu,1)>0
    print('Proportional, expansion Q, joint break-even stake, resident change under full domestic license ownership',
          fmt((q,(F('.30')/q-F('.43')+fee)/(fee*mu),receipts(q,fee,1,mu,1))))
    print('Central low fee, expansion, domestic ownership threshold',
          fmt((-receipts(q,F('.08'),1,mu,0)/(100*q*mu*F('.08')),)))
    # World Bank April 2026 Annex B2.1.7 col 6 and B2.1.8 cols 1,2.
    b,s=-.0818,.0297
    l,h,sl,sh=-.097,-.041,.035,.055
    contrast=l-h
    se0=sqrt(sl**2+sh**2)
    rstar=(sl**2+sh**2-(contrast/1.96)**2)/(2*sl*sh)
    print('Buyer exposure 95% normal interval in log postings per index unit',
          fmt((b-1.96*s,b+1.96*s)))
    print('Complementarity subgroup contrast, 95% interval at zero covariance, minimum SE, maximum SE, critical correlation',
          fmt((contrast,contrast-1.96*se0,contrast+1.96*se0,abs(sl-sh),sl+sh,rstar)))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    run(get_path())
