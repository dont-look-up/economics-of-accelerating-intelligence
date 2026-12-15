"""Additional T4 audit. All inputs parsed from decimal strings as rational numbers."""
import argparse
from dataclasses import replace
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
from certificate import HOME, dot, inputs, knots, rows, save

HALF = Q(1, 2)


def require(condition, message):
    if not condition:
        raise ArithmeticError(message)


def rendered(row):
    return {k: f"{float(v):.9f}" if isinstance(v, Q) else v for k, v in row.items()}


def population():
    old, new = inputs()
    checks = {t["variable"]: Q(t["value"]) for t in rows("checks.csv") if t["year"] == "2025"}
    delta = checks["survey_worker_change"]/1000
    water = Q(".005")
    e = Q(".0005")
    bounds = {old.year: (max(old.N-water, new.N-water-delta-e),
                          min(old.N+water, new.N+water-delta+e)),
              new.year: (max(new.N-water, old.N-water+delta-e),
                          min(new.N+water, old.N+water+delta+e))}
    data = []
    for r, row in zip((old, new), rows("survey.csv")):
        def value(name):
            return Q(row[name])
        gross = value("all_bn")
        require(r.C+value("carried_bn")+value("kind_bn") == gross, "gross flow")
        require(sum(value(x+"_mode_bn") for x in ("bank", "mto", "other")) == r.C, "modes")
        hypothetical = gross/value("reported_average_k")
        senders = r.N*(1-r.z)
        require(senders < hypothetical < r.N, "check alternative denominator")
        lo, hi = bounds[r.year]
        require(lo < hi, "incompatible population levels or change")
        data.append(rendered(dict(year=r.year, workers_low_m=lo, workers_high_m=hi,
                                  gross_per_worker_k=gross/r.N, senders_m=senders,
                                  hypothetical_gross_remitters_m=hypothetical,
                                  implied_extra_over_cash_senders_m=hypothetical-senders)))
    # One stylized stress would require this share of service and sales inside the pair.
    jobs = checks["service_and_sales"]/100
    require(0 < new.d < min(new.pair, jobs) and new.pair+jobs <= 1, "job intersection")
    # Restrict headcount in each year's rounding box by the other release's change.
    # Other coordinates vary separately. This is a display sensitivity only.
    limits = []
    for r in (old, new):
        coords = {"N": bounds[r.year]}
        for key in ("C", "B", "z", "m", "t", "saudi", "uae", "a"):
            value = getattr(r, key)
            step = water if key in ("C", "B") else e
            coords[key] = value-step, value+step
        stats = []
        for choice in product(*coords.values()):
            u = replace(r, **dict(zip(coords, choice)))
            k0, k1, k2, upper = knots(u)
            require(k1 < 250 < k2 and u.l > 0 and u.a > u.pair, "mass or knot order")
            stats.append(dict(K0_k=k0, K1_k=k1, K2_k=k2, upper_bn=upper,
                              minimum_worst_pct=100*k0*u.N*u.d/u.C,
                              cap250_pct=25000*u.N*u.d/u.C, ten_pct_k=u.C/(10*u.N*u.d)))
        for key in stats[0]:
            v = [p[key] for p in stats]
            limits.append(rendered(dict(year=r.year, quantity=key, min_corner=min(v),
                                       max_corner=max(v), corners=len(v))))
        require(min(t["minimum_worst_pct"] for t in stats) > 5, "5% robustness")
    return data, limits


def flow_extreme(cumulative, flows, weights, maximize, strict=False):
    """Linear objective for the April to September sum with rounded monthly AND cumulative cells.

    Offset states use million dollars. Each vertex of the closure is half-integral
    because 2 times this path has integer node bounds and edge differences.
    A separate positive-slack witness justifies approaching closed endpoints.
    """
    if len(cumulative) != 1+len(flows) or len(weights) != len(flows):
        raise ValueError("window length")
    state = [Q(k, 16) for k in range(-7, 8)] if strict else [-HALF, Q(0), HALF]
    values = {cumulative[0]+s: Q(0) for s in state}
    for i, (u, weight) in enumerate(zip(flows, weights)):
        updated = {}
        for s in state:
            end = cumulative[i+1]+s
            candidates = [score+weight*(end-start) for start, score in values.items()
                          if abs(end-start-u) <= (Q(7, 16) if strict else HALF)]
            if candidates:
                updated[end] = (max if maximize else min)(candidates)
        values = updated
    if not values:
        raise ValueError("incompatible rounded cumulative and current flows")
    return (max if maximize else min)(values.values())


