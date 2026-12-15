#!/usr/bin/env python3
"""WP02-A, independent calculations. Only Python's standard library.

Usage: python3 -B independent.py [study-directory] [new-output-directory]
Defaults target the installed review subdirectory, checking all frozen outputs.
The script writes nothing in default mode.
"""
import csv
from fractions import Fraction as F
from hashlib import sha256
import io
from itertools import product
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
HALF = F(1, 2)
SIGNS = (-HALF, HALF)
BINS = ("LT3", "3to6", "6to12", "12to24", "24to36", "GE36")
CUTS = (3, 6, 12, 24, 36)
METRICS = ("u", "n", "x", "gap")


def need(rule, message):
    if not rule:
        raise ValueError(message)


def expect_bytes(path, data):
    need(path.read_bytes() == data, f"Different output: {path.name}")


def verify_base(path):
    for line in (HERE / "BASE.sha256").read_text(encoding="utf-8").splitlines():
        digest, fn = line.split(maxsplit=1)
        need(sha256((path / fn).read_bytes()).hexdigest() == digest,
             "Different input: " + fn)


def read(path):
    with path.open(encoding="utf-8", newline="") as src:
        for row in csv.DictReader(src):
            yield {k: (v if k == "series" else F(v) if v else None)
                   for k, v in row.items()}


def show(x):
    if isinstance(x, F) and x.denominator == 1:
        return str(x.numerator)
    if isinstance(x, (F, float)):
        return f"{float(x):.10f}"
    return "" if x is None else str(x)


def tab(contents, name, header, rows):
    out = io.StringIO(newline="")
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(header.split())
    for row in rows:
        need(len(header.split()) == len(row), f"Table shape: {name}")
        writer.writerow(map(show, row))
    contents[name + ".csv"] = out.getvalue().encode("utf-8")


def sumcheck(d, key, components, tol=HALF):
    error = d[key] - sum(d[c] for c in components)
    need(abs(error) <= tol*(1+len(components)), f"{key} vs {components}")
    return error


def stock(g, u, n):
    need(0 < n <= u < g, "N, U, G ordering")
    return tuple(100*s/g for s in (u, n, u-n, n-(u-n)))


def levels(d):
    return stock(d["G"], d["U"], d["N"])


def corners(d, joint):
    # Half a thousand for each printed level. For joint=True impose also
    # the contemporaneous G = E+U = H+N identities. Breakpoints of the
    # clipped U,N boxes occur on the half grid. Between breakpoints each
    # extremum has form A + B/G and hence occurs at an endpoint.
    g, u, n = (d[a] for a in "GUN")
    if not joint:
        return [stock(g+i, u+j, n+k) for i,j,k in product(SIGNS, repeat=3)]
    points = []
    for i in (-HALF, 0, HALF):
        G = g+i
        u1, u2 = max(u,G-d["E"])-HALF, min(u,G-d["E"])+HALF
        n1, n2 = max(n,G-d["H"])-HALF, min(n,G-d["H"])+HALF
        if n1 <= n2 <= u1 <= u2:
            points.extend(stock(G,U,N) for U,N in product((u1,u2), (n1,n2)))
    need(points, f"Joint margin constraints infeasible: {d['may']}")
    return points


def contrast(x, y):
    return tuple(b-a for a,b in zip(x,y))


def cuts(d, c):
    num = sum(d[b] for b in BINS[:CUTS.index(c)+1])
    return num, num/d["W"], d["W"]/d["G"], num/d["G"]


def midpoint(x0, x1, y0, y1):
    a = (x1-x0)*(y1+y0)/2
    b = (y1-y0)*(x1+x0)/2
    need(a+b == x1*y1-x0*y0, "midpoint")
    return a, b


