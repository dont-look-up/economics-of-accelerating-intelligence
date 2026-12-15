"""Monthly cash account and minimum remittance rules. No stochastic inputs."""
from __future__ import annotations
from dataclasses import dataclass
import csv
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
INPUT=json.loads((ROOT/'original/inputs.json').read_text(),parse_float=F)['synthetic']
ZERO=F(0)
EXP=F(INPUT['exporter_gap'])
LIMIT=F(INPUT['rent'])*INPUT['levy']
RESERVES=(0,3,6,12)


@dataclass(frozen=True)
class Case:
    alignment:str
    months:int
    collection:F
    prior:int
    delay:int
    duration:int
    cap:str
    outage:int

    @property
    def offset(self):
        return (60-self.months)//2 if self.alignment=='mid' else 0

    @property
    def net(self):
        remitted=LIMIT*self.collection-self.prior
        if remitted<0:
            raise ValueError('Infeasible prior spending')
        return remitted*(1-INPUT['transfer_cost_rate'])

    def allowed(self,t):
        if self.outage and 13<=t<=24:
            return ZERO
        # At most the full tax base LIMIT can ever enter the channel.
        return LIMIT if self.cap=='free' else F(self.cap)


def settings():
    for row in product(('start','mid'),(12,60),map(F,INPUT['collection_share']),
                       INPUT['donor_commitment'],(0,3,12),(1,6,12),
                       ('free','1','1/5'),(0,1)):
        yield Case(*row)


def account(c,share=F(1),opening=ZERO):
    """Track scheduled obligations, receipts, losses that expire and inventory."""
    if not 0<=share<=1 or opening<0 or c.months<1 or c.duration<1 or c.delay<0:
        raise ValueError('Bad terms or schedule')
    H=c.months
    due={}
    release={}
    for t in range(c.offset+1,c.offset+H+1):
        release[t+c.delay]=c.net/H
        for j in range(c.duration):
            due[t+j]=due.get(t+j,ZERO)+EXP/(H*c.duration)
    t=0
    end=max(max(due),max(release))
    cash=opening
    lost=q=owed=available=delivered=capacity=ZERO
    path=[(0,ZERO,ZERO,ZERO,ZERO)]
    while t<end or q:
        t+=1
        if t>300:
            raise ArithmeticError('Uncleared backlog')
        rate=c.allowed(t)
        new=release.get(t,ZERO)
        available+=new
        q+=new*share
        sent=min(q,rate)
        delivered+=sent
        q-=sent
        cash+=sent
        obligation=due.get(t,ZERO)
        paid=min(cash,obligation)
        lost+=obligation-paid
        cash-=paid
        owed+=obligation
        capacity+=rate
        assert q>=0 and cash>=0 and available*share==q+delivered
        assert opening+delivered==owed-lost+cash
        path.append((t,owed,available,capacity,delivered))
    assert (owed,available,delivered)==(EXP,c.net,share*c.net)
    peak=max(d-y for t,d,a,v,y in path)
    first=next(t for t,d,a,v,y in path if d-y==peak)
    assert lost==max(0,peak-opening)
    return path,peak,first


def constraints(path):
    """For each cut j optimise across deadlines t >= j by a backward pass."""
    best=None
    for j,d,a,v,y in reversed(path):
        candidate=(d-v,-j)
        best=candidate if best is None else max(best,candidate)
        yield j,-best[1],best[0]+v,a


def threshold(cuts,stock,net):
    """Report the active date pair and minimum share for both funding rules."""
    if stock<0 or net<=0:
        raise ValueError('Invalid stock or tax receipts')
    rate=ZERO
    j0=t0=0
    for j,t,z,a in cuts:
        if z<=stock:
            continue
        if a==0:
            return 'dates','','',j,t
        ratio=(z-stock)/a
        if ratio>rate:
            rate,j0,t0=ratio,j,t
    if rate>1:
        return 'share','','',j0,t0
    revolving=max(rate,EXP/net)
    if revolving>1:
        return 'stock_only',rate,'',j0,t0
    return 'both',rate,revolving,j0,t0


def number(x):
    if isinstance(x,F):return str(x)
    return x


def save(name,rows):
    path=ROOT/name
    path.parent.mkdir(exist_ok=True)
    with path.open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k:number(v) for k,v in row.items()})


def generate():
    cases=[]
    terms=[]
    by_key={}
    panel={}
    for run,c in enumerate(settings(),1):
        path,peak,first=account(c)
        cuts=list(constraints(path))
        assert peak==max(z-a for j,t,z,a in cuts)
        structural=max(ZERO,EXP-c.net)
        cases.append(dict(case=run,**vars(c),net=c.net,opening=peak,permanent=structural,
                          temporary=peak-structural,first_peak=first,final_month=path[-1][0]))
        key=(c.alignment,c.collection,c.prior,c.delay,c.duration,c.cap,c.outage)
        by_key.setdefault(key,{})[c.months]=cases[-1]
        for stock in RESERVES:
            kind,p,r,j,t=threshold(cuts,stock,c.net)
            terms.append(dict(case=run,stock=stock,verdict=kind,spend_share=p,
                              revolving_share=r,cut=j,deadline=t))
        if (c.collection,c.prior,c.delay,c.duration,c.alignment)==(1,6,3,1,'start'):
            col=(c.months,c.cap,c.outage)
            panel[col]=[d-y for _,d,a,v,y in path]
    comparisons=[]
    for key,items in by_key.items():
        f,s=items[12],items[60]
        diff=f['opening']-s['opening']
        assert f['permanent']==s['permanent']
        if not key[-1]:
            assert diff>=0
        comparisons.append(dict(fast=f['case'],slow=s['case'],fast_minus_slow=diff,
                         result='larger' if diff>0 else 'smaller' if diff<0 else 'same'))
    chart=[]
    for t in range(70):
        row={'month':t}
        for h,cap,i in [(h,q,i) for h in (12,60) for q,i in [('free',0),('1/5',0),('free',1)]]:
            p=panel[h,cap,i]
            val=p[min(t,len(p)-1)]
            label='closed' if i else ('open' if cap=='free' else 'cap')
            row[label+str(h)]=f'{float(val):.6f}'
        chart.append(row)
    return {'results/paths.csv':cases,'results/agreements.csv':terms,
            'results/comparisons.csv':comparisons,'figures/timing.csv':chart}


if __name__=='__main__':
    for name,rows in generate().items():
        save(name,rows)
        print(name,len(rows))
