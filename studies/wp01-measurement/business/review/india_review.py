"""Independent enumeration of public India WBES follow-up case margins."""
from pathlib import Path
import sys
from checks import HERE,verify,check_inputs,compare
from helpers import F,rows,hull,table


def contingency(n,a,b):
    for common in range(min(a,b)+1):
        cells=common,a-common,b-common,n-a-b+common
        if min(cells)>=0:
            yield cells


def tie(large_only,small_only):
    # Normalize the least case weight to one. Shared affirmative answers
    # cancel. If the smaller set nests in the larger, no finite tie exists.
    verify(large_only>small_only>=0,"Weight order")
    return F(large_only,small_only) if small_only else None


def solve(root):
    check_inputs(root,"INDIA_INPUT.sha256")
    data={int(r["variable"]):r for r in rows(root/"india","counts","code")}
    n=int(data[11]["valid"])
    def total(i):
        return int(data[i]["valid"])
    def affirmed(i):
        return int(data[i]["code1"])
    def size(i,key):
        return int(data[i][key] or 0)
    for i,d in data.items():
        verify(total(i)+size(i,"invalid")==n,"India file size")
        if i in (17,18):
            verify(all(d[f"code{k}"] is None for k in range(1,5)),"Unreported adopter base")
            continue
        coded=sum(size(i,k) for k in ("dont_know","not_applicable","code1","code2","code3","code4"))
        verify(coded==total(i) and size(i,"invalid")==size(i,"system_missing"),"India item base")
    work=total(75)
    verify(all(total(i)==work for i in (23,29,31,34,76,77,78)),"Action response counts")
    verify(affirmed(75)==total(80),"Hiring follow-up count")
    verify(len({total(i) for i in (19,20,21)})==1,"Chatbot and agent valid counts")
    pairs=[]
    thresholds=[]
    for label,first,last,follow in [("layoff_slowdown",76,77,79),("chatbot_agent",12,13,19)]:
        base=total(first)
        verify(total(last)==base,"Marginal base")
        feasible=list(contingency(base,affirmed(first),affirmed(last)))
        for error in (None,0,1,2):
            selected=[]
            for both,left,right,absent in feasible:
                union=base-absent
                if error is not None and abs(union-total(follow))>error:
                    continue
                selected.append((union,both,left,right,F(100*right,union)))
            verify(selected,"Infeasible follow-up")
            scenario=error if error is not None else "free"
            pairs.append([label,scenario,len(selected),*(a for vals in zip(*selected) for a in hull(vals))])
            if first==76:
                slow=[tie(row[3],row[2]) for row in selected]
                hired=[]
                for union,*_ in selected:
                    for _,h,r,_ in contingency(base,affirmed(75),union):
                        hired.append(tie(h,r))
                thresholds.append([scenario,min(v for v in slow if v),sum(v is None for v in slow),
                                   min(v for v in hired if v),sum(v is None for v in hired)])
    # Every integer from the largest individual set to the sum, capped by
    # file size, can be attained by nesting first, then adding new cases.
    vals=[affirmed(i) for i in (11,14,15,16)]+[total(19)]
    verify(max(vals)<=work<=min(n,sum(vals)),"Six-screen compatibility")
    # Stress all explicit unknown and inapplicable answers as potential yes
    # for the side with fewer affirmatives. No filling of system missings.
    stress=[]
    for keys in [(),("dont_know",),("dont_know","not_applicable")]:
        def potential(i):
            return affirmed(i)+sum(size(i,k) for k in keys)
        a,b,c=map(affirmed,(75,76,77))
        stress.append([len(keys),potential(76),potential(77),c-potential(76),
                       a-potential(76)-potential(77)])
    out={}
    table(out,"route","pair discrepancy feasible_tables union_min union_max both_min both_max first_only_min first_only_max second_only_min second_only_max missed_pct_min missed_pct_max",pairs)
    table(out,"ties","discrepancy slow_tie_inf slow_nested hire_tie_inf hire_nested",thresholds)
    table(out,"items","extra_categories layoffs_upper slowdown_upper slow_minus_layoffs_lower hires_minus_union_lower",stress)
    return out


if __name__=="__main__":
    root=Path(sys.argv[1]) if len(sys.argv)>1 else HERE.parent
    out=solve(root)
    if len(sys.argv)>2:
        dst=Path(sys.argv[2])
        dst.mkdir(exist_ok=True)
        for name,b in out.items():
            with (dst/name).open("xb") as fp:
                fp.write(b)
    else:
        compare(out,HERE/"india")
    print("India route and weighted count ordering checked")
