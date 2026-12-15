"""Separate fixed-coupon experiment. A levy can imply an owner rebate.
Output tracks the dates on which the earlier nonnegative corridor would fail.
"""
import argparse
from decimal import Decimal as D, localcontext
from itertools import product
from pathlib import Path
import arrears as archive

ROOT=Path(__file__).resolve().parent
K,I,H=D('.04'),D('.005'),D('.8')
RATIO=1-I/K
ZERO=D('0')
PERIODS=1600


def run_path(total,rate,n,share):
    """share=None denotes settlement. All other values are advances."""
    assert share is None or 0<=share<=1
    advance=share is not None
    b=H if advance else ZERO
    weight=(share or ZERO)*b
    discount=D(1)
    u=A=x=ZERO
    X=Z=AA=PA=PH=net_cash=ZERO
    min_x=min_z=min_levy=ZERO
    min_issue=D(2)
    min_worker=min_owner=D(1)
    error=ZERO
    for t in range(PERIODS):
        u=D('.85')*u+(total/n if t<n else ZERO)
        gross=D('.6')*(1-u)
        wage_tax=gross*D('.25')
        profit_tax=(1-gross)*D('.15')
        c,buffer=D('.0243'),D('.00675')
        q=min(c,max(ZERO,D('.45')*u-buffer))
        R=min(A,max(ZERO,buffer-D('.45')*u))
        L=(A-R)*rate
        closing=A-R-L+q
        guarantee=H*(q-R if advance else L)
        z=x-b*A
        levy=K*(x-weight*A)
        sales=(2+x)*(1+I)+D('.20')+guarantee-levy-wage_tax-profit_tax
        worker=gross-wage_tax-c+q-R
        owner=(1-gross)-profit_tax+c-q+R+guarantee-levy+(2+x)*(1+I)-sales
        public_identity=H*L+b*(closing-A)
        error=max(error,abs(worker+owner-D('.8')),
                  abs(guarantee-public_identity),abs(closing+L+R-A-q),
                  abs(sales-2-(1+I-K)*x-D('.06')*u-guarantee-K*weight*A))
        min_x=min(x,min_x)
        min_z=min(z,min_z)
        min_levy=min(levy,min_levy)
        min_issue=min(min_issue,sales)
        min_worker=min(min_worker,worker)
        min_owner=min(min_owner,owner)
        X+=x
        Z+=z
        AA+=A
        PA+=discount*A
        PH+=discount*guarantee
        net_cash+=guarantee
        assert min(c-q,R,L,closing)>=0
        A,x=closing,sales-2
        discount/=1+I
    tail=(abs(x)+D('.06')*D('.85')*u/D('.15'))/(K-I)
    assert A==0 and u<D('.015') and tail<D('1e-9')
    assert min(min_worker,min_owner,min_issue)>0 and error<D('1e-49')
    return dict(D=total,writeoff=rate,n=n,rule='settle' if share is None else 'advance',
                share='na' if share is None else share,gross=X,net=Z,arrears=AA,
                cash=net_cash,disc_cash=PH,disc_arrears=PA,
                min_x=min_x,min_z=min_z,min_levy=min_levy,min_worker=min_worker,
                min_owner=min_owner,min_issue=min_issue,
                x_negative=int(min_x<D('-2e-12')),z_negative=int(min_z<D('-2e-12')),
                rebate=int(min_levy<D('-2e-12')),error=error,tail=tail)


def show(row):
    return {k:format(float(v),'.12g') if isinstance(v,D) else v for k,v in row.items()}


def run(out):
    out.mkdir(exist_ok=True,parents=True)
    rows,pairs=[],[]
    with localcontext() as ctx:
        ctx.prec=55
        for total,rate in product([D('.1'),D('.3')],[D('0'),D('.1')]):
            base={}
            for share in (None,D(0),D('.50'),RATIO,D(1)):
                cases={}
                for n in (4,20):
                    r=run_path(total,rate,n,share)
                    if share is None: base[n]=r
                    basecase=base[n]
                    r['gross_change']=r['gross']-basecase['gross']
                    r['net_change']=r['net']-basecase['net']
                    r['disc_change']=r['disc_cash']-basecase['disc_cash']
                    if share is not None:
                        assert abs(r['cash']-basecase['cash'])<D('1e-45')
                        assert abs(r['gross_change']-K*share*H*r['arrears']/(K-I))<D('1e-15')
                        assert abs(r['net_change']-(I-K*(1-share))*H*r['arrears']/(K-I))<D('1e-15')
                        assert abs(r['disc_change']-I*H*r['disc_arrears'])<D('1e-45')
                    cases[n]=r
                    rows.append(show(r))
                diff={k:cases[4][k]-cases[20][k] for k in
                      ('gross','net','cash','arrears','disc_cash','disc_arrears',
                       'gross_change','net_change','disc_change')}
                pairs.append(show(dict(D=total,writeoff=rate,rule=r['rule'],share=r['share'],
                                    fails_corridor=max(max(v['x_negative'],v['z_negative'])
                                                       for v in cases.values()),
                                    any_rebate=max(v['rebate'] for v in cases.values()),**diff)))
    archive.save(out/'histories.csv',rows)
    archive.save(out/'contrast.csv',pairs)
    print('Signed rule check',len(rows),'cases',len(pairs),'pairs',
          'flags (below gross baseline, below net baseline, rebates)',
          [sum(r[k] for r in rows) for k in ('x_negative','z_negative','rebate')])


if __name__=='__main__':
    if not __debug__: raise RuntimeError('Enable assertions')
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',type=Path,default=ROOT/'levy')
    run(cli.parse_args().out)
