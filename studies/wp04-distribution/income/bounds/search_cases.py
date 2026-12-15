"""Deterministic search for boundaries of the common-order result."""
from itertools import permutations,combinations_with_replacement,product,combinations
from fractions import Fraction as F

def paths(n):
    return tuple(permutations(range(n)))

def example(n,a,h):
    """A,H are 0/1 row masks. Try all pure and a finite grid of mixed pairs."""
    ps=paths(n)
    cells=[tuple(sum((mask[i]>>j)&1 for i,j in enumerate(p)) for mask in (a,h)) for p in ps]
    if any(2*x>=n and 2*y>n for x,y in cells):return
    if max(x+y for x,y in cells)<=n:return
    for i,j in combinations(range(len(ps)),2):
        for k in range(1,12):
            x,y=(k*u+(12-k)*v for u,v in zip(cells[i],cells[j]))
            if x>=6*n and y>6*n:
                return a,h,ps[i],ps[j],k,x,y,cells

def local(n):
    z=(1<<n)-1
    # A,H can be a prefix and suffix in a row-specific common order iff disjoint or cover.
    rows=[(x,y) for x in range(z+1) for y in range(z+1) if not x&y or x|y==z]
    for r in combinations_with_replacement(rows,n):
        a,h=zip(*r)
        m=example(n,a,h)
        if m:return m

def stairs(n):
    z=(1<<n)-1
    # x and y are individually additive, but their labor and portfolio rankings may cross.
    A=[tuple((1<<k)-1 for k in reversed(c)) for c in combinations_with_replacement(range(n+1),n)]
    H=[h for h in product(range(z+1),repeat=n)
       if all(((x&y) in (x,y)) for x,y in combinations(h,2))]
    for a in A:
        for h in H:
            m=example(n,a,h)
            if m:return m

def midst(z):
    a=sorted(z)
    return a[(len(a)-1)//2]+a[len(a)//2]

def even_case():
    n=4
    ps=paths(n)
    for u in combinations_with_replacement(range(4),n):
        for v in combinations_with_replacement(range(4),n):
            if u[0] or v[0] or u[-1]==0 or v[-1]==0:continue
            for p,q in product(range(1,5),repeat=2):
                states=[tuple((tuple(1+l*u[i]+r*v[j] for i,j in enumerate(order)))
                              for l,r in ((p,1),(1,q))) for order in ps]
                best=max(F(midst(y),midst(x)) for x,y in states)
                for i,j in combinations(range(len(ps)),2):
                    x,y=(a+b for a,b in zip(states[i],states[j]))
                    val=F(midst(y),midst(x))
                    if val>best:
                        return u,v,p,q,ps[i],ps[j],states[i],states[j],val,best

if __name__=='__main__':
    print('row-specific order',local(3),flush=True)
    print('both axes change order',stairs(3),flush=True)
    print('averaged middle ranks',even_case(),flush=True)
