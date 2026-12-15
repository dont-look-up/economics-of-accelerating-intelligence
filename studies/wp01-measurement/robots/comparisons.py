"""Extension after the original WP01-R analysis. Python 3.10+, standard library.
All rates are in percentage points. Integer or rational comparisons until display.
"""
import argparse
import csv
from fractions import Fraction as F
from functools import cache
from itertools import combinations, permutations
from math import sqrt
from pathlib import Path

from analysis import HERE, RATES, ROUND, TECH, csvrows, read, section, sign, tally, witness

PANELS = ("detail", "broad")
PARENTS = {"325", "334", "336", "339"}
CAPS = (F(1, 20), F(1, 10), F(1, 4), F(1, 2), F(1))
WEIGHTS = ("pairs", "companies")


def panel_data(panel):
    data, ranks = read()
    if panel == "detail":
        return {t: {i: b[i] for i in ranks} for t, b in data.items()}, ranks
    assert panel == "broad"
    b = {tech: {} for tech in TECH.values()}
    for row in csvrows("manufacturing.csv"):
        base = b[TECH[int(row["table"])]]
        k = row["code"]
        assert k not in base
        r = {a: F(row[a]) for a in RATES}
        assert min(r.values()) >= 0 and abs(sum(r.values()) - 100) <= ROUND * len(r)
        assert set(row["rse_over_50_columns"].split()) <= {"3", "4"}
        assert ("4" in row["rse_over_50_columns"]) == (row["table"] == "74" and k == "326")
        base[k] = dict(r, companies=int(row["companies"]))
    e = {}
    for row in csvrows("audit/manufacturing_ranks.csv"):
        k = row["code"]
        assert k not in e
        e[k] = {a: int(v) for a, v in row.items() if a.endswith(("_rank", "_jobs", "_soc"))}
        e[k].update({a: set(v.split()) for a, v in row.items() if a.endswith("_below")})
        assert 0 < e[k]["matched_jobs"] <= e[k]["title_jobs"] <= e[k]["proxy_jobs"] <= e[k]["oes_jobs"]
        assert e[k]["ai_rank"] == e[k]["ai_published_rank"]
    assert len(e) == len(b["ai"]) == len(b["robots"]) == 18
    assert all(b["ai"][k]["companies"] == b["robots"][k]["companies"] for k in e)
    assert {k[:3] for k in ranks if k[0] == "3"} == PARENTS
    for a in next(iter(e.values())):
        if a.endswith("_rank"):
            assert sorted(d[a] for d in e.values()) == list(range(1, len(e) + 1))
    for tech, base in b.items():
        n = sum(v["companies"] for v in base.values())
        assert abs(n - data[tech]["MFG"]["companies"]) <= len(e)
        assert all(e[j][tech + "_rank"] < e[k][tech + "_rank"]
                   for k in e for j in e[k][tech + "_forced_below"])
        for a in RATES:
            mean = sum(v["companies"] * v[a] for v in base.values()) / n
            assert abs(data[tech]["MFG"][a] - mean) <= F(1, 10)
    return b, e


def strata(panel, i, j):
    if panel == "detail":
        s = section(i, j)
        yield s
        if s != "across":
            yield "within"
        if s == "manufacturing":
            yield "same_parent" if i[:3] == j[:3] else "other_parent"
    else:
        yield ("additional", "bridge", "original_parents")[int(i in PARENTS) + int(j in PARENTS)]
    yield "all"


def match(panel, data, ranks):
    """Signed advantage of intended vs swapped labels on a common denominator."""
    out = []
    for i, j in combinations(ranks, 2):
        def difference(t):
            return (sign(ranks[j][t + "_rank"] - ranks[i][t + "_rank"]),
                    sign(data[t][j]["used"] - data[t][i]["used"]))
        a, u = difference("ai")
        r, v = difference("robots")
        adv = (a - r) * (u - v)
        key = ("same_index" if a == r else "same_use" if u == v else
               {4: "intended", -4: "swapped", 2: "partial_intended", -2: "partial_swapped"}[adv])
        out.append((set(strata(panel, i, j)), adv, key,
                    data["ai"][i]["companies"] * data["ai"][j]["companies"]))
    for cat in sorted(set.union(*(x[0] for x in out))):
        for metric in WEIGHTS:
            counts = dict.fromkeys(("intended", "swapped", "partial_intended", "partial_swapped",
                                    "same_index", "same_use"), 0)
            s = 0
            for labels, adv, k, w in out:
                if cat in labels:
                    weight = 1 if metric == "pairs" else w
                    counts[k] += weight
                    s += weight * adv
            p = sum(counts.values())
            yield dict(panel=panel, stratum=cat, metric=metric, mass=p, **counts,
                       advantage=s, normalized=s / (4 * p))


