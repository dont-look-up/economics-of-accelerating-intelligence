"""Cross-check via monotone step enclosures, no solver imports."""
import math,csv,sys
from pathlib import Path
src=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'research-innovation'
def table(name):
    with (src/f'synthetic_{name}.csv').open() as stream:return list(csv.DictReader(stream))

def bounds(q,F,tau,L,mu,side,N=4096):
    # At delayed offsets use left (lower) or right (upper) endpoint.
    h=1/N
    w=-math.expm1(-mu*h)
    K=1.
    x=[1.]
    for i in range(25*N):
        target=min(F,x[max(0,i-L*N+side)]**q)
        cap=K+w*(target-K)
        prop=.4*x[max(0,i-tau*N+side)]**1.5
        x.append(x[-1]+h*min(prop,.2*(cap if side else K)))
        K=cap
    return x,K

rows=table('paths')
assert len(rows)==144
widths=[]
for r in rows:
    if float(r['t'])!=25:continue
    q,F,tau,L,mu=tuple(map(float,[r[k] for k in ('q','F','tau','L','mu')]))
    sides=[bounds(q,F,int(tau),int(L),mu,s) for s in (0,1)]
    (a,c),(b,d)=sides
    assert a[-1]-1e-10<=float(r['x'])<=b[-1]+1e-10
    assert c-1e-10<=float(r['K'])<=d+1e-10
    widths.append(math.log(b[-1]/a[-1]))
    if (q,tau,L,mu)==(1.25,1,2,1):
        print('F',F,'x25 bracket',a[-1],b[-1],'x10 bracket',a[40960],b[40960])
        print('annual log change x100',100*math.log(a[-1]/b[-4097]),100*math.log(b[-1]/a[-4097]))
print(len(widths),'cases; greatest log bracket width',max(widths))
print('max RK refinement',max(float(r['diff24_48']) for r in rows if r['t']=='25'))
print('max smooth gap',max(abs(float(r['smooth_gap25'])) for r in table('equivalence')))
root_errors=[]
for r in table('asymptotes'):
    if r['F']!='inf':continue
    L,mu,z=map(float,[r[k] for k in ('L','mu','observed')])
    # Positive-root residual divided by lower bound on derivative
    root_errors.append(abs(z*(z+mu)-mu*.2*math.exp(-z*L))/mu)
print('root distance upper bounds',root_errors)

def midpoint(q,tau,L,mu,F,N=512):
    # Frozen midpoint frontier and exact K update; x by midpoint.
    dt=1/N
    w=-math.expm1(-mu*dt)
    mid=-math.expm1(-mu*dt/2)
    x=[1.]
    K=1.
    for i in range(25*N):
        def hist(lag):
            j=i-lag*N
            if j<0:return 1.
            return .5*(x[j]+x[j+1])
        y=hist(L)**q
        U=((1-F**-4)*y**-4+F**-4)**(-.25)
        x.append(x[-1]+dt*min(.4*hist(tau)**1.5,.2*(K+mid*(U-K))))
        K+=w*(U-K)
    return x

for n in (256,512):
    differences=[[],[]]
    for r in table('equivalence'):
        q,tau,L,mu=float(r['q']),int(r['tau']),int(r['L']),float(r['mu'])
        x=midpoint(q,tau,L,mu,math.inf,n)
        for j,t in enumerate([25,25-L]):
            F=2*x[t*n]**q
            y=midpoint(q,tau,L,mu,F,n)
            differences[j].append(math.log(x[-1]/y[-1]))
    print('midpoint',n,'max smooth gaps (implemented cap, delayed cap)',*[max(d) for d in differences])
