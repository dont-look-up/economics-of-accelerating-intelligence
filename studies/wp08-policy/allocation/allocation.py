"""Robust allocations for the annual ledger.

All inequalities and certificates use rational arithmetic. Algebraic roots are
enclosed using integer square roots. No optimizer or floating point tolerance
is needed for comparisons of feasibility.
"""
from fractions import Fraction as R
from itertools import combinations
from functools import lru_cache
from math import isqrt
from algebra import ZERO, ONE, K, Quad, BASE, loss, reduced

X, Y = (loss(BASE[i]) for i in (35, 61))
SWITCH = -Y.right.b / Y.right.a - K
FLOOR, BREAK, OPEN = Y(K), X(SWITCH), X(ONE)
WIDTH = R(1, 10**14)
D = 10**22


def dot(a,b):
    return sum(x*y for x,y in zip(a,b))


def root_boxes(q):
    """Closed enclosures of all distinct real roots of a nonzero polynomial."""
    a,b,c = q.a, q.b, q.c
    if a==0:
        if b:
            yield (-c/b,-c/b)
        return
    d=b*b-4*a*c
    if d < 0:
        return
    if d == 0:
        yield (-b/(2*a),-b/(2*a))
        return
    n=isqrt(d.numerator*d.denominator*D*D)
    lo=R(n,D*d.denominator)
    hi=lo if lo*lo==d else R(n+1,D*d.denominator)
    for sign in (-1,1):
        yield tuple(sorted(((-b+sign*lo)/(2*a),(-b+sign*hi)/(2*a))))


def bound(rows, u):
    return max(p(u) for p in rows.values())


def knots(rows):
    return sorted({ZERO, ONE} | {k for p in rows.values()
                                 for k in (p.points if hasattr(p,'points') else (p.k,))})


def uniform(rows):
    """Between crossings the maximum is one concave piece.

    The lower certificate at a crossing uses the maximum of the endpoint
    minima of each row, valid throughout its enclosing box.
    """
    cuts=knots(rows)
    vals=[(bound(rows,u),u,bound(rows,u)) for u in cuts]
    for a,b in zip(cuts,cuts[1:]):
        pieces=sorted(set(p.branch(a) for p in rows.values()),
                      key=lambda q:(q.a,q.b,q.c))
        for p,q in combinations(pieces,2):
            for lo,hi in root_boxes(p-q):
                if hi<=a or lo>=b:
                    continue
                l,r=max(lo,a),min(hi,b)
                u=(l+r)/2
                lower=max(min(f(l),f(r)) for f in pieces)
                vals.append((bound(rows,u),u,lower))
    upper,u,_=min(vals)
    lower=min(v[2] for v in vals)
    assert ZERO<=upper-lower<WIDTH
    return u, lower, upper


def equalize(matrix):
    """Solve M x = v 1 with sum x = 1 for a square subgame."""
    n=len(matrix)
    rows=[list(row)+[-ONE,ZERO] for row in matrix]+[[ONE]*n+[ZERO,ONE]]
    for i in range(n+1):
        j=next((k for k in range(i,n+1) if rows[k][i]),None)
        if j is None:
            return None
        rows[i],rows[j]=rows[j],rows[i]
        rows[i]=[t/rows[i][i] for t in rows[i]]
        for k in range(n+1):
            if k!=i and rows[k][i]:
                rows[k]=[x-rows[k][i]*y for x,y in zip(rows[k],rows[i])]
    probabilities=tuple(row[-1] for row in rows[:-1])
    return (probabilities,rows[-1][-1]) if min(probabilities)>=0 else None


def game(rows):
    """Return a saddle certificate, not an optimizer's convergence flag.

    A probability vector over knots attains the upper bound. State weights
    attaining the same lower bound at each knot certify every other share
    by interval concavity. Raise an error if support search fails.
    """
    points=knots(rows)
    mat={i:tuple(p(x) for x in points) for i,p in rows.items()}
    # For this finite game drop redundant rows at the knots only.
    keep=[i for i,row in mat.items() if not any(
        (row!=other or j<i) and all(x<=y for x,y in zip(row,other))
        for j,other in mat.items())]
    for n in range(1,min(len(points),len(keep))+1):
        for js in combinations(range(len(points)),n):
            cols={i:tuple(row[j] for j in js) for i,row in mat.items()}
            for ix in combinations(keep,n):
                sub=[cols[i] for i in ix]
                plan=equalize(sub)
                if plan is None:
                    continue
                p,val=plan
                if any(dot(row,p)>val for row in cols.values()):
                    continue
                dual=equalize(list(zip(*sub)))
                if dual is None:
                    continue
                q,dual_val=dual
                if dual_val!=val:
                    continue
                if any(dot([mat[i][j] for i in ix],q)<val for j in range(len(points))):
                    continue
                return (val,{points[j]:w for j,w in zip(js,p) if w},
                        {i:w for i,w in zip(ix,q) if w})
    raise ArithmeticError('No matching saddle certificate')


def combination(x,y,w):
    return Quad(*(w*a+(1-w)*b for a,b in zip(vars(x).values(),vars(y).values())))


