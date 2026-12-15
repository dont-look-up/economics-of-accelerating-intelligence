"""Smooth scalar counterexample. No market-data interpretation."""
from math import log


def g(z):
    return 1+z-z**64/32


def area(z):
    return z+z*z/2-z**65/2080


def flow(z):
    return z/g(z)


def advance(z,mass,duration,n):
    """Spatially rescaled RK4 across a rectangular pulse or a gap."""
    h=1/n
    path=chain=0.
    for _ in range(n):
        w=z
        a=mass-duration*flow(w)
        y=z+a*h/2
        b=mass-duration*flow(y)
        v=z+b*h/2
        c=mass-duration*flow(v)
        u=z+c*h
        d=mass-duration*flow(u)
        z+=h*(a+2*b+2*c+d)/6
        path+=h*duration*(w+2*y+2*v+u)/6
        chain+=h*mass*(g(w)+2*g(y)+2*g(v)+g(u))/6
    return z,path,chain


def run(segments,n):
    z=burden=chain=0.
    for m,t in segments:
        z,a,c=advance(z,m,t,n)
        burden+=a
        chain+=c
    total=burden+area(z)
    assert abs(chain-total)<1.e-10
    return total


def example():
    first=.996
    rest=1-first
    pre=.992
    gap=log(first/pre)+first-pre-(first**64-pre**64)/2048
    left=area(1.)
    right=area(first)+area(pre+rest)-area(pre)
    assert left<right
    rows=[dict(path="atoms",duration=0.,gap=gap,compressed=left,spread=right,
              contrast=left-right,refinement=None)]
    for width in (.1,.01,.001,.0001,.00001):
        def pair(n):
            return [run([(first,width),(0,t),(rest,width)],n) for t in (0.,gap)]
        lo=pair(2048)
        hi=pair(4096)
        rows.append(dict(path="two_pulses",duration=width,gap=gap,
                     compressed=hi[0],spread=hi[1],contrast=hi[0]-hi[1],
                     refinement=max(abs(x-y) for x,y in zip(lo,hi))))
    assert rows[-1]["contrast"]<0
    for t1,t2 in ((.001,.01),(.01,.1),(.1,1),(1,5),(5,20)):
        lo=[run([(1,t)],2048) for t in (t1,t2)]
        hi=[run([(1,t)],4096) for t in (t1,t2)]
        assert hi[0]>hi[1]
        rows.append(dict(path="uniform",duration=t1,gap=t2-t1,compressed=hi[0],
                     spread=hi[1],contrast=hi[0]-hi[1],
                     refinement=max(abs(x-y) for x,y in zip(lo,hi))))
    return rows
