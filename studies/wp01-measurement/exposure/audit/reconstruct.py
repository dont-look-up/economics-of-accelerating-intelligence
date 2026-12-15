"""Independent WP01-X reconstruction, prepared before seeing the original results."""
import csv
import math
import sys
from pathlib import Path
from decimal import Decimal as D
from collections import Counter, deque
from itertools import combinations, permutations, groupby
from statistics import mean
from random import Random
from hashlib import sha256

ROOT=Path(__file__).resolve().parents[1]
G=Path(sys.argv[1]).absolute() if len(sys.argv)>1 else ROOT.parent/'global'
INPUT=ROOT/'data'


def read(file):
    with file.open(newline='',encoding='utf-8') as f:
        return list(csv.DictReader(f))


def table(file):
    data=read(file)
    d={('XKX' if r['code']=='KOS' else r['code']):r for r in data}
    assert len(data)==len(d)
    return d


def f(v):
    return 'NA' if v is None else ('%.8f'%v)


def mid(coordinates):
    # Twice the centred rank, from signs of pairwise differences.
    return {i:sum((x>y)-(x<y) for y in coordinates.values()) for i,x in coordinates.items()}


def cosine(x,y):
    assert x.keys()==y.keys()
    a=sum(x[i]*y[i] for i in x)
    b=sum(v*v for v in x.values())
    c=sum(v*v for v in y.values())
    if b*c==0:
        return None
    return a/(b*c)**.5


def rankpartial(x,y,z):
    a,b,c=map(mid,(x,y,z))
    def fit(a):
        den=sum(t*t for t in c.values())
        num=sum(a[i]*c[i] for i in a)
        return {i:den*a[i]-num*c[i] for i in a}
    return f(cosine(a,b)),f(cosine(a,c)),f(cosine(b,c)),f(cosine(fit(a),fit(b)))


def summarize(x,y,select=None,raw=False):
    assert x.keys()==y.keys()
    ds=co=tx=ty=tb=0
    for i,j in combinations(x,2):
        if select and not select(i,j):
            continue
        u=x[i]-x[j]
        v=y[i]-y[j]
        if not u and not v: tb+=1
        elif not u: tx+=1
        elif not v: ty+=1
        elif u*v<0: ds+=1
        else: co+=1
    n=ds+co
    share=ds/n if n else None
    if raw:
        return (ds,n,share)
    print('n',len(x),'D C Xonly Yonly both',ds,co,tx,ty,tb,'share',f(share),end=' ')
    if select:
        print()
        return
    tau=(ds+co+tx)*(ds+co+ty)
    k=len(x)//4
    best=lambda w:set(sorted(w,key=lambda i:(-w[i],i))[:k])
    print('rho tau',f(cosine(mid(x),mid(y))),f((co-ds)/math.sqrt(tau) if tau else None),
          'joint/q',len(best(x)&best(y)),k)


def compatible(box):
    # Direct greedy certificate, independent of matching implementation.
    seq=[]
    todo=set(box)
    minima=[-math.inf,-math.inf]
    while todo:
        candidates=[i for i in todo if all(all(box[i][u]<=box[j][u+1] for u in (0,2)) for j in todo)]
        if not candidates:
            return None
        i=min(candidates)
        minima=[max(minima[s],box[i][2*s]) for s in (0,1)]
        assert all(minima[s]<=box[i][2*s+1] for s in (0,1))
        seq.append(i)
        todo.remove(i)
    return seq