def summary(tech, panel, base, e):
    def compare(tag, use, order, ids, cat):
        stats = [dict(companies=base[i]["companies"] * base[j]["companies"],
                      use_sign=sign(use[j] - use[i]) * sign(order[j] - order[i]))
                 for i, j in combinations(ids, 2) if cat in strata(panel, i, j)]
        return dict(panel=panel, tech=tech, case=tag, stratum=cat, **tally(stats),
                    weighted_tau=tally(stats, True)["tau_b"])
    u = {k: v["used"] for k, v in base.items()}
    a = {k: v["applicable_untested"] + v["test_only"] + u[k] for k, v in base.items()}
    x = {k: v[tech + "_rank"] for k, v in e.items()}
    for cat in sorted({s for i, j in combinations(e, 2) for s in strata(panel, i, j)}):
        yield compare("display", u, x, e, cat)
    for tag, use in (("applicable", a), ("use_given_applicable", {k: u[k] / a[k] for k in e}),
                     ("use_given_known", {k: u[k] / (a[k] + base[k]["not_applicable"]) for k in e})):
        yield compare(tag, use, x, e, "all")
    for k in e:
        yield compare("drop_" + k, u, x, [j for j in e if j != k], "all")
    ids = [k for k in e if 4 * e[k]["matched_jobs"] >= 3 * e[k]["oes_jobs"]]
    yield compare("coverage_ge75", u, x, ids, "all")
    for key in next(iter(e.values())):
        if key.endswith("_rank") and key.startswith("ai_" if tech == "ai" else "rob_"):
            yield compare(key, u, {k: v[key] for k, v in e.items()}, e, "all")


def common(base, ids, weighted):
    """All extrema for a common share, including exact ties on the breakpoints."""
    def rate(k, q):
        return base[k]["used"] + q * base[k]["unknown"]
    events = {F(), F(1)}
    for i, j in combinations(ids, 2):
        d = base[j]["unknown"] - base[i]["unknown"]
        if d:
            q = (base[i]["used"] - base[j]["used"]) / d
            if 0 < q < 1:
                events.add(q)
    pts = sorted(events)
    events.update((i + j) / 2 for i, j in zip(pts, pts[1:]))
    values = []
    for q in sorted(events):
        tau = tally([dict(use_sign=sign(rate(j, q) - rate(i, q)),
                          companies=base[i]["companies"] * base[j]["companies"])
                     for i, j in combinations(ids, 2)], weighted)["tau_b"]
        values.append((tau, q))
    return dict(knots=len(pts), lo=min(values)[0], q_lo=min(values)[1],
                hi=max(values)[0], q_hi=max(values)[1])


def rounding(v):
    """Projection on use of the 100% adding-up polytope for one row (closed)."""
    others = [v[a] for a in RATES if a != "used"]
    lo = max(F(), v["used"] - ROUND, 100 - sum(x + ROUND for x in others))
    hi = min(v["used"] + ROUND, 100 - sum(max(F(), x - ROUND) for x in others))
    assert lo < hi
    return lo, hi


def edges(bounds):
    return [(i, j) for i, (_, hi) in enumerate(bounds)
            for j, (lo, _) in enumerate(bounds) if hi <= lo]


def realize(order, bounds):
    prev, step, levels = min(l for l, _ in bounds), max(h - l for l, h in bounds), []
    for i in order:
        lo, hi = bounds[i]
        prev = max(prev, lo)
        levels.append(prev)
        step = min(step, hi - prev)
    assert step > 0
    delta = step / (len(order) + 1)
    values = [x + j * delta for j, x in enumerate(levels, 1)]
    assert all(bounds[i][0] < v < bounds[i][1] for i, v in zip(order, values))
    return values


