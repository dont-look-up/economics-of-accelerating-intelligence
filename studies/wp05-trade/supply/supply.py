"""WP05 T5. Exact arithmetic on selected public operating and ownership accounts.

Run with Python 3.11+ and no third-party modules. All fractions are exact until
the last decimal conversion. Geographic stress and substitution are conditional.
"""
import argparse
import csv
from decimal import Decimal, localcontext
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
YEARS = (2023, 2024, 2025)
PAIRS = ((2024, 2025), (2023, 2024), (2023, 2025))
H = F(1, 20)        # EUR million half display unit
Z = F(1, 2000)      # EUR million half unit of EUR thousands
J = F(1, 2)         # NT$ million half unit
RATE = F(249, 1000)
UT = F(1, 2000)     # ownership rounding sensitivity in fraction
BANDS = {
    "outer": ((F(".10"), F(".20")), (F(".10"), F(".20"))),
    "narrow": ((F(".13"), F(".17")), (F(".17"), F(".20"))),
    "example": ((F(".15"), F(".15")), (F(".18"), F(".18"))),
}


def load(name, index="year"):
    path = HERE / "data" / (name + ".csv")
    with path.open(encoding="utf8", newline="") as fp:
        result = {}
        for row in csv.DictReader(fp):
            key = row.pop(index)
            if index == "year":
                key = int(key)
            if key in result:
                raise ValueError(f"duplicate row {key}")
            result[key] = {k: F(v) for k, v in row.items()
                           if k not in ("source", "tsmc_accelerator_label")}
    if index == "year" and tuple(result) != YEARS:
        raise ValueError(f"unexpected year coverage {path}")
    return result


def show(v, digits=8):
    if not isinstance(v, F):
        return v
    with localcontext() as ctx:
        ctx.prec = 55
        s = f"{Decimal(v.numerator) / Decimal(v.denominator):.{digits}f}"
        return s if F(s) else s.lstrip("-")


