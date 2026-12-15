"""Exact integer transshipment with explicit primal and dual witnesses."""
from fractions import Fraction as F
from heapq import heappush,heappop
from math import lcm
from itertools import permutations,combinations

UNNAMED="other"


class Network:
    def __init__(self):
        self.nodes={}
        self.neighbors=[]
        self.arcs=[]

    def node(self,name):
        if name not in self.nodes:
            self.nodes[name]=len(self.neighbors)
            self.neighbors.append([])
        return self.nodes[name]

    def add(self,left,right,limit,price=0):
        assert type(limit)==type(price)==int and limit>=0
        i=self.node(left)
        j=self.node(right)
        k=len(self.arcs)
        self.arcs.extend([[i,j,price,limit],[j,i,-price,0]])
        self.neighbors[i].append(k)
        self.neighbors[j].append(k+1)
        return k

    def solve(self,target):
        # All original arcs form a directed acyclic graph. Initialize
        # feasible node potentials with a zero-price artificial source.
        m=len(self.neighbors)
        p=[0]*m
        for step in range(m):
            any_update=False
            for i,j,c,k in self.arcs:
                if k and p[j]>p[i]+c:
                    p[j]=p[i]+c
                    any_update=True
            if not any_update:
                break
        else:
            raise ArithmeticError("Negative initial cycle")
        s,t=self.nodes["s"],self.nodes["t"]
        delivered=0
        iterations=0
        while delivered<target:
            dist=[None]*m
            path=[None]*m
            dist[s]=0
            heap=[(0,s)]
            while heap:
                d,u=heappop(heap)
                if d!=dist[u]:
                    continue
                if u==t:
                    break
                for k in self.neighbors[u]:
                    i,j,c,room=self.arcs[k]
                    if not room:
                        continue
                    cost=c+p[i]-p[j]
                    assert cost>=0
                    z=d+cost
                    if dist[j] is None or z<dist[j]:
                        path[j]=k
                        dist[j]=z
                        heappush(heap,(z,j))
            assert dist[t] is not None,"An infeasible case reached optimization"
            p=[u+(min(v,dist[t]) if v is not None else dist[t]) for u,v in zip(p,dist)]
            u=t
            moved=target-delivered
            chain=[]
            while u!=s:
                edge=path[u]
                chain.append(edge)
                u=self.arcs[edge][0]
                moved=min(moved,self.arcs[edge][3])
                assert len(chain)<=m
            assert moved>0
            for k in chain:
                self.arcs[k][3]-=moved
                self.arcs[k^1][3]+=moved
            iterations+=1
            assert iterations<4000
            delivered+=moved
        objective=0
        dual=target*(p[t]-p[s])
        balance=[0]*m
        for k in range(0,len(self.arcs),2):
            i,j,c,room=self.arcs[k]
            amount=self.arcs[k+1][3]
            assert room>=0 and amount>=0
            balance[i]+=amount
            balance[j]-=amount
            reduced=c+p[i]-p[j]
            assert (not room or reduced>=0) and (not amount or reduced<=0)
            objective+=c*amount
            dual+=min(0,reduced)*(amount+room)
        assert all(z==(target if i==s else -target if i==t else 0)
                   for i,z in enumerate(balance))
        assert objective==dual
        return objective,iterations


def cuts(x,room,base,typ,caps,limit):
    """All named wrappers have a common cell cap. The largest k supplies
    give the tightest cut among subsets with cardinality k."""
    rows=[]
    order=sorted(x,key=x.get,reverse=True)
    for k in range(1,len(order)+1):
        available={i:min(room[i],k*limit*base[i]) if limit else room[i] for i in room}
        h=sum(min(caps[t],sum(available[i] for i in room if typ[i]==t)) for t in caps)
        need=sum(x[j] for j in order[:k])
        rows.append((k,need,h,h-need))
    return rows


