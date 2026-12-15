"""Post-freeze sensitivity. Use the frozen dominance bounds at new targets."""
from witness import TARGETS, policy, simulate
from enclose import Q, DATES, STARTS, kernels, window

UNIT=60*Q
DEN=10**18
NANO=10**9
OBJECTIVES=(0,10**7,-1,1)


def calendar(wide,margin):
    a=policy(wide)
    if wide and margin==10**7:
        # This adjustment follows the main analyst's margin experiment.
        # At the limiting start the 2^11 N-corner enumeration agrees.
        a[TARGETS[True]+30]=(1,1)
    return a


def full_cover(K,wide,margin):
    cutoff=-(UNIT*margin)//NANO
    return [window(K,j,wide,cutoff) for j in STARTS]


def signed_slack(gap,margin):
    return NANO*gap+UNIT*margin


def search(wide,margin):
    """Pilot points only. Sign proof uses the full-cover and actual maxima."""
    target=TARGETS[wide]
    a=calendar(wide,margin)
    # Initial guesses use the first strict bounds and the main study's
    # coarser one-point bracket. Do not read the comparison files here.
    x={(True,0):612977463661,(False,0):783181427027,
       (True,10**7):10555414*10**12//2**24,
       (False,10**7):13459928*10**12//2**24}
    base=x[wide,10**7 if margin==10**7 else 0]*10**6
    lo,hi=base-10**11,base+10**11
    while hi-lo>1:
        m=(lo+hi)//2
        r=simulate(kernels(m,DEN),target,a)
        if signed_slack(r[0],margin)>0: lo=m
        elif signed_slack(r[1],margin)<0: hi=m
        else: raise ArithmeticError("witness zero not separated at this precision")
    return lo,hi


def check(wide,margin,lo,hi,den=DEN):
    assert hi-lo==1
    target=TARGETS[wide]
    cover=full_cover(kernels(lo,den),wide,margin)
    value=min(row[0] for row in cover)
    arg=min(STARTS,key=lambda j:cover[j][0])
    upper=simulate(kernels(hi,den),target,calendar(wide,margin))
    assert arg==target
    assert signed_slack(value,margin)>0>signed_slack(upper[1],margin)
    return cover,upper


if __name__=="__main__":
    for wide in (True,False):
        for m in OBJECTIVES:
            a,b=search(wide,m)
            low,y=check(wide,m,a,b)
            print(wide,m,a,b,min(signed_slack(x[0],m) for x in low),signed_slack(y[1],m),
                  sum(x[-1] for x in low),flush=True)
