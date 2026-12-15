"""Independent test of published capital arithmetic and model restrictions."""
from __future__ import annotations

from itertools import combinations, product

from tools_us import Q, YEARS, average, clip, fit, report, scale, write

LOANS = ("first", "junior", "ci", "cre", "card", "consumer", "other")
HH = ("first", "junior", "card", "consumer")
RULES = ("all_loss", "household", "provisions", "income", "income_aoci")
TICK = 20
POINT = Q(1, 4)


def readbank(row):
    # All fiscal and ratio values are exact in twentieths.
    out = {k: (scale(v, TICK) if v else None) for k, v in row.items()
           if k not in ("year", "index", "bank")}
    assert out["rwa0"] > 1 and out["rwa1"] > 1
    assert out["cet0"] > 1 and out["cet1"] > 1
    assert (row["year"] == "2026") == (out["other_revenue"] is None)
    assert all(v is not None for k, v in out.items() if k != "other_revenue")
    return dict(year=int(row["year"]), ix=int(row["index"]), name=row["bank"], **out)


def detail(r):
    k, l, m, a, b = (r[key] for key in ("cet0", "cet1", "cmin", "rwa0", "rwa1"))
    depletion = Q(k*a-l*b, 20*a)
    ratio_change = Q(k-l, 20)
    correction = Q(l*(b-a), 20*a)
    opening_gap = Q((k-l)*b, 20*a)
    assert ratio_change == depletion+correction
    assert opening_gap == depletion+Q(k*(b-a), 20*a)
    return dict(year=r["year"], ix=r["ix"], z_pct=depletion,
                z_usd=Q(k*a-l*b, 40000), ratio_change=ratio_change,
                ratio_correction=correction, shortfall_signed=opening_gap,
                shortfall_positive=max(Q(0), opening_gap),
                min_drop=Q(k-m, 20), recovery=Q(l-m, 20),
                opposite_sign=int(depletion*ratio_change < 0))


def level(r, kind, dr=0, floor=False):
    """Driver X and offset A in Z + A = lambda X. dr is -1, 0 or +1."""
    if kind in ("all_loss", "household"):
        keys = ("loan",) if kind == "all_loss" else HH
        return sum(max(r[k]+dr, 0) if floor else r[k]+dr for k in keys), 0
    if kind == "provisions":
        return r["provision"]-r["ppnr"]+2*dr, 0
    if kind in ("income", "income_aoci"):
        # Higher X and lower A give lower residuals simultaneously.
        a = r["aoci1"]-r["aoci0"]-2*dr if kind == "income_aoci" else 0
        return -r["pretax"]+dr, a
    raise ValueError(kind)


def line_sets(r, rule, width, floor=False):
    """Signed lower-residual envelopes. For a given x in [0,1], the least
    unavoidable absolute error is max(0, min(lower), min(-upper)).
    Each inner minimum ranges over the two possible R0 endpoints.
    """
    ends = {r["rwa0"]-width, r["rwa0"]+width}
    obj = []
    for direction in (1, -1):
        dr = direction*width
        x, a = level(r, rule, dr, floor)
        common = -(r["cet1"]+dr)*(r["rwa1"]+dr)+2000*a
        obj.append(tuple((direction*((r["cet0"]-dr)*r0+common),
                         -direction*2000*x, 20*r0) for r0 in sorted(ends)))
    return obj


def feasible(groups):
    # At tolerance zero all k0 values are positive, so each low bound is
    # feasible first at minimum opening RWA and each high bound at maximum.
    return clip([line[:2] for g in groups for line in (g[0][0], g[1][-1])])


def need(group, coef):
    p, q = coef.numerator, coef.denominator
    return max(Q(0), *(min(Q(a*q+b*p, d*q) for a, b, d in side)
                       for side in group))


def minimax(groups):
    """Piecewise-linear envelope over all rational crossings, retaining R0."""
    lines = {(0, 0, 1)}
    for g in groups:
        for side in g:
            lines.update(side)
    cand = {Q(0), Q(1)}
    for (a, b, c), (x, y, z) in combinations(lines, 2):
        denom, num = b*z-c*y, c*x-a*z
        if denom and ((0 <= num <= denom) or (denom <= num <= 0)):
            cand.add(Q(num, denom))
    best, where = None, None
    for value in sorted(cand):
        bound = Q(0)
        for group in groups:
            bound = max(bound, need(group, value))
            if best is not None and bound >= best:
                break
        if best is None or bound < best:
            best, where = bound, value
    assert (best == 0) == (feasible(groups) is not None)
    return best, where