def education(a,b):
    effects = []
    for key in ("below", "tertiary"):
        weights = [d[key+"_G"]/(d["below_G"]+d["tertiary_G"]) for d in (a,b)]
        rates = [d[key+"_N"]/d[key+"_G"] for d in (a,b)]
        effects.append(midpoint(*weights, *rates))
    mix, within = map(sum, zip(*effects))
    reconcile = ((b["N"]/b["G"] - a["N"]/a["G"])-mix-within)
    check = []
    for d in (a,b):
        check.append(d["N"]/d["G"] -
                     (d["below_N"]+d["tertiary_N"])/(d["below_G"]+d["tertiary_G"]))
    need(reconcile == check[1]-check[0], "education margins")
    return [100*e for e in (mix, within, reconcile, *effects[0], *effects[1])]


def allocation(a, b):
    # Average products of the other two factors on the six replacement
    # orders. Old-old and new-new arise twice each, mixed products once.
    def weight(y,z):
        return (2*y[0]*z[0]+2*y[1]*z[1]+y[0]*z[1]+y[1]*z[0])/6
    p = [d["P"] for d in (a,b)]
    s = [d["G"]/d["P"] for d in (a,b)]
    e = [1-d["U"]/d["G"] for d in (a,b)]
    rest = [d["T"]-d["G"]+d["U"] for d in (a,b)]
    dn,dx = contrast(levels(a),levels(b))[1:3]
    components = ((p[1]-p[0])*weight(s,e), (s[1]-s[0])*weight(p,e),
                  -dn*weight(p,s)/100, -dx*weight(p,s)/100, rest[1]-rest[0])
    need(sum(components) == b["T"]-a["T"], "T expansion")
    return components


def korea(inputs, tables):
    young = {int(d["may"]):d for d in read(inputs/"kr_15_29.csv")}
    wide = {int(d["may"]):d for d in read(inputs/"kr_15_34.csv")}
    need(sorted(young)==list(range(2017,2027)) and sorted(wide)==[2025,2026],
         "Korean date coverage")
    older = {y:{k:row[k] - young[y][k] for k in row
                if row[k] is not None and k not in ["mean_months", "may", "edition"]}
             for y,row in wide.items()}
    measures, waiting, checks, changes, waitdecomp, mixes, emp, bounds = ([] for _ in range(8))
    for pop, panel in [("15-29",young), ("15-34",wide), ("30-34",older)]:
        for y,d in sorted(panel.items()):
            tol = HALF if pop != "30-34" else 2*HALF
            pairs = [(k, ("below_"+k,"tertiary_"+k)) for k in "GHN"]
            pairs += [(k+"G", (k+"H", k+"N")) for k in ("","below_","tertiary_")]
            pairs += [("G",("E","U")), ("W",BINS), ("W",("left","R"))]
            errors = [sumcheck(d,*p,tol) for p in pairs]
            checks.append([pop,y,*errors])
            need(0 < d["R"] <= d["E"] <= d["H"] and d["R"] <= d["W"] <= d["H"],
                 "Experience order")
            measures.append([pop,y,d["G"],d["U"],d["N"],d["U"]-d["N"],*levels(d),
                             d["G"]-d["U"],d["E"],d["G"]-d["U"]-d["R"],d["E"]-d["R"],
                             d.get("mean_months"),100*d["R"]/d["W"],100*d["R"]/d["G"]])
            for c in CUTS:
                num,f,w,z = cuts(d,c)
                need(z==w*f and z<=w<=1,"wait sequence")
                waiting.append([pop,y,c,num,100*f,100*w,100*z])
            for h in (1,4):
                if y-h not in panel:
                    continue
                p = [pop,y-h,y]
                a = panel[y-h]
                delta = contrast(levels(a),levels(d))
                du,dn,dx,dgap = delta
                need(du==dn+dx and dgap==dn-dx, "u decomposition")
                changes.append([*p,d["U"]-a["U"],d["N"]-a["N"],
                                d["U"]-d["N"]-a["U"]+a["N"],*delta])
                mixes.append([*p,*education(a,d)])
                if pop == "15-29":
                    emp.append([*p,d["T"]-a["T"],*allocation(a,d)])
                    for joint in (False,True):
                        lhs, rhs = corners(a,joint), corners(d,joint)
                        differences = [contrast(x,z) for x,z in product(lhs,rhs)]
                        for name, center, vals in zip(METRICS,delta,zip(*differences)):
                            if not joint:
                                need(min(vals)<=center<=max(vals), "unrestricted box")
                            bounds.append([y-h,y,"coupled" if joint else "box",name,
                                           center,min(vals),max(vals)])
                for c in CUTS:
                    _,f,w,z = cuts(a,c)
                    _,f2,w2,z2 = cuts(d,c)
                    share, inside = midpoint(w,w2,f,f2)
                    need(z2-z == share+inside,"wait accounting")
                    waitdecomp.append([*p,c,100*(f2-f),100*(w2-w),100*(z2-z),
                                       100*share,100*inside])
    tab(tables,"kr_checks","age may G_ed H_ed N_ed G_HN below_HN tertiary_HN G_EU W_bins W_leftR",checks)
    tab(tables,"kr_levels","age may G U N X u n x gap G_minus_U E implied_other direct_other mean_months R_over_W R_over_G",measures)
    tab(tables,"kr_cuts","age may months B B_over_W W_over_G B_over_G",waiting)
    tab(tables,"kr_windows","age start end dU dN dX du dn dx gap",changes)
    tab(tables,"kr_cuts_split","age start end months dB_over_W dW_over_G dB_over_G dW_component dB_component",waitdecomp)
    tab(tables,"kr_mix","age start end mix within reconcile below_mix below_within tertiary_mix tertiary_within",mixes)
    tab(tables,"kr_jobs","age start end dT population leaver_share never experienced other",emp)
    tab(tables,"kr_ranges","start end restrictions statistic printed_delta low high",bounds)


