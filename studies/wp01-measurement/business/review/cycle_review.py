"""Rival cycle explanation, leave-one-out orthogonal projections."""
from itertools import product
from math import sqrt
from pathlib import Path
import sys
from checks import HERE,compare,check_inputs
from helpers import F,mean,hull,verify,rows,table
from months_review import load_source,QUARTER,caution
from canada import STRICT,COVERED


def fit(w,codes,x,y,omit=None):
    # All projections use training data only. Functions on the full set of
    # industries retain their out-of-sample coordinate for prediction.
    training=tuple(i for i in codes if i!=omit)
    def dot(a,b):
        return sum(w[i]*a[i]*b[i] for i in training)
    basis=[]
    fitted={i:F(0) for i in codes}
    leverage={i:F(0) for i in codes}
    for values in x:
        v=values.copy()
        for col,size in basis:
            multiple=dot(v,col)/size
            v={s:v[s]-multiple*col[s] for s in codes}
        norm=dot(v,v)
        verify(norm>0,"Singular fit")
        coef=dot(y,v)/norm
        for s in codes:
            fitted[s]+=coef*v[s]
            leverage[s]+=w[s]*v[s]**2/norm
        basis.append((v,norm))
    err={s:y[s]-fitted[s] for s in codes}
    verify(all(dot(err,c)==0 for c in x),"Residual orthogonality")
    # Last variable's coefficient is unchanged by subtracting the projection
    # onto the preceding controls. Always enter the timing variable last.
    return err,leverage,coef


def solve(root):
    check_inputs(root,"CYCLE_INPUT.sha256")
    panel,_,pay=load_source(root)
    r=list(rows(HERE/"primary","ca_use_plan","id letter"))
    q3={y:{s:mean(panel[f"{y}-{m}"][s]["vacancy_pct"] for m in QUARTER)
           for s in COVERED} for y in range(2023,2027)}
    flagged={s for s in COVERED if any(caution(panel[f"{y}-{m}"][s])
                                     for y,m in product(q3,QUARTER))}
    y={s:q3[2026][s]-q3[2025][s] for s in COVERED}
    cycle=[q3[2024],{s:q3[2024][s]-q3[2023][s] for s in COVERED}]
    ones={s:F(1) for s in COVERED}
    scores=[]
    for band,caution_rule,weights in product(("strict","broad"),("keep","clean"),("equal","jobs")):
        codes=tuple(s for s in (STRICT if band=="strict" else COVERED)
                    if caution_rule=="keep" or s not in flagged)
        w=ones if weights=="equal" else pay
        total=sum(w[s] for s in codes)
        factors=[("none",[])]
        for category,yr in [("plan",2025),("plan",2024),("plan",2026),("used",2025)]:
            values={d["id"]:d[category] for d in r if d["year"]==yr}
            factors.append((f"{category}{yr}",[values]))
        for (label,signal),controls in product(factors,(False,True)):
            x=[ones]+(cycle if controls else [])+signal
            errors,leverages,coef=fit(w,codes,x,y)
            failures={}
            slopes=[]
            for held in codes:
                e,_,b=fit(w,codes,x,y,held)
                verify(e[held]==errors[held]/(1-leverages[held]),"PRESS identity")
                failures[held]=e[held]
                slopes.append(10*b)
            abs_loss=sum(w[s]*abs(failures[s]) for s in codes)/total
            sq_loss=sum(w[s]*failures[s]**2 for s in codes)/total
            effect=[10*coef,*hull(slopes)] if signal else [None]*3
            scores.append([band,caution_rule,weights,len(codes),label,int(controls),*effect,
                           abs_loss,sqrt(float(sq_loss)),max(leverages.values())])
    result={}
    table(result,"fits","scope caution weights n signal controls slope min_slope max_slope mae rmse max_leverage",scores)
    return result


if __name__=="__main__":
    root=Path(sys.argv[1]) if len(sys.argv)>1 else HERE.parent
    tables=solve(root)
    if len(sys.argv)>2:
        dst=Path(sys.argv[2])
        dst.mkdir(parents=True,exist_ok=True)
        with (dst/"fits.csv").open("xb") as out:
            out.write(tables["fits.csv"])
    else:
        compare(tables,HERE/"cycle")
    print("Rival models and exact PRESS identities checked")
