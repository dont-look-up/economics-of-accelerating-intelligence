"""Printed-input arithmetic and evidence validation. Run with Python 3.9+."""
import csv, json, math
from pathlib import Path
base = Path(__file__).resolve().parent

def pooling(data):
    if not data or any(v[1] <= 0 for v in data.values()):
        raise ValueError("Positive SE and at least one estimate needed")
    raw = {s:1/v[1]**2 for s,v in data.items()}
    w = {s:x/sum(raw.values()) for s,x in raw.items()}
    b = sum(w[s]*data[s][0] for s in w)
    se = sum(raw.values())**(-0.5)
    return dict(estimate=b,se=se,weights=w,normal95=[b-1.96*se,b+1.96*se])

def band(q, ratings):
    if not 0 <= q <= 1:
        raise ValueError("Share outside unit interval")
    a,b=ratings["eligible"],ratings["ineligible"]
    y=q*a[0]+(1-q)*b[0]
    max_se=q*a[1]+(1-q)*b[1]
    return dict(rating=y,max_se=max_se,outer95=[y-1.96*max_se,y+1.96*max_se])

def calculate(inputs):
    h=inputs["F01"]
    joint = h["any"]*h["other"]
    dk=dict(linkage=h["linked"]/h["invited"],joint=joint,
            joint_rounding=[(h["any"]+d)*(h["other"]+d) for d in (-.0005,.0005)],
            response_sum=sum(h[x] for x in ["same","other","breaks","leisure"]),
            at_least_both=h["any"]*max(0,h["same"]+h["other"]-1))
    s=inputs["F05"]["sites"]
    dev=dict(design=sum(v[2] for v in s.values()),analyzed=sum(v[3] for v in s.values()),
             pooled=pooling(s),omit={k:pooling({i:v for i,v in s.items() if i!=k}) for k in s})
    a=inputs["F07"]
    if a["eligible"]+a["ineligible"]!=a["total"] or sum(a[k] for k in
            ["technical","emotional","human","no_escalation"])!=a["treated_eligible"]:
        raise ValueError("Inconsistent totals")
    q=a["eligible"]/a["total"]
    r=a["ratings"]
    auto=a["no_escalation"]/a["treated_eligible"]
    chat=dict(eligible_share=q,overall_response=a["rated"]/a["total"],no_takeover=auto,
              conditional_projection=q*auto,
              mix_break_even=r["ineligible"][0]/(r["ineligible"][0]-r["eligible"][0]),
              standardizations={str(x):band(x,r) for x in [q,.25,.5,.75]},
              duration_transforms_pct={k:100*math.expm1(v[0]) for k,v in a["log_duration"].items()})
    return {"F01":dk,"F05":dev,"F07":chat}

def validate():
    def records(name):
        with (base/name).open(encoding="utf-8",newline="") as f:
            rows=list(csv.DictReader(f))
        if not all(None not in row and all(row.values()) for row in rows):
            raise ValueError("Unexpected or empty field")
        return rows
    rows=records("evidence.csv")
    if len(rows)!=11 or {r["id"] for r in rows}!={f"F{i:02}" for i in range(1,12)}:
        raise ValueError("Missing or repeated source")
    if not all(r["url"].startswith("https://") for r in rows):
        raise ValueError("Missing locator")
    if len(records("searches.csv"))!=21:
        raise ValueError("Search coverage changed")
    return calculate(json.loads((base/"inputs.json").read_text()))

if __name__=="__main__":
    print(json.dumps(validate(),indent=2,sort_keys=True))
