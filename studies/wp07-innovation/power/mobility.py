"""Conditional service comparisons. Synthetic parameters, exact arithmetic.

All volumes use source-equivalent MWh. Nothing here converts observations into
AI work, infers destination spare capacity or estimates actual unserved energy.
"""
from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations, product

from bounds import check, excess
from survey import blocks, CLOCKS, panel


def dispatch(x,C,a,rho,b,r):
    """Immediate service. Assumes 0<=a<=x, admissible costs and capacities."""
    g=a+(1-rho)*(x-a)
    return max(0,g-C,x-C-F(b)/r)


def limits(E,H,C,M,a,rho,b,r,B):
    """Constant host, variable host and a shared time window. Returns MWh."""
    check(H>0,0<=a<=M,H*a<=E<=H*M,C>=0,0<=rho<=1,0<=b<=B,r>0)
    mu=F(E)/H
    p=F(mu-a)/(M-a) if M>a else F(0)
    q=F(b)/B if B else F(0)
    overlap=max(0,p+q-1)
    def f(x,z):
        return dispatch(x,C,a,rho,z,r)
    low=H*f(mu,b)
    base=(1-p)*f(a,0)
    fixed=H*(base+p*f(M,b))
    variable=H*(base+(p-overlap)*f(M,0)+overlap*f(M,B))
    locked_high=max(0,a+(1-rho)*(M-a)-C)
    flex=max(H*(base+p*locked_high),E-C*H-H*F(b)/r)
    original=H*((1-p)*max(0,a-C)+p*max(0,M-C))
    check(0<=low<=flex<=fixed<=variable<=original<=excess(E,H,C,M)[1])
    return dict(immediate_min_mwh=low,immediate_fixed_max_mwh=fixed,
                immediate_variable_max_mwh=variable,window_min_mwh=low,
                window_max_mwh=flex,original_max_mwh=original,
                source_high_hours=H*p,host_high_hours=H*q,
                joint_high_min_hours=H*overlap)


def mobility():
    for row in blocks():
        E,H,C,M=(row[k] for k in ('mwh','hours','cap_mw','assumed_peak_mw'))
        for a,rho,r,b in product((0,F(C,4),F(C,2),F(3*C,4)),
                                 (0,F(1,5),F(1,2),1),(1,F(6,5),F(3,2)),(0,100)):
            result=limits(E,H,C,M,a,rho,b,r,200)
            yield dict(id=row['id'],clock=row['clock'],a_mw=a,rho=rho,
                       host_ratio=r,mean_host_mw=b,B_mw=200,**result)


def efficiency():
    """Affected share alpha and service multiplier volume relative to baseline.
    All affected energy scales with volume / productivity, holding the shape fixed.
    """
    for row in blocks():
        E,H,C,M=(row[k] for k in ('mwh','hours','cap_mw','assumed_peak_mw'))
        for alpha,v in product((0,F(1,5),F(1,2),1),(1,F(11,10),F(5,4))):
            g=F(6,5)
            z=1-alpha+alpha*v/g
            zmean=F(H*C,E)
            zpeak=F(C,M)
            lo,hi=excess(E*z,H,C,M*z)
            yield dict(id=row['id'],clock=row['clock'],share=alpha,volume_multiplier=v,
                       productivity_multiplier=g,load_multiplier=z,
                       mean_ceiling_multiplier=zmean,guarantee_ceiling_multiplier=zpeak,
                       energy_mwh=E*z,min_mwh=lo,max_mwh=hi)


def windows():
    """No external host. Keep one annual release/deadline pair or four.

    This comparison uses the identified box conditional on energy displays.
    At the illustrative parameters the immobile part never exceeds C.
    """
    d=panel()[2025,2025]
    M=1100
    rho=F(1,5)
    for clock in CLOCKS:
        box=d.box(clock).limited(M)
        for C in (880,890,900,910,920):
            check((1-rho)*M<=C)
            # With within-quarter scheduling, residual equals sum of positive
            # quarterly energy gaps. Maximum over the box is a maximum over subsets.
            largest=0
            for i in range(1,5):
                for s in combinations(range(4),i):
                    upper=min(sum(box.u[k] for k in s),
                              box.amax-sum(box.l[k] for k in range(4) if k not in s))
                    largest=max(largest,upper-C*sum(box.h[k] for k in s))
            qlow,qhigh=box.min_excess(C),largest
            low,high=max(0,box.amin-C*box.n),max(0,box.amax-C*box.n)
            check(low<=qlow<=qhigh,high<=qhigh)
            yield dict(clock=clock,cap_mw=C,assumed_peak_mw=M,share=rho,
                       annual_window_min_mwh=low,annual_window_max_mwh=high,
                       quarter_window_min_mwh=qlow,quarter_window_max_mwh=qhigh)


