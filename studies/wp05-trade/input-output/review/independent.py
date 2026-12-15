"""Independent ICIO check from the two compressed sector extracts.

Usage: python3 -B independent.py [path/to/study/root]
No primary module is imported. All brackets conditional on the integer extracts.
"""
from pathlib import Path
from functools import lru_cache
from hashlib import sha256
import sys
import csv
import math

S = 10**26
ONE = (S,S)
ZERO = (0,0)
POINTS = [0,1,2,4,8,12]
FIN = ('HFCE','NPISH','GGFC','GFCF','INVNT','DPABR')
FAMILIES = ('pay','people')
PARTS = ('direct','otherUS','foreign')
GROUPS = {'direct':(0,),'otherUS':(1,),'US':(0,1),'foreign':(2,),'covered':(0,1,2)}
ROOT = Path(sys.argv[1]) if len(sys.argv)==2 else Path(__file__).resolve().parent.parent


def bounded(n,d):
    """Interval containing n/d, in units 1/S."""
    assert d>0
    return n*S//d,-((-n*S)//d)


def plus(x,y):
    return x[0]+y[0],x[1]+y[1]


def minus(x,y):
    return x[0]-y[1],x[1]-y[0]


def over(x,d):
    assert d>0
    return x[0]//d,-((-x[1])//d)


def times(x,m):
    return (m*x[0],m*x[1]) if m>=0 else (m*x[1],m*x[0])


def prod(x,y):
    p=[s*t for s in x for t in y]
    return over((min(p),max(p)),S)


def inv(x):
    assert x[0]>0
    return S*S//x[1],-((-S*S)//x[0])


def sqrt_bound(a,b):
    """Enclose the geometric midpoint. Inputs are already scaled."""
    u=math.isqrt(a[0]*b[0])
    v=math.isqrt(a[1]*b[1])
    return u,v+int(v*v!=a[1]*b[1])


def ssum(seq):
    a=b=0
    for x,y in seq:
        a+=x
        b+=y
    return a,b


@lru_cache(maxsize=None)
def rate(p):
    """Enclose log(1/p) with 2 atanh((1-p)/(1+p)); nonnegative terms."""
    assert 0<p[0]<=p[1]<=S
    z=prod(minus(ONE,p),inv(plus(ONE,p)))
    assert z[1]*2<S*2 and z[0]>=0
    z2=prod(z,z)
    term=z
    total=ZERO
    for k in range(57):
        total=plus(total,over(term,2*k+1))
        term=prod(term,z2)
    tail=over(prod(term,inv(minus(ONE,z2))),115)
    return times((total[0],total[1]+tail[1]),2)


def trial(matrix, vectors):
    """Gaussian elimination with pivoting, several columns at once."""
    n=len(matrix)
    a=[[float(z) for z in row]+[float(b[i]) for b in vectors]
       for i,row in enumerate(matrix)]
    for j in range(n):
        k=max(range(j,n),key=lambda i:abs(a[i][j]))
        a[j],a[k]=a[k],a[j]
        piv=a[j][j]
        assert piv
        a[j][j:]=[x/piv for x in a[j][j:]]
        for i in range(j+1,n):
            t=a[i][j]
            if t:
                a[i][j:]=[x-t*y for x,y in zip(a[i][j:],a[j][j:])]
    for i in range(n-1,-1,-1):
        for j in range(i+1,n):
            t=a[i][j]
            if t:
                a[i][n:]=[x-t*y for x,y in zip(a[i][n:],a[j][n:])]
    return [list(v) for v in zip(*(r[n:] for r in a))]


