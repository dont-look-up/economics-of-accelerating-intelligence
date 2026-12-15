"""Directional and finite maximum-withdrawal schedules in constant UF."""
from __future__ import annotations
from fractions import Fraction as F
from common import save,index

BOUNDS={"below35":(F(0),F(35)),"35to350":(F(35),F(350)),
        "350to1500":(F(350),F(1500)),"above1500":(F(1500),None),
        "unknown":(F(0),None)}
FLAT={"35to350":F(35),"above1500":F(150)}
CHANGES=tuple(map(F,("-.01","-.001",".001",".01")))


def maximum(b):
    return min(b,max(F(35),min(F(150),b/10)))


def installment(value,side):
    if value<35 or (value==35 and side<=0):
        return value
    return value/2


def cash(b,side):
    # The flat 35-UF segment still pays in full at every interior point.
    # Side distinguishes the right limit at the discontinuity B=350 only.
    w=maximum(b)
    if b==350:
        return installment(w,side)
    return installment(w,0)


def responses(b,q,side):
    before=maximum(b)
    after=maximum(q*b)
    delta=after-before
    earlier=cash(b,side)
    future=cash(q*b,side)
    held=min(before,after)
    # W is monotone. Side limits can have equal numeric W on
    # opposite sides of the cash discontinuity. Direction breaks ties.
    held_early=earlier if q>=1 else future
    return {"maximum":delta,"early":future-earlier,"fixed":held-before,
            "fixed_early":held_early-earlier}


def bounds(interval,q,closed=False):
    """One-sided endpoints suffice for an affine or fractional-linear piece.

    Default uses open balance bands and includes limits. For a closed
    support additionally include the actual boundary values.
    """
    left,right=interval
    if right is None:
        right=max(left,F(1500),F(1500)/q)+1
    assert 0<=left<right
    switches={F(35),F(350),F(1500)}
    knots={left,right}|{k for k in switches|{s/q for s in switches} if left<k<right}
    observed=[]
    for k in sorted(knots):
        for s in (-1,0,1):
            if k==left and (s<0 or s==0 and not closed):
                continue
            if k==right and (s>0 or s==0 and not closed):
                continue
            if k==0:
                if s==0:
                    continue
                delta={name:F(0) for name in ("maximum","early","fixed","fixed_early")}
                ratio={"maximum":q-1,"early":q-1,"fixed":min(0,q-1),"fixed_early":min(0,q-1)}
            else:
                delta=responses(k,q,s)
                ratio={name:z/maximum(k) for name,z in delta.items()}
            observed.append({**delta,**{"relative_"+name:z for name,z in ratio.items()}})
    return {key:(min(r[key] for r in observed),max(r[key] for r in observed))
            for key in observed[0]}


def restrictions(band,record,q):
    n=int(record["n"])
    broad=bounds(BOUNDS[band],q)
    if band not in FLAT:
        return broad
    assert n%2==1
    rate=F(record["median_pct"])/100
    value=FLAT[band]
    # The rate median is printed to one tenth of one percent. Under the
    # maximum model, value/B is monotone decreasing in the two flat bands.
    lo=value/(rate+F(".0005"))
    hi=value/(rate-F(".0005"))
    left,right=BOUNDS[band]
    assert left<lo<=hi and (right is None or hi<right)
    a=bounds((left,hi),q)
    c=bounds((lo,right),q)
    b=bounds((lo,hi),q,closed=True)
    assert all(vals==(0,0) for vals in b.values())
    m=n//2
    return {key:tuple((m*a[key][j]+b[key][j]+m*c[key][j])/n for j in range(2))
            for key in broad}


