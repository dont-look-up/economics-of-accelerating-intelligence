"""Dominance filter using integer bit rectangles for the last three counts."""
from functools import lru_cache


@lru_cache(maxsize=2048)
def cover(b,c):
    # Each b-level has 46 possible c values (phase 3 has 45 observations).
    assert c<=45 and b<=144
    return ((1<<(c+1))-1)*(((1<<(46*(b+1)))-1)//((1<<46)-1))


def join(left,right):
    if not left or left==right:
        return right
    if not right:
        return left
    if len(left)+len(right)<10:
        result=[]
        for p in sorted(left|right,reverse=True):
            if not any(y>=p[1] and z>=p[2] and w>=p[3] for _,y,z,w in result):
                result.append(p)
        return frozenset(result)
    dominated=[0]*12
    out=[]
    for point in sorted(left|right,reverse=True):
        _,b,c,d=point
        if not (dominated[d]>>(46*b+c))&1:
            out.append(point)
            covered=cover(b,c)
            for k in range(d+1):
                dominated[k]|=covered
    return frozenset(out)
