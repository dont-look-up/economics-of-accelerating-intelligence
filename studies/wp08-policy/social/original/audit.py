"""WP08-S. Published-moment reconstruction. No microdata, no network."""
from pathlib import Path
from math import hypot,sqrt,isclose
from itertools import product
from io import StringIO
import csv,sys
ROOT=Path(__file__).resolve().parent

def interval(a,b,r,s,bound=10):
    # Missing means can be at most bound points from own respondent mean.
    if not (0<=a<=10 and 0<=b<=10 and 0<=r<=1 and 0<=s<=1 and bound>=0):
        raise ValueError("outside support")
    return (a-b-(1-r)*min(bound,a)-(1-s)*min(bound,10-b),
            a-b+(1-r)*min(bound,10-a)+(1-s)*min(bound,b))

def audit():
    with (ROOT/'inputs.csv').open() as f:
        rows=list(csv.reader(f))[1:]
    (A,B),(n,m)=[list(map(int,r[2:4])) for r in rows[:2]]
    r,s=n/A,m/B
    assert (round(100*r,2),round(100*s,2))==(31.35,20.29)
    assert (n+m,A+B)==(1633,7030)
    for src,key,*vals in rows[2:]:
        a,b,u,v=map(float,vals)
        d=a-b
        if src=='FI5':
            t=d/(2-r-s)
            se=hypot(u/sqrt(n),v/sqrt(m))
            assert abs(interval(a,b,r,s,t)[0])<1e-10
            lo,hi=interval(a,b,r,s)
            corners=[r*a+(1-r)*x-s*b-(1-s)*y for x,y in product((0,10),repeat=2)]
            assert abs(lo-min(corners))<1e-10 and abs(hi-max(corners))<1e-10
            drift=d/(r-s)
            yield dict(outcome=key,difference=d,illustrative_se=se,
                       frame_low=lo,frame_high=hi,opposing_zero=t,
                       planned_frame_zero=d/(2-n/2000-m/5000),
                       common_missing_mean_zero=(s*b-r*a)/(s-r),
                       common_positive_zero=drift,common_shift_feasible=drift<=10-max(a,b),
                       rounding_zero_low=(d-.01)/(2-r-s),
                       rounding_zero_high=(d+.01)/(2-r-s),
                       zero_if_95pct_answer_item=d/(2-.95*(r+s)),
                       lower_if_missing_within_quarter=interval(a,b,r,s,.25)[0],
                       lower_if_missing_within_third=interval(a,b,r,s,1/3)[0])
        else:
            threshold=(u*u+v*v-(d/1.96)**2)/(2*u*v)
            assert isclose(u*u+v*v-2*u*v*threshold,(d/1.96)**2,abs_tol=1e-10)
            yield dict(outcome=key,difference=d,round_low=d-.001,round_high=d+.001,
                       se_min=abs(u-v),se_max=u+v,rho_cut=threshold,
                       worst_normal_low=d-1.96*(u+v),worst_normal_high=d+1.96*(u+v))

def main():
    rows=list(audit())
    assert len(rows)==7 and round(rows[0]['difference'],2)==.48
    assert round(rows[3]['difference'],3)==.155
    assert 5*(33+33+83)==745 and 745-726==19
    for name,part in [('selection',rows[:3]),('covariance',rows[3:])]:
        out=StringIO()
        w=csv.DictWriter(out,fieldnames=part[0],lineterminator=chr(10))
        w.writeheader()
        for row in part:
            w.writerow({k:round(v,8) if type(v)==float else v for k,v in row.items()})
        file=ROOT/(name+'.csv')
        if sys.argv[1:]==['--write']:file.write_bytes(out.getvalue().encode())
        assert out.getvalue().encode()==file.read_bytes()
        print(name,len(part),'checks passed')

if __name__=='__main__': main()