def maximum(box):
    keys=sorted(box)
    n=len(keys)
    s,t=2*n,2*n+1
    net=[set() for _ in range(2*n+2)]
    def arc(i,j):
        net[i].add(j)
    forced=[]
    for a,i in enumerate(keys):
        arc(s,a)
        arc(n+a,t)
        for b,j in enumerate(keys):
            if box[i][1]<box[j][0] and box[i][2]>box[j][3]:
                arc(a,n+b)
                forced.append((i,j))
    flow=0
    while True:
        q=deque([s])
        p={s:None}
        while q and t not in p:
            u=q.popleft()
            for v in net[u]:
                if v not in p:
                    p[v]=u
                    q.append(v)
        if t not in p:
            break
        cur=t
        while cur!=s:
            prev=p[cur]
            net[prev].remove(cur)
            net[cur].add(prev)
            cur=prev
        flow+=1
    keep=[label for a,label in enumerate(keys) if a in p and a+n not in p]
    assert len(keep)==n-flow
    sequence=compatible({i:box[i] for i in keep})
    assert sequence is not None
    return forced,flow,sequence


def tiny():
    rng=Random(197)
    for trial in range(80):
        labels=list(range(1+trial%6))
        box={i:tuple(sum([sorted([rng.randrange(8),rng.randrange(8)]) for _ in (0,1)],[]))
             for i in labels}
        def ok(p):
            for u in (0,2):
                floor=0
                for i in p:
                    floor=max(floor,box[i][u])
                    if floor>box[i][u+1]:
                        return False
            return True
        k=max(k for k in range(len(labels)+1) if any(map(ok,permutations(labels,k))))
        assert len(maximum(box)[2])==k
    print('80 permutation checks passed')


for item in ['data/frame.csv','data/europe.csv','imputation/flags.csv']:
    assert sha256((G/item).read_bytes()).hexdigest() in (ROOT/'design.md').read_text()
fr=table(G/'data/frame.csv')
eu=table(G/'data/europe.csv')
flags=set(' '.join(r['codes_with_marker'] for r in read(G/'imputation/flags.csv')).split())
E=table(INPUT/'exposure.csv')
core={i for i,r in E.items() if r['quality']!='low'}
use={i for i,r in fr.items() if r['q2_26']}
S=sorted(core&use)
strict=[i for i in S if all(fr[i][z] for z in ('population','gdp','age','employment'))]
economic=[i for i in S if fr[i]['status']=='in frame']
print('input counts',len(E),len(core),len(use),len(S),len(strict),len(economic))
print('no match',*sorted(core-use))
print('no core exposure',*sorted(use-core))
print('flags',len(flags),*sorted(flags&core&use))


def col(data,label,keys):
    return {i:D(data[i][label]) for i in sorted(keys)}


def xp(keys,a='x',b='q2_26',file=fr):
    return col(E,a,keys),col(file,b,keys)


def report(label,keys,a='x',b='q2_26',file=fr):
    x,y=xp(keys,a,b,file)
    print(label,end=' ')
    summarize(x,y)


for label,keys in [('core',S),('broad',use&E.keys()),('no_flags',set(S)-flags),
                   ('economic',economic),('strict',strict),
                   ('high',[i for i in S if E[i]['quality']=='high']),
                   ('early',[i for i in S if int(E[i]['year'])<=2022]),
                   ('late',[i for i in S if int(E[i]['year'])>=2022])]:
    report(label,keys)
for label in ['h1_25','h2_25','q1_26','prior_q1_26']:
    report(label,[i for i in S if fr[i][label]],b=label)
for label in sorted({fr[i]['region'] for i in S}):
    keys=[i for i in S if fr[i]['region']==label]
    if len(keys)>=5:
        report(label,keys)
x,y=xp(S)
for equal in [True,False]:
    print('within income' if equal else 'across income',end=' ')
    summarize(x,y,select=lambda i,j:fr[i]['wdi_income_group'] and fr[j]['wdi_income_group']
              and (fr[i]['wdi_income_group']==fr[j]['wdi_income_group'])==equal)
for label in sorted({fr[i]['wdi_income_group'] for i in S}):
    report(label,[i for i in S if fr[i]['wdi_income_group']==label])
