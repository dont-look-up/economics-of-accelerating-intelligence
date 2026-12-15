"""Recompute the settlement restrictions without importing chapter routines."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import csv,json

ROOT=Path(__file__).resolve().parents[1]
UNIT=600  # accommodates H=60, duration=12 and every printed rent example
TARGET=12*UNIT


def rows(f):
    with (ROOT/f).open() as g:
        return list(csv.DictReader(g))


def data(f):
    return json.loads((ROOT/f).read_text(),parse_float=F)


def original():
    x=data('original/inputs.json')
    y=data('original/followup.json')
    z=data('original/checks.json')
    s=x['P01']
    assert s['gross_dismissal_pp']-s['hires_pp']==F('-10.4')
    assert s['cases']==7857 and s['daily_chf']*s['workers_per_case']==4175
    for d,r in zip(s['days_saved'],z['P01']['rounded_table9']):
        net=4175*d-159300
        assert r['net_chf_case']==net
        assert r['net_chf_million']==F(net*7857,1000000)
    assert 4175*s['baseline_days']-159300==-50082
    assert round(float(4175*(s['baseline_days']+F('1.96')*s['days_se'])-159300))==-1450
    j=x['P04']
    m=sum((i+1)*n for i,n in enumerate(j['by_month_count']))
    assert m==1620 and sum(j['by_month_count'])+1==j['users']==301
    assert (m+j['max_months'])*j['monthly_jd']==j['outlay_jd']==243900
    assert [j['initial_employment_pp']+f for f in j['interaction_pp']]==[F('1.7'),F('1.5')]
    a=y['P04']
    assert a['initial_months']+a['third_interaction_months']==F('2.153')
    assert round(F(243900*1000,598*2153),2)==F('189.44')
    assert round(F(243900,598)/F('2.2'),2)==F('185.39')
    k=x['P07']
    assert sum(k['hours_wage_nonagself_agself'])==k['total_h']==F('61.92')
    assert 12*(x['P08']['treated_usd']-x['P08']['control_usd'])==11400
    p=x['P10']['fy20_to_fy25']
    assert sum(p[1:])/100==F('3996.871')
    assert (p[-1]-p[0])/100==F('197.977')
    print('Prior arithmetic checked independently for Swiss, Jordanian, Kenyan, US and Alaska inputs.')


def key(r):
    return (r['alignment'],int(r['months']),F(r['collection']),int(r['prior']),
            int(r['delay']),int(r['duration']),r['cap'],int(r['outage']))


def payments(p):
    """Direct cumulative formulae in integer ticks. No cohort-level loop."""
    alignment,h,c,b,k,d,cap,closed=key(p)
    t0=24 if alignment=='mid' and h==12 else 0
    a=(20*c-b)*540
    assert a.denominator==1 and a%h==0
    a=int(a)
    assert F(a,UNIT)==F(p['net'])
    speed={'free':20*UNIT,'1':UNIT,'1/5':120}[cap]
    def tri(x):
        return max(x,0)*(max(x,0)+1)//2
    last=int(p['final_month'])
    assert last>=t0+h+max(k,d-1)
    ts=range(last+1)
    dollars=[]
    sent=[]
    ability=[]
    for t in ts:
        h0=t-t0
        slots=tri(h0)-tri(h0-d)-tri(h0-h)+tri(h0-d-h)
        dollars.append(slots*(TARGET//(h*d)))
        sent.append(a//h*min(h,max(0,h0-k)))
        ability.append(speed*(t-closed*max(0,min(24,t)-12)))
    actual=[min(sent[j]+ability[t]-ability[j] for j in range(t+1)) for t in ts]
    assert dollars[-1]==TARGET and sent[-1]==actual[-1]==a
    assert dollars[-2]<TARGET or actual[-2]<a
    need=[dollars[t]-actual[t] for t in ts]
    peak=max(need)
    assert UNIT*F(p['opening'])==peak
    assert need.index(peak)==int(p['first_peak'])
    assert F(p['permanent'])*UNIT==max(0,TARGET-a)
    assert F(p['temporary'])*UNIT==peak-max(0,TARGET-a)
    if not closed and d==1:
        closed_form=TARGET//h*min(k,h)+max(h-k,0)*max(0,TARGET//h-min(a//h,speed))
        assert peak==closed_form
    return dollars,sent,ability


def treaty(p,r,arrays):
    d,a,v=arrays
    j,t=int(r['cut']),int(r['deadline'])
    stock=int(r['stock'])*UNIT
    lhs=d[t]-stock-(v[t]-v[j])
    assert 0<=j<=t<len(v)
    first=min(i for i,x in enumerate(a) if x>0)
    if r['verdict']=='dates':
        assert a[j]==0 and lhs>0 and r['spend_share']==r['revolving_share']==''
        return
    # No date with zero prior receipts can invalidate a feasible report.
    assert all(d[i]-stock<=v[i]-v[min(first-1,i)] for i in range(len(v)))
    if r['verdict']=='share':
        assert 0<a[j]<lhs and r['spend_share']==r['revolving_share']==''
        return
    s=F(r['spend_share'])
    assert 0<=s<=1 and (s==0 or (a[j]>0 and a[j]*s==lhs))
    # Direct check of feasibility at the claimed minimum. Any smaller share
    # violates the named cut whenever the minimum is positive.
    u,w=s.numerator,s.denominator
    received=0
    for i in range(1,len(d)):
        received=min(a[i]*u,received+(v[i]-v[i-1])*w)
        assert received+stock*w>=d[i]*w
    assert received==a[-1]*u
    if r['verdict']=='stock_only':
        assert a[-1]<TARGET and r['revolving_share']==''
    else:
        assert r['verdict']=='both'
        assert s<=F(r['revolving_share'])==max(s,F(TARGET,a[-1]))<=1


def verify():
    paths=rows('results/paths.csv')
    terms=rows('results/agreements.csv')
    paired=rows('results/comparisons.csv')
    assert len(paths)==1296 and len(terms)==5184 and len(paired)==648
    assert {key(p) for p in paths}==set(product(('start','mid'),(12,60),(F(2,5),F(3,4),1),
                                         (0,6),(0,3,12),(1,6,12),('1/5','1','free'),(0,1)))
    by_id={r['case']:r for r in paths}
    assert len(by_id)==1296
    assert {(t['case'],int(t['stock'])) for t in terms}==set(product(by_id,[0,3,6,12]))
    solver={i:payments(p) for i,p in by_id.items()}
    for t in terms:
        treaty(by_id[t['case']],t,solver[t['case']])
    assert sorted(x[y] for x in paired for y in ('fast','slow'))==sorted(by_id)
    for r in paired:
        p,q=by_id[r['fast']],by_id[r['slow']]
        assert key(p)==(key(q)[0],12,*key(q)[2:]) and int(q['months'])==60
        diff=F(p['opening'])-F(q['opening'])
        assert diff==F(r['fast_minus_slow'])
        assert r['result']==('larger' if diff>0 else 'same' if diff==0 else 'smaller')
        if not int(p['outage']):assert diff>=0
    for a in ('start','mid'):
        for c in ('0','1'):
            diff=[F(r['fast_minus_slow']) for r in paired if by_id[r['fast']]['alignment']==a
                  and by_id[r['fast']]['outage']==c]
            print(a,c,len(diff),sum(z>0 for z in diff),sum(z==0 for z in diff),
                  sum(z<0 for z in diff),min(diff),max(diff))
    for i in ('0','3','6','12'):
        print('Opening',i,dict(Counter(t['verdict'] for t in terms if t['stock']==i)))
    print('Verified all 1,296 paths, 648 pairings and 5,184 contract tests.')


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Asserts required')
    original()
    verify()