def extremes(ref, weights, forced):
    """Sharp signed numerator extrema over strict orders respecting forced arcs.

    Choose the last element recursively. Lookup tables for signed contributions
    from two halves of the remaining set avoid per-branch inner loops.
    """
    n = len(ref)
    signed = [[sign(ref[j] - ref[i]) * weights[i] * weights[j] for i in range(n)] for j in range(n)]
    if not forced:
        ascending = tuple(sorted(range(n), key=ref.__getitem__))
        total = sum(abs(signed[j][i]) for i, j in combinations(range(n), 2))
        return ((-total, ascending[::-1]), (total, ascending))
    return signed_opt(signed, forced)


def signed_opt(signed, forced):
    n = len(signed)
    total = sum(abs(signed[j][i]) for i, j in combinations(range(n), 2))
    succ = [0] * n
    for i, j in forced:
        succ[i] |= 1 << j

    half = n // 2
    def sums(row):
        out = [0]
        for value in row:
            out += [x + value for x in out]
        return out
    first = [sums(row[:half]) for row in signed]
    last = [sums(row[half:]) for row in signed]
    mask = (1 << half) - 1

    @cache
    def choose(bits):
        if not bits:
            return 0, None, 0, None
        low, high = total + 1, -total - 1
        rest = bits
        while rest:
            pick = rest & -rest
            rest ^= pick
            j = pick.bit_length() - 1
            if bits & succ[j]:
                continue
            extra = first[j][bits & mask] + last[j][bits >> half]
            lo, _, hi, _ = choose(bits ^ pick)
            if lo + extra < low:
                low, lowj = lo + extra, j
            if hi + extra > high:
                high, highj = hi + extra, j
        assert low <= high, "Cycle in forced order"
        return low, lowj, high, highj

    def path(p):
        bits, order = (1 << n) - 1, []
        score = choose(bits)[p]
        while bits:
            j = choose(bits)[p + 1]
            bits ^= 1 << j
            order.append(j)
        order.reverse()
        assert score == sum(signed[j][i] for i, j in combinations(order, 2))
        assert all(order.index(i) < order.index(j) for i, j in forced)
        return score, tuple(order)
    result = path(0), path(2)
    choose.cache_clear()
    return result


def endpoint_scores(ref, weights, bounds):
    """Extrema of the signed numerator allowing ties at a single contact rate.

    Interior members of a tie can leave it without worsening the chosen
    objective. A surviving block must contain both lower and upper endpoints.
    """
    ids = range(len(ref))
    contacts = {h for _, h in bounds} & {l for l, _ in bounds}
    assert len(contacts) == 1 and all(l < h for l, h in bounds)
    z, = contacts
    upper = {i for i in ids if bounds[i][1] == z}
    lower = {i for i in ids if bounds[i][0] == z}
    candidates = []
    for r in range(len(upper | lower) + 1):
        for block in combinations(sorted(upper | lower), r):
            if block and (not upper.intersection(block) or not lower.intersection(block)):
                continue
            groups = [(i,) for i in ids if i not in block]
            intervals = [bounds[i] for i in ids if i not in block]
            if block:
                groups.append(block)
                intervals.append((z, z))
            arcs = [(i, j) for i, j in permutations(range(len(groups)), 2)
                    if intervals[i][1] <= intervals[j][0]]
            matrix = [[sum(sign(ref[j] - ref[i]) * weights[i] * weights[j]
                           for j in g for i in h) for h in groups] for g in groups]
            for value, order in signed_opt(matrix, arcs):
                trace = [groups[j] for j in order]
                assert value == sum(weights[i] * weights[j] * sign(ref[j] - ref[i])
                                    for a, b in combinations(trace, 2) for i in a for j in b)
                candidates.append((value, trace))
    return min(candidates), max(candidates)