def bank():
    table = rows("review_bank.csv")
    monthly = rows("bank_months.csv")
    require([int(r["month"]) for r in table] == list(range(1, 10)), "review month")
    require([r["month"] for r in monthly] == [r["month"] for r in table[3:]], "original month")
    amounts = [Q(r["month_2026p_thousand"])/1000 for r in table]
    require(abs(sum(amounts)-Q("26625.688")) <= Q(".005"), "Table 11 USD '000")
    fields = {}
    for source in rows("bank_margins.csv"):
        year = int(source["year"])
        label = str(year)+("p" if year > 2024 else "")
        path = [Q(t[f"cum_{label}_m"]) for t in table[2:]]
        require(path[0] == Q(source["cumulative_march_m"]) and
                path[-1] == Q(source["cumulative_september_m"]), "cumulative endpoints")
        u = [Q(t[f"usd_m_{label}"]) for t in monthly]
        fx = [Q(t[f"php_per_usd_{year}"]) for t in monthly]
        flow_extreme(path, u, fx, False, strict=True)
        if year == 2026:
            require(all(abs(a-b) < HALF for a, b in zip(u, amounts[3:])), "precision cross-check")
            require(all(abs(sum(amounts[:i])-p) < HALF for i, p in enumerate(path, 3)),
                    "Table 11 cumulative cross-check")
        fields[year] = path, u, fx
    out = []
    for target in rows("results/bank_window.csv"):
        y = int(target["year"])
        p = [1+Q(t[f"inflation_pct_{y}"])/100 for t in monthly]
        series = {}
        for year in (y-1, y):
            path, u, fx = fields[year]
            for sign in (-1, 0, 1):
                w = [(f+sign*Q(".00005"))/(pr-sign*Q(".0005") if year == y else 1)
                     for f, pr in zip(fx, p)]
                series[year, sign] = (flow_extreme(path, u, w, sign > 0) if sign else dot(u, w))
                if year == y == 2026 and not sign:
                    finer = dot(amounts[3:], w)
        low, central, high = [100*(series[y, s]/series[y-1, -s]-1) for s in (-1, 0, 1)]
        require(abs(central-Q(target["matched_pct"])) < Q(1, 10**9), "published bank growth")
        require(0 < Q(target["corner_lo_pct"]) <= low < central < high <=
                Q(target["corner_hi_pct"]), "bank joint bounds")
        out.append(rendered(dict(year=y, low_pct=low, point_pct=central, high_pct=high,
                                 with_finer_numerator_pct=100*(finer/series[y-1, 0]-1) if y == 2026 else "")))
    return out


def routing():
    ledger = rows("bank_margins.csv")[:2]
    x = [(Q(r["total_thousand_usd"])/1000,
          (Q(r["saudi_thousand_usd"])+Q(r["uae_thousand_usd"]))/1000) for r in ledger]
    (t0, g0), (t1, g1) = x
    limit = (g1-g0)/(t1+t0)
    out = []
    for fraction in (Q(0), limit, Q(".005"), Q(1)):
        lo = [max(Q(0), g-fraction*t) for t, g in x]
        hi = [min(t, g+fraction*t) for t, g in x]
        for i, (total, recorded) in enumerate(x):
            for origin in (lo[i], hi[i]):
                # True pair x recorded pair, plus the other three transport cells.
                a = min(origin, recorded)
                b, c = origin-a, recorded-a
                d = total-a-b-c
                require(min(a, b, c, d) >= 0 and b+c <= fraction*total, "routing allocation")
                require(a+b == origin and a+c == recorded and a+b+c+d == total, "routing margins")
        low, high = lo[1]-hi[0], hi[1]-lo[0]
        require((low > 0) == (fraction < limit), "routing sign")
        if fraction == limit:
            require(low == 0, "break-even routing")
        out.append(rendered(dict(max_error_pct=100*fraction, first_low_m=lo[0], first_high_m=hi[0],
                                 next_low_m=lo[1], next_high_m=hi[1], change_low_m=low,
                                 change_high_m=high)))
    return out


def literature():
    mean, low, high = [Q(t["denominator"]) for t in rows("literature.csv") if t["source"] == "L4"]
    weeks = [int(t["person_weeks"]) for t in rows("income.csv")]
    actual = Q(weeks[2], weeks[0])
    implied = (mean-low)/(high-low)
    data = []
    for index, m, share in ((1, low, 1-implied), (2, high, implied)):
        interruption = Q(1, 10)/share
        exposure = share*interruption*m/mean
        require(0 < interruption < 1 and 0 < exposure < 1, "income exposure")
        data.append(rendered(dict(group=("low" if index == 1 else "high"),
                                  both_arms_weight_pct=100*Q(weeks[index], weeks[0]),
                                  implied_control_weight_pct=100*share,
                                  loss_pct=100*exposure,
                                  offset_pct=100*exposure/(1-exposure))))
    require(abs((1-actual)*low+actual*high-mean) > Q(".001"), "do not pool both arms")
    return data


def run(out):
    out.mkdir(parents=True, exist_ok=True)
    pop, caps = population()
    for file, data in (("population", pop), ("rounding", caps), ("bank", bank()),
                       ("income", literature()), ("routing", routing())):
        save(out / (file+".csv"), data)
    print("Review tables ready. Bank rounding signs and cap threshold verified.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HOME / "audit")
    run(parser.parse_args().out)
