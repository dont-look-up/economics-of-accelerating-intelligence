"""Post-comparison recheck of the largest divided and level gaps."""
from pathlib import Path
import csv
from verify import HERE,output,sub
import direct


def checks():
    cases=[(0.,6.,.10),(.5,6.,.001),(.25,6.,.003),(.25,6.,.03)]
    results=[]
    for b,t,d in cases:
        if d==.03:
            name,code="comparison/additional.csv","zero"
        elif d==.003:
            name,code="comparison/additional.csv","two_star"
        else:
            name,code="first/finite.csv","two_star"
        with (HERE/name).open() as f:
            r,=[s for s in csv.DictReader(f) if s.get("poles")!="triple"
                and (float(s["beta"]),float(s["tau"]),float(s["D"]),s["rule"])==(b,t,d,code)]
        rho=float(r["rho"])
        def find(n):
            x,y=[direct.trajectory(b,t,T,d/direct.B,rho,n)[0] for T in (12,60)]
            return tuple(q/direct.B for q in direct.coeff(b,*sub(x,y),rho))
        v,w=find(64),find(128)
        old=[float(r["scaled_"+k]) for k in ("total","target","ordinary")]
        refinement=direct.distance(w,v)
        cross=direct.distance(w,old)
        assert refinement<1.e-8 and cross<1.e-8
        results.append(dict(beta=b,tau=t,D=d,rule=code,old=old[0],
                 total64=v[0],total128=w[0],max_revision=refinement,max_against_saved=cross))
    return results


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Use unoptimized Python")
    from tempfile import TemporaryDirectory
    rows=checks()
    with TemporaryDirectory() as d:
        output(Path(d),"stress",rows)
        print((Path(d)/"stress.csv").read_text(),end="")