def jp_data(inputs, v):
    ind = list(read(inputs/"jp_industry.csv"))
    dur = list(read(inputs/"jp_duration.csv"))
    if v == 2026:
        ind = [r for r in ind if r["march"] < 2023] + list(read(HERE/"current_industry.csv"))
        dur = [r for r in dur if r["march"] < 2023] + list(read(HERE/"current_duration.csv"))
    s, loss, ann, maturity = {}, {}, {}, {}
    years = list(range(2015,v))
    rows = {(int(r["march"]),r["series"]):r for r in ind}
    need(len(rows)==len(ind)==len(dur)*2==len(years)*2, "Japanese rows")
    recon = []
    for y in years:
        m = min(3, v-y)
        maturity[y] = m
        total, info = [rows[y,k] for k in ("all","information")]
        for r in (total, info):
            need(r["extract_june"] == y+m,"extract year")
            need(all((h<=m) == (r[f"cum_{h}"] is not None) for h in (1,2,3)),
                 "cumulative maturity")
        s[y] = (info["starts"], total["starts"] - info["starts"])
        loss[y,0] = (F(0),F(0))
        for h in range(1,m+1):
            a, i = total[f"cum_{h}"], info[f"cum_{h}"]
            loss[y,h] = (i,a-i)
            for k in (0,1):
                need(0<=loss[y,h-1][k]<=loss[y,h][k]<=s[y][k],"loss nesting")
        a, = (r for r in dur if r["march"]==y)
        need(total["starts"]==a["starts"],"duration base")
        running = F(0)
        for h,key in enumerate(("total_to_date","first","second","third")):
            count, rate = a[key], a[key+"_pct"]
            if h>m:
                need(count is None and rate is None, "premature duration count")
                continue
            need(count is not None and rate is not None, "missing duration count")
            # nearest 0.1 percentage point, allowing either tie rule
            need(20*abs(100*count-rate*a["starts"])<=a["starts"],
                 f"duration rate at {y} {h}")
            if h:
                running += count
                recon.append([v,y,h, sum(loss[y,h]),running,running-sum(loss[y,h])])
        need(running==a["total_to_date"]==sum(loss[y,m]),"terminal agreement")
        ann[y] = a["first"]
    return s,loss,ann,maturity,recon


