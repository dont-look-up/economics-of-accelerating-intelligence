"""Independent C4f lower bounds. All certifying operations use integers.

States and transition entries are enclosed by integers in units 1/Q. Population
ratios are exact, even for dates where the population numerators have many digits.
"""
import csv
import hashlib
from itertools import product
from math import lcm
from pathlib import Path

BASE = Path(__file__).resolve().parent
Q = 1 << 96
BOTH = ((1,1),(-1,-1),(0,0))
FULL = ((1,1),(-1,1),(1,-1),(-1,-1))


def load():
    source = BASE/"flows.csv"
    if not source.is_file():
        source = BASE/"../../economics-of-accelerating-intelligence/studies/wp03-speed/calendar/data/flows.csv"
    assert hashlib.sha256(source.read_bytes()).hexdigest()=="4c62726f9d2b7f00060176e8d7dae3206a16d196fbc2ac8c3da4d050b12830b2"
    with source.open() as f:
        raw = [v for v in csv.DictReader(f) if "1995-01"<=v["month"]<="2025-09"]
    months = [v["month"] for v in raw]
    assert months==[f"{1995+k//12:04d}-{1+k%12:02d}" for k in range(369)]
    data = [[[int(r[x+y]) for y in "EUN"] for x in "EUN"] for r in raw]
    pop = tuple(map(sum,data[0]))
    ratios = []
    for t, table in enumerate(data):
        totals = tuple(map(sum,table))
        mult = lcm(*totals)
        mass = [[v * p * (mult//n) for v in row] for p,n,row in zip(pop,totals,table,strict=True)]
        new_pop = tuple(map(sum,zip(*mass)))
        assert sum(new_pop) == mult*sum(pop)
        pop = new_pop
        if t==368:
            break
        # Earlier employment vs nonemployment conditional on each current origin.
        r = [(mass[0][j],pop[j]-mass[0][j]) for j in (1,2)]
        assert min(y for pair in r for y in pair)>0
        ratios.append(r)
    return months,data,ratios


DATES,DATA,RATIOS = load()
STARTS = range(len(DATES)-119+1)
assert len(STARTS)==251


def kernels(num,den,stop=309):
    """Construct lower and upper endpoint matrices for transitions t to t+1.
    Coefficients are ordered by old U, old N, new U, new N. Each column
    contributes to U survivors and N survivors. Bounds include all rounding.
    """
    assert 0<=num<=den and den>0
    out=[]
    for t in range(stop):
        by_origin=[]
        for j,(h,k) in enumerate(RATIOS[t],start=1):
            e,u,n = DATA[t+1][j]
            fail = u+n
            assert fail>0 and e>0
            by_action={}
            for sign in (-1,0,1):
                mass = num*sign*(min(h*e,k*fail) if sign<0 else min(h*fail,k*e))
                w_new,w_old = den*h*fail-mass,den*k*fail+mass
                assert 0<=w_new<=den*h*(e+fail) and 0<=w_old<=den*k*(e+fail)
                assert w_new+w_old == den*(h+k)*fail
                pairs=[]
                for value,block in ((w_old,k),(w_new,h)):
                    pair=[]
                    for count in (u,n):
                        z=value*count*Q
                        base=block*den*(e+fail)*fail
                        lo,r=divmod(z,base)
                        pair.append((lo,lo+int(r!=0)))
                    pairs.append(tuple(pair))
                by_action[sign]=pairs
            by_origin.append(by_action)
        table={}
        for c,d in (*FULL,(0,0)):
            columns=[by_origin[j][a][age] for age in (0,1) for j,a in enumerate((c,d))]
            table[c,d]=tuple(tuple(tuple(x[y][p] for x in columns) for y in range(2)) for p in range(2))
        out.append(table)
    return out


def high(x,action,a=1):
    u,n=action[1]
    i,j=x
    return ((u[0]*i+u[1]*j+Q-1)//Q+a*u[2],(n[0]*i+n[1]*j+Q-1)//Q+a*n[2])


def low(x,action,a=1):
    u,n=action[0]
    i,j=x
    return ((u[0]*i+u[1]*j)//Q+a*u[2],(n[0]*i+n[1]*j)//Q+a*n[2])


def hull(points):
    """Upper vertices of the convex hull plus the negative quadrant.

    Sort descending in x. A lower y than any already seen is dominated.
    Points on or below an upper chord are redundant for every positive
    linear functional, and hence for every future nonnegative affine map.
    """
    keep=[]
    last=-1
    for x,y in sorted(points,reverse=True):
        if y<=last:
            continue
        last=y
        while len(keep)>=2:
            a,b=keep[-2]; c,d=keep[-1]
            if (x-a)*(d-b) < (y-b)*(c-a):
                break
            keep.pop()
        keep.append((x,y))
    return keep


def step(pts,row,wide):
    if wide:
        x,=pts
        # At fixed input the two candidate U envelopes differ only by
        # a scalar times the same nonnegative split. N plus maximizes N.
        a=high(x,row[1,1]); b=high(x,row[-1,1])
        return [(max(a[0],b[0]),max(a[1],b[1]))]
    return hull(high(x,row[a]) for x in pts for a in BOTH)


def plus_certificate(index,rows,wide):
    # At t=24 there is no older member of the fast cohort.
    y_lower=y_upper=(0,0)
    fmin=(0,0)
    check=[]
    for t in range(24,35):
        row=rows[t]
        if wide:
            # For any N history at fixed U plus the all-plus trajectory
            # dominates. Ensure its old U count stays below k/h.
            h,k=RATIOS[index+t][0]
            check.append((k*Q)//h-y_upper[0])
        next_up=high(y_upper,row[1,1])
        if not wide:
            # Against both other vertices of the piecewise affine path,
            # evaluated at lower and upper enclosures of the plus trajectory.
            for action in BOTH[1:]:
                alt=low(y_lower,row[action])
                check.extend((alt[j]-next_up[j]) for j in range(2))
        y_lower=low(y_lower,row[1,1])
        y_upper=next_up
        fmin=low(fmin,row[1,-1 if wide else 1])
    assert min(check)>0
    return min(check),Q+sum(fmin)


def post(rows,wide,h,f):
    # S_35 has one current entrant and the sum of two old vectors.
    # The true f dominates its lower bound. At a fixed suffix, increasing f
    # by one adds at most one to S_t but adds five to the fast reference.
    # Hence the same lower f must enter both sides of this bound.
    states=[(x+f[0],y+f[1]) for x,y in h]
    peak=max(map(sum,states))
    for t in range(35,59):
        states=step(states,rows[t],wide)
        peak=max(peak,max(map(sum,states)))
    return 5*(Q+sum(f))-(Q+peak)


def window(K,index,wide,stop_at=0):
    rows=K[index:index+59]
    assert len(rows)==59
    check,terminal=plus_certificate(index,rows,wide)
    h=[(0,0)]; pre=0; n=0
    for t in range(24):
        pre=max(pre,Q+max(map(sum,h)))
        h=step(h,rows[t],wide)
        n=max(n,len(h))
    earlier=5*terminal-pre
    ramp=4*terminal-max(map(sum,h))
    assert earlier>0 and ramp>0
    nodes=0
    def branch(t,H,F):
        nonlocal nodes
        nodes+=1
        # Unresolved N dates may use different endpoints for prior and
        # common cohorts only in this outer bound.
        a,b=H,F
        for j in range(t,35):
            m=rows[j]
            a=[high(x,m[1,1],0) for x in a]
            b=low(b,m[1,-1 if wide else 1])
        floor=post(rows,wide,a,b)
        if not wide or t==35 or floor>stop_at:
            return floor
        result=[]
        for z in (1,-1):
            p=rows[t][1,z]
            result.append(branch(t+1,[high(x,p,0) for x in H],low(F,p)))
        return min(result)
    late=branch(24,h,(0,0))
    return min(earlier,ramp,late),earlier,ramp,late,check,n,nodes


def run(num,den,wide):
    K=kernels(num,den)
    return [window(K,j,wide) for j in STARTS]


if __name__=="__main__":
    import time
    for num,wide in ((612977463661,True),(783181427027,False)):
        start=time.monotonic()
        data=run(num,10**12,wide)
        print(wide,"secs",time.monotonic()-start,"unresolved",sum(r[0]<=0 for r in data),
              "branches",sum(r[-1] for r in data))
        for i in sorted(STARTS,key=lambda j:data[j][0])[:5]:
            print(i,DATES[i],[v/(60*Q) for v in data[i][:5]],data[i][-2:])