def serve(xs,bs,C,a,share2,r):
    """Separate half-unit assignment, evaluated slot by slot for the finite audit.

    Serve immobile first. Compare immediately available portable service with
    allocating the pooled jobs sequentially over all slots in the window.
    """
    slots=[]
    for x,b in zip(xs,bs,strict=True):
        mobile=(x-a)*share2
        pinned=2*x-mobile
        local=min(pinned,2*C)
        free=2*C-local+2*b//r
        slots.append((pinned-local,mobile,free))
    early=sum(g+v-min(v,s) for g,v,s in slots)
    work=sum(v for g,v,s in slots)
    for _,_,space in slots:
        work-=min(work,space)
    window=sum(g for g,_,_ in slots)+work
    return early,window


def enumerate_dispatch():
    """Exact brute check over integer paired source and destination profiles.

    The comparison groups by both energies. Constant profiles and corner
    schedules are tested for equality whenever the grid can represent them.
    """
    M,B=3,2
    for H,a,C,twice,r in product(range(1,4),(0,1),(1,2,3),(0,1,2),(1,2)):
        n=lower=fixed_upper=variable_upper=0
        vals=defaultdict(list)
        for xs in product(range(a,M+1),repeat=H):
            for bs in product(range(B+1),repeat=H):
                y,z=serve(xs,bs,C,a,twice,r)
                check(y>=z>=0)
                vals[sum(xs),sum(bs)].append((y,z,min(bs)==max(bs)))
                n+=1
        check(n==((M-a+1)*(B+1))**H,len(vals)==((M-a)*H+1)*(B*H+1))
        for (E,T),items in vals.items():
            f=limits(E,H,C,M,a,F(twice,2),F(T,H),r,B)
            l=2*f['immediate_min_mwh']
            u=2*f['immediate_variable_max_mwh']
            c=2*f['immediate_fixed_max_mwh']
            w=2*f['window_max_mwh']
            check(all(l<=z<=w and l<=y<=(c if const else u) for y,z,const in items))
            if E%H==0 and T%H==0:
                check(min(y for y,_,_ in items)==min(z for _,z,_ in items)==l)
                lower+=1
            if (E-H*a)%(M-a)==0:
                check(max(z for _,z,_ in items)==w)
                if T%H==0:
                    check(max(y for y,_,const in items if const)==c)
                    fixed_upper+=1
                if T%B==0:
                    check(max(y for y,_,_ in items)==u)
                    variable_upper+=1
        yield dict(hours=H,a_mw=a,cap_mw=C,rho=F(twice,2),host_ratio=r,
                   paired_tests=n,energy_pairs=len(vals),lower_cases=lower,
                   fixed_upper_cases=fixed_upper,variable_upper_cases=variable_upper)



def nested(energies,durations,C,M,a,rho,b,r,B):
    """Known source energy in each block. One annual destination energy.

    Conditional minimum with targeting, constant and variable maxima. No
    chronological restrictions other than instantaneous portability.
    """
    check(len(energies)==len(durations)>0)
    H=sum(durations)
    whole=limits(sum(energies),H,C,M,a,rho,b,r,B)
    fixed=raw=irreducible=0
    for x,h in zip(energies,durations,strict=True):
        check(h>0,h*a<=x<=h*M)
        mu=F(x)/h
        fixed+=h*dispatch(mu,C,a,rho,b,r)
        raw+=h*dispatch(mu,C,a,rho,0,r)
        irreducible+=h*dispatch(mu,C,a,rho,B,r)
    targeted=max(irreducible,raw-H*F(b)/r)
    check(whole['immediate_min_mwh']<=targeted<=fixed<=whole['immediate_fixed_max_mwh'])
    return dict(fixed_min_mwh=fixed,targeted_min_mwh=targeted,
                fixed_max_mwh=whole['immediate_fixed_max_mwh'],
                variable_max_mwh=whole['immediate_variable_max_mwh'])


def check_nested():
    """Two blocks of lengths one and two. Fixed integer block loads.

    Dispatch at b_i=0 stresses all deficits. With r=1,2 and rho=0,.5,1 all
    variable service breakpoints use half-integral host energy. Thus an optimum
    at a half-integral budget is representable on this host grid.
    """
    count=0
    M,B=3,2
    for a,C,t,r in product((0,1),range(4),(0,1,2),(1,2)):
        for x,y in product(range(a,M+1),repeat=2):
            losses=defaultdict(list)
            # Enumerate host energy, measured in half units, assigned to each block.
            for u,v in product(range(2*B+1),range(4*B+1)):
                mobile1=min((x-a)*t,F(u,r))
                mobile2=min(2*(y-a)*t,F(v,r))
                served1=min(2*x,2*C+mobile1)
                served2=min(4*y,4*C+mobile2)
                losses[u+v].append(2*x+4*y-served1-served2)
            for budget,values in losses.items():
                row=nested((x,2*y),(1,2),C,M,a,F(t,2),F(budget,6),r,B)
                check(2*row['targeted_min_mwh']==min(values))
                count+=1
    return count


