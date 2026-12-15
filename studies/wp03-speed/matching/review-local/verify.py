"""WP03-L local exercise. Standard library only. See proof.md."""
from __future__ import annotations
import argparse,csv,hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
from functools import lru_cache
from algebra import (R,ONE,ZERO,H,A,B,CHECK,GRID,DURATIONS,PAIRS,
                      label,products,energy,coeff,poles)
import direct,pulse,tests

HERE=Path(__file__).resolve().parent


def lock(base,file):
    for row in (HERE/file).read_text(encoding="utf-8").splitlines():
        digest,path=row.split(maxsplit=1)
        assert hashlib.sha256((base/path).read_bytes()).hexdigest()==digest,path


def show(x):
    if x is None:
        return ""
    if isinstance(x,R):
        if not x or abs(x)<R("1e-45"):
            return "0"
        return format(x,".18g")
    if isinstance(x,float):
        return format(x,".16g") if x else "0"
    return str(x)


def output(root,name,items):
    assert items
    with (root/(name+".csv")).open("w",encoding="utf-8",newline="") as f:
        w=csv.writer(f,lineterminator="\n")
        keys=tuple(items[0])
        w.writerow(keys)
        for x in items:
            assert tuple(x)==keys
            w.writerow(list(map(show,x.values())))


def classify(x,tol=1.e-8):
    return 1 if x>tol else (-1 if x< -tol else 0)


def sub(x,y):
    return tuple(a-b for a,b in zip(x,y))


def named(c,scale,tag):
    return {tag+k:v*scale for k,v in zip(("total","target","ordinary"),c)}


def linear_tables(root):
    states=[]
    contrasts=[]
    small={}
    for beta,tau in GRID+CHECK:
        exact={}
        numer={}
        for T in DURATIONS:
            v=products(beta,tau,T)
            estimate,info=direct.integrate(beta,tau,T)
            err=direct.distance(tuple(map(float,v)),estimate)
            assert err<1.e-8,(beta,tau,T,v,estimate)
            exact[T]=v
            numer[T]=estimate
            states.append(dict(**label(beta,tau),T=T,G=v[0],J=v[1],H=v[2],
              G_ode=estimate[0],J_ode=estimate[1],H_ode=estimate[2],max_error=err,
              **named(coeff(beta,*v),ONE/B,"Q0_"),**info))
        for short,long in PAIRS:
            dg,dj,dh=sub(exact[short],exact[long])
            ag,aj,ah=sub(numer[short],numer[long])
            assert dh>0 and ah>0
            threshold=dg/(2*dh)
            other=(dg-(1+beta)*dj)/(2*dh)
            ode=ag/(2*ah)
            alt=(ag-(1+float(beta))*aj)/(2*ah)
            c0=coeff(beta,dg,dj,dh)
            c1=coeff(beta,dg,dj,dh,ONE)
            q0=direct.coeff(float(beta),ag,aj,ah)
            q1=direct.coeff(float(beta),ag,aj,ah,1.)
            err=max(direct.distance(tuple(map(float,c0)),q0)/float(B),
                    direct.distance(tuple(map(float,c1)),q1)/float(B),
                    abs(float(threshold)-ode),abs(float(other)-alt))
            assert err<1.e-8,(beta,tau,short,long,err)
            if short==12 and long==60:
                small[beta,tau]=(dg,dj,dh,threshold,other)
            contrasts.append(dict(**label(beta,tau),short=short,long=long,
                delta_G=dg,delta_J=dj,delta_H=dh,
                **named(c0,ONE,"B_Q0_"),**named(c0,ONE/B,"Q0_"),
                **named(c1,ONE/B,"Q1_"),total_rho_slope=-dh/(B*(1+beta)),
                rho_total=threshold,rho_ordinary=other,rho_total_ode=ode,
                rho_ordinary_ode=alt,max_cross_error=err))
    output(root,"linear",states)
    output(root,"contrasts",contrasts)
    return small


