"""Guanghua repeated observations and matched switches, no microdata."""
from math import comb
from helpers import F, verify, rows, product, table, mean, hull


def from_rate(size,rate):
    # Both endpoints admitted for nearest-tenth ties.
    return [v for v in range(size+1) if abs(100*v-size*rate)<=F(size,20)]


def sign_tail(d,net):
    verify(abs(net)<=d and (d-net)%2==0,"Incompatible paired margins")
    return min(F(1),F(2*sum(comb(d,i) for i in range((d-abs(net))//2+1)),2**d))


def calculate(base,out):
    d={(r["scope"],r["field"]):r["value"] for r in rows(base,"china","scope field source unit")}
    a,b,c=[int(d["full",f"n_{y}"]) for y in (2024,2025,2026)]
    n=int(d["paired","n"])
    h=int(d["balanced","n"])
    m0,m1,en,ex=[int(d["balanced",x]) for x in ("active_2024","active_2026","entries","exits")]
    repeat=int(d["study","at_least_two_waves"])
    verify(a+b+c==d["study","three_wave_records"],"Record count")
    # Exactly two visits: first-last only n-h, remaining repeat-n allocated
    # to first-middle or middle-last without presuming the split.
    two=repeat-h
    other=repeat-n
    singles=a+b+c-3*h-2*two
    verify(0<=other<=min(a-n,c-n) and b>=h+other,"Overlap consistency")
    table(out,"cn_panel","records distinct single double triple first_last_only adjacent_only middle_only",
          [[a+b+c,singles+two+h,singles,two,h,n-h,other,b-h-other]])
    inferred=[]
    counts=[]
    for scope,y,size in [("full",2024,a),("full",2025,b),("full",2026,c),
                         ("paired",2024,n),("paired",2026,n)]:
        printed=d[scope,f"use_{y}"]
        nums=from_rate(size,printed)
        verify(len(nums)==1,"Rounding inversion not unique for these inputs")
        counts.extend(nums)
        inferred.append([scope,y,size,printed,*nums,100*F(nums[0],size)])
    table(out,"cn_invert","population year n printed count reconstructed",inferred)
    start,mid,end,p0,p1=counts
    weights=F(n,a),F(n,c)
    verify(m1-m0==en-ex and 0<=ex<=min(m0,h-m1),"Transition accounting")
    # z is the count with endpoints 1 -> 0. Every one-switch history
    # contributes one gross event. The rest occur as offsetting pairs.
    # Let t be the number following 1,0,1. The number following 0,1,0
    # then follows by subtraction. For fixed z,t one-switch histories
    # can switch early or late independently in either direction.
    histories=[]
    for z in range(ex+1):
        rise=z+en-ex
        twice=ex-z
        diff=z+rise
        for t in range(twice+1):
            t010=twice-t
            t111=m0-z-t
            t000=h-t111-twice-diff
            if min(t111,t000,t010,rise)<0:
                continue
            lower=t111+t010
            upper=lower+diff
            # Each intermediate count in [lower,upper] can be achieved.
            # This check also covers a +/-1 perturbation of the total middle.
            verify(upper<=mid-1 and mid+1-lower<=b-h,"Middle total binds")
            for g,k in product((0,rise),(0,z)):
                # Order 000,001,010,011,100,101,110,111
                vec=(t000,rise-g,t010,g,z-k,t,k,t111)
                verify(sum(vec)==h and min(vec)>=0 and sum(vec[4:])==m0 and
                       sum(vec[1::2])==m1 and t010+t+rise==en and
                       t010+t+z==ex and lower<=sum(vec[2:4])+sum(vec[6:])<=upper,
                       "History reconstruction failed")
            histories.append([twice+diff,twice,t111,diff,lower,upper])
    table(out,"cn_histories","statistic low high",
          [[label,*hull(xs)] for label,xs in zip(("ever","twice","always","discordant"),
                                                list(zip(*histories))[:4])]+
          [["middle",min(x[4] for x in histories),max(x[5] for x in histories)]])
    def discord(q0,q1):
        rest0,rest1=q0-m0,q1-m1
        # In the 2-wave remainder each possible 11 count gives a fixed
        # endpoint discordance. Its identities are disjoint from the 3-wave panel.
        verify(0<=rest0<=n-h and 0<=rest1<=n-h,"Matched nesting")
        additional=set(rest0+rest1-2*x for x in range(max(0,rest0+rest1-(n-h)),
                                                     min(rest0,rest1)+1))
        sub=set(v[3] for v in histories)
        return sub, {u+v for u,v in product(sub,additional)}
    def bounds(name,net,possible):
        d0,d1=hull(possible)
        verify(set(possible)==set(range(d0,d1+1,2)),"Non-contiguous endpoint support")
        probs=[sign_tail(d,net) for d in possible]
        return [name,net,d0,d1,(d0+net)//2,(d1+net)//2,(d0-net)//2,(d1-net)//2,
                f"{float(min(probs)):.12g}",f"{float(max(probs)):.12g}"]
    sub,pair=discord(p0,p1)
    table(out,"cn_pairs","panel net discord_low discord_high enters_low enters_high exits_low exits_high prob_low prob_high",
          [bounds("three",m1-m0,sub),bounds("matched",p1-p0,pair)])
    cases=[]
    summary=[]
    details=[]
    for da,dc,dx,dy in product((-1,0,1),repeat=4):
        v,w,x,y=start+da,end+dc,p0+dx,p1+dy
        verify(0<=v-x<=a-n and 0<=w-y<=c-n,"Complement infeasible")
        if da==dc==0:
            _,ds=discord(x,y)
            summary.append(bounds(f"{x}_{y}",y-x,ds))
        ar,br=100*F(x,n),100*F(y,n)
        ao,bo=100*F(v-x,a-n),100*F(w-y,c-n)
        delta=100*(F(w,c)-F(v,a))
        threshold=delta/(2*(br-ar))
        for which,weight in zip(("early","middle","late"),
                                (weights[0],mean(weights),weights[1])):
            inc=weight*(br-ar)
            comp=(1-weight)*(bo-ao)
            # Allocate the weight change on the opposite endpoint's rates.
            mix=(weights[1]-weights[0])*((br-bo) if which=="early" else
                 ar-ao if which=="late" else (ar-ao+br-bo)/2)
            verify(delta==inc+comp+mix,"Rate identity")
            balanced=100*weight*F(m1-m0,n)
            fraction=inc/delta
            cases.append([which,delta,inc,comp,mix,100*fraction,100*threshold,balanced,inc-balanced])
            if not any((da,dc,dx,dy)):
                details.append([which,100*weight,ar,br,ao,bo,
                                weight*ar+(1-weight)*ao,weight*br+(1-weight)*bo,
                                delta,inc,comp,mix,100*fraction,100*threshold,balanced,inc-balanced])
    labels="overall paired complement reweight pct_explained pct_overlap_half three two"
    table(out,"cn_growth","rule overlap_pct pair0 pair1 rest0 rest1 standardized0 standardized1 "+labels,details)
    table(out,"cn_count_sensitivity","rule variable min max",
          [[w,k,*hull(v)] for w in ("early","middle","late") for k,v in
           zip(labels.split(),zip(*(r[1:] for r in cases if r[0]==w)))])
    table(out,"cn_pair_sensitivity","counts net discord_low discord_high enters_low enters_high exits_low exits_high prob_low prob_high",summary)