def destination():
    """Selected 2025 Ireland comparison, exact extrema over the joint rounding box.

    Q4 is the only block with a positive minimum gap. The portable share and
    destination limit can cover any of the four mean deficits, taken individually.
    The minimum possible residual depends on Q4 energy alone. The upper bound
    depends on annual energy alone. These extrema need not use one common vector.
    """
    obs=panel()[2025,2025]
    a,C,M,rho,r,B=0,900,1100,F(1,5),F(6,5),200
    for clock in CLOCKS:
        box=obs.box(clock).limited(M)
        intervals=box.marginal_bounds()
        H=box.n
        for i,((lo,hi),h) in enumerate(zip(intervals,box.h)):
            check((hi<=C*h if i<3 else lo>C*h),dispatch(F(hi,h),C,a,rho,B,r)==0)
        t=box.h[3]
        low,high=(x-C*t for x in intervals[3])
        check(low==box.min_excess(C))
        for b in (0,F(1,4),F(1,2),1,2,3,100):
            worst=limits(box.amax,H,C,M,a,rho,b,r,B)
            # Construct admissible moment vectors at each Q4 endpoint.
            for e in intervals[3]:
                vals=list(box.l[:3])+[e]
                needed=max(0,box.amin-sum(vals))
                for i in range(3):
                    extra=min(needed,box.u[i]-vals[i])
                    vals[i]+=extra
                    needed-=extra
                check(needed==0,box.amin<=sum(vals)<=box.amax)
                sample=nested(vals,box.h,C,M,a,rho,b,r,B)
                check(sample['fixed_min_mwh']==max(0,e-C*t-b*t/r),
                      sample['targeted_min_mwh']==max(0,e-C*t-b*H/r))
            yield dict(clock=clock,mean_host_mw=b,
                       required_fixed_low_mw=r*low/t,required_fixed_high_mw=r*high/t,
                       required_targeted_low_mw=r*low/H,required_targeted_high_mw=r*high/H,
                       min_fixed_low_mwh=max(0,low-b*t/r),min_fixed_high_mwh=max(0,high-b*t/r),
                       min_targeted_low_mwh=max(0,low-b*H/r),min_targeted_high_mwh=max(0,high-b*H/r),
                       max_fixed_mwh=worst['immediate_fixed_max_mwh'],
                       max_variable_mwh=worst['immediate_variable_max_mwh'])



def defer(box,C,M,rho):
    """No host, no fixed component, pinned part fits. Only forward rescheduling."""
    check(M>0,0<=rho<=1,C>=(1-rho)*M)
    b=box.limited(M)
    if C>=M:
        return 0,0
    def fill(A,order):
        e=list(b.l)
        spare=A-sum(e)
        for i in order:
            increment=min(spare,b.u[i]-b.l[i])
            e[i]+=increment
            spare-=increment
        check(spare==0)
        return e
    ids=range(len(b.h))
    least=fill(b.amin,ids)
    most=fill(b.amax,reversed(ids))
    lo=hi=future_low=future_high=0
    for i in reversed(ids):
        hi=max(hi,future_high+most[i]*(1-F(C)/M))
        future_low+=least[i]-C*b.h[i]
        future_high+=most[i]-C*b.h[i]
        lo=max(lo,future_low)
    check(0<=lo<=hi<=b.range_excess(C,M)[1])
    return lo,hi


def deferral(data):
    for clock in CLOCKS:
        b=data[2025,2025].box(clock)
        for C in (880,890,900,910,920):
            lo,hi=defer(b,C,1100,F(1,5))
            yield dict(clock=clock,cap_mw=C,assumed_peak_mw=1100,share=F(1,5),
                       deferred_min_mwh=lo,deferred_max_mwh=hi)


def check_defer():
    """Direct integer queue with rho=1/2. Also test continuous rounded boxes."""
    from bounds import Blocks
    n=windows=0
    for M in (2,3,4):
        for C in range((M+1)//2,M+2):
            groups=defaultdict(list)
            for xs in product(range(M+1),repeat=4):
                queue=0
                for x in xs:
                    # Half-units. x units pinned and x released at this slot.
                    queue+=x
                    service=min(queue,2*C-x)
                    queue-=service
                groups[sum(xs[:2]),sum(xs[2:])].append(queue)
                n+=1
            for (a,b),values in groups.items():
                model=Blocks((2,2),(a,b),(a,b),a+b,a+b)
                low,high=defer(model,C,M,F(1,2))
                check(2*low==min(values),max(values)<=2*high)
                if a%M==b%M==0:
                    check(max(values)==2*high)
            for lo1,lo2 in product(range(3),repeat=2):
                upper=(lo1+2,lo2+2)
                for amin in range(lo1+lo2,sum(upper)+1):
                    for amax in range(amin,sum(upper)+1):
                        b=Blocks((2,2),(lo1,lo2),upper,amin,amax)
                        low,high=defer(b,C,M,F(1,2))
                        points=[(x,y) for x in range(lo1,lo1+3) for y in range(lo2,lo2+3)
                                if amin<=x+y<=amax]
                        # For any exact totals compare independent constant and
                        # end-bunched paths by reflected fluid-queue recursion.
                        low_values=[]
                        high_values=[]
                        for amounts in points:
                            q=w=0
                            for e in amounts:
                                q=max(0,q+e-2*C)
                                d=F(e,M)
                                w=max(0,w-C*(2-d))
                                w=max(0,w+d*(M-C))
                            low_values.append(q)
                            high_values.append(w)
                        check(low==min(low_values),high==max(high_values))
                        windows+=1
    return n,windows
