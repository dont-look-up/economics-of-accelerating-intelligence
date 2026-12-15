"""Integer identified sets from published US grouped records, unweighted."""
from collections import defaultdict, Counter
from itertools import product
from arithmetic import HERE, R, read, save, half

ORDER=("control","preference","AI","combined")
WAVES=("1","2","3","pool")


def response(row):
    n=int(row["n"])
    shown=R(row["no_followup_pct"])
    tol=half(row["no_followup_pct"])
    lost=[k for k in range(n+1) if abs(R(100*k,n)-shown)<=tol]
    assert len(lost)==1
    return n,n-lost[0]


def choices(high,mean,sd,ddof):
    """All integer counts compatible with rounding to three decimals.
    Both endpoints included. Integer calculations avoid square-root error.
    """
    target=R(mean)*1000
    width=R(sd)*1000
    assert int(width)==width and int(target)==target
    m,s=2*int(target),2*int(width)
    pairs=[]
    for n in range(1,high+1):
        for k in range(((m-1)*n+1999)//2000,(m+1)*n//2000+1):
            if ddof is not None:
                if n<=ddof:
                    continue
                num=k*(n-k)*2000**2
                den=n*(n-ddof)
                if not (s-1)**2*den<=num<=(s+1)**2*den:
                    continue
            pairs.append((n,k))
    return pairs


def profiles(r,reached,kind,slack=2):
    ddof={"means":None,"means_sd":1,"population":0}[kind]
    options={w:choices(reached*(3 if w=="pool" else 1),r["mean"+w],r["sd"+w],ddof)
             for w in WAVES}
    okay=set(options["pool"])
    # Compress wave pairs with identical sum, preserving multiplicities.
    pairs=Counter((n+p,k+j) for (n,k),(p,j) in product(options["2"],options["3"]))
    grouped=defaultdict(Counter)
    for (m,a),((n,k),freq) in product(options["1"],pairs.items()):
        mass=m+n
        if (mass,a+k) in okay and mass>=reached-slack:
            grouped[mass][m,a]+=freq
    return options,grouped


def aggregate(group1,group2,r1,r2):
    """Index feasible pairs of arms by total observed records and
    number of respondents missing every valid record."""
    grouped=defaultdict(Counter)
    for (n,a),(m,b) in product(group1.items(),group2.items()):
        key=n+m,max(r1-n,0)+max(r2-m,0)
        # Entries n and m include every wave. The values keep wave 1 only.
        d=grouped[key]
        for ((w,k),f),((u,q),g) in product(a.items(),b.items()):
            d[w+u,k+q]+=f*g
    result={}
    for key,pairs in grouped.items():
        values=[R(k,n) for n,k in pairs]
        result[key]=(sum(pairs.values()),min(values),max(values),
                     min(k for n,k in pairs),min(n-k for n,k in pairs),
                     min(n for n,k in pairs),max(n for n,k in pairs))
    return result


def joined(negative,positive,obs,lost,nt,nc):
    cnt=0
    ranges=defaultdict(list)
    for (mass,missing),a in negative.items():
        for y in range(lost-missing+1):
            b=positive.get((obs-mass,y))
            if not b:
                continue
            cnt+=a[0]*b[0]
            # Endpoints for the difference across observed wave-one records.
            # And across the fixed randomized arm populations under completions.
            ranges["observed"].extend([b[1]-a[2],b[2]-a[1]])
            ranges["completion"].extend([R(b[3],nt)-1+R(a[4],nc),
                                          1-R(b[4],nt)-R(a[3],nc)])
            ranges["wave1_records"].extend([a[5]+b[5],a[6]+b[6]])
    endpoints={}
    for name in ("observed","completion","wave1_records"):
        endpoints["low_"+name]=min(ranges[name],default=None)
        endpoints["high_"+name]=max(ranges[name],default=None)
    return dict(profiles=cnt,**endpoints)


def tests():
    assert response(dict(n=200,no_followup_pct="33.5"))==(200,133)
    assert (2,1) in choices(2,".500",".707",1)
    assert (2,1) not in choices(2,".500",".500",1)
    assert (2,1) in choices(2,".500",".500",0)
    a={4:Counter({(2,1):2}),5:Counter({(3,2):1})}
    b={5:Counter({(3,0):1})}
    z=aggregate(a,b,4,5)
    g=joined(z,z,19,0,10,10)
    assert g["profiles"]==4
    assert g["low_observed"]==R(-2,15)
    assert g["high_completion"]==R(1,2)
    assert joined(z,z,10,0,10,10)["profiles"]==0


def run(base,target):
    tests()
    data={r["arm"]:r for r in read(HERE,"moments")}
    sample={r["arm"]:response(r) for r in read(base,"response")}
    assert set(data)==set(sample)==set(ORDER)
    assigned,reached=zip(*(sample[arm] for arm in ORDER))
    nt,nc=sum(assigned[2:]),sum(assigned[:2])
    counts=[]
    for arm in (*ORDER,"No_AI","Any_AI","All"):
        members=([arm] if arm in ORDER else ORDER[:2] if arm=="No_AI" else
                 ORDER[2:] if arm=="Any_AI" else ORDER)
        n,m=(sum(sample[a][j] for a in members) for j in range(2))
        counts.append(dict(arm=arm,randomized=n,any=m,missing=n-m,missing_pct=R(100*(n-m),n)))
    save(target,"response",counts)
    option_counts=[]
    result=[]
    for kind in ("means","means_sd","population"):
        conditional=[]
        for arm,r in zip(ORDER,reached):
            opts,patterns=profiles(data[arm],r,kind)
            conditional.append(patterns)
            option_counts.append(dict(arm=arm,restriction=kind,
                **{"n_"+w:len(opts[w]) for w in WAVES},
                n_profiles=sum(sum(x.values()) for x in patterns.values()),
                min_records=min(patterns,default=None),max_records=max(patterns,default=None)))
        negative=aggregate(conditional[0],conditional[1],reached[0],reached[1])
        positive=aggregate(conditional[2],conditional[3],reached[2],reached[3])
        for m in (1723,1724,1725):
            for missing in sorted({0,1725-m}):
                res=joined(negative,positive,m,missing,nt,nc)
                result.append(dict(restriction=kind,assumed_records=m,
                                   participants_without_valid_record_at_most=missing,**res))
    save(target,"moment_checks",option_counts)
    save(target,"wave_sets",result)