def envelope(tech, panel, base, e, metric, out):
    ids = sorted(e, key=lambda k: e[k][tech + "_rank"])
    weighted = metric == "companies"
    w = [base[k]["companies"] if weighted else 1 for k in ids]
    x = list(range(len(ids)))
    u, d = ([base[k][a] for k in ids] for a in ("used", "unknown"))
    common_key = dict(panel=panel, tech=tech, metric=metric)
    out["common"].append({**common_key, **common(base, ids, weighted)})
    P = sum(w[i] * w[j] for i, j in combinations(x, 2))
    T = sum(w[i] * w[j] for i, j in combinations(x, 2) if u[i] == u[j])
    sign0 = sign(sum(w[i] * w[j] * sign(u[j] - u[i]) for i, j in combinations(x, 2)))
    assert sign0 != 0

    def save(case, arg, pair, arcs, bounds=None):
        row = dict(**common_key, case=case, level=arg, arcs=len(arcs), pair_mass=P,
                   ref_ties=T if bounds is None else 0)
        for end, (score, order) in zip(("low", "high"), pair):
            row[end + "_score"] = score
            row[end] = score / sqrt(P * (P - row["ref_ties"]))
            row[end + "_order"] = " ".join(ids[i] for i in order)
            row[end + "_use"] = "" if bounds is None else " ".join(map(str, realize(order, bounds)))
        out["bounds"].append(row)

    arcs = [(i, j) for i in x for j in x if ids[i] in e[ids[j]][tech + "_forced_below"]]
    save("occupation", "", extremes(u, w, arcs), arcs)
    closure = [rounding(base[k]) for k in ids]
    for error in (F(), F(1, 2), F(1)):
        bounds = [(max(F(), lo - error), min(F(100), hi + error)) for lo, hi in closure]
        arcs = edges(bounds)
        save("round_plus_pp", error, extremes(x, w, arcs), arcs, bounds)

    @cache
    def solve(q):
        assert 0 < q <= 1
        bounds = [(l, l + q * m) for l, m in zip(u, d)]
        arcs = edges(bounds)
        return extremes(x, w, arcs), arcs, bounds

    def flipped(q):
        (lo, hi), _, _ = solve(q)
        return lo[0] < 0 if sign0 > 0 else hi[0] > 0
    ratios = {(u[j] - u[i]) / d[i] for i, j in permutations(x, 2)}
    pts = sorted({F(), F(1)} | {r for r in ratios if 0 < r < 1})
    for cap in CAPS:
        save("unknown", cap, *solve(cap))
    assert flipped(F(1))
    low, high = 0, len(pts) - 1
    while high - low > 1:
        mid = (high + low) // 2
        if flipped(pts[mid]):
            high = mid
        else:
            low = mid
    q0, q1 = pts[low], (pts[low] + pts[high]) / 2
    assert flipped(q1) and solve(q1)[0] == solve(pts[high])[0]
    if q0:
        assert not flipped(q0)
        save("unknown_at", q0, *solve(q0))
    save("unknown_after", q1, *solve(q1))
    assert q0 > 0  # Data-specific prerequisite for the contact diagnostic.
    min_tie, max_tie = endpoint_scores(x, w, solve(q0)[2])
    at, trace = min_tie if sign0 > 0 else max_tie
    out["ties"].append(dict(**common_key, infimum=q0, initial=sign0, mass=P,
                            signed_at=at, reversed=int(at * sign0 < 0),
                            use_order=" ".join("=".join(ids[i] for i in group) for group in trace)))
    out["boundary"].append(dict(**common_key, initial=sign0, infimum=q0, pct=float(100 * q0),
                                 attained=0, next_event=pts[high], after=q1))
    solve.cache_clear()


def generate():
    out = {k: [] for k in ("descriptive", "labels", "weak", "common", "boundary", "bounds", "ties")}
    for panel in PANELS:
        data, e = panel_data(panel)
        out["labels"].extend(match(panel, data, e))
        for tech, base in data.items():
            out["descriptive"].extend(summary(tech, panel, base, e))
            for reverse in (False, True):
                order = sorted(e, key=lambda k: e[k][tech + "_rank"], reverse=reverse)
                rows = list(witness(order, base))
                worst = max(rows, key=lambda r: r["required_share"])
                mass = {k: base[k]["unknown"] * base[k]["companies"] for k in order}
                total = sum(mass[r["code"]] * r["required_share"] for r in rows)
                out["weak"].append(dict(panel=panel, tech=tech, order="down" if reverse else "up",
                    binding=worst["code"], cap=worst["required_share"],
                    feasible=int(worst["required_share"] <= 1), share=float(total / sum(mass.values()))))
            for metric in WEIGHTS:
                envelope(tech, panel, base, e, metric, out)
    return out


def export(output):
    output.mkdir(exist_ok=True, parents=True)
    for name, rows in generate().items():
        with (output / f"{name}.csv").open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use Python with assertions enabled.")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, default=HERE / "audit")
    export(p.parse_args().out)