for a in ('x','wc'):
    keys=[i for i in S if E[i][a] and fr[i]['gdp'] and fr[i]['population']]
    z={i:D(fr[i]['gdp'])/D(fr[i]['population']) for i in keys}
    print('conditional',a,len(keys),*rankpartial(*xp(keys,a),z))
matched=[i for i in S if E[i]['enriched'] and E[i]['mechanism']]
for label,keys in [('common wage',matched),
                   ('agree',[i for i in matched if E[i]['enriched']==E[i]['mechanism']]),
                   ('recent wage',[i for i in matched if min(int(E[i]['e_year']),int(E[i]['m_year']))>=2022])]:
    for a in ('x','enriched','mechanism','m_x'):
        report(label+' '+a,keys,a)
for kind,keys in [('core',S),('strict',strict),('economic',economic)]:
    for m in ('population','age','employment','gdp'):
        d={i:D(fr[i][m]) for i in keys if fr[i][m]}
        yes=no=D(0)
        for i,j in combinations(d,2):
            sign=(x[i]-x[j])*(y[i]-y[j])
            if sign<0: no+=d[i]*d[j]
            if sign>0: yes+=d[i]*d[j]
        print('weights',kind,m,len(d),'coverage',f(sum(d.values())/D(fr['WLD'][m])),
              'pair_share',f(no/(yes+no)))
for a in ('persons','firms','h1_25'):
    region=[i for i in eu if eu[i]['eu']=='1' and i in core and eu[i]['persons'] and eu[i]['firms']]
    if a!='h1_25':
        report('EU available '+a,region,b=a,file=eu)
    region=sorted(set(region)&use)
    report('EU common '+a,region,b=a,file=fr if a=='h1_25' else eu)
    report('EU ex NL '+a,set(region)-{'NLD'},b=a,file=fr if a=='h1_25' else eu)
for src,fields in [('lac',['automation','augmentation','uncertain','total']),('wp121',['display_total'])]:
    data=table(INPUT/(src+'.csv'))
    for field in fields:
        for group in [data.keys()&use,data.keys()&use&core]:
            print(src,field,end=' ')
            summarize(col(data,field,group),col(fr,'q2_26',group))


def loo(keys):
    xx,yy=xp(keys)
    cases=[]
    for i in keys:
        ds,n,share=summarize(*xp(set(keys)-{i}),raw=True)
        cases.append((share,i,ds,n))
    print('loo extrema',min(cases),max(cases))
    for i in ('USA','CHN','IND','DEU'):
        print('drop',i,[a for a in cases if a[1]==i])
    report('drop jointly',set(keys)-{'USA','CHN','IND','DEU'})
    r=len(keys)//10
    drop=[sorted(keys,key=lambda i:(-z[i],i)) for z in (xx,yy)]
    for axis,labels in zip(('x','y'),drop):
        report('trim '+axis,labels[r:-r])
    report('trim both',set(drop[0][r:-r])&set(drop[1][r:-r]))
    rx,ry=mid(xx),mid(yy)
    print('largest rank gaps',sorted(((abs(rx[i]-ry[i])/2,i) for i in keys),reverse=True)[:6])
    print('max incident reversals',sorted(((sum((xx[i]-xx[j])*(yy[i]-yy[j])<0
            for j in keys),i) for i in keys),reverse=True)[:6])


loo(S)
tiny()
for dx,dy,free in [('0','0',False),('.00005','.05',False),('.005','1',False),
                   ('.01','2',False),('.01','2',True)]:
    ex,ey=D(dx),D(dy)
    m=flags if free else set()
    box={i:(max(0,x[i]-ex),min(1,x[i]+ex),
            *( (0,100) if i in m else (max(0,y[i]-ey),min(100,y[i]+ey)) )) for i in S}
    edges,ndelete,order=maximum(box)
    gaps=[(y[i]-y[j],i,j) for i in S for j in S if x[i]+ex<x[j]-ex and i not in m and j not in m]
    best=max(gaps)
    print('boxes',dx,dy,free,'forced delete retained radius gap',len(edges),ndelete,len(order),best[0]/2,best)
    print('optimal ordering',' '.join(order))
