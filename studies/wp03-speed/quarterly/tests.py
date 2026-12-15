"""Small, independent finite enumerations and edge cases. No sampling claims."""
from itertools import product
from math import fsum
from processes import add_terms
from processes import (TOL,backward,block,check,check_rows,contrasts,dot,gap,hidden,
                       life,mul,quarterly,same,starts,valid,weights)
from bounds import (argentina,boxes,extreme_wait,levels,mask,mix_interval,rounding,
                    vertices)
from checks import range_poly


def by_paths(seq):
    """Explicit probability tree, through first E absorption, starting in U."""
    total=0.
    for j,a in enumerate(seq):
        for path in product(range(len(a)),repeat=j):
            x=1.
            i=0
            for t,s in enumerate(path):
                x*=seq[t][i][s]
                i=s
            total+=(j+1)*x*(1-add_terms(a[i]))
    for path in product(range(len(seq[0])),repeat=len(seq)):
        x=1.
        i=0
        for a,s in zip(seq,path):
            x*=a[i][s]
            i=s
        total+=(len(seq)+1)*x
    return total


def finite_masks():
    a=((.5,.2),(.1,.7))
    b=((.2,.6),(.3,.1))
    c=((.8,.1),(.4,.5))
    choices=(a,b,c)
    observed=(False,True,False,False,True,False,False,True)
    seq=tuple(a if z else None for z in observed)
    bound=mask(seq,observed,choices,6,2,3)
    full=mask(seq,observed,choices,6,2)
    seen={j:[] for j in range(5)}
    for path in product(range(3),repeat=observed.count(False)):
        ptr=iter(path)
        x=tuple(a if z else choices[next(ptr)] for z in observed)
        waits=[by_paths(x[i:i+3]) for i in range(6)]
        score=add_terms(waits[2:4])/2-add_terms(waits)/6
        jumps=add_terms(u!=v for u,v in zip(path,path[1:]))
        for j in range(jumps,5):
            seen[j].append(score)
    for j in range(5):
        r=bound[j] if j<4 else full
        same(r[0],min(seen[j]))
        same(r[2],max(seen[j]))


def rounded_bruteforce():
    # Two states, three dates, free and tied row choices. A one-dimensional
    # transient chain suffices to test the nonlinear signed remainder.
    box=(((.2,.4),(.6,.8)),)
    seq=[((.7,),)]*4
    bounds=rounding(seq,[box]*4,3,1,3)
    ws=[]
    for choice in product((.6,.8),repeat=4):
        cases=[1+choice[i]+choice[i]*choice[i+1] for i in range(3)]
        ws.append(cases[1]-add_terms(cases)/3)
    check(bounds["taylor_low"]<=min(ws)+TOL<=max(ws)+TOL<=bounds["taylor_high"]+2*TOL)
    check(bounds["witness_low"]>=min(ws)-TOL and bounds["witness_high"]<=max(ws)+TOL)
    expected=(1+.8+.8**2)-(1+.6+.6**2)
    same(bounds["separate_low"],-2*expected/3)
    same(bounds["separate_high"],2*expected/3)
    check(len(list(vertices((40,20,30,10),40)))>0)
    t=mix_interval(boxes((80,20),0),boxes((20,80),0),boxes((50,50),0))
    same(t[0],.5)
    same(t[1],.5)
    check(mix_interval(boxes((30,70)),boxes((40,60)),boxes((70,30))) is None)
    lo,hi=levels((30,50,20),(3,5,2),True,0,0)
    same(lo,10)
    same(hi,10)
    lo,hi=levels((30,50,20),(3,5,1),True)
    check(lo>hi)


def chronology():
    a=((.7,.2,.1),(.3,.5,.2),(.1,.6,.3))
    b=((.5,.3,.2),(.2,.2,.6),(.1,.1,.8))
    check(mul(a,b)!=mul(b,a))
    q=quarterly({5:b,3:a,4:a},False)
    check(len(q)==1)
    same(q[1][1][0],fsum(a[1][i]*a[i][j]*b[j][0]
                          for i,j in product(range(3),repeat=2)))
    check(not quarterly({5:b,3:a},True))
    p={1:block(a),2:block(b),3:block(a)}
    same(life(p,0,4).wait,by_paths(tuple(p.values())))
    check(starts(p,(2,1,3))==[0] and not starts(p,(2,1,4)))
    check(not starts({1:p[1],3:p[3]},(2,1,3)))
    same(life({},0,1).wait,1)
    # Enter at t0. The row dated t0 may be changed freely.
    same(life(p,0,4).wait,life(dict([(0,block(b)),*p.items()]),0,4).wait)
    flat={t:block(a) for t in range(1,30)}
    s,f,g,_=contrasts([life(flat,t,9) for t in range(20)],4)
    for x in (g.wait,g.u,g.n,g.last,g.exit):
        same(x,0)
    check(g.peak>0 and g.through!=0)
    # Counterexample to universal peak dominance with a common calendar.
    # Three release dates immediately turn U into E, N is always persistent.
    process={t:((0.,0. if 9<=t<=11 else 1.),(0.,1.)) for t in range(1,39)}
    ss,ff,gg,_=contrasts([life(process,b,20) for b in range(20)],4)
    same(ss.peak,.85)
    same(ff.peak,.25)
    same(gg.peak,-.6)
    # Earliest and latest constructions with identical quarterly endpoints.
    stay=((1.,),)
    u=life({1:stay,2:stay},0,3)
    same(hidden([u],[1],0)[0],7)
    same(hidden([u],[1],0)[1],9)
    same(hidden([u],[1],1)[0],1)
    # Deterministically U -> E -> N -> U. Full endpoint and no-E differ by one.
    steps={0:((1,0,0),(1,0,0),(0,0,1)),1:((0,0,1),(0,1,0),(0,0,1)),
           2:((1,0,0),(0,1,0),(0,1,0))}
    same(quarterly(steps,False)[0][1][1],1)
    same(quarterly(steps,True)[0][0][0],0)
    # E absorbing throughout implies no hidden E before a non-E endpoint.
    c=((1.,0.,0.),)+a[1:]
    steps={0:c,1:c,2:c}
    for r,t in zip(block(quarterly(steps,False)[0]),quarterly(steps,True)[0]):
        for x,y in zip(r,t):
            same(x,y)
    # A quadratic with an interior extremum exercises the full interval check.
    lo,l,h,hi=range_poly((0.,1.,-1.),1.)
    same(lo,0)
    same(hi,.25)
    same(h,.25)


def tests():
    chronology()
    rounded_bruteforce()
    finite_masks()


if __name__=="__main__":
    tests()
    print("Small independent checks passed.")
