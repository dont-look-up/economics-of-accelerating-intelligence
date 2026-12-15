"""WP05 T4. Arithmetic on released aggregates only. Python standard library."""
from csv import DictReader, DictWriter
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
SHOCK = 0.10
CAP = 250.0  # PHP thousand per person over six months
TOL = 1e-9


def read(file):
    with (ROOT / file).open(encoding="utf-8", newline="") as f:
        return list(DictReader(f))


def write(name, rows):
    RESULTS.mkdir(exist_ok=True)
    with (RESULTS / (name + ".csv")).open("w", newline="", encoding="utf-8") as f:
        writer = DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: format(v, ".12g") if isinstance(v, float) else v
                             for k, v in row.items()})


def close(x, y, tolerance=TOL):
    if not abs(x - y) <= tolerance:
        raise ValueError(f"Mismatch {x} vs {y}, tolerance {tolerance}")


def survey():
    return [{k: float(v) if k not in {"year", "source", "status"} else v
             for k, v in row.items()} for row in read("survey.csv")]


def shares(r):
    return tuple(r[k + "_pct"] / 100 for k in
                 ("asia", "saudi", "uae", "no_cash", "mid", "top"))


def cash_floor(r, share):
    """Infimum of cash sent by an arbitrary national subset of this size."""
    n = r["workers_m"]
    *_, mid, top = shares(r)
    if not -TOL <= share <= 1 + TOL:
        raise ValueError("Invalid mass")
    return n * (40 * max(0, share - (1 - mid - top))
                + 60 * max(0, share - (1 - top)))


def within_asia(r, x):
    """Closed bounds. Attainability for released cells checked separately."""
    a = shares(r)[0]
    amount = r["asia_cash_bn"]
    if not 0 <= x <= a:
        raise ValueError("Subset must be contained in Asia")
    if x == 0 or x == a:
        value = amount if x else 0.0
        return value, value
    return cash_floor(r, x), amount - cash_floor(r, a - x)


def nationwide(r, x):
    if x in (0, 1):
        amount = x * r["cash_bn"]
        return amount, amount
    return cash_floor(r, x), r["cash_bn"] - cash_floor(r, 1 - x)


def loss(amount, recovery):
    if not (0 <= recovery <= 1 and amount >= 0):
        raise ValueError("Amounts are nonnegative and replacement is a share")
    return amount * (1 - recovery)


def exposure(r):
    a, s, u, *_ = shares(r)
    rows = []
    for k, h in (("Saudi", s), ("UAE", u), ("pair", s + u), ("all", 1)):
        f = nationwide if k == "all" else within_asia
        base_lo, base_hi = f(r, h)
        d = h * SHOCK
        shock_lo, shock_hi = f(r, d)
        n, c = r["workers_m"], r["cash_bn"]
        upper_cap = min(n * d * CAP, shock_hi)
        for replacement in (0.0, 0.5):
            scale = loss(1, replacement)
            rows.append(dict(year=r["year"], host=k, recovery=replacement,
                             workers_k=1000 * n * h, affected_k=1000 * n * d,
                             base_lo_bn=base_lo, base_hi_bn=base_hi,
                             equal_lo_bn=base_lo * SHOCK * scale,
                             equal_hi_bn=base_hi * SHOCK * scale,
                             sorted_lo_bn=shock_lo * scale, sorted_hi_bn=shock_hi * scale,
                             sorted_hi_pct=100 * shock_hi / c * scale,
                             capped_hi_bn=upper_cap * scale, capped_hi_pct=100 * upper_cap / c * scale,
                             national_mean_bn=d * c * scale,
                             asia_mean_bn=d / a * r["asia_cash_bn"] * scale if h < 1 else ""))
    return rows


