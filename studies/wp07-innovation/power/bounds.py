"""Exact integrated-excess and clock calculations independent of the initial analysis.

All energy arguments are in MWh, durations in hours and power in MW.
The exposure envelope in the empirical calculations uses quarter intervals.
"""
from dataclasses import dataclass
from datetime import date, timedelta
from fractions import Fraction as F
from itertools import combinations, product


def check(*conditions):
    if not all(conditions):
        raise ValueError('domain or consistency condition failed')


def last_sunday(y,m):
    check(m in (3,10))
    end=date(y,m,31)
    return end-timedelta(days=(end.weekday()+1)%7)


def hours(start,end,zone,clock):
    """Local midnight to exclusive local midnight. Covers this empirical period only.
    Winter offsets before the spring transition are already included in differences.
    """
    check(type(start)==date,type(end)==date,end>start,zone in ('IE','SG'),
          clock in ('calendar','civil'),2015<=start.year<=2025,end<=date(2026,1,1))
    elapsed=(end-start).days*24
    if clock=='civil' and zone=='IE':
        for y in range(start.year,end.year+1):
            elapsed-=int(start<=last_sunday(y,3)<end)
            elapsed+=int(start<=last_sunday(y,10)<end)
    return elapsed


def quarters(y,clock):
    dates=[date(y,m,1) for m in (1,4,7,10)]+[date(y+1,1,1)]
    parts=tuple(hours(a,b,'IE',clock) for a,b in zip(dates,dates[1:]))
    check(sum(parts)==hours(dates[0],dates[-1],'IE',clock))
    return parts


def excess(E,H,C,M=None):
    """Continuous extrema. With M absent, report upper supremum, not necessarily attained."""
    check(H>0,E>=0,C>=0)
    low=max(0,E-H*C)
    if M is None:
        return low,E
    check(M>=0,E<=M*H)
    return low,F(E)*max(0,M-C)/M if M else 0


def overload_duration(E,H,C,M):
    """Range of duration with load strictly above C. Final bool flags attainment of supremum."""
    low,_=excess(E,H,C,M)
    if M<=C or not E:
        return 0,0,True
    if C==0:
        return F(E)/M,H,True
    return F(low)/(M-C),min(H,F(E)/C),E>H*C


def slot_bounds(E,n,C,M):
    """n one-hour bins with real-valued load. Concentrate all energy in full bins plus one residual."""
    check(type(n)==int)
    lower,_=excess(E,n,C,M)
    if not M:
        return 0,0
    full,rest=divmod(E,M)
    return lower,full*max(0,M-C)+max(0,rest-C)


def enumerated(max_n=5,max_M=6):
    """Exhaust all integer schedules. Repeat for the first half-integer cap.

    Integer minima at fractional caps use the most even integer allocation.
    Continuous-slot minima at fractional caps need not coincide with those.
    """
    for n in range(1,max_n+1):
        for M in range(max_M+1):
            caps=list(range(M+2))+[F(1,2)]
            limits={}
            paths=0
            for levels in product(range(M+1),repeat=n):
                paths+=1
                E=sum(levels)
                for C in caps:
                    z=sum(max(0,x-C) for x in levels)
                    key=E,C
                    if key not in limits:
                        limits[key]=z,z
                    else:
                        a,b=limits[key]
                        limits[key]=min(a,z),max(b,z)
            check(paths==(M+1)**n,len(limits)==(n*M+1)*len(caps))
            for (E,C),(lo,hi) in limits.items():
                lower,upper=slot_bounds(E,n,C,M)
                if isinstance(C,F):
                    r,s=divmod(E,n)
                    check(lo==(n-s)*max(0,r-C)+s*max(0,r+1-C),lo>=lower)
                else:
                    check(lo==lower)
                check(hi==upper,upper<=excess(E,n,C,M)[1])
            yield dict(hours=n,maximum_mw=M,schedules=paths,thresholds=len(caps),
                       schedule_thresholds=paths*len(caps),energy_thresholds=len(limits))


