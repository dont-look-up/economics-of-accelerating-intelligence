"""Post-disclosure comparison. Run verify.py for the original 656 rows."""
from __future__ import annotations
import argparse,csv
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
from algebra import R,products,coeff,B
from verify import HERE,lock,output,finite,sub,classify

SEAL="d008db07c418b9cab299078c82ce6d37383ed78fe751b6541c1dcd35e21e0a24"


def read(base,name):
    with (base/(name+".csv")).open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))


def audit(chapter,root):
    first=HERE/"first"
    other=chapter/"local"
    observations=defaultdict(list)
    def test(kind,expected,actual,keys,limit=1.e-8):
        diff=abs(float(expected)-float(actual))
        observations[kind].append((diff," ".join(map(str,keys))))
        if diff>limit:
            raise ArithmeticError((kind,expected,actual,keys))
    linear={(R(r["beta"]),R(r["tau"]),int(r["T"])):r for r in read(first,"linear")
            if r["poles"]!="triple"}
    for a in read(other,"linear"):
        key=R(a["beta"]),R(a["lag"]),int(a["T"])
        x=linear[key]
        for j,k in (("XX","H"),("ZZ","G"),("XZ","J")):
            test("linear",x[k],a[j],(*key,j))
            test("stepped",x[k+"_ode"],a["step_"+j],(*key,j))
        test("residual32",0,a["error"],key)
    contrasts={(R(r["beta"]),R(r["tau"]),int(r["short"]),int(r["long"])):r
               for r in read(first,"contrasts") if r["poles"]!="triple"}
    for a in read(other,"criterion"):
        key=R(a["beta"]),R(a["lag"]),int(a["fast"]),int(a["slow"])
        c=contrasts[key]
        for j,k in (("dXX","delta_H"),("dZZ","delta_G"),("dXZ","delta_J"),("critical","rho_total"),
                    ("intercept","Q0_total"),("slope","total_rho_slope"),("exposed","Q0_target")):
            test("criterion",c[k],a[j],(*key,j))
    codes={"half":"half_star","at":"star","double":"two_star","unit":"unit","none":"zero"}
    saved={(R(r["beta"]),R(r["tau"]),R(r["D"]),r["rule"]):r
           for r in read(first,"finite") if r["poles"]!="triple"}
    more=[]
    unmatched=[]
    for a in read(other,"finite"):
        beta,tau,d,rule=R(a["beta"]),R(a["lag"]),R(a["D"]),codes[a["rule"]]
        key=beta,tau,d,rule
        if key in saved:
            tag="shared"
            q=saved[key]
        else:
            tag="added"
            assert d in (R(".03"),R(".003"))
            g,j,h=sub(products(beta,tau,12),products(beta,tau,60))
            star=g/(2*h)
            rho={"zero":R(0),"half_star":star/2,"star":star,
                 "two_star":star*2,"unit":R(1)}[rule]
            nominal=coeff(beta,g,j,h,rho)
            actual,diagnostic=finite(beta,tau,d,rho)
            w,x,o=actual
            q=dict(beta=beta,tau=tau,D=d,rule=rule,rho=rho,
                 Q_total=nominal[0]/B,Q_target=nominal[1]/B,
                 scaled_total=w,scaled_target=x,scaled_ordinary=o,
                 person_months_total=w*float(d*d),person_months_target=x*float(d*d),
                 person_months_ordinary=o*float(d*d),**diagnostic)
            more.append(q)
        for j,k in (("rho","rho"),("local_W","Q_total"),("local_X","Q_target"),
                    ("dW","person_months_total"),("dX","person_months_target"),
                    ("dOrdinary","person_months_ordinary")):
            test("finite_"+tag,q[k],a[j],(*key,j))
        for j,k in (("scaled_W","scaled_total"),("scaled_X","scaled_target")):
            test("normalized_"+tag,q[k],a[j],(*key,j),1.e-5)
        for j,k,v in (("local_sign","Q_total",float(d*d)),("finite_sign","person_months_total",1.)):
            sign=classify(float(q[k])*v,1.e-6)
            if sign!=int(a[j]):
                unmatched.append(dict(beta=beta,tau=tau,D=d,rule=rule,which=j,
                            chapter=a[j],review=sign))
            observations["decisions_"+tag].append((abs(sign-int(a[j]))," ".join(map(str,(*key,j)))))
    assert len(more)==150 and len(saved)==375
    assert len(observations["linear"])==315 and len(observations["criterion"])==588
    output(root,"additional",more)
    out=[]
    for k,records in sorted(observations.items()):
        worst,where=max(records)
        out.append(dict(group=k,n=len(records),largest=worst,case=where))
        print(k,len(records),worst)
    output(root,"comparisons",out)
    if unmatched:
        output(root,"disagree",unmatched)
        raise ArithmeticError(("Sign disagreement",len(unmatched)))


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Use unoptimized Python")
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--chapter",type=Path,default=HERE.parent)
    p.add_argument("--save",type=Path)
    p.add_argument("--live",action="store_true",
        help="Compare the present chapter instead of requiring the original chapter seal")
    args=p.parse_args()
    lock(args.chapter,"INPUTS.sha256")
    for name in ("PLAN.sha256","BEFORE.sha256","FIRST.sha256","COMPARE.sha256","SHA256SUMS"):
        if (HERE/name).exists():
            lock(HERE,name)
    if not args.live:
        assert sha256((args.chapter/"LOCAL-FIRST.sha256").read_bytes()).hexdigest()==SEAL
        for s in (args.chapter/"LOCAL-FIRST.sha256").read_text().splitlines():
            digest,file=s.split(maxsplit=1)
            assert sha256((args.chapter/file).read_bytes()).hexdigest()==digest,file
    if args.save:
        args.save.mkdir(exist_ok=False)
        audit(args.chapter,args.save)
    else:
        with TemporaryDirectory() as d:
            root=Path(d)
            audit(args.chapter,root)
            for table in ("additional","comparisons"):
                present=read(root,table)
                expected=read(HERE/"comparison",table)
                assert len(present)==len(expected)
                for x,y in zip(present,expected):
                    assert x.keys()==y.keys()
                    for k in x:
                        if x[k]!=y[k]:
                            if k=="case":
                                # Near ties can move the largest discrepancy.
                                continue
                            assert abs(R(x[k])-R(y[k]))<R("5e-12"),(k,x[k],y[k])