def sorted_solution(x,weight,room,typ,caps,score,sign):
    """Independent monotone pairing for uncapped assignments."""
    chosen=[]
    remaining=caps.copy()
    for i in sorted(room,key=lambda a:sign*score[a]):
        t=typ[i]
        take=min(remaining[t],room[i])
        if take:
            chosen.append([i,take])
            remaining[t]-=take
    assert not any(remaining.values())
    chosen.reverse()
    value=F()
    for j in sorted(x,key=weight.get,reverse=True):
        left=x[j]
        while left:
            i,avail=chosen[-1]
            entered=min(avail,left)
            value+=entered*weight[j]*score[i]
            left-=entered
            chosen[-1][1]-=entered
            if entered==avail:
                chosen.pop()
    return value


def solve(x,weight,room,base,typ,caps,score,limit=None,upper=False):
    total=sum(caps.values())
    assert total>=sum(x.values())
    supply={**x,UNNAMED:total-sum(x.values())}
    prices={**weight,UNNAMED:F()}
    sign=-1 if upper else 1
    q=lcm(*(z.denominator for z in [*supply.values(),*room.values(),*caps.values(),
                                   *((limit or 1)*b for b in base.values())]))
    p=lcm(*(v.denominator for v in score.values()))*lcm(*(v.denominator for v in prices.values()))
    def units(amount):
        scaled=amount*q
        assert scaled.denominator==1
        return int(scaled)
    net=Network()
    links={}
    for j,amount in supply.items():
        net.add("s",("wrapper",j),units(amount))
        for i in room:
            value=sign*prices[j]*score[i]*p
            assert value.denominator==1
            cap=amount if j==UNNAMED or limit is None else min(amount,limit*base[i])
            links[i,j]=net.add(("wrapper",j),("cell",i),units(cap),int(value))
    for i,available in room.items():
        net.add(("cell",i),("type",typ[i]),units(available))
    for t,available in caps.items():
        net.add(("type",t),"t",units(available))
    bill,iterations=net.solve(units(total))
    slots={k:F(net.arcs[link+1][3],q) for k,link in links.items()}
    for j,amount in supply.items():
        assert sum(slots[i,j] for i in room)==amount
    for i in room:
        assert sum(slots[i,j] for j in supply)<=room[i]
        if limit is not None:
            assert all(slots[i,j]<=limit*base[i] for j in x)
    for t in caps:
        assert sum(slots[i,j] for i in room if typ[i]==t for j in supply)==caps[t]
    value=sum(z*prices[j]*score[i] for (i,j),z in slots.items())
    assert value==F(sign*bill,q*p)
    if limit is None:
        assert value==sorted_solution(x,weight,room,typ,caps,score,sign)
    return value,{k:z for k,z in slots.items() if z},iterations


def tests():
    # Signed objective, a shared type limit, and an unpriced competitor.
    # Enumerate every integer assignment. Integrality gives exact LP extrema.
    x={"j":F(2),"k":F(1),"m":F(1)}
    w={"j":F(2,9),"k":F(1,8),"m":F(0)}
    room={"a":F(2),"b":F(2),"c":F(3)}
    base={i:F(2) for i in room}
    typ={"a":1,"b":1,"c":2}
    caps={1:F(3),2:F(2)}
    score={"a":F(-1,4),"b":F(1,2),"c":F(1,5)}
    labels=["j","j","k","m",UNNAMED]
    for limit in (None,F(1,2)):
        outcomes=[]
        for pair in (["a","a","b"],["a","b","b"]):
            cells=pair+["c","c"]
            for items in permutations(labels):
                pairs=list(zip(cells,items))
                if limit and any(pairs.count((a,j))>1 for a,j in pairs if j!=UNNAMED):
                    continue
                outcomes.append(sum(score[a]*w.get(j,F()) for a,j in pairs))
        for upper,truth in [(False,min(outcomes)),(True,max(outcomes))]:
            assert solve(x,w,room,base,typ,caps,score,limit,upper)[0]==truth
        for k,amount,capacity,slack in cuts(x,room,base,typ,caps,limit):
            assert amount==max(sum(x[j] for j in r) for r in combinations(x,k))
            assert slack>=0
    assert cuts(x,room,base,typ,caps,F(1,5))[0][-1]<0
