"""Oracle check after calculating the transfer exercise, before comparison."""
import csv,io,sys
from decimal import Decimal as D,localcontext
from itertools import product
from pathlib import Path
from check import check,hashes,data,regression,HERE,STRICT,BROAD


def clip(x):
    return min(D(1),max(D(0),x))


def optimum(e,d,w):
    denom=sum(w.values())
    def avg(fn):
        return sum(w[s]*fn(e[s],d[s]) for s in w)/denom
    ed=avg(lambda a,b:a*b)
    dd=avg(lambda a,b:b*b)
    unconstrained=ed/dd if dd else None
    c=clip(unconstrained) if dd else D(0)
    rmse=lambda k:avg(lambda a,b:(a-k*b)**2).sqrt()
    mae=lambda k:avg(lambda a,b:abs(a-k*b))
    deriv=avg(lambda a,b:-b if a>0 else b if a<0 else abs(b))
    # Minimize the weighted absolute distance to e/d with mass w times |d|.
    points=sorted((e[s]/d[s],w[s]*abs(d[s])) for s in w if d[s])
    total=sum(v for _,v in points)
    value,mass=D(0),D(0)
    for z,v in points:
        mass+=v
        if 2*mass>=total:
            value=clip(z)
            break
    best=min([mae(0),mae(1)]+[mae(z) for z,_ in points if 0<z<1])
    check(abs(mae(value)-best)<D("1e-36"),"Absolute median")
    check(deriv<0 or mae(0)-best<D("1e-36"),"Boundary")
    return ed,dd,unconstrained,c,rmse(0)-rmse(c),deriv,value,mae(0)-best


def run(root):
    hashes(root,"ORACLE_INPUT.sha256")
    hashes(HERE,"ORACLE_SCOPE.sha256")
    with localcontext() as ctx:
        ctx.prec=48
        p,g,v,n,cautions=data(root)
        fp=io.StringIO(newline="")
        out=csv.writer(fp,lineterminator="\n")
        out.writerow("scope weight rule metric model drop ed dd unconstrained l2_c rmse_gain derivative l1_c mae_gain".split())
        for scope,weights,rule,metric,model in product(("strict","broad"),("equal","jobs"),
                                                       ("all","clean"),("vacancy","payroll"),("e","f")):
            z=g if metric=="payroll" else v
            def y(s,t):
                return z[s,t] if metric=="payroll" else z[s,t]-z[s,t-1]
            keys=STRICT if scope=="strict" else BROAD
            pool=[s for s in keys if rule=="all" or s not in cautions]
            for drop in [""]+pool:
                w={s:n[s] if weights=="jobs" else D(1) for s in pool if s!=drop}
                def forecasts(augmented):
                    def x(s,t):
                        lags=[z[s,t],z[s,t-1]] if model=="f" else []
                        return [D(1),*lags]+([p[s,t]] if augmented else [])
                    fit=regression({s:x(s,2024) for s in w},{s:y(s,2025) for s in w},w)
                    return {s:fit(x(s,2025)) for s in w}
                a,b=forecasts(True),forecasts(False)
                values=optimum({s:y(s,2026)-b[s] for s in w},{s:a[s]-b[s] for s in w},w)
                out.writerow([scope,weights,rule,metric,model,drop]+
                             [f"{x:.12f}" if x is not None else "" for x in values])
        return fp.getvalue().encode()


if __name__=="__main__":
    root=Path(sys.argv[1]) if len(sys.argv)>1 else HERE.parent
    b=run(root)
    if len(sys.argv)>2:
        with (Path(sys.argv[2])/"oracle.csv").open("xb") as fp:
            fp.write(b)
    else:
        check((HERE/"oracle.csv").read_bytes()==b,"oracle.csv")
    print("Oracle interpolation checked")
