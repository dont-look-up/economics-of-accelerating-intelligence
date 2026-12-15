"""Conditional US extensions after viewing aggregate follow-up counts."""
from itertools import product
from functools import lru_cache
from fractions import Fraction as Q
from collections import defaultdict,Counter
from pathlib import Path
import argparse
from tempfile import TemporaryDirectory
from arithmetic import read, save, verify, HERE
import waves

WAVE=(628,488,608)
ORDER=waves.ORDER


def near(observed,target,mode):
    """Observed is an integer numerator and denominator in units of .001."""
    k,n=observed
    z,s=target
    # Compare k/n with [(z-.5)^s,(z+.5)^s] including integer bounds.
    lo=n*(2*z-1)**s
    hi=n*(2*z+1)**s
    val=k*(2**s)
    if lo<val<hi:
        return True
    if val in (lo,hi):
        return mode=="closed" or (mode=="even" and z%2==0) or (mode=="up" and val==lo)
    return False


def thousand(v):
    z=Q(v)*1000
    assert int(z)==z
    return int(z)


def binary(n,m,s,mode):
    k=round(m*n/1000)
    assert n<1000  # at most one admissible integer
    if not near((1000*k,n),(m,1),mode):
        return None
    if s and (n<2 or not near((10**6*k*(n-k),n*(n-1)),(s,2),mode)):
        return None
    return k


def arm_shapes(row,max_wave,mass,use_sd,mode):
    table={}
    for w in ("1","2","3","pool"):
        m=thousand(row["mean"+w])
        s=thousand(row["sd"+w]) if use_sd else None
        domain=range(mass-2,mass+1) if w=="pool" else range(1,max_wave+1)
        table[w]={n:z for n in domain if (z:=binary(n,m,s,mode)) is not None}
    out=[]
    for a,b,total in product(table["1"],table["2"],table["pool"]):
        c=total-a-b
        if c not in table["3"]:
            continue
        k=table["1"][a]
        if k+table["2"][b]+table["3"][c]!=table["pool"][total]:
            continue
        assert total>max_wave
        out.append(((a,b,c),k,table["pool"][total],mass-total))
    return out


def compatible(shapes,reached,extra):
    # The engagement table contains 1,725 records. Add back missing
    # employment responses to their own arms. The preference table is
    # assumed to omit one report in arm 'extra', with wave unknown.
    missing=[i for i,r in enumerate(shapes) for _ in range(r[3])]
    start=[sum(r[0][j] for r in shapes) for j in range(3)]
    for k in range(3):
        left=[WAVE[j]+int(j==k)-start[j] for j in range(3)]
        if min(left)<0:
            continue
        for cells in product(range(3),repeat=len(missing)):
            if any(cells.count(j)!=left[j] for j in range(3)):
                continue
            changes=Counter(zip(missing,cells))
            if any(shapes[i][0][j]+d>reached[i] for (i,j),d in changes.items()):
                continue
            if shapes[extra][0][k]+changes[extra,k]>=1:
                # All preference totals exceed the numbers ever reached.
                # The single deleted record can overlap a surviving person.
                return True
    return False