def certified(M, vectors):
    """M=diag(X)-Z^T is diagonally dominant by rows and is a Z matrix."""
    gap=[sum(r) for r in M]
    assert min(gap)>0 and all(t<=0 for i,r in enumerate(M) for j,t in enumerate(r) if i!=j)
    scaled=[[round(z*S) for z in col] for col in trial(M,vectors)]
    def defects():
        return [[S*q-sum(t*a for t,a in zip(r,z)) for q,r in zip(b,M)]
                for b,z in zip(vectors,scaled)]
    # Apply one residual correction. Soundness only uses the final exact residual.
    delta=trial(M,defects())
    scaled=[[a+round(u) for a,u in zip(z,d)] for z,d in zip(scaled,delta)]
    ans=[]
    radii=[]
    for z,d in zip(scaled,defects()):
        e=max((abs(t)+g-1)//g for t,g in zip(d,gap))
        radii.append(e)
        ans.append([(max(0,a-e),a+e) for a in z])
    assert all(v>=0 for row in vectors for v in row)
    assert all(0<=l<=h for row in ans for l,h in row)
    return ans,radii


def sign(x):
    return (x[0]>0)-(x[1]<0)


def locate(coefs, p):
    """Enclose all sign changes on [0,12]. The endpoint weights are p^(-sigma)."""
    assert len(coefs)==len(p)>0
    if all(t==ZERO for t in coefs):
        return 'identically zero',[],0
    if all(v==p[0] for v in p) and sign(ssum(coefs)):
        return 'constant sign '+str(sign(ssum(coefs))),[],1
    deriv=[prod(c,rate(q)) for c,q in zip(coefs,p)]
    def inner(c,e):
        return ssum(prod(x,y) for x,y in zip(c,e))
    def mid(a,b):
        return [sqrt_bound(x,y) for x,y in zip(a,b)]
    e0=[ONE]*len(p)
    e12=e0
    pinv=[inv(v) for v in p]
    for _ in range(12):
        e12=[prod(x,y) for x,y in zip(e12,pinv)]
    roots=[]
    cells=0
    def visit(l,r,el,er,depth):
        nonlocal cells
        cells+=1
        whole=[(x[0],y[1]) for x,y in zip(el,er)]
        if sign(inner(coefs,whole)):
            return
        sl=sign(inner(coefs,el))
        sr=sign(inner(coefs,er))
        d=sign(inner(deriv,whole))
        if d and sl and sr:
            if sl==sr:
                return
            assert (sr-sl)*d>0
            while r-l>1e-9:
                m=(l+r)/2
                em=mid(el,er)
                sm=sign(inner(coefs,em))
                assert sm, ('root touches a dyadic test point',m)
                if sl==sm:
                    el,l=em,m
                else:
                    er,r=em,m
            roots.append((l,r,sl,sr))
            return
        assert depth<45,('unresolved interval',l,r)
        m=(l+r)/2
        em=mid(el,er)
        visit(l,m,el,em,depth+1)
        visit(m,r,em,er,depth+1)
    visit(0.,12.,e0,e12,0)
    s0=sign(inner(coefs,e0))
    s12=sign(inner(coefs,e12))
    assert s0 and s12 and s12==s0*(-1)**len(roots)
    return f'{s0} to {s12}',roots,cells


def tests():
    assert locate([ZERO,ZERO],[ONE,ONE])[0]=='identically zero'
    assert locate([ONE,minus(ZERO,bounded(1,2))],[bounded(4,5)]*2)[0]=='constant sign 1'
    assert rate(ONE)==ZERO
    assert sqrt_bound(bounded(2,1),bounded(8,1))==bounded(4,1)
    # Two interior roots with positive values at both boundaries.
    status,pairs,n=locate([bounded(9,2),bounded(-9,2),ONE],[ONE,bounded(1,2),bounded(1,4)])
    assert len(pairs)==2 and status=='1 to 1'
    for (l,r,sl,sr),t in zip(pairs,[1.5,3.]):
        assert l<math.log2(t)<r and sl==-sr and r-l<=1e-9
    # A simple cycle, checked against the inverse by hand.
    vals,_=certified([[6,-3],[-1,5]],[[2,0],[0,3]])
    for (lo,hi),q in zip(vals[0]+vals[1],[10,2,9,18]):
        assert lo*27<=q*S<=hi*27
    print('synthetic checks pass')


def data(year):
    base=ROOT/'data'/str(year)
    def read(name):
        with (base/(name+'.csv')).open(encoding='utf8',newline='') as f:
            return list(csv.DictReader(f))
    r=read('accounts')
    labels=[z['node'] for z in r]
    assert len(labels)==len(set(labels))==243
    x=[int(z['out']) for z in r]
    assert min(x)>0
    zs=[v for s in 'EMR' for v in read('z_'+s)]
    index={v['supplier']:v for v in zs}
    assert len(zs)==len(index)==243
    z=[[int(index[i][j]) for j in labels] for i in labels]
    assert min(min(v) for v in z)>=0
    usa={v['supplier']+'_E':int(v['USA']) for v in read('investment')}
    assert len(usa)==81 and min(usa.values())>=0 and set(usa)=={k for k in labels if k.endswith('_E')}
    f=[usa.get(key,0) for key in labels]
    assert sum(f)>0
    va=[int(t['va']) for t in r]
    tax=[int(t['tls']) for t in r]
    residue=[int(t['cost_gap']) for t in r]
    for j,t in enumerate(r):
        assert sum(z[j])+sum(int(t[k]) for k in FIN)+int(t['sales_gap'])==x[j]
        assert sum(s[j] for s in z)+va[j]+tax[j]+residue[j]==x[j]
    pay=[int(t['pay_usd100k'])*1000 if t['pay_usd100k'] else None for t in r]
    emp=[int(t['emp_100'])*1000000 if t['emp_100'] else None for t in r]
    assert sum(t is None for t in pay)==3 and sum(t is None for t in emp)==39
    assert all(pay[i] and emp[i] for i,key in enumerate(labels) if key=='USA_E')
    return labels,x,z,va,tax,residue,pay,emp,f


def vmean(i):
    return (i[0]+i[1])/(2*S)


def run(year):
    name,x,z,va,tax,err,c,n,f=data(year)
    N=len(x)
    k=name.index('USA_E')
    r=[i for i in range(N) if f[i]>0]
    dom=[i for i in range(N) if name[i].startswith('USA_')]
    assert len(dom)==3
    A=[[v/y for v,y in zip(row,x)] for row in z]
    M=[[x[i]*(i==j)-z[j][i] for j in range(N)] for i in range(N)]
    test=max(1-sum(row)/x[i] for i,row in enumerate(M))
    assert test<1
    print(year,'areas',N//3,'suppliers',len(r),f'share_USA={f[k]/sum(f):.11f}',f'column_bound={test:.11f}')
    # Integer numerator in the units of the original output row.
    Y=[]
    for family in (c,n):
        for mode in range(3):
            def keep(i):
                return i==k if mode==0 else (i in dom and i!=k if mode==1 else i not in dom)
            Y.append([v if keep(i) and v is not None else 0 for i,v in enumerate(family)])
    dual,radii=certified(M,Y)
    assert max(radii)<10**5
    print('certified_max_error_in_1e-26_units',max(radii))
    price=[minus(ONE,over(t,5)) for t in dual[0]]
    assert all(0<lo<=hi<=S for lo,hi in price)
    p=list(map(vmean,price))
    # A second route to prices via direct costs and a geometric series.
    cost=[(va[i]+tax[i]+err[i]-(c[k]/5 if i==k else 0))/x[i] for i in range(N)]
    d=[1.]*N
    AT=list(zip(*A))
    for _ in range(2000):
        new=[v+math.sumprod(q,d) if hasattr(math,'sumprod') else v+math.fsum(a*b for a,b in zip(q,d))
             for q,v in zip(AT,cost)]
        if max(abs(a-b) for a,b in zip(new,d))<1e-15:
            break
        d=new
    assert max(abs(a-b) for a,b in zip(new,p))<1e-12
    print(f"price_USA_E={p[k]:.11f}",f"min_price={min(p):.11f}",f"max_price={max(p):.11f}")
    F=sum(f)
    weights=[v/F for v in f]
    def exposure(group,m):
        subset=[j+3*m for j in GROUPS[group]]
        e=[ssum(dual[j][i] for j in subset) for i in range(N)]
        benchmark=over(ssum(times(t,u) for t,u in zip(e,f)),F)
        post=[minus(t,over(dual[3*m][i],5)) if (3*m) in subset else t for i,t in enumerate(e)]
        coef=[times(minus(post[i],prod(benchmark,price[i])),f[i]) for i in r]
        return benchmark,post,coef
    roots=[]
    primary={}
    for m,family in enumerate(FAMILIES):
        for group in GROUPS:
            B,L,g=exposure(group,m)
            primary[family,group]=(B,L)
            msg,cuts,cells=locate(g,[price[i] for i in r])
            vals=' '.join(f'{a:.10f}..{b:.10f}' for a,b,_,_ in cuts)
            print(family,group,f'base={vmean(B):.11f}',msg,'cells',cells,'crossings',len(cuts),*([vals] if vals else []))
            roots+=[(family,group,u,v) for u,v,_,_ in cuts]

    def final(sigma):
        d=[f[i]*p[i]**(-sigma) for i in range(N)]
        cost=math.fsum(q*t for q,t in zip(d,p))
        return [v/cost for v in d]
    def dot(a,b):
        return math.fsum(t*v for t,v in zip(a,b))
    T=[[float(i==j)-a for j,a in enumerate(row)] for i,row in enumerate(A)]
    scores=sorted(POINTS+[(a+b)*.5 for _,_,a,b in roots])
    quantities=[weights]+[final(sig) for sig in scores]
    assert max(abs(f-b/dot(weights,p)) for f,b in zip(quantities[1],weights))<1e-13
    assert max(abs(f*y-b) for f,y,b in zip(quantities[2] if scores[1]==1 else final(1),p,weights))<1e-13
    output=trial(T,quantities)
    discrepancy=max(abs(dot(v,q)-k0) for q,h in zip(output,quantities) for v,k0 in zip(T,h))
    assert discrepancy<1e-12
    assert min(min(y) for y in output)>-1e-14
    extra=lambda i: c[k]/5 if i==k else 0
    def account(g,t,q,new):
        hit=[a+3*t for a in GROUPS[g]]
        return math.fsum(Y[a][i]*u/x[i]*(.8 if new and i==k else 1)
                         for i,u in enumerate(q) for a in hit)
    def balance(v,delta):
        return [(w-delta*extra(i))/x[i] for i,w in enumerate(v)]
    old=output[0]
    baseline={(t,g):account(g,t,old,False) for t in range(2) for g in GROUPS}
    for (t,g),value in baseline.items():
        assert abs(vmean(primary[FAMILIES[t],g][0])-value)<1e-10
    other=[(a+b)/xx for a,b,xx in zip(tax,err,x)]
    oldva=dot(balance(va,False),old)
    assert abs(oldva+dot(other,old)-1)<1e-12
    print('sigma P dOutput dVA dTaxesResidual',*(m+'_'+g for m in FAMILIES for g in GROUPS))
    for sigma,q,y in zip(scores,quantities[1:],output[1:]):
        VA=dot(balance(va,True),y)
        spending=dot(q,p)
        assert abs(VA+dot(other,y)-spending)<1e-12 and abs(spending-1)<1e-12
        P=(math.exp(dot(weights,[math.log(v) for v in p])) if sigma==1
           else dot(weights,[v**(1-sigma) for v in p])**(1/(1-sigma)))
        assert max(abs(u-v*w**(-sigma)*P**(sigma-1)) for u,v,w in zip(q,weights,p))<1e-12
        vals=[]
        for t,m in enumerate(FAMILIES):
            for g in GROUPS:
                val=account(g,t,y,True)
                prediction=dot([vmean(z0) for z0 in primary[m,g][1]],q)
                assert abs(val-prediction)<1e-10
                delta=val-baseline[t,g]
                for a0,b0,l,h in roots:
                    if (a0,b0)==(m,g) and l<=sigma<=h:
                        assert abs(delta)<1e-7
                vals.append(delta)
        for j in (0,5):
            assert abs(vals[j]+vals[j+1]-vals[j+2])<1e-10
            assert abs(vals[j+2]+vals[j+3]-vals[j+4])<1e-10
        if sigma in POINTS:
            print(sigma,*(f'{v:.11f}' for v in [P,sum(y)-sum(old),VA-oldva,
                                                    dot(other,y)-dot(other,old),*vals]))
    print('dual, quantity and cost checks pass')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    assert sha256((ROOT/'design.md').read_bytes()).hexdigest()=='37509366a523876cb2b0a4afb40d3ecee0a4af9815524e93e4121445e65a91cd'
    count=0
    for line in (ROOT/'DATA.sha256').read_text().splitlines():
        digest,f=line.split(maxsplit=1)
        assert sha256((ROOT/f).read_bytes()).hexdigest()==digest,f
        count+=1
    assert count==14
    tests()
    for year in (2022,2019):
        run(year)