def rank(r, rule, width):
    lo, hi = r["rwa0"]-width, r["rwa0"]+width
    x = [Q(100*level(r, rule, s)[0], v) for s in (-width, width) for v in (lo, hi)]
    g = line_sets(r, rule, width)
    zlo = min(Q(a, c) for a, _, c in g[0])
    zhi = -min(Q(a, c) for a, _, c in g[1])
    return min(x), max(x), zlo, zhi


def conflicts(arm, rule, width):
    ranges = [rank(r, rule, width) for r in arm]
    pairs = []
    for i, j in combinations(range(len(arm)), 2):
        for p, q in ((i, j), (j, i)):
            _, x1, z0, _ = ranges[p]
            x0, _, _, z1 = ranges[q]
            if x1 < x0 and z0 > z1:
                pairs.append((arm[p]["ix"], arm[q]["ix"], x0-x1, z0-z1))
    return pairs


def restrictions(path, byyear, totals):
    results, impossible, disagreements = [], [], []
    for year in YEARS:
        for source, sub in (("institutions", byyear[year]), ("aggregate", [totals[year]])):
            for rule in RULES:
                for width, floor in ((0, False), (1, False), (1, True)):
                    if floor and rule not in ("all_loss", "household"):
                        continue
                    tag = dict(year=year, panel=source, rule=rule, half_tick=width,
                               floor_losses=int(floor))
                    g = [line_sets(r, rule, width, floor) for r in sub]
                    hits = [feasible([v]) for v in g]
                    both = feasible(g)
                    err, lam = minimax(g)
                    rank_conflicts = ""
                    if not floor and source == "institutions" and rule in ("all_loss", "household"):
                        bad = conflicts(sub, rule, width)
                        rank_conflicts = len(bad)
                        for small, large, dx, dz in bad:
                            disagreements.append(dict(year=year, rule=rule, tick=width,
                                                  lower_loss_ix=small, higher_loss_ix=large,
                                                  loss_distance_pp=dx, reverse_z_distance_pp=dz))
                    results.append(dict(**tag, cases=len(sub), blocked=hits.count(None),
                                        common=int(both is not None),
                                        lo=both[0] if both else "", hi=both[1] if both else "",
                                        minimax_coefficient=lam, minimax_error_pp=err,
                                        worst_cases=sum(need(v, lam) == err for v in g),
                                        rank_reversals=rank_conflicts))
                    if source == "institutions" and not floor:
                        for r, v, hit in zip(sub, g, hits, strict=True):
                            cost = Q(0) if hit is not None else minimax([v])[0]
                            impossible.append(dict(year=year, ix=r["ix"], rule=rule,
                                              half_tick=width, compatible=int(hit is not None),
                                              lo=hit[0] if hit else "", hi=hit[1] if hit else "",
                                              individual_error=cost))
    write(path, "restrictions", results)
    write(path, "individual", impossible)
    write(path, "reversals", disagreements)


