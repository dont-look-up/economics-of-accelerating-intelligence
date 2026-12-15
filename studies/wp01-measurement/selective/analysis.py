"""WP01-S tables, standard library only. No per-person output."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from math import comb, inf, isfinite, sqrt
from statistics import NormalDist
import csv

from verify_source import HERE, records
from trial import rows, mean, fills, totals, estimate, gate
from pairing import envelope
from bridge import paths, critical, splits, project


TABLES = HERE/"tables"
METHODS = ("arm_mean", "unbounded", "to60", "initial")
CAPS = (120, 240, 480, inf)
PCTS = (0, 10, 20, 30)
SCREENS = {"pooled": lambda r: 0,
           "developer": lambda r: r.dev,
           "rule": lambda r: r.eligible(),
           "developer_rule": lambda r: (r.dev, r.eligible())}


def render(x):
    if isinstance(x, (float, F)):
        if isfinite(x):
            return f"{float(x):.10f}"
        if x == inf:
            return "+inf"
        if x == -inf:
            return "-inf"
        raise ValueError("undefined number")
    return x


def write(name, table):
    TABLES.mkdir(parents=True, exist_ok=True)
    assert table and all(tuple(r) == tuple(table[0]) for r in table)
    with (TABLES/(name+".csv")).open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(table[0].keys())
        for row in table:
            w.writerow([render(x) for x in row.values()])


def times(data, method):
    if method in ("arm_mean", "initial"):
        x = totals(data, method)
        return x, x
    return (totals(data, (0, 0)), totals(data, {"unbounded": (inf, inf),
                                               "to60": (60, 60)}[method]))


def pooled(data, lo, hi, pct=20, cap=240, ix=None):
    if ix is None:
        ix = range(len(data))
    args = [[t[i] for i in ix if data[i].a == z]
            for z in (0, 1) for t in (lo, hi)]
    return envelope(*args, pct, cap)


def conditional(data, lo, hi, screen):
    cells = defaultdict(list)
    for i, row in enumerate(data):
        cells[SCREENS[screen](row)].append(i)
    use, skip = [], []
    total = defaultdict(F)
    eligible_cells = 0
    for ix in cells.values():
        if {data[i].a for i in ix} != {0, 1}:
            skip.extend(ix)
            continue
        eligible_cells += 1
        use.extend(ix)
        for k, v in pooled(data, lo, hi, ix=ix).items():
            total[k] += len(ix)*v
    if not use:
        raise ValueError("no comparable cells")
    out = dict(by=screen, groups=len(cells), groups_both=eligible_cells,
               overlap_n=len(use), omitted_n=len(skip),
               developers_with_omissions=len({data[i].dev for i in skip}),
               developers_without_overlap=len({r.dev for r in data}
                                              - {data[i].dev for i in use}))
    out.update({k: v/len(use) for k, v in total.items()})
    for k, v in total.items():
        worst = (1 if k.startswith("share") else 240) if k.endswith("hi") else (
            -240 if k.startswith("net") else 0)
        out["outer_"+k] = (v+len(skip)*worst)/len(data)
    for k, v in pooled(data, lo, hi, ix=use).items():
        out["repooled_"+k] = v
    return out


def policy(data, lo, hi, pct=20, cap=240):
    """Unconditional arm products and optional cell standardization.

    The direction is deliberately reversed against always allowing. Missing
    times in disjoint forecast groups can be moved independently.
    """
    decision = [r.eligible(pct) for r in data]
    out = dict(threshold=pct, cap=cap, n=len(data), eligible=sum(decision),
               eligible_rate=F(sum(decision), len(data)))
    all_means = {}
    for p, name in [(True, "vs_never"), (False, "vs_always")]:
        split = []
        weight = F(decision.count(p), len(data))
        for a in (0, 1):
            ix = [i for i, r in enumerate(data) if r.a == a]
            chosen = [i for i in ix if decision[i] == p]
            out[name+"_n"+str(a)] = len(chosen)
            u = [sum((min(t[i], cap) for i in chosen), F(0)) for t in (lo, hi)]
            overall = [x/len(ix) for x in u]
            standardized = [weight*x/len(chosen) for x in u] if chosen else None
            split.append((overall, standardized))
            all_means[p, a] = overall
        left, right = split if p else split[::-1]
        for j, suffix in [(0, ""), (1, "_std")]:
            if left[j] is None or right[j] is None:
                out[name+suffix+"_lo"] = out[name+suffix+"_hi"] = "unsupported"
                continue
            out[name+suffix+"_lo"] = left[j][0]-right[j][1]
            out[name+suffix+"_hi"] = left[j][1]-right[j][0]
    for end in ("lo", "hi"):
        out["cost_limit_"+end] = (out["vs_never_"+end]/out["eligible_rate"]
                                  if out["eligible"] else "undefined")
    for i, side in enumerate(("lo", "hi")):
        out["never_"+side] = all_means[True, 0][i]+all_means[False, 0][i]
        out["always_"+side] = all_means[True, 1][i]+all_means[False, 1][i]
        out["selected_"+side] = all_means[True, 1][i]+all_means[False, 0][i]
    if lo == hi:
        net = out["never_lo"]-out["always_lo"]
        assert out["vs_never_lo"]-out["vs_always_lo"] == net
        assert out["never_lo"]-out["selected_lo"] == out["vs_never_lo"]
    return out


def widening(x, base, extra):
    """Worst-case mixture over omitted issues. Does not assign outcomes to dropouts."""
    out = dict(released=base, added=extra, target_n=base+extra)
    for k, v in x.items():
        low = k.endswith("lo")
        outside = (0 if low else 1) if k.startswith("share") else (
                  (0 if k.startswith(("gain", "loss")) else -240) if low else 240)
        out[k] = (base*v+extra*outside)/(base+extra)
    return out


def source_tables(r):
    write("replication", gate(r))
    raw = records()
    state = []
    for z in (0, 1):
        arm = [x for x in r if x.a == z]
        reviews = [x.review for x in arm]
        state.append(dict(assigned=z, issues=len(arm),
                          developers=len({x.dev for x in arm}),
                          forecast_missing=sum(x.f1 is None for x in arm),
                          f0_mean=mean([x.f0 for x in arm]),
                          f1_mean=mean([x.f1 for x in arm]),
                          initial_mean=mean([x.initial for x in arm]),
                          review_missing=reviews.count(None),
                          review_zero=reviews.count(0),
                          review_mean=mean([t for t in reviews if t is not None]),
                          optional_missing=sum(
                              x["external_resource_needs_1_to_3"] == ""
                              for x in raw if F(x["ai_treatment"]) == z),
                          optional_outside_scale=sum(
                              x["external_resource_needs_1_to_3"] not in ("", "1", "2", "3")
                              for x in raw if F(x["ai_treatment"]) == z)))
    write("sample", state)
    write("regressions", [dict(review=x if isinstance(x, str) else
          "r0_%d_r1_%d" % x, **estimate(r, x))
          for x in ["arm_mean", "initial", (0, 60), (60, 0), (0, 0), (60, 60)]])
    precision = []
    for sd, name in [(.5, "binary"), (120, "minutes")]:
        factor = sqrt(sum(1/t["issues"] for t in state))
        se = factor*sd
        precision.append(dict(benchmark=name, sd=sd, se=se,
                        mde_normal_80_two_sided_05=se*(NormalDist().inv_cdf(.975)
                                                      +NormalDist().inv_cdf(.8))))
    write("resolution", precision)


def main_tables(data):
    marginal, grouped, selector, projected, cases = [], [], [], [], []
    for method in METHODS:
        lo, hi = times(data, method)
        for pct in PCTS:
            for cap in (CAPS if pct == 20 else (240,)):
                item = pooled(data, lo, hi, pct, cap)
                marginal.append(dict(review=method, threshold=pct, cap=cap, **item))
                if pct:
                    selector.append(dict(review=method,
                                         **policy(data, lo, hi, pct, cap)))
        for kind in SCREENS:
            grouped.append(dict(review=method,
                                **conditional(data, lo, hi, kind)))
        if method in ("arm_mean", "unbounded"):
            for b in (25, 0):
                region = project(data, lo, hi, b)
                projected.append(dict(review=method, arbitrary=b,
                                      paths=6, family_coverage=.95, **region))
            for key, values in [
                    ("empirical", pooled(data, lo, hi)),
                    ("assignment_outer", {k: v for k, v in project(data, lo, hi, 25).items()
                                          if not k.startswith("vs_")})]:
                for extra in (0, 13, 37):
                    cases.append(dict(review=method, basis=key,
                                      **widening(values, len(data), extra)))
    write("marginals", marginal)
    write("cells", grouped)
    write("selector", selector)
    write("projection", projected)
    write("omissions", cases)


def stability(data):
    table = []
    for method in ("arm_mean", "unbounded"):
        bag = defaultdict(list)
        for developer in sorted({r.dev for r in data}):
            sub = [x for x in data if x.dev != developer]
            lo, hi = times(sub, method)
            for k, v in pooled(sub, lo, hi).items():
                bag[k].append(v)
            for k, v in policy(sub, lo, hi).items():
                if k.startswith("vs_") and k.endswith(("lo", "hi")):
                    bag[k].append(v)
            if method == "arm_mean":
                for k, v in estimate(sub).items():
                    if k in ("log_transform", "raw_ratio"):
                        bag[k].append(v)
        for key, values in bag.items():
            table.append(dict(review=method, estimand=key, rounds=len(values),
                              minimum=min(values), maximum=max(values)))
    write("omit_one_developer", table)


def path_table(data):
    criticals = []
    n, a = len(data), sum(r.a for r in data)
    for b in (25, 0):
        m = n-b
        for g in splits(n, a, b):
            h = a-g
            d = critical(m, h)
            total = comb(m, h)
            criticals.append(dict(arbitrary=b, arbitrary_allowed=g, fair=m,
                                  fair_allowed=h, d=d, paths_total=total,
                                  paths_before=paths(m, h, d-1),
                                  paths_in_band=paths(m, h, d),
                                  achieved=F(paths(m, h, d), total)))
    write("critical_values", criticals)


def calculate():
    sample = rows()
    source_tables(sample)
    main_tables(sample)
    stability(sample)
    path_table(sample)
    return sample


if __name__ == "__main__":
    calculate()
    print("Finished frozen WP01-S v1.0 tables")
