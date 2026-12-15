"""Post hoc checks. See exploration.md. A fresh challenge sample would be needed."""
from collections import defaultdict
from math import exp, fsum, log, log1p, log2
from pathlib import Path
from statistics import mean
import argparse

import extract
from replay import (HERE, ROSTER, STANDARDS, chosen, day, fit, horizon, load, provider, read,
                    require, select, trend, write)

METHODS = ("flat", "ols", "published")


def proper_inputs(inputs, base, out):
    extract.verify_inputs(inputs)
    data = load(base)
    train = [data["M", "all", "archive", k] for k in ROSTER]
    rows = extract.read(inputs, "L0")
    losses = []
    for r in select(data, "L0"):
        if day(r) <= 0:
            continue
        trials = rows[r["alias"]]
        total = fsum(u.inv for u in trials)
        for m in METHODS:
            h, l = [trend(train, p, m)(r) for p in (50,80)]
            require(h > l, "projected curve must be decreasing")
            b = log(4) / (l-h)
            v = [b*(log2(u.minutes)-h) for u in trials]
            brier = fsum(u.inv*(extract.sigmoid(z)-u.y)**2 for u,z in zip(trials,v))/total
            nll = fsum(u.inv*(max(z,0) - z*u.y + log1p(exp(-abs(z))))
                       for u,z in zip(trials,v))/total
            losses.append(dict(key=r["key"], primary=int(chosen(r)), method=m,
                               brier=brier, nll=nll))
    write(out,"losses.csv",losses)


def slope(pairs):
    x, y = zip(*pairs)
    a,b = mean(x),mean(y)
    return fsum((u-a)*(v-b) for u,v in pairs)/fsum((u-a)**2 for u in x)


def diagnostics(source, out):
    results, bridge, decomposition, balance = [], [], [], []
    losses = read(source, "losses.csv")
    transfer = read(out, "transfer.csv")
    errors = [r for r in read(out,"errors.csv") if r["group"] == "broad"]
    data = load(source)
    train = [data["M","all","archive",k] for k in ROSTER]
    for group in ("primary","broad"):
        def include(r):
            return group == "broad" or r["primary"] == "1"
        for score in ("brier","nll"):
            for method in METHODS:
                row = {(r["key"],r["method"]):float(r[score]) for r in losses if include(r)}
                names = sorted({k for k,m in row})
                require(len(row) == len(names)*3 and len(names) == (6 if group=="primary" else 15),
                        "loss keys")
                results.append(dict(group=group,score=score,method=method,n=len(names),
                    mean_loss=mean(row[k,method] for k in names),
                    gain=mean(row[k,"flat"]-row[k,method] for k in names),
                    lower=sum(row[k,method]<row[k,"flat"] for k in names)))
        for p in STANDARDS:
            line = fit(train,p)
            block = [r for r in errors if include(r) and r["p"]==str(p)]
            last = horizon(train[-1],p)-line(train[-1])
            ols, anchored = (mean(float(r["error"]) for r in block if r["method"] == m)
                             for m in ("ols", "published"))
            decomposition.append(dict(group=group,p=p,last_residual=last,
                after_last=ols-last,published_mean=anchored,
                round_term=ols-last-anchored,mean_error=ols))
            for m in METHODS:
                lab = defaultdict(list)
                for r in block:
                    if r["method"] == m:
                        lab[provider(r["key"])].append(float(r["error"]))
                balance.append(dict(group=group,p=p,method=m,labs=len(lab),
                    mae=mean(mean(map(abs,v)) for v in lab.values()),
                    signed_mean=mean(mean(v) for v in lab.values())))
    for p in STANDARDS:
        for scope in ("all","pair"):
            pairs = [(log2(float(r["l0"])), log2(float(r["l1"]))) for r in transfer
                     if r["scope"]==scope and r["p"]==str(p)]
            require(len(pairs)==16,"missing paired data")
            slopes = [slope(pairs[:i]+pairs[i+1:]) for i in range(len(pairs))]
            diff = [b-a for a,b in pairs]
            bridge.append(dict(p=p,scope=scope,n=len(pairs),slope=slope(pairs),
                drop_min=min(slopes),drop_max=max(slopes),mean_change=mean(diff),
                abs_change=mean(map(abs,diff)),material=sum(abs(d)>=.5 for d in diff)))
    stress = []
    for r in select(data, "L0", "late", "unflagged"):
        old = data["L0","all","archive",r["key"]]
        for p in STANDARDS:
            te = [r if t["key"] == r["key"] else t for t in select(data,"L0")
                  if day(t) > 0 and chosen(t)]
            for m in METHODS:
                errors = [horizon(t,p)-trend(train,p,m)(t) for t in te]
                stress.append(dict(key=r["key"],p=p,method=m,original=2**horizon(old,p),
                    unflagged=2**horizon(r,p),delta=horizon(r,p)-horizon(old,p),
                    primary_mae=mean(map(abs,errors))))
    write(out,"unflagged.csv",stress)
    write(out,"proper.csv",results)
    write(out,"bridge.csv",bridge)
    write(out,"level_change.csv",decomposition)
    write(out,"balanced.csv",balance)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--source", type=Path, default=HERE/"data")
    parser.add_argument("--inputs", type=Path, help="optional full first-stage recomputation")
    args = parser.parse_args()
    if args.inputs:
        proper_inputs(args.inputs, args.source, args.source)
    diagnostics(args.source, args.out)
