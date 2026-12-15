"""Arrears, creditor cash, public assets and sovereign bullet maturities.

All paths are synthetic. A unit is baseline quarterly GDP. See arrears-design.md.
The historical F2 scripts and their grids are separate and unchanged.
"""
from collections import defaultdict
import argparse
import csv
from dataclasses import dataclass, asdict
from itertools import product
import lzma
from math import fsum
from pathlib import Path

ROOT=Path(__file__).resolve().parent
PERIODS=1600
BASE=2.
W=.60
LABOUR=.25
PROFIT=.15
Y=.45
HEAD=.015*Y
F=.06
K=.04
RHO=.85
DURATIONS=(2,4,8,20,40,80)
KEYS=('D','claim','writeoff','finance','eta','maturity')
METRICS=('gross_area','net_area','gross_peak','net_peak','missed','recovery',
         'chargeoff','private_loss','treasury_cash','arrears_area','premium',
         'max_sale','max_extra_sale','min_worker','min_owner')
FLOWS=('x','z','A','u','miss','rec','loss','cash','premium','new','redeem','workers','owners')


@dataclass(frozen=True)
class Contract:
    D: float
    claim: float
    writeoff: object
    finance: str
    eta: float
    maturity: int
    n: int


def histories():
    for args in product((.03,.10,.30),(.054,.157),('expire',0,.025,.10,.25,1),
                        ('settle','advance'),(0,.004),(1,4,20),DURATIONS):
        yield Contract(*args)


def check(condition,context):
    if not condition: raise ArithmeticError(context)


def path(p,h=.80,i=.005,keep=0):
    """Return summaries and optional first 'keep' quarters including terminal states.
    Gross sale pays the outgoing principal plus net issuance. The coupon spread
    is set on the closing stock and applies from the next opening for m dates.
    """
    m=p.maturity
    c=Y*p.claim
    b=h if p.finance=='advance' else 0.
    rate=p.writeoff
    dead=rate=='expire'
    check(p.finance in ('advance','settle') and 0<=h<=1 and 0<=i<K and
          (dead or 0<=rate<=1) and m>=1 and p.n>0 and 0<=p.D<=1 and 0<=p.eta,
          'parameter support')
    gov=LABOUR*W+PROFIT*(1-W)-i*BASE
    face=[BASE/m]*m
    extra=[0.]*m
    states=[0.]*m
    A=x=u=0.
    sum_a=sum_x=sum_z=sum_u=0.
    sum_m=sum_r=sum_l=sum_h=sum_p=0.
    promised=0.
    err=peak=netpeak=0.
    highest=lowest=BASE/m
    floor=ofloor=1.
    records=[]
    for t in range(PERIODS):
        u=RHO*u+(p.D/p.n if t<p.n else 0.)
        z=x-b*A
        miss=min(c,max(0.,Y*u-HEAD))
        paid=c-miss
        if dead:
            rec=0.
            loss=miss
            A1=0.
        else:
            rec=min(A,max(0.,HEAD-Y*u))
            loss=rate*(A-rec)
            A1=(A-rec)-loss+miss
        cash=h*(miss-rec) if b else h*loss
        private=(1-h)*loss
        levy=K*z
        premium=fsum(extra)
        interest=i*(BASE+x)+premium
        issuance=i*x+premium+F*u+cash-levy
        x1=x+issuance
        z1=x1-b*A1
        v=t%m
        redeem=face[v]
        new=redeem+issuance
        face[v]=new
        states[v]=x1
        extra[v]=p.eta*x1*new
        promised+=m*extra[v]
        wage=W*(1-u)
        workers=(1-LABOUR)*wage-paid-rec
        owners=(1-PROFIT)*(1-wage)-levy+paid+rec+cash+interest+redeem-new
        surplus=LABOUR*wage+PROFIT*(1-wage)+levy-gov-cash
        # Credit identity recognises an asset owned either by the private lender
        # or the treasury. It never adds the same repayment to both ledgers.
        errors=(fsum(face)-BASE-x1,interest-surplus-(new-redeem),
                A+c-paid-rec-loss-A1, cash-h*loss-b*(A1-A),
                (1-b)*(A1-A)+paid+rec+cash+private-c,
                workers+owners+gov-1,
                z1-(1+i-K)*z-F*u-h*loss-i*b*A-premium,
                paid+rec-min(c+A,max(0.,(1-LABOUR)*wage-(Y-c-HEAD))))
        err=max(err,max(map(abs,errors)))
        if err>2e-11 or min(x1,z1,new,workers,owners,rec,loss,A1,paid,private)<-2e-12:
            raise ArithmeticError((p,t,x1,z1,new,workers,owners,A1,errors))
        sum_x+=x
        sum_z+=z
        sum_a+=A
        sum_u+=u
        sum_m+=miss
        sum_l+=loss
        sum_r+=rec
        sum_h+=cash
        sum_p+=premium
        peak=max(peak,x)
        netpeak=max(netpeak,z)
        highest=max(highest,new)
        lowest=min(lowest,new)
        floor=min(floor,workers)
        ofloor=min(ofloor,owners)
        if t<keep:
            records.append(dict(t=t,x=x,z=z,A=A,u=u,miss=miss,rec=rec,loss=loss,
                                cash=cash,premium=premium,new=new,redeem=redeem,
                                workers=workers,owners=owners,x_next=x1,z_next=z1,A_next=A1))
        x,A=x1,A1

    # Future runoff. The geometric bound controls nominal sums, not machine error.
    uT=RHO*u
    L=max(states)+100*F*uT
    q=.99
    tail=L/(1-q)
    check(A==0 and Y*uT<HEAD and min(face)>(K-i)*tail and
          1+i-K+p.eta*(BASE+L)/q**(m-1)+.01<=q and tail<1e-9,
          ('tail',p,x,A,uT,tail,min(face)))
    remaining=fsum((r+1)*extra[(PERIODS+r)%m] for r in range(m))
    errs=(sum_u-p.D/(1-RHO), sum_m-sum_r-sum_l-A, sum_h-h*sum_l-b*A,
          promised-sum_p-remaining, sum_x-sum_z-b*sum_a,
          (K-i)*sum_z-F*sum_u-h*sum_l-i*b*sum_a-sum_p+(x-b*A))
    total_err=max(map(abs,errs))
    check(total_err<=2e-9,('cumulative',p,errs))
    return dict(**asdict(p),gross_area=sum_x,net_area=sum_z,gross_peak=peak,
        net_peak=netpeak,missed=sum_m,recovery=sum_r,chargeoff=sum_l,
        private_loss=(1-h)*sum_l,treasury_cash=sum_h,arrears_area=sum_a,
        premium=sum_p,max_sale=highest,max_extra_sale=highest-BASE/m,
        min_sale=lowest,min_worker=floor,min_owner=ofloor,nonemployment=sum_u,
        period_error=err,cumulative_error=total_err,tail=tail,remaining_coupon=remaining),records


