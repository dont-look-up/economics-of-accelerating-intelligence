"""Offline WP07-H replay from aggregate coefficients. No network dependencies."""
from csv import DictReader
from dataclasses import dataclass
from datetime import date
from math import fsum, isfinite, log, log2
from pathlib import Path
from statistics import mean, median
import argparse
from extract import ANCHORS, HERE, SPECS, require, write

CUTOFF = date(2025, 3, 19)
TARGETS = {"M": {50: 212, 80: 213}, "L0": {50: 207, 80: 204}}
ROSTER = ("GPT-2", "davinci-002 (GPT-3)", "gpt-3.5-turbo-instruct",
          "GPT-4 0314", "GPT-4 1106", "GPT-4o", ANCHORS[0], "o1-preview",
          "Claude 3.5 Sonnet (New)", "o1", "Claude 3.7 Sonnet")
STANDARDS = (80, 50)
UNIT = 0.5


def read(directory, file):
    with (directory / file).open(encoding="utf8", newline="") as f:
        return list(DictReader(f))


def provider(key):
    for stem, lab in [("Claude", "Anthropic"), ("Grok", "xAI"),
                      ("DeepSeek-", "DeepSeek"), ("Qwen", "Alibaba"),
                      ("Gemini", "Google"), ("Kimi", "Moonshot")]:
        if key.startswith(stem):
            return lab
    require(key.startswith(("GPT", "gpt", "o1", "o3", "o4", "davinci")), "unknown provider")
    return "OpenAI"


def horizon(row, p):
    a, b = float(row["intercept"]), float(row["slope"])
    require(isfinite(a) and isfinite(b) and b < 0, "invalid fit")
    return (log(p/(100-p)) - a) / b


def day(row):
    return (date.fromisoformat(row["released"]) - CUTOFF).days


def load(directory):
    data = {}
    for row in read(directory, "profiles.csv"):
        key = row["vintage"], row["scope"], row["spec"], row["key"]
        require(row["alias"].removesuffix(" (Inspect)") == key[-1], "invalid key")
        require(key not in data and (key[0] != "M" or day(row) < 0), "invalid date or key")
        require(row["listed_exclusion"] in ("0", "1"), "missing flags")
        require(0 < float(row["minimum"]) < float(row["maximum"]), "duration support")
        require(horizon(row, 50) > horizon(row, 80), "ordering")
        data[key] = row
    for spec in SPECS:
        for v, n in (("M", 14), ("L0", 33), ("L1", 20)):
            panel = select(data, v, spec)
            require(len(panel) == n, "unexpected roster count")
            if v == "M":
                require(tuple(r["key"] for r in panel if chosen(r)) == ROSTER,
                        "missing or changed training roster")
            if v == "L0":
                for name in ROSTER:
                    require(data[v, "all", spec, name]["released"] ==
                            data["M", "all", spec, name]["released"], "different dates")
    return data


def chosen(row):
    return row["listed_exclusion"] == "0"


def select(data, v, spec="archive", scope="all"):
    return sorted([r for (w, g, s, k), r in data.items() if (w,g,s) == (v,scope,spec)],
                  key=lambda r: (day(r), r["key"]))


@dataclass(frozen=True)
class Projection:
    intercept: float
    slope: float
    r2: float

    def __call__(self, row):
        return self.intercept + self.slope * day(row)


def fit(rows, p):
    x, y = [day(r) for r in rows], [horizon(r, p) for r in rows]
    mx, my = mean(x), mean(y)
    slope = fsum((t-mx)*(v-my) for t, v in zip(x, y)) / fsum((t-mx)**2 for t in x)
    ic = my - slope*mx
    loss = fsum((v-ic-t*slope)**2 for t, v in zip(x,y))
    r2 = 1 - loss/fsum((v-my)**2 for v in y)
    require(isfinite(slope) and slope > 0, "no historical doubling")
    return Projection(ic, slope, r2)


def trend(rows, p, method="ols"):
    if method == "ols":
        return fit(rows, p)
    require(method in ("published", "flat"), "undefined method")
    b = 0 if method == "flat" else 1 / TARGETS["M"][p]
    return Projection(horizon(rows[-1], p) - b*day(rows[-1]), b, 0)


def summarize(errors, flat):
    mae, ref = mean(map(abs, errors)), mean(map(abs, flat))
    return dict(n=len(errors), mae=mae, signed_mean=mean(errors),
                signed_median=median(errors), flat_mae=ref,
                ratio=mae/ref if ref else "", gain=ref-mae,
                over_half=sum(abs(d) >= UNIT for d in errors),
                positive=sum(d > 0 for d in errors))