def floors(p,q,w,row):
    return tuple((combination(p.branch(a),q.branch(a),w)-row.branch(a)).minimum(a,b)
                 for a,b in [(ZERO,K),(K,ONE)])


@lru_cache(maxsize=1)
def two_states():
    """For every row exhibit an exact dominating combination of states 35 and 61."""
    assert X.k==0 and Y.k==K
    out=[]
    for i,z in enumerate(BASE):
        row=loss(z)
        assert row.k in (0,K)
        # No grid approximation of the objective. A single feasible witness suffices.
        for j in range(101):
            w=R(j,100)
            margins=floors(X,Y,w,row)
            if min(margins)>=0:
                out.append((i,w,*margins))
                break
        else:
            raise ArithmeticError(f'Uncovered row {i}')
    return tuple(out)


def derivative(q,x):
    return 2*q.a*x+q.b


@lru_cache(maxsize=1)
def shape():
    """Structural conditions for the two-state cap and finite-count results."""
    assert len(two_states())==64
    assert derivative(X.right,ONE)>0 and X.right.a<0
    assert Y.left.b<0 and not Y.left.a and Y.right.a<0
    assert X(K)<Y(K) and X(ONE)>Y(ONE)==0
    assert K<SWITCH<ONE and Y(SWITCH)==Y(K) and X(SWITCH)>Y(K)
    assert (Y(ZERO)-Y(K))*(X(ONE)-X(K))>Y(K)*(X(K)-X(ZERO))
    for a,b in [(ZERO,K),(K,ONE)]:
        p,q=X.branch(a),Y.branch(a)
        assert min(derivative(p-q,x) for x in (a,b))>0
        # Sign of d2Y/dX2 is the sign of this determinant.
        assert q.a*p.b-p.a*q.b<0
    return True


def cap_mix(L):
    """A feasible rational policy, and a lower bound using the outer share limit.

    Return the high share, its mass, lower and upper values, a weight on
    state 35 for the lower bound, and a certified outer share limit.
    """
    assert shape()
    if L<FLOOR:
        raise ValueError('No admissible district')
    if L<=BREAK:
        # Every admissible share is <= SWITCH. State 61 alone suffices.
        return K, ZERO, FLOOR, FLOOR, ZERO, SWITCH
    if L>=OPEN:
        lo=hi=ONE
    else:
        roots=list(root_boxes(X.right-Quad(ZERO,ZERO,L)))
        lo,hi=next((l,h) for l,h in roots if h>=SWITCH and l<=ONE)
        lo,hi=max(SWITCH,lo),min(ONE,hi)
    assert X(lo)<=L and Y(lo)<=L
    assert hi==ONE or X(hi)>=L
    mass=(Y(K)-X(K))/(X(lo)-Y(lo)+Y(K)-X(K))
    upper=(1-mass)*Y(K)+mass*Y(lo)
    assert upper==(1-mass)*X(K)+mass*X(lo)
    weight=(Y(K)-Y(hi))/(X(hi)-X(K)+Y(K)-Y(hi))
    lower=weight*X(K)+(1-weight)*Y(K)
    assert min(weight*X(u)+(1-weight)*Y(u) for u in (ZERO,K,hi))==lower
    assert ZERO<=upper-lower<WIDTH
    return lo,mass,lower,upper,weight,hi


def finite(n):
    """Exact enclosures for equal-mass districts with unrestricted continuous shares.

    At fixed sum of X, Y is concave in each X coordinate on each branch.
    Only one coordinate anywhere needs to be interior. Enumerate constant
    counts and evaluate endpoints and all intersections for the last share.
    The vertex-only answer also supplies a feasible initial value.
    """
    assert shape() and isinstance(n,int) and n>0
    xk,yk,x1,y0=X(K),Y(K),X(ONE),Y(ZERO)
    vertex=min((max(nk*xk+j*x1,(n-j-nk)*y0+nk*yk)/n,n-j-nk,nk,j)
               for j in range(n+1) for nk in range(n-j+1))
    val,h,i,j=vertex
    if h:
        best=(val,h-1,i,j,ZERO)
    elif i:
        best=(val,h,i-1,j,K)
    else:
        best=(val,h,i,j-1,ONE)
    lower=val
    for j in range(n):
        for i in range(n-j):
            h=n-1-i-j
            x,y=i*xk+j*x1,h*y0+i*yk
            if max(x,y)/n>=best[0]:
                continue
            for a,b in [(ZERO,K),(K,ONE)]:
                diff=X.branch(a)-Y.branch(a)-Quad(ZERO,ZERO,y-x)
                if diff(a)>=0 or diff(b)<=0:
                    continue
                l,r=next((l,r) for l,r in root_boxes(diff) if r>=a and l<=b)
                l,r=max(l,a),min(r,b)
                assert diff(l)<=0<=diff(r)
                low=max(x+X(l),y+min(Y(l),Y(r)))/n
                lower=min(lower,low)
                u=(l+r)/2
                candidate=max(x+X(u),y+Y(u))/n
                best=min(best,(candidate,h,i,j,u))
    assert ZERO<=best[0]-lower<WIDTH
    return (*best,lower,*vertex)
