"""Standalone history audit. All inputs transcribed from the cited print editions."""
import csv
import json
from pathlib import Path
from math import isclose

base = Path(__file__).resolve().parent
def read(name):
    with (base / name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))

def bounds(b, s, c, t, sign):
    # Cauchy-Schwarz, with unreported covariance. Pointwise Gaussian diagnostics.
    center = b + sign*c
    small, large = abs(s-t), s+t
    return dict(contrast=center, se_range=[small,large],
                outer95=[center-1.96*large, center+1.96*large],
                critical_rho=((center/1.96)**2-s*s-t*t)/(2*sign*s*t))

def audit():
    sources, queries = read("evidence.csv"), read("queries.csv")
    assert len({r['id'] for r in sources}) == 11
    assert all(set(r['query'].split()) <= {q['id'] for q in queries} for r in sources)
    assert all(None not in r and all(r.values()) for r in sources+queries)
    # A1, Table 1, three different supports
    naive, paired = 13.7-7.1, 6.0
    assert isclose(naive-paired,.6)
    # A5, Table 1. Percentage points of reported share per year
    levels = [9.9,10.5,11.6,12.9]
    years = [1980,1990,2000,2005]
    rates = [(y-x)/(b-a) for x,y,a,b in zip(levels,levels[1:],years,years[1:])]
    assert isclose(sum((b-a)*r for a,b,r in zip(years,years[1:],rates)),3)
    # A8, Table 13 column 3, current plus lag
    usa = bounds(-.278,.111,-.047,.106,1)
    # A11, Table II, col 1 less col 4 in percentage points
    india = bounds(4.6,.8,2.4,1.1,-1)
    assert usa['outer95'][1]>0 and india['outer95'][0]<0
    assert isclose(usa['contrast'],-.325) and isclose(india['contrast'],2.2)
    return dict(A1_naive_pp=naive,A1_paired_pp=paired,A5_annual_pp=rates,
                A8_lag_sum=usa,A11_difference_pp=india)

if __name__ == "__main__":
    def clean(v):
        if isinstance(v, dict):
            return {k:clean(x) for k,x in v.items()}
        if isinstance(v, list):
            return [clean(x) for x in v]
        return round(v,8)
    print(json.dumps(clean(audit()), indent=2))