def comparison(train, test, p, method="ols"):
    line, base = trend(train, p, method), trend(train, p, "flat")
    return summarize([horizon(r,p)-line(r) for r in test],
                     [horizon(r,p)-base(r) for r in test])


def eci_results(data, directory):
    drops = read(directory, "deletions.csv")
    deleted = {(r["vintage"], int(r["block"]), r["key"]): r for r in drops}
    blocks = sorted({int(r["block"]) for r in drops})
    require(len(drops) == len(deleted) == 4*len(blocks), "nonunique family omission")
    for v in ("L0", "L1"):
        for scope, s in (("all", "archive"), ("anchors", "late"), ("anchors", "equal")):
            low, high = [data[v, scope, s, k] for k in ANCHORS]
            require((low["released"], high["released"]) == ("2024-06-20", "2025-08-07"),
                    "anchor name or version")
            for p in STANDARDS:
                a, b = horizon(low,p), horizon(high,p)
                dif = b - a
                sensitivity = []
                if scope == "anchors" and s == "late":
                    require(len(blocks) == int(low["families"]), "family count")
                    for j in blocks:
                        x, y = [horizon(deleted[v,j,k],p) for k in ANCHORS]
                        sensitivity.append(y-x)
                yield dict(vintage=v, scope=scope, spec=s, p=p, low=2**a, high=2**b,
                           factor=2**dif, doublings=dif, delta=dif-4, points=20/dif if dif>0 else "",
                           material=int(abs(dif-4)>=UNIT), deletions=len(sensitivity),
                           drop_min=min(sensitivity, default=""), drop_max=max(sensitivity, default=""))


def revisions(data):
    # Post hoc reconstruction of the later Figure 1. The added release
    # remains entirely outside the roster used for forecasts in report().
    for spec in ("early", "late"):
        base = [data["L0","all",spec,k] for k in ROSTER]
        extra = data["L0","all",spec,"o3"]
        require(day(extra) == 28 and extra["released"] == "2025-04-16", "o3 date")
        for p in STANDARDS:
            fixed = 1 / fit(base,p).slope
            figure = 1 / fit(base+[extra],p).slope
            target = TARGETS["L0"][p]
            yield dict(spec=spec, p=p, fixed_days=fixed, figure_days=figure,
                       membership_change=figure-fixed, target=target, delta=figure-target,
                       pass_1d=int(abs(figure-target)<=1),
                       extra_minutes=2**horizon(extra,p))


def vintage(data, source, train):
    # Re-evaluate the six mean absolute errors holding the penalty fixed.
    metadata = read(source,"january.csv")
    require(len(metadata)==33 and sum(int(x["flagged"]) for x in metadata)==396 and
            sum(int(x["changed_scores"]) for x in metadata)==5, "January coverage")
    january = {r["key"]:r for r in metadata}
    for k, row in january.items():
        late = data["L0","all","archive",k]
        if row["flagged"] == "0":
            require(all(late[c]==row[c] for c in ("runs","intercept","slope")),
                    "January coefficients")
    key, = [k for k in january if january[k]["flagged"]!="0"]
    require(key not in ROSTER+("o3",), "January affected later Figure 1")
    test = [r for r in select(data,"L0") if chosen(r) and day(r)>0]
    earlier = [{**r, **january[r["key"]]} for r in test]
    for p in STANDARDS:
        for method in ("flat","ols","published"):
            old = comparison(train,earlier,p,method)["mae"]
            new = comparison(train,test,p,method)["mae"]
            yield dict(key=key, p=p, method=method, january=2**horizon(january[key],p),
                       march=2**horizon(data["L0","all","archive",key],p),
                       january_mae=old, march_mae=new, difference=new-old)