@lru_cache(maxsize=None)
def ranges(t,n,k,l,j,q):
    """t,n,k are treatment assigned, valid wave 1 and employed.
    l,j,q are the corresponding comparison counts."""
    a,b=t-n,l-j
    assert a>0 and b>0
    obs=Q(k,n)-Q(q,j)
    low,high=Q(k,t)-Q(q+b,l),Q(k+a,t)-Q(q,l)
    # The zero-completion and all-one cases give extrema when missing
    # employment rates coincide on the continuous scale.
    equal=min(Q(k,t)-Q(q,l),Q(k+a,t)-Q(q+b,l))
    adverse=max(Q(),equal/min(Q(a,t),Q(b,l)))
    # Exact rate gap on the finite integer lattice. For each treated
    # success count find the least comparison successes for reversal.
    best=None
    if low<=0:
        for i in range(a+1):
            v=max(0,((k+i)*l+t-1)//t-q)
            if v<=b:
                z=max(Q(),Q(v,b)-Q(i,a))
                if best is None or z<best:
                    best=z
        assert adverse<=best
    return obs,low,high,equal,adverse,best


def summarize(entries,assigned):
    keys=("observed","completion_low","completion_high","equal_min","threshold","integer_threshold")
    out=dict(shapes=len(entries))
    if entries:
        points=[]
        for shapes in entries:
            n,k=[sum((r[0][0] if i==0 else r[1]) for r in shapes[2:]) for i in range(2)]
            j,q=[sum((r[0][0] if i==0 else r[1]) for r in shapes[:2]) for i in range(2)]
            points.append(ranges(sum(assigned[2:]),n,k,sum(assigned[:2]),j,q))
    else:
        points=[]
    for u,k in enumerate(keys):
        v=[z[u] for z in points if z[u] is not None]
        out[k+"_min"]=min(v,default=None)
        out[k+"_max"]=max(v,default=None)
    return out


def activity_consistent(rows,cell,names,item,mean):
    counts=(*cell,sum(cell))
    v=[]
    for label,n in zip((*names,"pool"),counts):
        m=thousand(rows[label][item])
        q=round(m*n/1000)
        if not near((q*1000,n),(m,1),"closed"):
            return False
        v.append(q)
    if sum(v[:3])!=v[3]:
        return False
    if mean:
        # A.7 omits observations with zero applications.
        used,rate=mean
        return used<=sum(cell) and abs(Q(v[3],used)-rate)<=Q(".05")
    return True


def test():
    assert binary(8,562,0,"closed") is None
    assert binary(16,562,0,"closed")==9
    assert binary(16,562,0,"even")==9
    assert binary(16,562,0,"up") is None and binary(16,563,0,"up")==9
    assert binary(16,563,0,"even") is None
    assert binary(2,500,707,"closed")==1
    for u,v in product(range(3),range(3)):
        x=ranges(5,2,u,6,2,v)
        test=[max(Q(),Q(b,4)-Q(a,3)) for a,b in product(range(4),range(5))
              if Q(u+a,5)<=Q(v+b,6)]
        assert min(test)==x[-1]


def calculate(chapter,target):
    test()
    margins=read(HERE,"margin")
    rates=[{row["wave"]:row for row in read(HERE,"activity") if row["arm"]==arm} for arm in ORDER]
    threshold=[(int(r["positive_apps"]),Q(r["positive_app_mean"])) for r in margins]
    a9=[int(r["engagement_rows"]) for r in margins]
    a12=[int(r["preference_rows"]) for r in margins]
    assert sum(a9)==1725 and sum(a12)==sum(WAVE)==1724
    diff=[x-y for x,y in zip(a9,a12)]
    extra=diff.index(1)
    assert min(diff)==0 and sum(diff)==1
    moments=read(HERE,"moments")
    response=read(chapter,"response")
    assert all([r["arm"] for r in arr]==list(ORDER) for arr in (response,margins,moments))
    assigned,reached=zip(*(waves.response(r) for r in response))
    sets=[]
    challenges=[]
    support=[]
    for sd,mode in product([False,True],("closed","up","even")):
        choices=[arm_shapes(r,n,m,sd,mode) for r,n,m in zip(moments,reached,a9)]
        grouped=defaultdict(list)
        for candidate in product(*choices):
            lost=sum(x[3] for x in candidate)
            if lost>2:
                continue
            grouped[1725-lost,"arm"].append(candidate)
            if compatible(candidate,reached,extra):
                grouped[1725-lost,"arm_wave"].append(candidate)
        for total,link in product((1725,1724,1723),("arm","arm_wave")):
            v=grouped[total,link]
            pre=dict(sd=int(sd),ties=mode,total=total,bridge=link)
            sets.append(dict(**pre,**summarize(v,assigned)))
            if mode!="closed" or not v:
                continue
            if link=="arm_wave":
                for i,m in enumerate(ORDER):
                    for t in range(3):
                        nums=[r[i][0][t] for r in v]
                        z=dict(**pre,arm=m,wave=t+1,minimum=min(nums),maximum=max(nums),
                               distinct=len(set(nums)))
                        support.append(z)
            checks={}
            for label,col in (("applications","applications"),("interviews","interviews"),
                              ("offers","offers"),("with_A7","applications")):
                row_ok=[all(activity_consistent(rates[i],row[0],("1","2","3"),col,
                           threshold[i] if label=="with_A7" else None)
                           for i,row in enumerate(candidate)) for candidate in v]
                checks[label]=row_ok
            challenges.append(dict(**pre,profiles=len(v),
                      **{k:sum(yes) for k,yes in checks.items()},
                      all_three=sum(all(p) for p in zip(*(checks[k] for k in
                                    ("applications","interviews","offers"))))))
    save(target,"joint",sets)
    save(target,"margins",support)
    save(target,"additional",challenges)


def replay(chapter):
    for file in ("BRIDGE-PLAN.sha256","BRIDGE-CODE.sha256","BRIDGE.sha256"):
        verify(HERE,file)
    with TemporaryDirectory() as d:
        root=Path(d)
        calculate(chapter,root)
        for ref in (HERE/"bridge").glob("*.csv"):
            assert (root/ref.name).read_bytes()==ref.read_bytes()
    print("Replayed US conditional margins, rounding and reversal thresholds")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--chapter",type=Path,default=HERE.parent)
    p.add_argument("--save",type=Path)
    args=p.parse_args()
    if args.save:
        args.save.mkdir(exist_ok=False)
        calculate(args.chapter,args.save)
    else:
        replay(args.chapter)