def accounting(raw,root):
    data={r["band"]:r for r in raw["cl_requests"]}
    status=index(raw["cl_status"],"kind","status")
    n=sum(int(data[k]["n"]) for k in BOUNDS)
    assert n==int(data["All"]["n"])==int(status["requested","All"]["n"])
    audit=[]
    def check(tag,all_row,parts,field,tol):
        count=sum(int(r["n"]) for r in parts)
        overall=int(all_row["n"])
        subtotal=sum(F(r[field])*int(r["n"]) for r in parts)
        factor=F(all_row[field])
        target=factor*overall
        unknown=overall-count
        audit.append(dict(scope=tag,field=field,overall=overall,n=count,missing=unknown,
                printed=factor,direct_mean=F(subtotal,count),
                direct_gap=F(subtotal,count)-factor,display_overlap=int(abs(F(subtotal,count)-factor)<=tol*2),
                implied_missing=(target-subtotal)/unknown if unknown else None,
                implied_low=((factor-tol)*overall-subtotal-count*tol)/unknown if unknown else None,
                implied_high=((factor+tol)*overall-subtotal+count*tol)/unknown if unknown else None))
    labeled=[data[k] for k in BOUNDS if k!="unknown"]
    for metric,tol in (("mean_clp",F(1,2)),("mean_pct",F(".05"))):
        check("request_bands",data["All"],labeled,metric,tol)
    for group in ("paid","requested"):
        subtotal=[r for (kind,s),r in status.items() if kind==group and s!="All"]
        check(group,status[group,"All"],subtotal,"mean_clp",F(1,2))
        if group=="requested":
            check(group,status[group,"All"],[r for r in subtotal if r["mean_pct"]],"mean_pct",F(".05"))
    wp=status["working_paper","active"]
    check("working_active",wp,[status["requested",k] for k in ("active","pending_pension")],
          "mean_clp",F(1,2))
    known=sum(int(r["n"]) for r in labeled)
    missing=n-known
    low,flat,proportional,cap=(data[k] for k in tuple(BOUNDS)[:4])
    change=int(low["n"])+F(int(proportional["n"]),10)
    weighted=lambda r:F(r["mean_clp"])*int(r["n"])
    value=sum(map(weighted,labeled))
    move=weighted(low)+weighted(proportional)
    paid_total=weighted(status["paid","All"])
    target=weighted(data["All"])
    assert target>=value
    survivor=int(status["requested","survivor"]["n"])
    comp=[dict(metric=k,value=v) for k,v in [
        ("requests",n),("known",known),("unknown",missing),("survivors",survivor),
        ("unknown_ex_survivors_if_nested",missing-survivor),
        ("depleted_all",F(int(low["n"]),n)),("depleted_known",F(int(low["n"]),known)),
        ("paid_people",int(status["paid","All"]["n"])),
        ("paid_to_request_count",F(int(status["paid","All"]["n"]),n)),
        ("paid_clp_implied",paid_total),("requested_clp_implied",target),
        ("known_requested_clp",value),("unknown_requested_clp_if_comparable",target-value),
        ("slope_known",change/known),("slope_all_low",change/n),("slope_all_high",(change+missing)/n),
        ("early_slope_known",(int(low["n"])+F(int(proportional["n"]),20))/known),
        ("elasticity_known",move/value),("elasticity_all_low",move/target),
        ("elasticity_all_high",(move+target-value)/target),
        ("elasticity_first_known",(weighted(low)+weighted(proportional)/2)/
                     (weighted(low)+weighted(flat)+(weighted(proportional)+weighted(cap))/2)),
        ("unit_35_from_mean",F(flat["mean_clp"])/35),("unit_150_from_mean",F(cap["mean_clp"])/150),
        ("unit_35_from_median",F(flat["median_clp"])/35),
        ("unit_150_from_median",F(cap["median_clp"])/150)]]
    save(root,"request_checks",audit)
    save(root,"moments",comp)
    return data


def finite(data,root):
    details=[]
    aggregate=[]
    for diff in CHANGES:
        q=1+diff
        for method in ("open","closed","median"):
            rows={}
            for band in BOUNDS:
                if method=="median":
                    cells=restrictions(band,data[band],q)
                else:
                    cells=bounds(BOUNDS[band],q,method=="closed")
                rows[band]=cells
                for key,(lo,hi) in cells.items():
                    details.append(dict(change=diff,method=method,band=band,metric=key,low=lo,high=hi))
            amounts={k:int(data[k]["n"])*F(data[k]["mean_clp"]) for k in BOUNDS if k!="unknown"}
            amounts["unknown"]=int(data["All"]["n"])*F(data["All"]["mean_clp"])-sum(amounts.values())
            for scope in ("known","all"):
                keep=[k for k in rows if k!="unknown" or scope=="all"]
                for key in next(iter(rows.values())):
                    relative=key.startswith("relative")
                    if method=="median" and relative:
                        # A median about people does not directly bound value
                        # weights without an extra distributional assumption.
                        continue
                    mass={k:amounts[k] if relative else int(data[k]["n"]) for k in keep}
                    total=sum(mass.values())
                    lo,hi=[sum(rows[k][key][j]*mass[k] for k in keep)/total for j in range(2)]
                    aggregate.append(dict(change=diff,method=method,sample=scope,metric=key,
                                      low=lo,high=hi))
    save(root,"finite_bands",details)
    save(root,"finite_totals",aggregate)