def limits(root):
    rows=[]
    for beta,tau in ((ONE,ONE),(ONE,R(3)),(ONE,R(6)),(ONE/2,R(3))):
        for t in (12,120,1200,12000,120000):
            g,j,h=sub(products(beta,tau,t),products(beta,tau,5*t))
            limit=(H*tau*tau*(1+ONE/5)/(2*(1+A*tau)*t)
                   if beta==1 else 2*((1-beta)/(1+beta))**2)
            rows.append(dict(experiment="slow_ramps",beta=beta,tau=tau,
                    short=t,long=5*t,rho=g/(2*h),leading=limit,ratio=g/(2*h*limit)))
    for t in (R(".1"),R(".01"),R(".001"),R(".0001"),R(".00001")):
        g,j,h=sub(products(ONE,t,12),products(ONE,t,60))
        limiting=t*t*(ONE/12-ONE/60-H*H*h)/(2*h)
        rows.append(dict(experiment="small_lag",beta=ONE,tau=t,
                    short=12,long=60,rho=g/(2*h),leading=limiting,ratio=g/(2*h*limiting)))
    output(root,"limits",rows)


@lru_cache(None)
def finite(beta,tau,d,rho):
    a,f=direct.integrate(beta,tau,12,d/B,rho)
    c,s=direct.integrate(beta,tau,60,d/B,rho)
    result=direct.coeff(float(beta),*sub(a,c),float(rho))
    results=tuple(x/float(B) for x in result)
    return results,dict(steps=max(f["steps"],s["steps"]),
              extrap_change=max(f["extrap_change"],s["extrap_change"]),
              tail_product=max(f["tail_product"],s["tail_product"]),
              identity=max(f["identity"],s["identity"]),
              smallest_base=min(f["min_base"],s["min_base"]))


def finite_tables(root,small):
    scenarios=[]
    for (beta,tau),(g,j,h,star,other) in small.items():
        choices=[("zero",ZERO),("half_star",star/2),("star",star),
                 ("two_star",star*2),("unit",ONE)]
        if (beta,tau) in ((ZERO,ZERO),(ONE,ZERO),(ONE,R(6)),(ONE/2,R(3)),
                          (R(".75"),R(6)),*CHECK):
            masses=(".1",".03",".01",".003",".001")
        else:
            masses=(".1",".01",".001")
        for code,rho in choices:
            predicted=tuple(z/B for z in coeff(beta,g,j,h,rho))
            for val in masses:
                d=R(val)
                estimated,info=finite(beta,tau,d,rho)
                x=tuple(float(d*d)*z for z in estimated)
                dev=sub(estimated,tuple(map(float,predicted)))
                signs=[(classify(float(q)),classify(e),classify(y,1.e-6))
                       for q,e,y in zip(predicted,estimated,x)]
                scenarios.append(dict(**label(beta,tau),rule=code,rho=rho,D=d,
                  **named(predicted,ONE,"Q_"),**named(estimated,1,"scaled_"),
                  **named(x,1,"person_months_"),**named(dev,1,"difference_"),
                  **{k+"_sign":"/".join(str(n) for n in v) for k,v in
                     zip(("total","target","ordinary"),signs)},**info))
    output(root,"finite",scenarios)


def run(root):
    tests.tests()
    output(root,"pulses",pulse.example())
    small=linear_tables(root)
    limits(root)
    finite_tables(root,small)


def main():
    if not __debug__:
        raise RuntimeError("Use unoptimized Python")
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--chapter",type=Path,default=HERE.parent)
    p.add_argument("--save",type=Path)
    a=p.parse_args()
    lock(a.chapter,"INPUTS.sha256")
    for name in ("PLAN.sha256","BEFORE.sha256","FIRST.sha256","SHA256SUMS"):
        if (HERE/name).exists():
            lock(HERE,name)
    if a.save:
        a.save.mkdir(exist_ok=False)
        run(a.save)
        print("Saved",a.save)
        return
    with TemporaryDirectory() as folder:
        root=Path(folder)
        run(root)
        names=sorted(p.name for p in (HERE/"first").glob("*.csv"))
        assert names==sorted(p.name for p in root.glob("*.csv"))
        for name in names:
            expected=(HERE/"first"/name).read_bytes()
            actual=(root/name).read_bytes()
            if actual!=expected:
                # A platform may choose another final bit for pow or log.
                with (root/name).open() as a1,(HERE/"first"/name).open() as a2:
                    data=list(csv.reader(a1))
                    ref=list(csv.reader(a2))
                assert len(data)==len(ref)
                for aa,bb in zip(data,ref):
                    assert len(aa)==len(bb)
                    for x,y in zip(aa,bb):
                        if x!=y:
                            assert abs(R(x)-R(y))<R("5e-12"),(name,x,y)
            print(name,"passed",len(actual.splitlines())-1,"rows")


if __name__=="__main__":
    main()