def rounded_bounds(r):
    # Monotone on each side of the kinks. Each reported input can move separately.
    steps = {"workers_m": .005, "asia_pct": .05, "saudi_pct": .05, "uae_pct": .05,
             "mid_pct": .05, "top_pct": .05, "asia_cash_bn": .005}
    corners = []
    for signs in product((-1, 1), repeat=len(steps)):
        v = dict(r)
        for k, sign in zip(steps, signs):
            v[k] += sign * steps[k]
        a, s, u, z, m, t = shares(v)
        if not (a > s + u and t > 1 - a and 1 - z - m - t > 0):
            raise ValueError("Mass inconsistent at rounding corner")
        corners.append(exposure(v)[4])
    fields = ("base_lo_bn", "base_hi_bn", "sorted_lo_bn", "sorted_hi_bn", "capped_hi_bn")
    return [dict(year=r["year"], field=k, low=min(row[k] for row in corners),
                 high=max(row[k] for row in corners), corners=len(corners)) for k in fields]


def pairs(rs):
    rows = []
    for label in ("all", "senders", "Asia", "outside"):
        def cell(r):
            a, _, _, z, *_ = shares(r)
            n, c, region = r["workers_m"], r["cash_bn"], r["asia_cash_bn"]
            return dict(all=(n, c), senders=(n * (1 - z), c),
                        Asia=(n * a, region), outside=(n * (1 - a), c - region))[label]
        (n0, c0), (n1, c1) = map(cell, rs)
        u0, u1 = c0 / n0, c1 / n1
        count, mean = (n1 - n0) * (u1 + u0) / 2, (u1 - u0) * (n0 + n1) / 2
        close(count + mean, c1 - c0)
        rows.append(dict(cell=label, n0_m=n0, n1_m=n1, cash0_bn=c0, cash1_bn=c1,
                         mean0_k=u0, mean1_k=u1, count_effect_bn=count, mean_effect_bn=mean,
                         delta_bn=c1 - c0, cash_pct=100 * (c1 / c0 - 1),
                         n_pct=100 * (n1 / n0 - 1), mean_pct=100 * (u1 / u0 - 1)))
    return rows


def components(rs):
    out = []
    for r in rs:
        for parts, total in [(("cash_bn", "carried_bn", "kind_bn"), "all_bn"),
                             (("bank_mode_bn", "mto_mode_bn", "other_mode_bn"), "cash_bn")]:
            close(sum(r[k] for k in parts), r[total])
    for k in ("all_bn", "cash_bn", "carried_bn", "kind_bn",
              "bank_mode_bn", "mto_mode_bn", "other_mode_bn"):
        x, y = [r[k] for r in rs]
        base = "cash_bn" if "mode" in k else "all_bn"
        out.append(dict(cell=k, old=x, new=y, delta=y - x, growth_pct=100 * (y / x - 1),
                        share_of_parent_change_pct=100 * (y - x) / (rs[1][base] - rs[0][base])))
    return out


def ledger():
    pairs = read("bank_margins.csv")[:2]
    def series(name):
        return [float(r[name + "_thousand_usd"]) / 1000 for r in pairs]
    total, us, sa, ae = map(series, ("total", "usa", "saudi", "uae"))
    gulf = [x + y for x, y in zip(sa, ae)]
    rest = [x - y for x, y in zip(total, us)]
    residual = [x - y for x, y in zip(rest, gulf)]
    rows = []
    for label, (x, y) in zip(("total", "usa", "saudi", "uae", "pair", "ex_usa", "other"),
                             (total, us, sa, ae, gulf, rest, residual)):
        rows.append(dict(source=label, old_usd_m=x, new_usd_m=y, delta_usd_m=y - x,
                         growth_pct=100 * (y / x - 1), new_share_pct=100 * y / total[1],
                         change_share_pct=100 * (y - x) / (total[1] - total[0])))
    return rows