def correction(s, loss, ann, m, v, mode):
    """Sharp bounds under the specified common-terminal-table hypothesis.

    Endpoint choices can be realized by allocating the industry's remaining
    departures over years 2..m arbitrarily up to the corresponding year
    totals. There are no separately imposed restrictions on those years.
    """
    years = (2022,2024)
    pairs = []
    for y in years:
        a, b = loss[y,m[y]]
        lo, hi = max(F(0),ann[y]-b), min(a,ann[y])
        if mode=="upward":
            i,j = loss[y,1]
            lo,hi = max(i,lo),min(ann[y]-j,hi)
        need(lo<=hi,"loss bounds")
        pairs.append((lo,hi))
    results = []
    for i,j in product(*pairs):
        ki0,kr0 = s[2022][0]-i, s[2022][1]-(ann[2022]-i)
        ki1,kr1 = s[2024][0]-j, s[2024][1]-(ann[2024]-j)
        results.append((ki1-ki0,100*(ki1/ki0-kr1/kr0)))
    return [v, mode, *pairs[0], *pairs[1],
            *[t for series in zip(*results) for t in (min(series),max(series))]]


def japan(inputs, tables):
    series, windows, trends, revisions, alternatives = ([] for _ in range(5))
    for v in (2025,2026):
        s,loss,ann,m,recon = jp_data(inputs,v)
        revisions.extend(recon)
        k = {idx:tuple(x-y for x,y in zip(s[idx[0]],ls)) for idx,ls in loss.items()}
        for y,h in sorted(k):
            series.append([v,y,h,*s[y],*loss[y,h],*k[y,h]])
            if (y-2,h) in k:
                z = y-2
                pct = [100*(b/a-1) for a,b in zip(k[z,h],k[y,h])]
                changes = contrast(k[z,h],k[y,h])
                data = [v,z,y,h,*changes,*pct,pct[0]-pct[1]]
                for group in (0,1):
                    n0,n1 = (s[t][group] for t in (z,y))
                    e0,e1 = (k[t,h][group]/s[t][group] for t in (z,y))
                    components = midpoint(n0,n1,e0,e1)
                    need(sum(components)==changes[group],"Japan growth split")
                    data.extend(components)
                windows.append(data)
        for h in (0,1):
            def lr(y):
                i,r = k[y,h]
                return math.log(float(i/r))
            observed=lr(2024)-lr(2022)
            for a,b in [(0,0)]+[(i,j) for j in range(2016,2023) for i in range(2015,j)]:
                forecast = 0 if a==0 else 2*(lr(b)-lr(a))/(b-a)
                kind = "design" if (a,b) in [(0,0),(2015,2019),(2019,2022)] else "extension"
                trends.append([v,h,kind,a,b,100*observed,100*forecast,100*(observed-forecast)])
        for mode in ("upward","terminal"):
            alternatives.append(correction(s,loss,ann,m,v,mode))
    tab(tables, "jp_levels","version cohort cutoff I R Li Lr Ki Kr",series)
    tab(tables, "jp_windows","version start end cutoff dKi dKr i_pct r_pct gap i_starts i_retention r_starts r_retention",windows)
    tab(tables, "jp_checks","version cohort cutoff industry_total duration_total difference",revisions)
    tab(tables, "jp_trends","version cutoff origin start end observed extrapolated excess",trends)
    tab(tables, "jp_revisions","version restriction info22_min info22_max info24_min info24_max deltaKi_min deltaKi_max gap_min gap_max",alternatives)


def main():
    root = Path(sys.argv[1]) if len(sys.argv)>1 else HERE.parent
    verify_base(root)
    outputs={}
    korea(root/"inputs",outputs)
    japan(root/"inputs",outputs)
    for name,data in outputs.items():
        if len(sys.argv)>2:
            dst = Path(sys.argv[2])
            dst.mkdir(parents=True,exist_ok=True)
            with (dst/name).open("xb") as f:
                f.write(data)
        else:
            expect_bytes(HERE/"first"/name,data)
    print(f"{len(outputs)} WP02-A review tables {'created' if len(sys.argv)>2 else 'reproduced'}")


if __name__=="__main__":
    main()
