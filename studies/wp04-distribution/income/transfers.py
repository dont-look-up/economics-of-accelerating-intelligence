"""Budget-balanced compensation with endogenous industry sales and fixed wages.

Exploratory following the basket results. Check all 120 allocations. Growth
thresholds use decimal logs. b = integer/20, epsilon=1.5 signs are also
bracketed with exact rational powers in verify.py.
"""
from decimal import Decimal as D,localcontext
from baskets import ORDERS,BASKETS,name
from transport import LAB,DIRECT,PENSION,write


def transfer(markup,b,order):
    p=D(markup)*D('.0055')
    shares=[D(i)/20 for i in b]
    old=[]
    new=[]
    for l,j in zip(LAB,order):
        a=D(DIRECT[j])+D('.4')*PENSION[j]
        old.append(D('.008')*l+D('.0008')*a)
        new.append(D('.0042')*l+(p-D('.55'))*D('.004')*a)
    alpha=sum(new)
    d0=1-sum(s*x for s,x in zip(shares,old))
    d1=1-sum(s*x/p for s,x in zip(shares,new))
    target=[p**s*x for s,x in zip(shares,old)]
    w=[1-alpha*s/p for s in shares]
    assert min(w)>0 and d0>0 and d1>0
    cost=sum(c*v for c,v in zip(target,w))
    # Foreign orders F need to exceed three distinct thresholds:
    # total schedule, naive frozen-output test, consistent foreign schedule.
    thresholds=[sum(target)/alpha,sum(target)*d1/(alpha*d0),cost/(alpha*d0)]
    out={}
    for key,f in zip(('total','frozen','balanced'),thresholds):
        out[key+'_epsilon']=f'{-f.ln()/p.ln():.12f}'
        out[key+'_slack_pct']=f'{100*(p**D("-1.5")/f-1):.10f}'
    return out


def results():
    with localcontext() as ctx:
        ctx.prec=50
        for m in (125,150):
            for lab,b in BASKETS.items():
                for i,order in enumerate(ORDERS):
                    yield dict(markup=m,baskets=lab,order=name(i),**transfer(m,b,order))


def main():
    values=list(results())
    write('transfers',values)
    for m in (125,150):
        for b in BASKETS:
            r=[v for v in values if v['markup']==m and v['baskets']==b]
            assert len(r)==120
            def gap(v):
                return D(v['balanced_epsilon'])-D(v['frozen_epsilon'])
            low,high=min(r,key=gap),max(r,key=gap)
            eps=[D(v['balanced_epsilon']) for v in r]
            print(m,b,'required elasticity',min(eps),max(eps),
                  'permits compensation',*[sum(D(x[k+'_slack_pct'])>=0 for x in r) for k in
                                           ('total','frozen','balanced')],
                  'errors',sum(D(x['frozen_slack_pct'])*D(x['balanced_slack_pct'])<0 for x in r),
                  'max gaps',low['order'],gap(low),high['order'],gap(high))
            if m==125 and b!='common':
                print(low,high)


if __name__=='__main__':
    main()
