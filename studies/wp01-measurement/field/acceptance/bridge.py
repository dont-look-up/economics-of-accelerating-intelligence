"""WP01. Published inputs in inputs.json. Synthetic restrictions labeled below."""
from pathlib import Path
import json
from itertools import product

DATA = json.loads(Path(__file__).with_name("inputs.json").read_text())


def net(saved_sec, deficit, repair_min, review_min):
    return saved_sec / 60 - deficit * repair_min - review_min


def blend(covered, front, unseen):
    if not 0 <= covered <= 1 or any(a > b for a,b in (front, unseen)):
        raise ValueError("Invalid shares or intervals")
    return [covered*x + (1-covered)*y for x,y in zip(front, unseen)]


def bpo(d):
    t, p = d["control_seconds"], d["control_correct"]
    out = {}
    for arm in ("GPT", "overview"):
        s, es, f, ef = d[arm]
        case = dict(raw_gain_pct=100*s/t,
                    correct_per_hour=3600*(p-f)/(t-s),
                    control_correct_per_hour=3600*p/t,
                    discard_time_release_pct=100*(1-(t-s)*p/(t*(p-f))),
                    break_even_min=s/(60*f),
                    break_even_after_5min=(s/60-5)/f,
                    rounding_minutes=[(s-.0005)/(60*(f+.0005)),(s+.0005)/(60*(f-.0005))])
        for r,v in product((0,30,60),(0,5)):
            g = net(s,f,r,v)
            half = 1.96*(es/60+r*ef)
            case[f"repair{r}_review{v}"] = dict(net_min=g, outer95=[g-half,g+half],
                    release_pct=100*g/(t/60+(1-p)*r))
        # Conditional upper limit on repair time for a positive conservative lower endpoint
        case["robust_radius_min"] = (s-1.96*es)/(60*(f+1.96*ef))
        out[arm] = case
    return out


def screening(d):
    n,r,c,k = d["AI"]
    N,R,C,K = d["control"]
    x,y = r/n,R/N
    extra = c/n-C/N
    return dict(raw_reduction_pct=100*(1-r/R), standardized_pct=100*(1-x/y),
                AI_reads=x, control_reads=y, recalls_excess_per_1000=1000*extra,
                detection_ratio=(k/n)/(K/N), recall_ratio=(c/n)/(C/N),
                ppv_ratio=(k/c)/(K/C), duration_break_even=y/x,
                recall_break_even_read_units=(y-x)/extra,
                stress_read_units={f"duration{ratio}_extra{v}":y-x*ratio-v
                    for ratio,v in product((1,2),(0,1))})


def physical(d):
    x,y=d['with'],d['without']
    return dict(layers_with=sum(x), layers_without=sum(y),
                first_interval_output_pct=100*(x[0]/y[0]-1),
                full_output_pct=100*(sum(x)/sum(y)-1),
                implied_time_release_pct=100*(1-sum(y)/sum(x)))


def execute():
    a=bpo(DATA['H01'])
    lo,hi = sorted(a['GPT'][k]['release_pct'] for k in ('repair60_review5','repair0_review0'))
    return dict(H01=a,H02=screening(DATA['H02']),H04=physical(DATA['H04']),
                H05_delta_points=DATA["H05"]["2026Q3"]-DATA["H05"]["2025Q3"],
                synthetic_half_coverage_pct=blend(.5,(lo,hi),(-20,20)))


def tidy(x):
    if isinstance(x,dict):
        return {k:tidy(v) for k,v in x.items()}
    if isinstance(x,list):
        return list(map(tidy,x))
    return round(x,8)


if __name__ == '__main__':
    print(json.dumps(tidy(execute()),indent=2))