def render(rows):
    if not rows:
        raise ValueError("empty output")
    from io import StringIO
    fp = StringIO(newline="")
    w = csv.DictWriter(fp, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    for row in rows:
        if row.keys() != rows[0].keys():
            raise ValueError("field set changed")
        w.writerow({k: show(v) for k, v in row.items()})
    return fp.getvalue()


def clean(row, suffix):
    return {k.removesuffix(suffix): v for k, v in row.items()}


def diagnostic(y, test, left, right, tol):
    return dict(year=y, test=test, left_eurm=left, right_eurm=right,
                difference_eurm=left-right, max_rounding_eurm=tol,
                exact=int(left == right), compatible=int(abs(left-right) <= tol))


def ratio_range(n, d, nerr=H, derr=H):
    if d <= derr or n < nerr:
        raise ValueError("positive numerator and denominator needed")
    return ((n-nerr)/(d+derr), (n+nerr)/(d-derr))


def quotient_range(a, b):
    if b[0] <= 0 <= b[1]:
        return ("", "")
    values = [x/y for x, y in product(a, b)]
    return min(values), max(values)


def sign(r):
    return "+" if r[0] > 0 else "-" if r[1] < 0 else "undetermined"


def ownership(associate, counterparty):
    a = {y: clean(row, "_eurm") for y, row in associate.items()}
    z = {y: {k: v/1000 for k, v in clean(row, "_eurk").items()}
         for y, row in counterparty.items()}
    checks, levels, changes = [], [], []
    items = ("proportionate_income", "recognized_income", "dividend_received")
    adjustments = ("policy_alignment", "basis_adjustment", "intercompany_elimination")
    for y in YEARS:
        t, u = a[y], z[y]
        theta = t["ownership_pct"]/100
        n, q, e, d, p = (t[k] for k in ("lagged_net_income", *items, "purchases"))
        if theta != RATE or p <= 0:
            raise ValueError("unexpected stake or purchase denominator")
        due = u["payable_to_asml"]
        expected = q + sum(t[k] for k in adjustments)
        check = lambda test, left, right, tol: checks.append(
            diagnostic(y, test, left, right, tol))
        check("net_share_contract", q, theta*n, H+theta*H)
        check("net_share_rate_rounded", q, theta*n, H+theta*H+UT*(n+H))
        check("recognition_bridge", e, expected, 5*H)
        check("declared_due_vs_group_receipt", due, d, H+Z)
        check("same_year_payment_vs_group_receipt", u["paid_to_asml"], d, H+Z)
        check("due_vs_holding_profit_times_stake", due, theta*u["holding_profit"], Z*(1+theta))
        check("summary_vs_gmbh_sales", t["lagged_sales"], u["gmbh_revenue"], H+Z)
        check("summary_vs_holding_profit", n, u["holding_profit"], H+Z)
        if y > YEARS[0]:
            check("opening_payable_vs_paid", z[y-1]["payable_to_asml"], u["paid_to_asml"], 2*Z)
            change = t["investment"] - a[y-1]["investment"]
            check("carrying_change_vs_flows", change, e+t["oci_share"]-d, 5*H)
        claims = t["advance"] + t["loans"] + t["investment"] + t["receivable"]
        levels.append(dict(year=y, lagged_net_margin_pct=100*n/t["lagged_sales"],
                           pro_rata_per100=100*q/p, recognized_per100=100*e/p,
                           receipt_per100=100*d/p, cash_less_recognized_eurm=d-e,
                           purchase_times_stake_eurm=p*theta,
                           assets_listed_eurm=claims, loans_plus_advances_eurm=t["advance"]+t["loans"],
                           loan_advance_pct=100*(t["advance"]+t["loans"])/claims,
                           liabilities_listed_eurm=t["payable"]+t["accrual"]))
    for y0, y1 in PAIRS:
        a0, a1 = a[y0], a[y1]
        delta = {k: a1[k]-a0[k] for k in a0}
        base = delta["proportionate_income"]
        for k in (*items, *adjustments, "purchases"):
            amounts = delta[k]-2*H, delta[k]+2*H
            row = dict(start=y0, end=y1, item=k, delta_eurm=delta[k],
                       lo_eurm=amounts[0], hi_eurm=amounts[1],
                       amount_direction=sign(amounts), delta_per100="", lo_per100="",
                       hi_per100="", per100_direction="", share_change_ratio="",
                       lo_ratio="", hi_ratio="")
            if k in items:
                before = ratio_range(a0[k], a0["purchases"])
                after = ratio_range(a1[k], a1["purchases"])
                interval = 100*(after[0]-before[1]), 100*(after[1]-before[0])
                row.update(delta_per100=100*(a1[k]/a1["purchases"]-a0[k]/a0["purchases"]),
                           lo_per100=interval[0], hi_per100=interval[1],
                           per100_direction=sign(interval))
            if k == "recognized_income" and abs(base) > 2*H:
                lo, hi = quotient_range(amounts, (base-2*H, base+2*H))
                row.update(share_change_ratio=delta[k]/base, lo_ratio=lo, hi_ratio=hi)
            changes.append(row)
    return {"ledger": checks, "ownership": levels, "changes": changes}


def geography(regions, groups):
    labels = [r for r in regions if r != "Total"]
    pair = ("Taiwan", "South Korea")
    def value(r, y, col="sales"):
        return regions[r][f"{col}_{y}_eurm"]
    for y in YEARS:
        if groups[y]["asml_sales_eurm"] != value("Total", y):
            raise ValueError("global sales bases differ")
        for col in ("sales", "assets"):
            if sum(value(r, y, col) for r in labels) != value("Total", y, col):
                raise ValueError(f"published {col} rows do not sum {y}")
    output = []
    for start, end in PAIRS:
        total0, total1 = (value("Total", y) for y in (start, end))
        growth = total1-total0
        for block in [(label,) for label in labels] + [pair]:
            s, t = (sum(value(r, y) for r in block) for y in (start, end))
            asset = sum(value(r, end, "assets") for r in block)
            rest = growth-(t-s)
            err = 2*H*(1+len(block))
            # Stress applies to end-year sales. The earlier total is fixed.
            cutoff = growth/t
            cut_lo, cut_hi = quotient_range((growth-2*H, growth+2*H),
                                            (t-len(block)*H, t+len(block)*H))
            output.append(dict(start=start, end=end, region=" + ".join(block),
                               start_sales_eurm=s, end_sales_eurm=t, global_change_eurm=growth,
                               block_change_eurm=t-s, change_outside_eurm=rest,
                               outside_direction=sign((rest-err, rest+err)),
                               end_sales_pct=100*t/total1,
                               end_asset_pct=100*asset/value("Total", end, "assets"),
                               fraction_erasing_growth=cutoff, cutoff_lo=cut_lo, cutoff_hi=cut_hi,
                               feasible=int(0 <= cutoff <= 1)))
    return {"geography": output}


def operating(groups):
    rows = []
    for y, g in groups.items():
        for entity, numerator, denominator, unit in (
                ("ASML", "asml_operating_income_eurm", "asml_sales_eurm", "EUR million"),
                ("ZEISS", "zeiss_ebit_eurk", "zeiss_revenue_eurk", "EUR thousand"),
                ("TSMC", "tsmc_operating_income_twdm", "tsmc_net_revenue_twdm", "NT$ million")):
            n, d = g[numerator], g[denominator]
            lo, hi = ratio_range(n, d, H if entity == "ASML" else J,
                                 H if entity == "ASML" else J)
            rows.append(dict(year=y, group=entity, unit=unit, reported_operating_income=n,
                             sales=d, margin_pct=100*n/d, lo_pct=100*lo, hi_pct=100*hi))
    return {"operating": rows}


def bounds(sales, income, share):
    """Net costs nonnegative. Either both activities profitable or loss allowed."""
    r = sales*share
    lo_loss = income - (sales-r)
    hi_loss = r
    return lo_loss, hi_loss, max(F(0), lo_loss), min(income, hi_loss)


def profit_extreme(s0, s1, d, upper=True):
    """Witness for maximizing or minimizing S1*m1 - S0*m0 under |m1-m0|<=d."""
    if not 0 <= d <= 1 or min(s0, s1) < 0:
        raise ValueError("nonnegative sales and valid margin movement required")
    if not upper:
        v, b, a = profit_extreme(s1, s0, d)
        return -v, a, b
    m0, m1 = (1-d, F(1)) if s1 >= s0 else (F(0), d)
    return s1*m1 - s0*m0, m0, m1


def first_d(s0, s1, target):
    """Minimum absolute change in margin needed to attain at least target."""
    if target > s1:
        return None
    if target <= max(0, s1-s0):
        return F(0)
    return (target - max(0, s1-s0)) / min(s0, s1)


def downstream(groups):
    level, frontier, thresholds = [], [], []
    g0, g1 = groups[2024], groups[2025]
    t0, t1 = (g["tsmc_net_revenue_twdm"] for g in (g0, g1))
    y0, y1 = (g["tsmc_operating_income_twdm"] for g in (g0, g1))
    growth = y1-y0
    if min(t0, t1, y0, growth) <= 0 or y0 >= t0 or y1 >= t1:
        raise ValueError("check scope of positive-profit trend formula")
    for y, t, n in [(2024, t0, y0), (2025, t1, y1)]:
        hpc = groups[y]["tsmc_hpc_twdm"]
        cases = {name: band[y-2024] for name, band in BANDS.items()}
        cases["HPC"] = (hpc/t, hpc/t)
        for name, (lo, hi) in cases.items():
            losslo, _, positive_lo, _ = bounds(t, n, lo)
            _, losshi, _, positive_hi = bounds(t, n, hi)
            # Positive other income may accrue to this category even if sales are low.
            other = groups[y]["tsmc_other_operating_net_twdm"]
            alt = losshi + max(F(0), other)
            upper_rounded = (hpc+J if name == "HPC" else hi*(t+J))/(n-J)
            lower_rounded = ((n-J)+(hpc-J)-(t+J) if name == "HPC"
                             else (n-J)-(1-lo)*(t+J))
            level.append(dict(year=y, scope=name, sales_frac_lo=lo, sales_frac_hi=hi,
                              income_floor_twdm=losslo, income_cap_twdm=losshi,
                              floor_nonnegative_twdm=positive_lo, cap_nonnegative_twdm=positive_hi,
                              share_cap_pct=100*losshi/n, share_cap_outer_pct=100*upper_rounded,
                              income_floor_outer_twdm=lower_rounded, cap_with_other_net_twdm=alt,
                              sales_share_for_half=n/(2*t), sales_share_for_half_outer=(n-J)/(2*(t+J)),
                              extra_income_for_half_twdm=max(0, n/2-losshi)))
    for name, ((a, b), (c, e)) in BANDS.items():
        # Other-activity income and net cost constraints do not clip either
        # accelerator margin endpoint in the observed bands. Check this,
        # also for independent display uncertainty.
        if b*(t0+J) > min(y0-J, t0-J-y0-J) or e*(t1+J) > min(y1-J, t1-J-y1-J):
            raise ValueError("residual activity clips an accelerator endpoint")
        for d in (F(0), F(".10"), F(".25"), F(1)):
            lo, l0, l1 = profit_extreme(b*t0, c*t1, d, False)
            hi, h0, h1 = profit_extreme(a*t0, e*t1, d)
            frontier.append(dict(scope=name, max_margin_drift=d, group_change_twdm=growth,
                                 lower_twdm=lo, upper_twdm=hi,
                                 lower_growth_share_pct=100*lo/growth, upper_growth_share_pct=100*hi/growth,
                                 low_start_margin=l0, low_end_margin=l1,
                                 high_start_margin=h0, high_end_margin=h1,
                                 low_start_sales_frac=b, low_end_sales_frac=c,
                                 high_start_sales_frac=a, high_end_sales_frac=e))
        for target_frac in (F(1, 2), F(1)):
            target = target_frac * growth
            hit = first_d(a*t0, e*t1, target)
            hmin = first_d(a*(t0-J), e*(t1+J), target_frac*(growth-2*J))
            hmax = first_d(a*(t0+J), e*(t1-J), target_frac*(growth+2*J))
            fulfilled = None if hit is None else profit_extreme(a*t0, e*t1, hit)[0]
            thresholds.append(dict(scope=name, share_of_change=target_frac, target_twdm=target,
                                   min_margin_drift=hit, min_drift_outer_lo=hmin, min_drift_outer_hi=hmax,
                                   possible=int(hit is not None), best_at_min_twdm=fulfilled,
                                   unrestricted_losses_lo_twdm=c*t1-(t1-y1)-b*t0,
                                   unrestricted_losses_hi_twdm=e*t1-(a*t0-(t0-y0))))
    return {"categories": level, "frontier": frontier, "thresholds": thresholds}


def block(x, premium, theta, margin, reroute, rho, alpha, q, fixed,
          lost=F(15), price=F(100), alt_pass=F(0)):
    """One initial order, with separate price and quantity experiments.

    q is the fraction a substitute can deliver. Positive substitution triggers
    the setup cost once. Positive values in returned loss fields cost the buyer.
    """
    if any(v < 0 or v > 1 for v in (theta, reroute, rho, alpha, q, alt_pass)):
        raise ValueError("fraction outside [0,1]")
    if min(x, fixed, lost, margin) < 0 or margin > price or price <= 0 or premium < -price:
        raise ValueError("invalid base or cost")
    stranded = margin*(1-reroute)
    price_loss = x*(1-rho-theta*alpha)
    setup = fixed if q else F(0)
    switch_loss = (1-q)*price_loss + q*((1-alt_pass)*premium+theta*stranded) + setup
    failure_loss = lost + theta*stranded
    restore_loss = (1-q)*lost + q*(1-alt_pass)*premium + theta*stranded + setup
    cutoff = None if not q or alt_pass == 1 else (
        price_loss - theta*stranded - fixed/q)/(1-alt_pass)
    return dict(incumbent_price_loss=price_loss, part_switch_loss=switch_loss,
                switch_premium_cutoff=cutoff, switch_advantage=price_loss-switch_loss,
                choose_switch=int(switch_loss < price_loss), outage_loss=failure_loss,
                part_restore_loss=restore_loss, restore_advantage=failure_loss-restore_loss,
                choose_restore=int(restore_loss < failure_loss))


def substitution():
    rows = []
    for theta, m, r, rho, alpha, q, k in product(
            (F(0), RATE), (F(0), F(10)), (F(0), F(1)), (F(0), F(".5")),
            (F(0), F(1)), (F(0), F(".25"), F(1)), (F(0), F(1))):
        args = dict(x=F(10), premium=F(6), theta=theta, margin=m, reroute=r,
                    rho=rho, alpha=alpha, q=q, fixed=k, lost=F(15))
        rows.append(dict(**args, **block(**args)))
    return {"substitution": rows}


def calculate():
    groups = load("groups")
    return {**ownership(load("associate"), load("counterparty")),
            **geography(load("regions", "region"), groups), **operating(groups),
            **downstream(groups), **substitution()}


def csv_outputs(rows):
    return {"results/"+name+".csv": render(table) for name, table in rows.items()}


def publish(files, write=False):
    failed = []
    for name, text in files.items():
        target = HERE/name
        if write:
            target.parent.mkdir(exist_ok=True, parents=True)
            target.write_bytes(text.encode("utf8"))
        elif not target.is_file() or target.read_bytes() != text.encode("utf8"):
            failed.append(name)
    if failed:
        raise SystemExit(f"mismatch or missing {failed}")


if __name__ == "__main__":
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("--write", action="store_true", help="rebuild deterministic output tables")
    opts = arg.parse_args()
    tables = calculate()
    publish(csv_outputs(tables), opts.write)
    print(f"{len(tables)} tables, {sum(map(len,tables.values()))} rows, "
          f"{sum(1-r['compatible'] for r in tables['ledger'])} nonmatching comparison(s)")

