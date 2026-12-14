"""Synthetic displacement benchmark. Python standard library only."""
import csv
import json
from pathlib import Path

CONFIG = json.loads(Path("configs/demo.json").read_text())


def simulate(start, duration, p, d, coverage, months):
    if not all(0 <= v <= 1 for v in (p, d, coverage)):
        raise ValueError("Invalid probability")
    if min(start, duration) < 0 or start + duration > months:
        raise ValueError("Invalid ramp")
    a = u = 0.
    yield (0, a, u)
    for t in range(1, months + 1):
        flow = coverage / duration if start < t <= start + duration else 0
        a += flow
        u = (1-p)*u + d*flow
        yield (t, a, u)


def paths(p):
    for name, ramp in CONFIG["ramps"].items():
        yield name, list(simulate(*ramp, p, CONFIG["displacement"],
                                  CONFIG["coverage"], CONFIG["months"]))


def render(series):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 400" font-family="sans-serif" fill="#192e45">',
           '<rect width="760" height="400" fill="white"/>',
           '<text x="35" y="33" font-size="21">Workers still displaced (% of initial cohort)</text>',
           '<text x="35" y="56" font-size="14">Synthetic demonstration · 10% monthly re-employment · no country calibration</text>']
    for y in range(0, 7, 2):
        v = 324 - 36*y
        svg.append(f'<path d="M65 {v}H695" stroke="#d3dce5"/><text x="38" y="{v+5}">{y}</text>')
    for t in range(0, 61, 12):
        svg.append(f'<text x="{65+10.5*t}" y="347" text-anchor="middle">{t}</text>')
    for i, (name, color) in enumerate(zip(["early","slow","fast"],["#8b539d","#007669","#b44318"])):
        pts = " ".join(f"{65+t*10.5},{324-3600*u:.4f}" for t,a,u in series[name])
        svg.append(f'<polyline points="{pts}" stroke="{color}" stroke-width="3" fill="none"/>')
        start, length = CONFIG["ramps"][name]
        svg.append(f'<text x="{70+220*i}" y="87" fill="{color}">{name} · months {start+1}–{start+length}</text>')
    svg.append('<text x="380" y="380" text-anchor="middle">Month</text></svg>')
    Path("results/demo.svg").write_text("\n".join(svg)+"\n")


def main():
    out = Path("results")
    out.mkdir(exist_ok=True)
    series = dict(paths(CONFIG["reemployment"]))
    with (out/"monthly.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["scenario","month","exposed_share","displaced_share"])
        for name, rows in series.items():
            w.writerows((name,*row) for row in rows)
    with (out/"sensitivity.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["p","scenario","peak_pct","month_peak","person_months_per_worker","pct6","pct12","pct24","pct60"])
        for p in (0,.05,.1,.2,1):
            for name, rows in paths(p):
                u = [r[2] for r in rows]
                w.writerow([p,name,round(100*max(u),7),u.index(max(u)),round(sum(u),7),
                            *[round(100*u[t],7) for t in (6,12,24,60)]])
    render(series)


if __name__ == "__main__":
    main()
