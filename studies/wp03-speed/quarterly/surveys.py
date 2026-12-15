"""Survey inputs, display constraints, attachment and panel diagnostics."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import mean

from processes import add_terms
from processes import (TOL, backward, block, check, check_rows, norm, project,
                       qstr, quarter, same)
from bounds import argentina, boxes, levels, mix_interval, vertices

ROOT = Path(__file__).resolve().parent
CAL = ROOT.parent / "calendar"
if not CAL.exists():
    CAL = ROOT.parents[1] / "economics-of-accelerating-intelligence/studies/wp03-speed/calendar"
US = {
    "data/flows.csv": "4c62726f9d2b7f00060176e8d7dae3206a16d196fbc2ac8c3da4d050b12830b2",
    "data/manifest.csv": "43cd524fb39f145fd74ba3eb791d9e3855d50c4e3d9e6819a039402df73c5eec",
    "results/primary.csv": "1291945598a3fdfd09275c08a0dc7e60e05e56f6cd4f13a967d572491c99bcdc",
}


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def validate():
    for p in sorted(ROOT.glob("*.sha256")):
        for line in p.read_text().splitlines():
            h, f = line.split()
            check(digest(ROOT / f) == h, "changed input " + f)
    for f, h in US.items():
        check(digest(CAL / f) == h, "WP03-C dependency " + f)


def read(p):
    with p.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def src(name):
    return read(ROOT / "data" / (name+".csv"))


def us():
    mat = {}
    for r in read(CAL / "data/flows.csv"):
        if "1995-01" <= r["month"] <= "2025-09":
            y,m = map(int,r["month"].split("-"))
            mat[12*y+m-1] = check_rows(tuple(
                norm(tuple(int(r[a+b]) for b in "EUN")) for a in "EUN"))
    check(list(mat) == list(range(1995*12, 2025*12+9)))
    primary = {r["start"]:r for r in read(CAL / "results/primary.csv")}
    return mat, primary


def euro(out):
    p, bx, literal, prev = {}, {}, {}, None
    for r in src("eurostat"):
        s = r["period"]
        t = quarter(s)
        check(t not in p)
        vals = [r[x+"_pct"] for x in ("ue","uu","un","eu","en","ne","nu")]
        ue, uu, un, eu, en, ne, nu = map(float,vals)
        p[t] = check_rows(((1-(eu+en)/100,eu/100,en/100), project((ue,uu,un)),
                           (ne/100,nu/100,1-(ne+nu)/100)))
        nb = ((ne/100-.0005,ne/100+.0005), (nu/100-.0005,nu/100+.0005),
              (0.,1.))
        ub = tuple((x/100-.0005, x/100+.0005) for x in (ue,uu,un))
        ul = tuple((float(x)/100-e, float(x)/100+e)
                   for x in vals[:3] for e in [.0005 if "." in x else .005])
        bx[t], literal[t] = (ub,nb), (ul,nb)
        attrs = {"period":s}
        for z in ("u","e","n"):
            fields = {"u":["ue","uu","un"],"e":["eu","en"],"n":["ne","nu"]}[z]
            lo,hi = levels([r[x+"_pct"] for x in fields],
                           [r[x+"_mn"] for x in fields], z=="u")
            check(lo <= hi + TOL, "incompatible million denominators")
            attrs[z+"_mn_lo"], attrs[z+"_mn_hi"] = lo,hi
        out["eu_levels"].append(attrs)
        if prev:
            x = add_terms(float(prev[j+"_mn"]) for j in ("eu","uu","nu"))
            a, b = attrs["u_mn_lo"], attrs["u_mn_hi"]
            out["eu_vintage"].append(dict(period=prev["period"],
                release=prev["release"], next_release=r["release"], into_u=x,
                incoming_low=x-.15, incoming_high=x+.15, as_origin_lo=a,
                as_origin_hi=b, separation=max(0., a-x-.15, x-.15-b)))
        prev = r
    check(list(p) == list(range(quarter("2021Q2"),quarter("2026Q3")+1)))
    check(tuple(round(x*100, 1) for row in p[max(p)] for x in row) ==
          (96.6,1.2,2.2,22.5,53.6,23.9,3.8,3.7,92.5))
    for key,i,j in (("ue",1,0),("un",1,2),("ne",2,0)):
        split = quarter("2025Q1")
        fixed = mean(p[t][i][j] for t in p if t < split)
        for t in range(split,max(p)+1):
            actual = p[t][i][j]
            for label, pred in (("fixed",fixed),("last",p[t-1][i][j]),
                                ("four",mean(p[t-v][i][j] for v in range(1,5)))):
                out["eu_holdout"].append(dict(period=qstr(t), cell=key,
                    method=label, predicted_pp=100*pred, actual_pp=100*actual,
                    abs_pp=abs(pred-actual)*100))
    return p,bx,literal


def compress(row):
    """Project the final-two-destination total and individual displays together."""
    a,b,c,d = row
    return boxes((a,b))+((c+d-.1,c+d+.1),)


def shortbound(a,b,raw):
    z = mix_interval(boxes(a),boxes(b),boxes(raw))
    return z if z else ("","")


def read_rates(rows):
    out = {}
    for r in rows:
        t = quarter(r["period"])
        k = (int(r["edition"]),t,r["origin"])
        check(k not in out)
        out[k] = tuple(float(r[x+"_pct"]) for x in "eudr")
        project(out[k])
    return out


def za(out):
    rates = read_rates(src("za-a1"))
    prior=read_rates(src("za-2013-check"))
    check(len(prior)==60 and all(x==rates[2014,t,s] for (y,t,s),x in prior.items()))
    seen, complete, selected, centers, bx = {}, {}, {}, {}, {}
    dup = defaultdict(set)
    for (yr,t,s), r in rates.items():
        dup[t,s].add(r)
    check(len(rates)==967 and all(len(z)==1 for z in dup.values()))
    dates = sorted({t for yr,t,s in rates})
    for t in range(min(dates), max(dates)+1):
        years = sorted({yr for yr,a,s in rates if a==t})
        ready = [yr for yr in years if all((yr,t,s) in rates for s in "EUDR")]
        if ready:
            y = max(ready)
            selected[t] = y
            raw = tuple(rates[y,t,s] for s in "EUDR")
            centers[t] = check_rows(tuple(map(project,raw)))
            bx[t] = tuple(boxes([v/100 for v in r],.0005) for r in raw[1:])
        else:
            check(not years)
        out["za_coverage"].append(dict(period=qstr(t),
            editions=" ".join(map(str,years)), complete=" ".join(map(str,ready)),
            selected=selected.get(t,""),rows=add_terms((yr,t,s) in rates
            for yr in years for s in "EUDR")))
    check(len(dates)==57 and set(range(min(dates),max(dates)+1))-set(dates)==
          {quarter("2015Q1"),quarter("2016Q1")})
    for y in range(2014,2025):
        seen[y] = {t for yr,t,s in rates if yr==y}
        complete[y] = {t for t in seen[y] if all((y,t,s) in rates for s in "EUDR")}
    durations = read_rates(src("za-a7"))
    dr = {}
    for t in range(quarter("2019Q3"),quarter("2024Q4")+1):
        short, long = [durations[2024,t,s] for s in "SL"]
        u = rates[2024,t,"U"]
        dr[t] = {"S":project(short),"L":project(long)}
        lo,hi = shortbound(short,long,u)
        out["za_duration"].append(dict(period=qstr(t),short_e=short[0],
            long_e=long[0], pooled_e=u[0], short_share_low=lo,
            short_share_high=hi, consistent=int(lo!="")))
    broad, counts, trans = {}, {}, {}
    for v in src("za-q4"):
        t = quarter(v["period"])
        raw = tuple(tuple(float(v[a+"_"+b]) for b in "eun") for a in "eun")
        broad[t] = check_rows(tuple(map(project,raw)))
        qty = tuple(tuple(int(v[a+b+"_th"]) for b in "eun") for a in "eun")
        counts[t] = tuple(map(norm,qty))
        trans[t] = tuple(map(norm,zip(*qty)))
        e,u,d,r = [rates[2024,t,s] for s in "EUDR"]
        def orient(p):
            return max(abs(x-100*y) for a,b in zip((e,u),p[:2])
                       for x,y in zip(a[:2],b[:2]))
        mixture = mix_interval(compress(d),compress(r), boxes(raw[2]))
        # Four-destination rounding projected onto E,U,D+R.
        de, re = d[0],r[0]
        share = [x[2]/add_terms(x[2:]) for x in vertices(u)]
        out["za_q4"].append(dict(period=v["period"], header=v["header_order"],
            as_rows=orient(counts[t]), as_columns=orient(trans[t]),
            rate=orient(tuple(tuple(x/100 for x in z) for z in raw)),
            de=de,re=re,ne=raw[2][0],ue=u[0],
            d_share_lo=mixture[0] if mixture else "",
            d_share_hi=mixture[1] if mixture else "",
            d_entry_lo=min(share),d_entry_hi=max(share)))
    heading = {quarter(v["period"]) for v in src("za-q4")
               if v["header_order"]=="rows_q4"}
    variants = {"rates":broad,"counts":counts}
    for inc in ((2020,), (2021,), (2020,2021)):
        flip = {quarter(str(y)+"Q4") for y in inc}
        check(flip <= heading)
        variants["flip"+"+".join(map(str,inc))] = {
            t:trans[t] if t in flip else a for t,a in counts.items()}
    return centers,bx,complete,dr,variants


def frange(groups, k):
    """Age-specific rectangular relaxation with aggregate row margins imposed."""
    def bound(func):
        g = [1.]*len(groups)
        for _ in range(k-1):
            g = [1+func(add_terms(x*y for x,y in zip(r[1:],g)) for r in rows)
                 for rows in groups]
        return g[0]
    return bound(min),bound(max)


def france(out):
    for raw in src("france"):
        yr = raw["year"]
        def get(a, group):
            return tuple(float(raw[a+b]) for b in group)
        def proj(a):
            rows = list(vertices(get(a,"euhr"),float(raw[a+"n"])))
            check(rows)
            return rows
        def broad(a):
            return list(vertices(get(a,"eun")))
        def grouped(a):
            rows = proj(a)
            return tuple((min(z)*100,max(z)*100) for z in
                         zip(*[(x,y,h+r) for x,y,h,r in rows]))
        # Each row is a simplex with independent E,U,N intervals after
        # eliminating the unreported split within aggregate N.
        mix = mix_interval(grouped("h"), grouped("r"), boxes(get("n","eun")))
        sh = [x[2]/add_terms(x[2:]) for x in proj("u")]
        detail = [proj(a) for a in "uhr"]
        pooled = [broad(a) for a in "un"]
        # Choose the mean of lattice-feasible displays, preserving the U
        # E,U,N contributions exactly when coarsening to the broad model.
        def average(group):
            return tuple(mean(z) for z in zip(*group))
        u,h,r = map(average,detail)
        n = average(pooled[1])
        check(min(sh)>0)
        direct = (float(raw["he"])-float(raw["re"]))
        out["fr_attachment"].append(dict(year=yr,
            ue=float(raw["ue"]),he=float(raw["he"]),re=float(raw["re"]),
            ne=float(raw["ne"]),diff=direct,entry_lo=min(sh),
            entry_hi=max(sh),stock_lo=mix[0] if mix else "",
            stock_hi=mix[1] if mix else "",mixture=int(bool(mix)),
            entry_next=100*(u[2]*h[0]+u[3]*r[0])/(u[2]+u[3]),
            implied_min=min((p-a)/(b-a) for p,b,a in product(
                (float(raw["ne"])-.05,float(raw["ne"])+.05),
                (float(raw["he"])-.05,float(raw["he"])+.05),
                (float(raw["re"])-.05,float(raw["re"])+.05)))))
        for k in (1,4,8,20):
            a = backward([(u[1:],h[1:],r[1:])]*(k-1))[0]
            b = backward([((u[1],add_terms(u[2:])), n[1:])]*(k-1))[0]
            dl,dh = frange(detail,k)
            bl,bh = frange(pooled,k)
            check(dl-TOL <= a <= dh+TOL and bl-TOL <= b <= bh+TOL)
            out["fr_wait"].append(dict(year=yr,k=k,detailed=a,pooled=b,
                difference=b-a,relaxed_low=bl-dh,relaxed_high=bh-dl))


def caba(out):
    panel = list(map(argentina,src("buenos-aires")))
    out["ba_panel"].extend(panel)
    for status in "EUN":
        tag = "via_"+status
        a = max(panel,key=lambda r:r[tag+"_lo"])
        b = min(panel,key=lambda r:r[tag+"_hi"])
        d = max(0,a[tag+"_lo"]-b[tag+"_hi"])
        # Include a version restricted to initially nonemployed respondents.
        rest = [r for r in panel if r["origin"]!="E"]
        g = max(0,max(r[tag+"_lo"] for r in rest)-min(r[tag+"_hi"] for r in rest))
        out["ba_conflict"].append(dict(middle=status,high_origin=a["origin"],
            low_origin=b["origin"],min_gap=d,common_minimax=d/2,
            min_gap_initial_nonE=g,nonE_minimax=g/2))
