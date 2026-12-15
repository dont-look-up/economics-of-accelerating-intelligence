"""Sharp bounds for changes between equal-length trailing means.

Time starts at 0. Monthly rates use ticks of 0.05 percentage points.
No annualization, no forecast, no microdata. Python standard library.
"""
from dataclasses import dataclass
from functools import lru_cache
from fractions import Fraction as Q
from heapq import heappop, heappush


@dataclass(frozen=True)
class Failure(Exception):
    """An ordered negative-weight cycle certifies empty feasible support."""
    cycle: tuple


class Graph:
    def __init__(self, size, edges):
        self.n = size
        self.edges = tuple(edges)
        # A zero source reaches all dates at no cost. Relax until stable.
        d = [0]*size
        past = [None]*size
        for _ in range(size):
            changed = None
            for i,j,b in edges:
                if d[j] > d[i]+b:
                    d[j] = d[i]+b
                    past[j] = (i,j,b)
                    changed = j
            if changed is None:
                break
        else:
            for _ in range(size):
                changed = past[changed][0]
            start = changed
            path = []
            while True:
                path.append(past[changed])
                changed = past[changed][0]
                if changed == start:
                    break
            assert sum(c for a,b,c in path)<0
            raise Failure(tuple(reversed(path)))
        self.pot = d
        self.g = [[] for _ in range(size)]
        for i,j,b in self.edges:
            weight = b + d[i]-d[j]
            if weight < 0:
                raise ValueError("bad potential")
            self.g[i].append((j,weight))
        # Keep this cache local. Distances on different supports cannot be reused.
        self.dist = lru_cache(maxsize=128)(self.shortest)

    def shortest(self,s):
        d = [None]*self.n
        d[s] = 0
        todo = [(0,s)]
        while todo:
            y,i = heappop(todo)
            if y!=d[i]:
                continue
            for j,b in self.g[i]:
                if d[j] is None or y+b < d[j]:
                    d[j] = y+b
                    heappush(todo,(y+b,j))
        if None in d:
            raise ValueError("disconnected graph")
        return tuple(y+self.pot[i]-self.pot[s] for i,y in enumerate(d))

    def maximum(self, origins, targets):
        """Maximize sum P(target) - sum P(origin) over two pairs."""
        i,j = origins
        a,b = targets
        x,y = self.dist(i),self.dist(j)
        if x[a]+y[b] > x[b]+y[a]:
            a,b = b,a
        value = x[a]+y[b]
        bias = x[a]-y[a]
        witness = [min(u,bias+v) for u,v in zip(x,y)]
        assert witness[a]+witness[b]-witness[i]-witness[j]==value
        assert all(witness[q]-witness[p]<=w for p,q,w in self.edges)
        return value,tuple(v-witness[0] for v in witness)


class Shares(Graph):
    def __init__(self,h,leading=False,floor=0,ceiling=2000,width=6,rad=1):
        """h is an ordered sequence in ticks. Leading=True adds width-1 unknown months."""
        if width<1 or rad<0 or floor>ceiling or len(h)<width:
            raise ValueError("bounds")
        self.lead = (width-1) if leading else 0
        self.h,self.floor,self.ceiling,self.width,self.rad = h,floor,ceiling,width,rad
        n = len(h)+self.lead
        edges=[]
        for i in range(n):
            edges.extend([(i,i+1,ceiling),(i+1,i,-floor)])
        for j in range(width,n+1):
            a=h[j-1-self.lead]
            edges.extend([(j-width,j,width*(a+rad)),(j,j-width,-width*(a-rad))])
        super().__init__(n+1, edges)

    def interval(self,start,end,k,save=False):
        """Return bounds in percentage points and optionally monthly witnesses in ticks."""
        if not (k>=1 and 0<=start<=end<len(self.h) and start+1+self.lead>=k):
            raise ValueError("date window")
        i,j = start+1+self.lead,end+1+self.lead
        u,v = (j-k,i),(j,i-k)
        pos,hi = self.maximum(u,v)
        neg,lo = self.maximum(v,u)
        if -neg>pos:
            raise ValueError("bounds reversed")
        limits = Q(-neg,20*k),Q(pos,20*k)
        if not save:
            return limits
        paths = []
        for target,p in zip(limits,(lo,hi)):
            x = tuple(b-a for a,b in zip(p,p[1:]))
            assert min(x)>=self.floor and max(x)<=self.ceiling
            for t in range(self.width,len(x)+1):
                assert abs(sum(x[t-self.width:t])-self.width*self.h[t-1-self.lead])<=self.width*self.rad
            assert Q(sum(x[j-k:j])-sum(x[i-k:i]),20*k)==target
            paths.append(x)
        return limits,paths
