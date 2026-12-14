"""Sharp endpoint compatibility, DWS survey vintages. Run with Python 3.9+."""
import csv, hashlib, sys
from pathlib import Path
from itertools import combinations, product
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
BASE=HERE.parent
sys.path.insert(0,str(BASE/'validation'))
from validate import hull, endpoint, distance, contam, turn
FLOW=BASE/'data/flows.csv'
S='EUN'
def read(p):
    with p.open() as f: return list(csv.DictReader(f))

def kernels():
    assert hashlib.sha256(FLOW.read_bytes()).hexdigest()=='4c62726f9d2b7f00060176e8d7dae3206a16d196fbc2ac8c3da4d050b12830b2'
    out={}
    for r in read(FLOW):
        if r['month'] > '2022-01': continue
        c={i+j:int(r[i+j]) for i in S for j in S}
        assert min(c.values())>=0 and r['month'] not in out
        out[r['month']]={k:v/sum(c[k[0]+j] for j in S) for k,v in c.items()}
    return out

def points(r,K,lag):
    year=int(r['wave'])
    months=[f'{year-3+i//12}-{1+i%12:02}' for i in range(36+int(r['survey'][-2:]))]
    assert [months[i] for i in (0,35,-1)]==[r['first'],r['last'],r['survey']]
    matrices=[K[m] for m in months]
    return {(m,s):endpoint(matrices[i+1+lag:],s) for i,m in enumerate(months[:36]) for s in S}

def dot(a,b): return sum(x*y for x,y in zip(a,b))
def mix(w,pts): return tuple(dot(w,col) for col in zip(*pts))
def tv(x,y): return sum(abs(a-b) for a,b in zip(x,y))/2

def certificates(y,p,objective):
    H=hull(p)
    best=(2.,None,None)
    dirs=set(product((0.,1.),repeat=3))-{(0.,)*3,(1.,)*3}
    for a,b in zip(H,H[1:]+H[:1]):
        d=tuple(v-u for u,v in zip(a,b))
        normal=(d[1],-d[0],0.)
        scale=max(normal)-min(normal)
        if scale:
            dirs.add(tuple((v-min(normal))/scale for v in normal))
        lines=[(sg*(x-z),sg*h) for x,z,h in zip(a,y,d) for sg in (-1,1)] if objective=='tv' else [(x/z,h/z) for x,z,h in zip(a,y,d)]
        for t in [0.,1.]+[(c-u)/(v-w) for (u,v),(c,w) in combinations(lines,2) if v!=w]:
            if 0<=t<=1:
                x=mix((1-t,t),(a,b))
                err=tv(x,y) if objective=='tv' else max(0.,max(1-z/u for z,u in zip(y,x) if u>0))
                if err<best[0]: best=err,(a,b),(1-t,t)
    for a,b,c in zip([H[0]]*len(H),H[1:],H[2:]):
        w=tuple(turn(u,v,y)/turn(a,b,c) for u,v in ((b,c),(c,a),(a,b)))
        if min(w)>=0:
            best=0.,(a,b,c),w
            break
    err,P,w=best
    x=mix(w,P)
    assert abs(sum(w)-1)<1e-10 and min(w)>=0
    z=y if objective=='tv' or err==0 else tuple((yi-(1-err)*xi)/err for yi,xi in zip(y,x))
    assert min(z)>=-1e-9 and abs(sum(z)-1)<1e-9
    assert (abs(tv(x,y)-err) if objective=='tv' else tv(mix((1-err,err),(x,z)),y))<1e-10
    dual=(0.,(0.,)*3,0.)
    for a in sorted(dirs):
        c=max(dot(a,v) for v in p)
        gap=dot(a,y)-c
        if gap>0:
            dual=max(dual,(gap if objective=='tv' else gap/(1-c),a,c))
    assert abs(err-dual[0])<1e-10
    assert abs(err-(distance if objective=='tv' else contam)(y,p))<1e-10
    return err,list(zip(P,w)),dual,x,z

def generate():
    K=kernels()
    summary=[('wave lag initial tv_pp floor_pp exception_pct E_gap_pp U_gap_pp N_gap_pp').split()]
    proof=[('wave lag initial objective mixture_month_state_weight xE xU xN zE zU zN lower_bound aE aU aN support').split()]
    for r in read(HERE/'targets.csv'):
        raw=[float(r[s+'_pct'])/100 for s in S]
        y=tuple(v/sum(raw) for v in raw)
        assert abs(sum(raw)-1)<.00101
        radius=.0005+max(abs(a-b) for a,b in zip(y,raw))
        for lag in (0,1):
            grid=points(r,K,lag)
            for states in ('U','EU','UN','EUN'):
                p={v:k for k,v in grid.items() if k[1] in states}
                key=[r['wave'],lag,states]
                errs=[]
                for name in ('tv','alpha'):
                    err,pairs,(low,a,c),x,z=certificates(y,p,name)
                    errs.append(err)
                    witness='|'.join(f'{p[v][0]}:{p[v][1]}:{w}' for v,w in pairs if w)
                    proof.append([*key,name,witness,*x,*z,low,*a,c])
                gap=[max(min(col)-z,z-max(col),0.) for col,z in zip(zip(*p),y)]
                t,alpha=errs
                assert max(gap)<=t+1e-10 and t<=alpha+1e-10
                summary.append([*key,*[round(100*v,8) for v in (t,max(0,t-radius),alpha,*gap)]])
    return {'results.csv':summary,'proof.csv':proof}

if __name__=='__main__':
    for name,rows in generate().items():
        with (HERE/name).open('w',newline='') as f: csv.writer(f,lineterminator='\n').writerows(rows)