@dataclass(frozen=True)
class Blocks:
    """A known block-energy box conditioned on an annual energy interval.

    The group annual interval can already contain constraints implied by
    other customers and the whole system. Endpoints are closed.
    """
    h: tuple
    l: tuple
    u: tuple
    amin: int
    amax: int

    def __post_init__(self):
        check(0<len(self.h)==len(self.u)==len(self.l))
        check(all(x>0 for x in self.h),all(0<=a<=b for a,b in zip(self.l,self.u)))
        check(sum(self.l)<=self.amin<=self.amax<=sum(self.u))

    @property
    def n(self):
        return sum(self.h)

    def marginal_bounds(self):
        return [(max(a,self.amin-sum(self.u)+b),min(b,self.amax-sum(self.l)+a))
                for a,b in zip(self.l,self.u)]

    def minimum_peak(self):
        """Minimum flat-cap value allowing at least one coherent schedule."""
        # Every lower block energy must fit. In addition the capped upper
        # energies must sum to at least amin. Test all nonempty subsets.
        candidates=[F(x)/t for x,t in zip(self.l,self.h)]
        for k in range(1,len(self.h)+1):
            for S in combinations(range(len(self.h)),k):
                candidates.append(F(self.amin-sum(self.u)+sum(self.u[i] for i in S))
                                  /sum(self.h[i] for i in S))
        return max(candidates)

    def largest_required_peak(self):
        """Maximum over admissible moment vectors of the largest block mean.
        This is not an upper bound on instantaneous or hourly peak load.
        """
        return max(F(b)/t for (_,b),t in zip(self.marginal_bounds(),self.h))

    def min_excess(self,C):
        check(C>=0)
        mandatory=sum(max(0,a-t*C) for a,t in zip(self.l,self.h))
        unpaid=self.amin-sum(min(t*C,b) for b,t in zip(self.u,self.h))
        return max(mandatory,unpaid)

    def annual_only_possible(self,C):
        """One admissible realization with annual mean <= C and at least one higher block."""
        check(C>=0)
        A=min(self.amax,C*self.n)
        return A>=self.amin and any(min(b,A-sum(self.l)+a)>t*C
                                    for a,b,t in zip(self.l,self.u,self.h))

    def limited(self,M):
        """Add a common feasible pointwise peak ceiling."""
        check(M>=0)
        u=tuple(min(t*M,b) for t,b in zip(self.h,self.u))
        return Blocks(self.h,self.l,u,self.amin,min(self.amax,sum(u)))

    def range_excess(self,C,M):
        restricted=self.limited(M)
        return restricted.min_excess(C),excess(restricted.amax,self.n,C,M)[1]


def annual_box(A,O,N,radius=500):
    """Admissible annual centre total from centre, other and total displays in MWh."""
    check(min(A,O,N,radius)>=0)
    lo=max(0,A-radius,N-O-2*radius)
    hi=min(A+radius,N+radius-max(0,O-radius))
    check(lo<=hi)
    return lo,hi


def with_quarters(A,O,N,Q,h,radius=500):
    check(len(Q)==len(h)==4,min(Q)>=0)
    lo,hi=annual_box(A,O,N,radius)
    l=tuple(max(0,q-radius) for q in Q)
    u=tuple(q+radius for q in Q)
    return Blocks(h,l,u,max(lo,sum(l)),min(hi,sum(u)))


def check_small():
    """Exhaust small integral boxes, annual windows and integer caps.
    Subset formula for minimum peak is checked by direct continuous feasibility
    and an attaining capped allocation. Max peak and excess use integral vertices.
    """
    boxes=tests=0
    spans=[(a,b) for a in range(3) for b in range(a,4)]
    for p,q in product(spans,repeat=2):
        l=(p[0],q[0])
        u=(p[1],q[1])
        for a in range(sum(l),sum(u)+1):
            for b in range(a,sum(u)+1):
                m=Blocks((1,2),l,u,a,b)
                vectors=[x for x in product(range(p[0],p[1]+1),range(q[0],q[1]+1))
                         if a<=sum(x)<=b]
                boxes+=1
                check(m.largest_required_peak()==max(max(x,F(y,2)) for x,y in vectors))
                cutoff=m.minimum_peak()
                def fits(C):
                    return (p[0]<=C and q[0]<=2*C and min(p[1],C)+min(q[1],2*C)>=a)
                check(fits(cutoff),not fits(cutoff-F(1,1000)))
                for C in range(5):
                    tests+=1
                    check(m.min_excess(C)==min(max(x-C,0)+max(y-2*C,0) for x,y in vectors))
                    check(m.annual_only_possible(C)==any(x+y<=3*C and (x>C or y>2*C)
                                                         for x,y in vectors))
    return boxes,tests


def gain(box,C,delta,M):
    """Sharp energy saving from raising one cap on the SAME original path.

    Closely nested exposures must not be treated as independent. The interval
    includes blockwise measurement uncertainty conditional on total energy.
    """
    from dataclasses import replace
    check(delta>=0,C>=0)
    b=box.limited(M)
    k=min(delta,max(0,M-C))
    if not k:
        return 0,0
    least=F(k)*b.min_excess(C)/(M-C)
    top=replace(b,amin=b.amax)
    greatest=F(k)*(b.amax-top.min_excess(C+k))/(C+k)
    check(0<=least<=greatest<=min(delta*b.n,b.amax))
    return least,greatest


def gain_checks():
    """Independent equal-slot checks, allowing only integer loads.

    Check containment always and equality when the continuous witnesses can
    be placed on an integer number of unit-duration slots.
    """
    total=0
    for M in range(6):
        for n in range(1,5):
            samples={}
            for seq in product(range(M+1),repeat=n):
                E=sum(seq)
                for c,d in product(range(M+2),range(4)):
                    y=sum(min(v,c+d)-min(v,c) for v in seq)
                    key=E,c,d
                    if key in samples:
                        low,high=samples[key]
                        samples[key]=min(y,low),max(y,high)
                    else:
                        samples[key]=(y,y)
                    total+=1
            for (E,c,d),(low,high) in samples.items():
                box=Blocks((n,),(E,),(E,),E,E)
                least,greatest=gain(box,c,d,M)
                check(least<=low<=high<=greatest)
                if M<=c or not d:
                    check(low==high==least==greatest==0)
                else:
                    s=min(c+d,M)
                    if E<=n*c or (E-n*c)%(M-c)==0:
                        check(low==least)
                    if E>=n*s or E%s==0:
                        check(high==greatest)
    return total
