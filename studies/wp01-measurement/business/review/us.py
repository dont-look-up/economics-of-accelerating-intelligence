"""BTOS attribution, three-category covariance and profile mixtures."""
from math import sqrt
from helpers import F, HERE, verify, hull, rows, product, table, percent_band


def uncertainty(u,d,s):
    # The first two variables are the marginal standard errors of
    # increases and decreases. The final one pertains to no change.
    verify(abs(u-d)<=s<=u+d,"Incompatible standard errors")
    cov=(s*s-u*u-d*d)/2
    sd2=u*u+d*d-2*cov
    verify(cov*cov<=u*u*d*d,"Covariance is not PSD")
    return cov,sd2


def calculate(base,out):
    groups={}
    for r in rows(base,"us_attribution","wave weight period"):
        key=(r["wave"],r["weight"],r["period"])
        groups[key]=[r[k] for k in ("up","down","same","se_up","se_down","se_same")]
    direction=[]
    se=[]
    for r in rows(HERE/"primary","us_direction","paper weight period"):
        key=("2023-24" if r["paper"]=="24-16" else "2025-26",
             "firm" if r["weight"]=="firm" else "employment",
             "last6" if r["period"]=="past" else "next6")
        verify(groups[key]==[r[k] for k in ("up","down","same","se_up","se_down","se_same")],
               "US direct table check")
        u,d,c,a,b,h=groups.pop(key)
        verify(u+d+c==100,"Employment changes sum")
        direction.append([*key,u+d,u-d,u/d])
        if a is None:
            continue
        cov,var=uncertainty(a,b,h)
        # At published centers u+d+c=100. Minimum and maximum differences
        # are attained by opposite moves with c fixed.
        r0=F(1,20)
        balance_lo,balance_hi=u-d-2*r0,u-d+2*r0
        # All corners pass the triangle restrictions, which are linear
        # inequalities. The full box is therefore feasible. Variance is
        # increasing in a,b and decreasing in h for positive standard errors.
        corners=[uncertainty(*x) for x in product(*(percent_band(z,2) for z in (a,b,h)))]
        vmin,vmax=hull(v for _,v in corners)
        for kind,error in [("additive",sqrt(var)),("independent",sqrt(a*a+b*b)),
                           ("arbitrary",float(a+b))]:
            mn,mx={"additive":(sqrt(vmin),sqrt(vmax)),
                   "independent":(sqrt((a-F(1,200))**2+(b-F(1,200))**2),
                                  sqrt((a+F(1,200))**2+(b+F(1,200))**2)),
                   "arbitrary":(float(a+b-F(1,100)),float(a+b+F(1,100)))}[kind]
            z=float(u-d)
            se.append([key[1],kind,cov if kind=="additive" else None,z,error,
                       z-1.96*error,z+1.96*error,mn,mx,balance_lo,balance_hi,
                       float(balance_lo)-1.96*mx,float(balance_hi)-1.96*mn,
                       float(balance_lo)+1.96*mn,float(balance_hi)+1.96*mx])
    verify(not groups,"All US direction rows checked")
    table(out,"us_direction","wave weight horizon change net break_even",direction)
    table(out,"us_precision","weight restriction covariance net se lo hi se_min se_max net_min net_max lower_min lower_max upper_min upper_max",se)

    control={r["outcome"]:r for r in rows(base,"us_controls","outcome")}
    status={r["status"]:r for r in rows(base,"us_outcomes","status")}
    pub={r["status"]:r for r in rows(HERE/"primary","us_status","status")}
    labels={"performance":"performance","staff_down":"down","sales_up":"sales_up",
            "future_performance":"expected_performance","future_staff_down":"expected_down"}
    groups=("yes","no","unknown")
    masses=[pub[k]["share"] for k in groups]
    verify(sum(masses)==F("99.9"),"Status rounding pattern changed")
    # The intersection with sum(w)=100 is the triangle formed by input
    # masses plus the three permutations of (0,.05,.05).
    vertices=[[x+(F(1,20) if i!=j else 0) for i,x in enumerate(masses)] for j in range(3)]
    witness=[w+F(1,30) for w in masses]
    mixture=[]
    for name,alias in labels.items():
        for k in (*groups,"all"):
            verify(status[k][alias]==pub[k][name] and status[k]["share"]==pub[k]["share"],
                   "US Table 8 cross-check")
        values=[pub[k][name] for k in groups]
        target=pub["all"][name]
        coeff=pub["table12_pp"][name]
        verify(coeff==control[alias]["use_indicator_pp"] and
               control[alias]["use_indicator_se_unit"]*100==pub["table9_se_pp"][name]
               and abs(pub["table9_pp"][name]-coeff)<=F(1,20),"US Table 9 and 12 cross-check")
        def pooled(weights):
            return sum(x*y for x,y in zip(values,weights))/sum(weights)
        raw=pooled(masses)*sum(masses)/100
        limits=hull(pooled(w)+delta for w,delta in product(vertices,(-F(1,20),F(1,20))))
        # One common set of status shares works for every column. Move
        # each subgroup value equally to meet a common unrounded overall
        # value inside both published precision bands.
        mu=pooled(witness)
        lo=max(mu-F(1,20),target-F(1,20))
        hi=min(mu+F(1,20),target+F(1,20))
        verify(hi>lo,"Table 8 mixture failure")
        z=(lo+hi)/2
        mixture.append([alias,raw,pooled(masses),target,*limits,z,z-mu,
                        values[0]-values[1],coeff,pub["table9_se_pp"][name]])
    table(out,"us_mixture","outcome unnormalized normalized all min max witness_mean common_adjustment raw_gap positive_index se",mixture)