def monthly():
    obs = read("bank_months.csv")
    if [r["month"] for r in obs] != [f"{m:02d}" for m in range(4, 10)]:
        raise ValueError("Month coverage")
    margins = read("bank_margins.csv")
    months, sums = [], []
    for year in (2025, 2026):
        def extract(r):
            def amounts(t):
                q = float(r[f"usd_m_{t}" + ("p" if t > 2024 else "")])
                return q, float(r[f"php_per_usd_{t}"])
            return (*amounts(year - 1), *amounts(year), 1 + float(r[f"inflation_pct_{year}"]) / 100)
        records = list(map(extract, obs))
        def index(sign):
            den = sum((x - sign * .5) * (f - sign * .00005) for x, f, *_ in records)
            num = sum((y + sign * .5) * (g + sign * .00005) / (p - sign * .0005)
                      for _, _, y, g, p in records)
            return num / den
        real = index(0)
        equal = sum(y * g / (p * x * f) for x, f, y, g, p in records) / len(records)
        old = sum(x * f for x, f, *_ in records)
        new = sum(y * g for _, _, y, g, _ in records)
        usd0, usd1 = (sum(r[i] for r in records) for i in (0, 2))
        diff = []
        for t, amount in zip((year - 1, year), (usd0, usd1)):
            row = margins[t - 2024]
            discrepancy = amount - (int(row["cumulative_september_m"]) - int(row["cumulative_march_m"]))
            close(discrepancy, 0, (len(obs) + 2) / 2)
            diff.append(discrepancy)
        for m, (x, f, y, g, p) in enumerate(records, 4):
            months.append(dict(year=year, month=m, usd_growth_pct=100 * (y / x - 1),
                               php_growth_pct=100 * (y * g / (x * f) - 1),
                               real_growth_pct=100 * (y * g / (x * f * p) - 1),
                               weight=x * f / old))
        sums.append(dict(year=year, usd0_m=usd0, usd1_m=usd1, usd0_check_m=diff[0], usd1_check_m=diff[1],
                         php0_bn=old / 1000, php1_bn=new / 1000, usd_pct=100 * (usd1 / usd0 - 1),
                         php_pct=100 * (new / old - 1), matched_pct=100 * (real - 1),
                         equal_pct=100 * (equal - 1), break_even_net_loss_pct=100 * (1 - 1 / real),
                         one_pct_loss_pct=100 * (.99 * real - 1), corner_lo_pct=100 * (index(-1) - 1),
                         corner_hi_pct=100 * (index(1) - 1)))
    return months, sums


def literature():
    allrows = read("literature.csv")
    out = []
    for r in allrows:
        obs, se = float(r["estimate"]), float(r["se"])
        ratio = ""
        if r["numerator"]:
            ratio = float(r["numerator"]) / float(r["denominator"])
            close(ratio, obs, .000051)
        out.append(dict(comparison=r["comparison"], unit=r["unit"], recalculated_ratio=ratio,
                        lower95=obs - 1.96 * se, upper95=obs + 1.96 * se))
    inc = read("income.csv")
    for k in ("respondents", "person_weeks"):
        close(int(inc[0][k]), int(inc[1][k]) + int(inc[2][k]))
    mean, low, high = [float(r["denominator"]) for r in allrows if r["source"] == "L4"]
    w = (mean - low) / (high - low)
    if not SHOCK <= w <= 1 - SHOCK:
        raise ValueError("Same number affected infeasible in one income group")
    selection = []
    for label, weight, mu in (("low", 1 - w, low), ("uniform", 1., mean), ("high", w, high)):
        selection.append(dict(target=label, control_weight=weight, shock_inside_group_pct=100 * SHOCK / weight,
                              lost_pct=100 * SHOCK * mu / mean, half_recovery_pct=50 * SHOCK * mu / mean,
                              breakeven_survivor_gain_pct=100 * SHOCK * mu / (mean - SHOCK * mu)))
    return out, selection


def run():
    rs = survey()
    months, window = monthly()
    papers, income = literature()
    chart = [dict(month=x["month"], usd25=x["usd_growth_pct"], real25=x["real_growth_pct"],
                  real26=y["real_growth_pct"]) for x, y in zip(months[:6], months[6:])]
    outputs = {"components": components(rs), "decomposition": pairs(rs),
               "exposure": [row for r in rs for row in exposure(r)],
               "rounding": [row for r in rs for row in rounded_bounds(r)],
               "bank_year": ledger(), "bank_month": months, "bank_window": window,
               "literature_check": papers, "income_sorting": income, "chart": chart}
    for name, rows in outputs.items():
        write(name, rows)
    print("Generated", len(outputs), "CSV files with", sum(map(len, outputs.values())), "rows.")


if __name__ == "__main__":
    run()
