"""Additional exploratory tests of incidence and the welfare criterion."""
from dataclasses import dataclass
from algebra import ZERO, ONE, YEAR, Q, Quad, BASE, loss
from allocation import FLOOR, OPEN, X, Y, K, cap_mix


@dataclass(frozen=True)
class Piecewise:
    points: tuple
    pieces: tuple
    best: object

    def branch(self,u):
        return self.pieces[min(sum(u>=k for k in self.points[1:-1]),len(self.pieces)-1)]

    def __call__(self,u):
        return self.branch(u)(u)

    def gain(self,u):
        return self.best-self(u)


def pass_through(z,tau=ZERO):
    """Net gains versus a no-levy baseline, unit welfare weights.

    tau of r is passed back to affected residents proportionally, before
    relief. The effective horizon here is monthly. Compare on the finite grid.
    """
    assert ZERO<=tau<=ONE and z.r>0
    a,t,m,phi=z.A,z.old*z.rho,z.m,z.flow
    loss_per_affected=tau*z.r/Q
    high=m*(1+loss_per_affected)
    low=m*loss_per_affected
    T=z.old+z.new*(1-z.delta)
    def direct(u):
        cash=phi*(1-u)
        return YEAR*(u*T+(a-u*t)*min(high,cash)+u*t*min(low,cash)-tau*z.r)
    points=sorted({ZERO,ONE,max(ZERO,1-high/phi),max(ZERO,1-low/phi)})
    best=max(map(direct,points))
    pieces=[]
    for l,r in zip(points,points[1:]):
        # Interpolate the net regret quadratic from exact values at three points.
        mid=(l+r)/2
        x,y,w=[best-direct(u) for u in (l,mid,r)]
        q=2*(w+x-2*y)/(r-l)**2
        linear=(w-x)/(r-l)-q*(l+r)
        poly=Quad(q,linear,x-q*l*l-linear*l)
        assert q<=0 and all(poly(u)==best-direct(u) for u in (l,mid,r,(l+mid)/2))
        pieces.append(poly)
    return Piecewise(tuple(points),tuple(pieces),best)


def maximin_row(z):
    """Minimizing worst negative relief equals maximizing minimum relief."""
    row=loss(z)
    zero=Quad(ZERO,ZERO,row.best)
    return Piecewise((ZERO,row.k,ONE) if row.k else (ZERO,ONE),
                     (row.left-zero,row.right-zero) if row.k else (row.right-zero,),ZERO)


def reach(z,u):
    """Mass receiving neither cash nor waiver, with bounds allowing new care.

    Active receipts assumed. In a full nested roster, fee-replacing and new
    users retain type as u grows. Idle contracts absorb spare roster members.
    """
    assert ZERO<=u<=ONE and z.r>0
    if u==ONE:
        return Q-z.old,Q-z.old-z.new,Q-z.old-z.new
    D=Q-z.A-(1-z.rho)*z.old*u
    approved_free=z.A-z.rho*z.old
    rejected_free=Q-z.A-(1-z.rho)*z.old
    new=u*z.new
    lo=D-min(new,rejected_free)
    hi=D-max(ZERO,new-approved_free)
    assert ZERO<=lo<=hi<=D<=Q
    return D,lo,hi


def local_slice(eta):
    """An equal eta fraction of each district may have its own worst state.

    Pooled nationwide shares govern common and local slices. The oracle is
    permitted the best share per state in each slice. At the threshold the
    unconditional mix and uniform K are both optimal.
    """
    assert ZERO<=eta<=ONE
    threshold=FLOOR/OPEN
    _,mass,sol,_,_,_=cap_mix(OPEN)
    local=(1-mass)*FLOOR+mass*OPEN
    assert (1-threshold)*sol+threshold*local==FLOOR
    if eta>=threshold:
        return ZERO,FLOOR
    return mass,(1-eta)*sol+eta*local