def accounting(path, panel, totals, summary):
    detail_rows, reconciled, gaps, rates = [], [], [], []
    summaries = {(int(r["year"]), int(r["row"])): r for r in summary}

    def check(y, i, item, diff, tol):
        reconciled.append(dict(year=y, ix=i, item=item, difference_usd=diff,
                           independent_allowance_usd=tol, beyond=int(abs(diff) > tol)))

    for y in YEARS:
        agg, sub = totals[y], panel[y]
        assert len(sub) == {2024:31, 2025:22, 2026:32}[y]
        assert [r["ix"] for r in sub] == list(range(1, len(sub)+1))
        for r in sub+[agg]:
            i = r["ix"]
            detail_rows.append(detail(r))
            summary_row = summaries[y, i or len(sub)+1]
            for item in ("loan", *LOANS):
                diff = r[item]-scale(summary_row[item], TICK)
                if diff:
                    gaps.append(dict(year=y, ix=i, item=item, gap_usd=Q(diff, 20)))
            for keys, label in [
                ({"loan":1, **{k:-1 for k in LOANS}}, "total_minus_components"),
                ({"ppnr":1, "nii":-1, "noninterest":-1, "expense":1}, "ppnr"),
                ({"pretax":1, "ppnr":-1, "provision":1, "securities":1, "trade":1, "misc":1,
                  **({"other_revenue":-1} if y != 2026 else {})},
                 "pretax" if y != 2026 else "pretax_printed_terms"),
                ({"aoci1":1, "aoci0":-1, "oci":-1}, "change_aoci_minus_oci"),
            ]:
                check(y, i, label, Q(sum(r[k]*a for k, a in keys.items()), 20), Q(len(keys), 20))
        for k in agg:
            if k in ("year", "ix", "name", "cet0", "cet1", "cmin") or k.endswith("_pct"):
                continue
            if agg[k] is None:
                assert all(r[k] is None for r in sub)
                continue
            check(y, -1, "sum_"+k, Q(sum(r[k] for r in sub)-agg[k], 20), Q(len(sub)+1, 20))
        for d in ("0", "1"):
            ratio, rwa = "cet"+d, "rwa"+d
            value = lambda r, a: Q((r[ratio]+a)*(r[rwa]+a), 40000)
            amounts = [sum(value(r, a) for r in sub)-value(agg, -a) for a in (-1,0,1)]
            center = amounts[1]
            # Compare directed error interval with 0; a positive discrepancy
            # uses the lower endpoint and a negative one uses the upper.
            directed = center-amounts[0] if center>=0 else amounts[2]-center
            check(y, -1, "implied_capital_"+d, center, directed)
        for item in LOANS:
            rates.append(dict(year=y, group=item, n=len(sub),
                             printed_loss_zero=sum(not r[item] for r in sub),
                             printed_rate_zero=sum(not r[item+"_pct"] for r in sub),
                             zero_loss_positive_rate=sum(not r[item] and r[item+"_pct"]>0 for r in sub),
                             positive_loss_zero_rate=sum(r[item]>0 and not r[item+"_pct"] for r in sub)))
    write(path, "denominators", detail_rows)
    write(path, "accounting", reconciled)
    write(path, "zeros", rates)
    write(path, "loan_recheck", [dict(sources_compared=len(summary)*8, differences=len(gaps))])
    if gaps:
        write(path, "loan_differences", gaps)


def score(path, panel):
    summary, temporal, membership = [], [], []
    for model in ("zero", *RULES):
        def variables(r):
            x, a = (0, 0) if model == "zero" else level(r, model)
            return Q(100*x, r["rwa0"]), Q(100*a, r["rwa0"]), detail(r)["z_pct"]
        x, a, z = zip(*(variables(r) for r in panel[2024]))
        coeffs = [("fixed", Q(1))] if model != "zero" else [("fixed", Q(0))]
        if model != "zero":
            coeffs.append(("fit24", fit(x, [v+c for v,c in zip(z, a, strict=True)])))
        for label, coefficient in coeffs:
            for y in YEARS:
                errors, weights = [], []
                for r in panel[y]:
                    x, a, z = variables(r)
                    errors.append(coefficient*x-a-z)
                    weights.append(r["rwa0"])
                summary.append(dict(year=y, model=model, fit=label, coefficient=coefficient,
                                    **report(errors, weights, POINT)))
    for y in YEARS[1:]:
        prior = {r["name"]: r for r in panel[y-1]}
        now = {r["name"]: r for r in panel[y]}
        assert len(prior) == len(panel[y-1]) and len(now) == len(panel[y])
        matched = sorted(set(prior)&set(now))
        for k in sorted(set(prior)|set(now)):
            membership.append(dict(year=y, prior_index=prior[k]["ix"] if k in prior else "",
                              now_index=now[k]["ix"] if k in now else "",
                              matched=int(k in matched), name=k))
        gap = lambda r: Q(r["cet0"]-r["cet1"], 20)
        prior_all = average([gap(r) for r in prior.values()])
        prior_matched = average([gap(prior[k]) for k in matched])
        for rule, f in [("same_name", lambda k: gap(prior[k])),
                        ("prior_all",lambda k:prior_all), ("prior_matched",lambda k:prior_matched),
                        ("no_change",lambda k:Q(0))]:
            scores = report([f(k)-gap(now[k]) for k in matched],
                            [now[k]["rwa0"] for k in matched], POINT)
            temporal.append(dict(year=y, forecast=rule, **scores))
    write(path, "bank_scores", summary)
    write(path, "membership", membership)
    write(path, "temporal", temporal)


def run(path, src):
    data = list(map(readbank, src["stress"]))
    panel = {y:[r for r in data if r["year"] == y] for y in YEARS}
    total = {r["year"]:r for r in map(readbank, src["totals"])}
    accounting(path, panel, total, src["loan-summary"])
    score(path, panel)
    restrictions(path, panel, total)