def show(v):
    return format(v,'.12g') if isinstance(v,float) else v


def save(name,rows):
    op=lzma.open if name.suffix=='.xz' else open
    options={'preset':5} if op is lzma.open else {}
    with op(name,'wt',encoding='utf-8',newline='',**options) as f:
        header=list(rows[0])
        form=csv.writer(f,lineterminator='\n')
        form.writerow(header)
        for r in rows:
            check(list(r)==header,'column order')
            form.writerow([show(r[k]) for k in header])


def read(name):
    op=lzma.open if name.suffix=='.xz' else open
    with op(name,'rt',encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))


def windows(p,traj):
    for align,offset in [('start',0),('centre',(80-p.n)//2),('end',80-p.n)]:
        records=traj[:80-offset]
        yield dict(**asdict(p),align=align,offset=offset,
            stock_area=fsum(t['x'] for t in records),
            net_area=fsum(t['z'] for t in records),peak=max(t['x'] for t in records),
            close=records[-1]['x_next'],net_close=records[-1]['z_next'],
            unpaid=records[-1]['A_next'],out=fsum(t['u'] for t in records),
            not_yet_out=p.D/(1-RHO)-fsum(t['u'] for t in records))


def run(folder):
    folder.mkdir(parents=True,exist_ok=True)
    full,graph,calendar,diagnostic=[],[],[],[]
    grouped=defaultdict(dict)
    for p in histories():
        target=p.D==.30 and p.claim==.054 and p.writeoff==.10
        try:
            row,records=path(p,keep=100 if target else 0)
        except ArithmeticError as error:
            diagnostic.append(dict(**asdict(p),diagnostic=str(error)))
            continue
        full.append(row)
        grouped[tuple(row[k] for k in KEYS)][p.n]=row
        if target:
            calendar.extend(windows(p,records))
            if p.n in (4,20) and ((p.maturity==1 and p.eta==0)
                                 or (p.maturity==20 and p.eta==.004)):
                graph.extend(dict(**asdict(p),**r) for r in records)
    if diagnostic:
        save(folder/'invalid.csv',diagnostic)
        raise ArithmeticError(('infeasible',len(diagnostic),diagnostic[0]))
    (folder/'invalid.csv').write_text(','.join([*KEYS,'n','diagnostic'])+'\n')
    contrasts=[]
    for group,cases in grouped.items():
        check(sorted(cases)==list(DURATIONS),'missing duration')
        fast,slow=cases[4],cases[20]
        contrasts.append(dict(zip(KEYS,group),**{key:fast[key]-slow[key] for key in METRICS}))
    focus=[r for r in contrasts if r['D'] in (.10,.30) and r['claim']==.054 and
           ((r['eta']==0 and r['maturity']==1) or r['eta']==.004)]
    save(folder/'histories.csv.xz',full)
    save(folder/'contrast.csv',contrasts)
    save(folder/'focus.csv',focus)
    save(folder/'calendar.csv',calendar)
    save(folder/'path.csv',graph)
    plot=[]
    for r in graph:
        if r['finance']=='advance' and r['eta']==0 and r['n']==4:
            t=r['t']
            sample=[a for a in graph if a['eta']==0 and a['t']==t]
            matches={(a['finance'],a['n']):a for a in sample}
            row=dict(t=t)
            for n in (4,20):
                a=matches['advance',n]
                s=matches['settle',n]
                for k in ('A','x','z','u','cash','loss','rec'):
                    row[k+str(n)]=a[k]
                row['settle'+str(n)]=s['x']
            plot.append(row)
    save(folder/'plot.csv',plot)
    print('admissible paths',len(full),'contrasts',len(contrasts),'invalid',len(diagnostic))
    print('maximum diagnostics',[(k,max(r[k] for r in full)) for k in
                                 ('period_error','cumulative_error','tail')])


if __name__=='__main__':
    if not __debug__: raise RuntimeError('Please enable assertions')
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',type=Path,default=ROOT/'arrears')
    run(cli.parse_args().out)