work=table(INPUT/'work.csv')
bad={i for i in work if not work[i]['b14']}
for i,j in combinations(work,2):
    if work[i]['group']==work[j]['group'] and work[i]['b14'] and work[j]['b14']:
        if (int(work[i]['b15'])-int(work[j]['b15']))*(int(work[i]['b14'])-int(work[j]['b14']))<0:
            bad.update([i,j])
print('conflict or missing',' '.join(sorted(bad)))
for label,remove in [('all',set()),('ex flags',{i for i in work if int(work[i]['c1_flag'])}),
                     ('ex conflicts',bad)]:
    for basis in ['x','y','y alone']:
        for sign in (1,-1):
            totals=Counter()
            for group in sorted(set(r['group'] for r in work.values())):
                subset={i for i in work if work[i]['group']==group}-remove
                if basis!='y alone': subset&=core
                if basis!='x': subset&=use
                score=col(E,'x',subset) if basis=='x' else col(fr,'q2_26',subset)
                position={i:sign*int(work[i]['b15']) for i in subset}
                ds,nt,_=summarize(score,position,raw=True)
                totals.update(n=len(score),discord=ds,both=nt)
                if basis=='x':
                    candidate={i:(score[i]-D('.01'),score[i]+D('.01'),position[i]-2,position[i]+2)
                               for i in score}
                    totals.update(robust=len(maximum(candidate)[0]))
                if label=='all' and sign==1:
                    print('work by block',basis,group,len(score),ds,nt)
            print('work',label,basis,sign,sorted(totals.items()))
weights=table(INPUT/'weights.csv')
occupation=read(INPUT/'occupation.csv')
two={}
for key,rows in groupby(sorted(occupation,key=lambda r:r['isco4']),key=lambda r:r['isco4'][:2]):
    a=list(rows)
    two[key]=[mean(D(r['published_mean']) for r in a),
              mean(D(r['task_sum'])/D(r['tasks']) for r in a),
              sum(D(r['task_sum']) for r in a)/sum(D(r['tasks']) for r in a)]
for style in range(3):
    alt={}
    for i,r in weights.items():
        k=[c for c in r if c!='code' and r[c]]
        den=sum(D(r[c]) for c in k)
        assert abs(den-1)<D('.000001')
        alt[i]=sum(D(r[c])*two[c][style] for c in k)/den
    errors={i:abs(alt[i]-D(E[i]['x'])) for i in alt}
    print('recovery',style,len(alt),sum(v>D('.00005000001') for v in errors.values()),
          f(max(errors.values())))
    summarize({i:alt[i] for i in S},y)


# Additional tail questions after the first blind run, see notes.md.
def tail(w,k):
    edge=sorted(w.values(),reverse=True)[k-1]
    must={i for i in w if w[i]>edge}
    tie=sorted(i for i in w if w[i]==edge)
    sets=[must|set(a) for a in combinations(tie,k-len(must))]
    return sets


for k in range(1,len(S)+1):
    xs,ys=tail(x,k),tail(y,k)
    joint=[len(a&b) for a in xs for b in ys]
    print('tail',k,joint[0],min(joint),max(joint))
top=sorted(S,key=lambda i:(-x[i],i))
q=len(top)//4
parts={'top':top[:q],'middle':top[q:-q],'bottom':top[-q:]}
for name,keys in parts.items():
    report('inside '+name,keys)
for i,j in combinations(parts,2):
    a,b=parts[i],parts[j]
    print('between',i,j,end=' ')
    summarize(x,y,lambda u,v:(u in a and v in b) or (v in a and u in b))
cx,cy=mid(x),mid(y)
order=sorted(S,key=lambda i:(-abs(cx[i]-cy[i]),i))
report('drop five gaps',order[5:])
