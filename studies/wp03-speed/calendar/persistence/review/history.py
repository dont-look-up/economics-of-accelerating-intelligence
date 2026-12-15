"""Blind calendar reconstruction from four data files, standard library only."""
import csv
from decimal import Decimal as D, getcontext
from hashlib import sha256
from pathlib import Path
import sys

getcontext().prec = 40
HERE = Path(__file__).resolve().parent
ZERO = D(0)
ONE = D(1)
EPS = D('1e-28')
JOBS = 'EUN'
E = (ONE,ZERO,ZERO)
U = (ZERO,ONE,ZERO)
N = (ZERO,ZERO,ONE)
BASIS = (E,U,N)
FIRST = (ZERO,ONE,ZERO,ZERO,ZERO)
GRID = tuple(D(i)/4 for i in range(-4,5))


def read(root,name):
    with (root/name).open(encoding='utf-8',newline='') as stream:
        return list(csv.DictReader(stream))


def check(root):
    for line in (HERE/'inputs.sha256').read_text(encoding='utf-8').splitlines():
        digest,path = line.split(maxsplit=1)
        assert sha256((root/path).read_bytes()).hexdigest()==digest,path


def date_index(text):
    y,m=map(int,text.split('-'))
    assert 1<=m<=12
    return 12*(y-1995)+m-1


def date_name(k):
    y,m=divmod(k,12)
    return f'{1995+y}-{m+1:02d}'


def out(*items):
    print(' | '.join(f'{v:.12f}' if isinstance(v,D) else str(v) for v in items))


def dot(x,y):
    return sum(a*b for a,b in zip(x,y,strict=True))


def advance(x,matrix):
    return tuple(dot(x,col) for col in zip(*matrix,strict=True))


def normalize(x):
    s=sum(x)
    assert min(x)>=0 and s>0
    return tuple(v/s for v in x)


def mix(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b,strict=True))


def tv(a,b):
    return sum(abs(x-y) for x,y in zip(a,b,strict=True))/2


def flows(root):
    counts={}
    for r in read(root,'data/flows.csv'):
        k=date_index(r['month'])
        if k<0:
            continue
        assert k not in counts
        cells=[r[i+j] for i in JOBS for j in JOBS]
        if '.' in cells:
            assert all(c=='.' for c in cells)
            continue
        counts[k]=tuple(tuple(D(r[i+j]) for j in JOBS) for i in JOBS)
    stop=date_index('2025-09')
    assert all(k in counts for k in range(stop+1))
    assert stop+1 not in counts and stop+2 not in counts
    return counts,{k:tuple(normalize(row) for row in x) for k,x in counts.items()}


def collapse(v):
    return v[0],v[1]+v[2],v[3]+v[4]


def history_rows(counts,p,theta):
    # m describes the synthetic population just before the current flow.
    m=normalize(tuple(map(sum,counts[0])))
    five=None
    steps=[]
    worst=ZERO
    for t in range(date_index('2025-09')+1):
        now=advance(m,p[t])
        from_e=[m[0]*p[t][0][j] for j in (1,2)]
        target=(now[0],from_e[0],now[1]-from_e[0],from_e[1],now[2]-from_e[1])
        assert min(target)>0
        if five is None:
            five=target
        worst=max(worst,tv(five,target))
        assert worst<EPS
        if t==date_index('2025-09'):
            break
        e,u,n=p[t+1][0]
        kernel=[(e,u,ZERO,n,ZERO)]
        for j in (1,2):
            r=from_e[j-1]/now[j]
            e,u,n=p[t+1][j]
            assert 0<r<1 and 0<e<1
            independent=r*e
            low,high=max(ZERO,r+e-1),min(r,e)
            joint=(1-abs(theta))*independent+abs(theta)*(high if theta>0 else low)
            assert low-EPS<=joint<=high+EPS
            for job in (joint/r,(e-joint)/(1-r)):
                assert -EPS<=job<=1+EPS
                job=max(ZERO,min(ONE,job))
                kernel.append((job,ZERO,(1-job)*u/(u+n),ZERO,(1-job)*n/(u+n)))
            check_row=mix(collapse(kernel[-1]),collapse(kernel[-2]),r)
            worst=max(worst,tv(check_row,p[t+1][j]))
        assert max(abs(sum(row)-1) for row in kernel)<EPS
        five=advance(five,kernel)
        steps.append(tuple(kernel))
        m=now
    assert worst<EPS
    return steps,worst


def waits(steps,age):
    # Continuation if still nonemployed tomorrow always belongs to an unattached state.
    # Current U following E is needed only at entry.
    continuation=[(ONE,ONE)]*(len(steps)+1)
    first=[ONE]*len(continuation)
    for h in range(2,age+1):
        rest=[]
        first=[]
        for t in range(len(continuation)-1):
            w,v=continuation[t+1]
            def one_more(i):
                q=steps[t][i]
                return 1+q[2]*w+q[4]*v
            rest.append((one_more(2),one_more(4)))
            first.append(one_more(1))
        continuation=rest
    return first


