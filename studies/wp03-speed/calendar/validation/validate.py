"""Sharp endpoint compatibility, unrestricted monthly chain. Python standard library."""
from itertools import combinations
from pathlib import Path
import math, csv, sys, hashlib
S='EUN'

def turn(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])

def hull(points):
    def chain(seq):
        side=[]
        for x in seq:
            while len(side)>1 and turn(side[-2],side[-1],x)<=0: side.pop()
            side.append(x)
        return side
    seq=sorted(set(points))
    if len(seq)==1: return seq
    return chain(seq)[:-1]+chain(seq[::-1])[:-1]

def distance(y,points):
    poly=hull(points)
    edges=list(zip(poly,poly[1:]+poly[:1]))
    if len(poly)>2 and all(turn(a,b,y)>=-1e-14 for a,b in edges):
        return 0.
    # TV on three statuses equals infinity norm. On each edge minimize a
    # max of six affine functions via endpoints and pairwise crossings.
    best=math.inf
    for a,b in edges:
        lines=[(sgn*(x-z),sgn*(v-x)) for x,v,z in zip(a,b,y) for sgn in [-1,1]]
        candidates=[0,1]+[(c-u)/(v-d) for (u,v),(c,d) in combinations(lines,2) if v!=d]
        best=min(best,min(max(u+v*t for u,v in lines) for t in candidates if 0<=t<=1))
    return best

def contam(y,points):
    # min alpha for y=(1-alpha)x+alpha z where x in hull and z unrestricted.
    # For exact fit y in hull. Otherwise maximize min_j y_j/x_j on edges:
    # minimizing max_j x_j/y_j over x has optimum at boundary unless x=y.
    if distance(y,points)<1e-12: return 0.
    poly=hull(points)
    best=1.
    for a,b in zip(poly,poly[1:]+poly[:1]):
        t0=[0.,1.]
        for i,j in combinations(range(3),2):
            c=a[i]*y[j]-a[j]*y[i]
            v=(b[i]-a[i])*y[j]-(b[j]-a[j])*y[i]
            if v: t0.append(-c/v)
        for t in t0:
            if 0<=t<=1:
                x=[ai+(bi-ai)*t for ai,bi in zip(a,b)]
                best=min(best,max(0.,max(1-yi/xi for yi,xi in zip(y,x) if xi>0)))
    return best

def endpoint(transition,initial):
    x=[float(i==initial) for i in S]
    for P in transition:
        x=[sum(x[k]*P[i+j] for k,i in enumerate(S)) for j in S]
    assert abs(sum(x)-1)<1e-12
    return tuple(x)

def load(path):
    with path.open() as f:
        rows=[r for r in csv.DictReader(f) if '2021-01'<=r['month']<='2024-01']
    assert [r['month'] for r in rows]==[f'{2021+i//12}-{i%12+1:02}' for i in range(37)]
    P=[]
    for r in rows:
        counts={i+j:int(r[i+j]) for i in S for j in S}
        assert min(counts.values())>=0
        P.append({k:v/sum(counts[k[0]+j] for j in S) for k,v in counts.items()})
    return P

def main():
    path=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'data/flows.csv'
    print(hashlib.sha256(path.read_bytes()).hexdigest())
    P=load(path)
    with open('targets.csv') as f: targets=list(csv.DictReader(f))
    out=[]
    with open('points.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['lag','initial','loss_month','E','U','N'])
        for lag in (0,1):
            by={}
            for state in S:
                by[state]=[]
                for i in range(36):
                    x=endpoint(P[i+1+lag:],state)
                    w.writerow([lag,state,f'{2021+i//12}-{i%12+1:02}',*x])
                    by[state].append(x)
            for states in ('U','EU','UN','EUN'):
                pts=[x for s in states for x in by[s]]
                for r in targets:
                    if r['N_pct']=='.': continue
                    target=[float(r[k+'_pct']) for k in S]
                    y=[v/sum(target) for v in target]
                    tv=distance(y,pts)
                    alpha=contam(y,pts)
                    gap=[max(min(col)-z,z-max(col),0.) for col,z in zip(zip(*pts),y)]
                    assert max(gap)<=tv+1e-10 and tv<=alpha+1e-10
                    out.append([lag,states,r['age'],*[round(100*z,8) for z in [tv,max(0,tv-.0005),alpha,*gap]]])
    with open('results.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('lag initial age min_tv_pp rounding_floor_pp contamination_pct gap_E_pp gap_U_pp gap_N_pp'.split())
        w.writerows(out)
if __name__=='__main__': main()