def report(directory, out):
    data = load(directory)
    trends, levels, scores, errors, sensitivity, transfer = [], [], [], [], [], []
    for v in ("M", "L0"):
        for s in SPECS:
            roster = [data[v, "all", s, k] for k in ROSTER]
            for period in ("all", "from_2023"):
                cohort = [r for r in roster if period=="all" or r["released"] >= "2023-01-01"]
                for p in STANDARDS:
                    line = fit(cohort,p)
                    reported = TARGETS[v][p] if s == "archive" and period == "all" else None
                    trends.append(dict(vintage=v, spec=s, period=period, p=p, n=len(cohort),
                        at_cutoff=line.intercept, per_day=line.slope, days=1/line.slope,
                        r2=line.r2, target=reported or "",
                        delta=1/line.slope-reported if reported else "",
                        pass_1d=int(abs(1/line.slope-reported)<=1) if reported else ""))

    def post(v, s="archive"):
        return [r for r in select(data,v,s) if day(r)>0]

    shared = {r["key"] for r in post("L0")} & {r["key"] for r in post("L1")}
    primary = {r["key"] for r in post("L0") if chosen(r)}
    require(len(primary) >= 4, "too few primary comparisons")
    for v in ("M","L0","L1"):
        for row in select(data,v):
            name, lo, hi = row["key"], float(row["minimum"]), float(row["maximum"])
            y, z = (horizon(row,p) for p in (50,80))
            levels.append(dict(vintage=v, key=name, provider=provider(name), day=day(row),
                released=row["released"], listed=row["listed_exclusion"],
                selected=int((v=="M" and name in ROSTER) or (v=="L0" and name in primary)),
                log50=y, log80=z, minutes50=2**y, minutes80=2**z, ratio=2**(y-z),
                below50=int(2**y<lo), below80=int(2**z<lo),
                above50=int(2**y>hi), above80=int(2**z>hi)))

    def assess(label, train, test, p, method="ols", details=False):
        scores.append(dict(group=label, method=method, p=p, fit_n=len(train),
                           **comparison(train,test,p,method)))
        if details:
            line = trend(train,p,method)
            for r in test:
                pred = line(r)
                e = horizon(r,p)-pred
                errors.append(dict(group=label, method=method, p=p, key=r["key"],
                    provider=provider(r["key"]), day=day(r), released=r["released"],
                    primary=int(r["key"] in primary), actual=2**horizon(r,p),
                    prediction=2**pred, error=e, absolute=abs(e), factor=2**e))

    train = [data["M","all","archive",k] for k in ROSTER]
    for p in STANDARDS:
        for group in ("primary","broad"):
            def eligible(r):
                return r["key"] in primary or group == "broad"
            test = list(filter(eligible, post("L0")))
            for method in ("ols","published","flat"):
                assess(group,train,test,p,method,group=="broad")
            assess(group+"_recent",[r for r in train if r["released"]>="2023-01-01"],test,p)
            for spec in ("late", "early", "equal"):
                consistent = [data["M","all",spec,k] for k in ROSTER]
                assess(group+"_"+spec, consistent, list(filter(eligible,post("L0",spec))),p)
            for what in ("train","test","provider"):
                def item(row):
                    return provider(row["key"]) if what=="provider" else row["key"]
                deleted = sorted({item(r) for r in (train if what=="train" else test)})
                for key in deleted:
                    tr = [r for r in train if what!="train" or item(r)!=key]
                    te = [r for r in test if what=="train" or item(r)!=key]
                    for method in ("ols","published"):
                        sensitivity.append(dict(group=group, p=p, method=method, omit=what,
                            name=key, fit_days=1/trend(tr,p,method).slope,
                            **comparison(tr,te,p,method)))
        for v in ("L0","L1"):
            for label, keys in (("paired",shared), ("paired_primary",shared & primary)):
                assess(label+"_"+v,train,[r for r in post(v) if r["key"] in keys],p)
        assess("L1_all",train,post("L1"),p,details=True)
        assess("L1_only",train,[r for r in post("L1") if r["key"] not in shared],p)
        for r in select(data, "L0", "late", "pair"):
            name = r["key"]
            for scope, spec in (("all","archive"),("pair","late")):
                a,b = [data[v,scope,spec,name] for v in ("L0","L1")]
                require(day(a)==day(b), "inconsistent release date")
                delta = horizon(b,p)-horizon(a,p)
                transfer.append(dict(key=name, post=int(day(a)>0),
                    primary=int(name in primary), p=p, scope=scope, tasks_a=a["tasks"],
                    tasks_b=b["tasks"], l0=2**horizon(a,p), l1=2**horizon(b,p),
                    change=delta, material=int(abs(delta)>=UNIT)))
    write(out,"vintage.csv",list(vintage(data,directory,train)))
    for title, rows in [("revision",list(revisions(data))), ("trends",trends), ("levels",levels), ("scores",scores),
                        ("errors",errors), ("omissions",sensitivity),
                        ("transfer",transfer), ("translation",list(eci_results(data,directory)))]:
        write(out, title+".csv", rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--source", type=Path, default=HERE/"data")
    args = parser.parse_args()
    report(args.source, args.out)