def delta(values):
    sums=[ZERO]
    for v in values:
        sums.append(sums[-1]+v)
    return [(5*(sums[i+36]-sums[i+24])-(sums[i+60]-sums[i]))/60
            for i in range(len(values)-59)]


def dates(root):
    rows=read(root,'historical/targets.csv')
    last,=[r for r in read(root,'validation/targets.csv') if r['age']=='20plus']
    rows.append(dict(**last,wave='2024',survey='2024-01',first='2021-01',last='2023-12'))
    for r in rows:
        months=range(date_index(r['first']),date_index(r['last'])+1)
        yield r['wave'],months,date_index(r['survey']),normalize(tuple(D(r[j+'_pct']) for j in JOBS))


def cross(a,b,z):
    return (b[0]-a[0])*(z[1]-a[1])-(b[1]-a[1])*(z[0]-a[0])


def hull(values):
    # Use E,U coordinates. Hull order is counterclockwise.
    points=sorted(set(values))
    def chain(seq):
        edge=[]
        for z in seq:
            while len(edge)>=2 and cross(edge[-2],edge[-1],z)<=D('1e-33'):
                edge.pop()
            edge.append(z)
        return edge[:-1]
    result=chain(points)+chain(reversed(points))
    assert len(result)>=3
    return result


def normal(f):
    z=min(f)
    return tuple((a-z)/(max(f)-z) for a in f)


def faces(poly):
    for a,b in zip(poly,poly[1:]+poly[:1]):
        yield a,b,normal((b[1]-a[1],a[0]-b[0],ZERO))


def location(poly,y):
    # TV on three probabilities is the largest absolute coordinate error.
    # Unit-oscillation payoffs give the dual lower bound. Its linear
    # pieces meet at edge normals and coordinate directions.
    tests=[(dot(y,f)-dot(a,f),f) for a,b,f in faces(poly)]
    for f in (*BASIS,*[tuple(1-k for k in a) for a in BASIS]):
        tests.append((dot(y,f)-max(dot(a,f) for a in poly),f))
    gap,axis=max(tests)
    if gap<=EPS:
        for a,b in zip(poly[1:-1],poly[2:]):
            c=poly[0]
            size=cross(c,a,b)
            weights=(cross(y,a,b)/size,cross(c,y,b)/size,cross(c,a,y)/size)
            if min(weights)>=-EPS:
                return ZERO,axis,list(zip((c,a,b),weights))
        raise ArithmeticError('point not in polygon')
    # Each segment has a piecewise affine L1 cost. Its breakpoints
    # are targets in individual coordinates, in addition to its endpoints.
    best=D(2)
    for a,b,_ in faces(poly):
        knots=[ZERO,ONE]+[(k-i)/(j-i) for i,j,k in zip(a,b,y) if i!=j and min(i,j)<k<max(i,j)]
        for t in knots:
            cost=tv(y,mix(a,b,t))
            if cost<best:
                best,proof=cost,[(a,1-t),(b,t)]
    assert abs(best-gap)<EPS
    return best,axis,proof


def survey(steps,months,when,target):
    points=[]
    for d in months:
        state=FIRST
        for t in range(d,when):
            state=advance(state,steps[t])
        assert abs(sum(state)-1)<EPS
        points.append(collapse(state))
    value,axis,proof=location(hull(points),target)
    witness=tuple(sum(v[j]*w for v,w in proof) for j in range(3))
    assert min(w for v,w in proof)>=-EPS and abs(tv(target,witness)-value)<EPS
    assert min(dot(target,axis)-dot(v,axis) for v in points)>=value-EPS or value==0
    return value


def sign(x):
    return 1 if x>D('1e-9') else -1 if x<D('-1e-9') else 0


def summarize(root):
    counts,p=flows(root)
    static,_=history_rows(counts,p,ZERO)
    base=delta(waits(static,60))
    assert all(map(sign,base))
    endpoint={}
    for theta in GRID:
        steps,err=history_rows(counts,p,theta)
        w=delta(waits(steps,60))
        changed={j for j,(x,y) in enumerate(zip(base,w)) if sign(x)*sign(y)<0}
        out('wait',theta,len(w),sum(sign(x)>0 for x in w),sum(sign(x)<0 for x in w),len(changed),
            sum(abs(w[j]-base[j])>=D('.1') for j in changed),min(w),max(w),
            max(abs(x-y) for x,y in zip(w,base)))
        if abs(theta)==1:
            endpoint[theta]=(steps,w,changed)
        if theta in (-1,0,1):
            for k,x in enumerate(w):
                out('start',theta,date_name(k),x)
        for wave,months,when,target in dates(root):
            out('DWS',theta,wave,survey(steps,months,when,target))
    a,b=endpoint[-1][2],endpoint[1][2]
    out('union',len(a|b),len(a&b),len(a-b),len(b-a))
    return static,base,endpoint


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    folder=Path(sys.argv[1]) if len(sys.argv)>1 else HERE.parent
    check(folder)
    summarize(folder)
