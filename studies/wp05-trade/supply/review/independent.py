"""WP05 T5. Independent reconstruction. Use Python 3.10+ with assertions."""
from csv import DictReader
from decimal import Decimal,localcontext
from fractions import Fraction as Q
from itertools import combinations,product
from math import isqrt
from pathlib import Path
import sys

BASE=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]
YEARS=(2023,2024,2025)
E=Q(1,20)    # half a last unit in EUR millions, first and fourth tables
Z=Q(1,2000)  # half a EUR thousand in EUR millions
if not __debug__:raise RuntimeError('Assertions required')


def read(table,key='year'):
    with (BASE/'data'/(table+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        rows=list(DictReader(f))
    data={(int(r[key]) if key=='year' else r[key]):
          {k:Q(s) for k,s in r.items() if k not in [key,'source','tsmc_accelerator_label']} for r in rows}
    assert len(data)==len(rows)
    return data


def fmt(x):
    if not isinstance(x,Q):return str(x)
    with localcontext() as c:
        c.prec=50
        return ('%.0f'%x if x.denominator==1 else
                format(Decimal(x.numerator)/Decimal(x.denominator),'.8f').rstrip('0').rstrip('.'))


def out(*fields):
    print(' | '.join(map(fmt,fields)))


def gap(x,half):
    return fmt(x)+(' exact' if x==0 else ' rounded' if abs(x)<=half else ' outside')


def recognition():
    a=read('associate')
    z=read('counterparty')
    cols='proportionate_income policy_alignment basis_adjustment intercompany_elimination recognized_income dividend_received'.split()
    bal='advance loans investment receivable payable accrual'.split()
    out('EUR m. Flows in order',*cols)
    out('Stock changes in order',*bal)
    for t in YEARS:
        r={k.removesuffix('_eurm'):v for k,v in a[t].items()}
        c={k.removesuffix('_eurk'):v/1000 for k,v in z[t].items()}
        h=r['ownership_pct']/100
        p,y,d=r['proportionate_income'],r['recognized_income'],r['dividend_received']
        n=r['lagged_net_income']
        bridge=p+sum(r[k] for k in cols[1:4])-y
        out(t,'share minus prediction, bridge, dividend less paid or due',
            gap(p-h*n,E*(1+h)),gap(bridge,5*E),
            gap(d-c['paid_to_asml'],E+Z),gap(d-c['payable_to_asml'],E+Z))
        out(t,'ownership rounded, implied share %, lagged sales less GmbH sales, lagged profit less holding profit',
            (h-Z)*(n-E)<=p+E and (h+Z)*(n+E)>=p-E,100*p/n,
            gap(r['lagged_sales']-c['gmbh_revenue'],E+Z),gap(n-c['holding_profit'],E+Z))
        out(t,'per 100 purchases',*[100*r[k]/r['purchases'] for k in cols])
        if t>2023:
            prior=a[t-1]['investment_eurm']
            residue=r['investment']-prior-y-r['oci_share']+d
            settlement=c['paid_to_asml']-z[t-1]['payable_to_asml_eurk']/1000
            out(t,'roll-forward residue, settlement less prior due',gap(residue,5*E),gap(settlement,2*Z))
    for u,t in combinations(YEARS,2):
        i,j=a[u],a[t]
        b0,b1=i['purchases_eurm'],j['purchases_eurm']
        def change(k):return j[k+'_eurm']-i[k+'_eurm']
        dp=change(cols[0])
        assert abs(dp)>2*E
        out(u,t,'flow changes',*map(change,cols),'purchases',b1-b0,'survival %',100*change(cols[4])/dp)
        out(u,t,'per 100 changes',*[100*(j[k+'_eurm']/b1-i[k+'_eurm']/b0) for k in cols])
        out(u,t,'balance changes',*map(change,bal),'assets sum change',sum(map(change,bal[:4])),
            'obligations sum change',sum(map(change,bal[4:])))
        for k in [cols[0],cols[4],cols[5]]:
            x,y=i[k+'_eurm'],j[k+'_eurm']
            assert ((y-E)/(b1+E)>(x+E)/(b0-E) or (y+E)/(b1-E)<(x-E)/(b0+E))


def location():
    r=read('regions','region')
    g=read('groups')
    a=read('associate')
    cells={k:[k] for k in r if k!='Total'}
    pair=['Taiwan','South Korea']
    cells['pair']=pair
    def value(t,key='Total',what='sales'):
        return sum(r[k][f'{what}_{t}_eurm'] for k in cells.get(key,[key]))
    for t in YEARS:
        h=g[t]
        for w in ('assets','sales'):
            assert sum(value(t,k,w) for k in r if k!='Total')==value(t,'Total',w)
        assert value(t)==h['asml_sales_eurm']
        out(t,'operating % ASML, ZEISS, TSMC, investee net %, HPC sales %',
            100*h['asml_operating_income_eurm']/value(t),100*h['zeiss_ebit_eurk']/h['zeiss_revenue_eurk'],
            100*h['tsmc_operating_income_twdm']/h['tsmc_net_revenue_twdm'],
            100*a[t]['lagged_net_income_eurm']/a[t]['lagged_sales_eurm'],
            100*h['tsmc_hpc_twdm']/h['tsmc_net_revenue_twdm'])
        for cell in ('pair','China'):
            out(t,cell,'sales and assets %',100*value(t,cell)/value(t),
                100*value(t,cell,'assets')/value(t,'Total','assets'))
    out('Omissions',*cells)
    for u,t in combinations(YEARS,2):
        G=value(t)-value(u)
        out(u,t,'growth, leave-out growth',G,*[G-value(t,k)+value(u,k) for k in cells])
        for key in ('pair','China'):
            B=value(t,key)
            delta=B-value(u,key)
            out(u,t,key,'minimum net haircut, end year or both years',G/B,G/delta if delta>=G else 'infeasible')


def gain(pos,neg,d):
    """Maximum favourable minus adverse income. Each tuple is (sales low, high, total cost)."""
    a,A,c=pos
    b,B,C=neg
    assert 2*A<c and 2*B<C and min(a,b)>0
    # Vertices of the unit square cut by |margin difference| <= d.
    points={(0,0),(1,1),(0,d),(d,0),(1,1-d),(1-d,1)}
    no_loss=max(x*A-y*b for x,y in points)
    # With losses, adverse loss rate u gives positive yield u*min(B,C/(1+u)).
    # The other activity's best response has loss rate max(u-d,0) at sales a.
    # Relax the latter activity's cost cap, then verify it at the optimum.
    l,h=C/B-1,C/b-1
    assert l>=1
    def best(u):
        return u*(min(B,C/(1+u))-a)
    u=max((Q(0),l,h),key=best)
    intercept=best(u)
    ceiling=intercept
    if (1+l)**2<C/a<(1+h)**2:
        scale=10**18
        v=Q(isqrt((C*scale**2)//a),scale)
        assert v*v<=C/a<(v+Q(1,scale))**2
        ceiling=max(intercept,C+a-2*a*v)
        if best(v-1)>intercept:
            u=v-1
            intercept=best(u)
    # Mixed-sign candidates never exceed d*max(A,B) (attainable).
    observed=max(no_loss,d*B)
    if u>=d and (1+u-d)*a<=c:
        observed=max(observed,intercept+a*d)
    upper=max(no_loss,d*B,ceiling+a*d)
    # A positive witness and an upper bound for every possible rate.
    assert 0<=upper-observed<Q(1,10**9) and fmt(upper)==fmt(observed)
    return no_loss,observed,ceiling


def downstream():
    rows=read('groups')
    g0,g1=rows[2024],rows[2025]
    r,s=(v['tsmc_net_revenue_twdm'] for v in [g0,g1])
    p,q=(v['tsmc_operating_income_twdm'] for v in [g0,g1])
    c,C=r-p,s-q
    out('NT$ m. Operating growth and half',q-p,(q-p)/2)
    for year,g in zip((2024,2025),(g0,g1)):
        T=g['tsmc_net_revenue_twdm']
        P=g['tsmc_operating_income_twdm']
        o=max(Q(0),g['tsmc_other_operating_net_twdm'])
        out(year,'upper income at 20%, half profit less expense-free upper and credit upper',
            T/5,P/2-T/5,P/2-T/5-o)
    for name,i,j,k,l in [('wide',10,20,10,20),('narrow',13,17,17,20),('example',15,15,18,18)]:
        early=(r*i/100,r*j/100,c)
        late=(s*k/100,s*l/100,C)
        assert early[1]<p and late[1]<q
        out(name,'level bounds allowing losses, 2024 then 2025',early[0]-c,early[1],late[0]-C,late[1])
        for d in map(Q,('0','.1','.25','1')):
            ub,u,cap=gain(late,early,d)
            lb,m,_=gain(early,late,d)
            out(name,'d',d,'nonnegative, then losses',-lb,ub,-m,u)
            if d in [0,1]:
                # The no-loss upper is affine in d and dominates both affine
                # upper limits on the additional loss cases at both endpoints.
                assert ub>=max(cap+late[0]*d,early[1]*d)
        base=gain(late,early,Q(0))[0]
        for G in [(q-p)/2,q-p]:
            d=max(Q(0),(G-base)/(late[1]-base))
            assert d<=1 and gain(late,early,d)[0]>=G
            if d>0:assert gain(late,early,d)[0]==G
            out(name,'minimum cap for',G,d)


def contracts():
    # Normalised one block, relative to the original purchase.
    x=10
    for theta,rho,alpha,m,redeploy in product([Q(0),Q('.249')],[0,Q('.5'),1],[0,1],[0,10],[0,1]):
        burden=x*(1-rho-theta*alpha)
        assert -burden-rho*x+(1-theta)*alpha*x+(1-alpha)*x==0
        edge=burden-theta*m*(1-redeploy)
        if alpha==1 and redeploy==0 and rho!=1:
            out('synthetic',theta,rho,alpha,m,'critical premium with no redeployment',edge,'gain at 6',edge-6)
        for z,F in product([Q(1),Q('.5'),Q('.1')],[0,1]):
            premium=edge-F/z
            keep=-x+rho*x+theta*(m+alpha*x)
            swap=(1-z)*keep+z*(-premium+theta*redeploy*m)-F
            assert swap==keep
            assert z*(edge-6)-F==z*(premium-6)
            # If the unit cannot arrive, both outside options forgo its stake.
            V=20
            assert z*(-(V-F/z)+theta*redeploy*m)-F==z*(-V+theta*redeploy*m)
        assert max(0,0*(edge-6)-1)==0
    out('Passed exact flow, capacity, tie and zero-option checks.')


if __name__=='__main__':
    recognition()
    location()
    downstream()
    contracts()
