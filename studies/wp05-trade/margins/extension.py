"""T2.2. Contract feasibility, decision checks, destination precision and RBI scope.
No network. Decimal fields read from published inputs. Python 3.11+.
"""
import argparse
import csv
from decimal import Decimal as D, localcontext, getcontext
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ZERO, ONE, HUNDRED = map(D, (0, 1, 100))
P = D(".9")
FEE = D(".05")
ETA = D("1.5")
LAMBDA = D(".20")
COST = D(".70")
DROP = D(".20")


def rows(path):
    with (ROOT / path).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def check(x, y, tol=D("1e-30")):
    if abs(x-y) > max(tol, D(10) ** (5-getcontext().prec)):
        raise ArithmeticError((x, y))


def sensitivity(raw):
    center = D(raw)
    gap = D(".5") * D(10) ** center.as_tuple().exponent
    return center - gap, center + gap


def box(x):
    return product(sensitivity(x["D"]), sensitivity(x["F"]))


def cell(x):
    return dict(country=x["country"], sector=x["sector"])


def account(d, f, retired, *, p=P, bill=FEE, foreign_share=ONE, e=ETA, k=ONE,
            c=COST, saved=ZERO, manual=ONE, setup=ZERO):
    """One installed technology, with domestic setup paid in the period.

    d and f are levels in national units. retired is old FVA removed per
    initial unit revenue, conditional on a contract that can actually be retired.
    Other monetary inputs are fractions of initial unit revenue. saved is the
    fractional cut in variable domestic outlay excluding the new contract.
    """
    if min(d, p) <= 0 or max(p, foreign_share, saved) > 1:
        raise ValueError("Invalid price, domestic share or savings")
    if min(f, retired, bill, foreign_share, e, k, c, saved, manual, setup) < 0:
        raise ValueError("Negative input")
    x = d + f
    g = f / x
    z = bill * foreign_share
    if retired > min(g, z) or p <= g + z - retired or c > 1 - g:
        raise ValueError("Infeasible replacement, domestic value or baseline costs")
    q = k * (p ** (-e))
    pi = ONE - g - c
    legacy = q * (g - retired)
    ai = q * z
    domestic = p * q - legacy - ai
    profit = q * (p - (g - retired) - bill - c * (ONE - saved)) - setup
    labor = q * c * (ONE - saved)
    new_local = q * (bill - z)
    check(profit + labor + new_local + setup, domestic)
    delta = domestic - (ONE - g)
    profit_delta = profit - manual * pi
    check(profit_delta - delta, c - labor - new_local - setup + (ONE - manual)*pi)
    adopt = profit_delta > 0
    return dict(q=q, g=g, z=z, d_delta=x*delta, profit_change=x*profit_delta,
                take=int(adopt), d_if_voluntary=x*delta if adopt else (manual-ONE)*d,
                setup_ceiling=profit_delta+setup,
                saving_required=saved-profit_delta/(q*c) if q*c else "")


def roots(d, f, *, p=P, bill=FEE, foreign_share=ONE, e=ETA, k=ONE):
    """Unclipped equality roots. Both relevant denominators must be positive."""
    x = d + f
    g = f / x
    z = foreign_share * bill
    if min(g, z, k) <= 0:
        raise ValueError("Positive foreign stocks, incoming flow and quantity required")
    q = k * p ** (-e)
    r = ONE - 1 / q
    a = ONE - p + z - r
    amount = a + g*r
    return dict(g=g, q=q, z=z, A=a, removal=amount, u=amount/z,
                old=amount/g, feasible_equality=int(0 <= amount <= min(z, g)),
                gain_possible=int(min(g, z) > amount))


def capacities():
    for x in rows("current.csv"):
        d, f = D(x["D"]), D(x["F"])
        for share, e in product((ONE, D(".5")), (ONE, ETA, D(2))):
            settings = dict(foreign_share=share, e=e)
            t = roots(d, f, **settings)
            corner = [roots(a, b, **settings) for a, b in box(x)]
            def upper(a, b):
                removal = min(LAMBDA*b/(a+b), t["z"])
                return account(a, b, removal, **settings)["d_delta"]
            bound = [upper(a, b) for a, b in box(x)]
            delta = account(d, f, ZERO, **settings)["d_delta"]

            # Post-analysis sensitivity. At this fee and one-fifth constraint
            # t=lambda*g throughout every box. Thus (d+upper)/d is affine
            # in f/d and the extrema of its reciprocal occur at corners.
            for a, b in box(x):
                assert LAMBDA*b < t["z"]*(a+b)
            ks = [a/(a+upper(a,b)) for a,b in box(x)]
            critical = d/(d+upper(d,f))
            yield dict(**cell(x), foreign_share=share, elasticity=e, **t,
                       old_min=min(y["old"] for y in corner), old_max=max(y["old"] for y in corner),
                       new_min=min(y["u"] for y in corner), new_max=max(y["u"] for y in corner),
                       lambda_cap=LAMBDA, minimum=delta, maximum=upper(d, f),
                       max_display_low=min(bound), max_display_high=max(bound),
                       k_critical=critical, k_min=min(ks), k_max=max(ks),
                       elasticity_critical=e-critical.ln()/P.ln())


def decisions():
    for x in rows("current.csv"):
        d, f = D(x["D"]), D(x["F"])
        g = f/(d+f)
        for share, saved, m, setup in product((ONE, D(".5")), (D(".10"), D(".20")),
                                             (ONE, D(".80")), (ZERO, D(".02"))):
            z = FEE*share
            for case, t in (("add", ZERO), ("capacity", min(LAMBDA*g, z)), ("full", z)):
                result = account(d, f, t, foreign_share=share, saved=saved, manual=m, setup=setup)
                yield dict(**cell(x), foreign_share=share, saving=saved, manual=m, setup=setup,
                           case=case, retired=t, **result)


def joint_result(cells, us):
    """Uniform and destination-specific foreign intensities at full offset.

    Feasibility and endpoint witnesses are checked for the selected cells.
    The helper is intentionally restricted to these two feasible constructions.
    """
    q = P ** (-ETA)
    rates, gross, retained = [], [], []
    for d, f in cells:
        x = d+f
        assert FEE*x <= f < P*x
        rates.append(P-f/x)
        gross.append(x)
        retained.append(P*x-f)
    assert all(a > b for a, b in zip(rates, rates[1:]))
    total, B = sum(gross), sum(retained)
    if total + us > 100:
        raise ValueError("Unselected exports cannot absorb all US sales")
    maximum = q*B - sum(d for d, f in cells)
    used, fill = ZERO, []
    for x in gross:
        fill.append(min(x, us-used))
        used += fill[-1]
    exposed = sum(u*r for u, r in zip(fill, rates))
    if total <= us:
        flexible_sales = gross.copy()
        flexible_content = [f for d, f in cells]
        flex = B
    else:
        if B <= (P-FEE)*us:
            raise ValueError("Interior witness not applicable")
        flexible_sales = [us*b/B for b in retained]
        flexible_content = [a*FEE for a in flexible_sales]
        flex = (P-FEE)*us
    check(sum(flexible_sales), min(total, us))
    check(sum(P*a-v for a, v in zip(flexible_sales, flexible_content)), flex)
    for (d, f), a, v in zip(cells, flexible_sales, flexible_content):
        for sold, content in [(a, v), (d+f-a, f-v)]:
            assert sold >= 0 and content + D("1e-30") >= FEE*sold
            assert (sold == 0 and content == 0) or P*sold > content
    return dict(min_uniform=maximum-DROP*q*exposed, min_flex=maximum-DROP*q*flex,
                max_change=maximum, fill_one=fill[0], fill_two=fill[1] if len(fill)>1 else "",
                flex_one=flexible_sales[0], flex_two=flexible_sales[1] if len(cells)>1 else "",
                flex_F_one=flexible_content[0], flex_F_two=flexible_content[1] if len(cells)>1 else "")


def display_check():
    """Enclose the partial derivatives of Israel's uniform minimum in BOTH regions."""
    a, b = [x for x in rows("current.csv") if x["country"]=="ISR"]
    raw, = [x["us_exgr_2024_pct"] for x in rows("margins.csv") if x["country"]=="ISR"]
    slo, shi = sensitivity(raw)
    q = P ** (-ETA)
    alpha, beta = q*P-1, q*(1-P)
    gamma = q*DROP
    amin, amax = min(d+f for d, f in box(a)), max(d+f for d, f in box(a))
    bmin = min(d+f for d, f in box(b))
    h1 = max(f/(d+f) for d, f in box(a))
    l2 = min(f/(d+f) for d, f in box(b))
    h2 = max(f/(d+f) for d, f in box(b))
    assert amin < slo <= shi < amax and h1 < l2
    # Lower bounds for positive derivatives, upper bounds for negative ones.
    # In the second region the first sector alone can exhaust the US margin.
    tests = [
        ("both", "D1", alpha-gamma*h2, 1),
        ("both", "F1", -beta+gamma*(1-h2), 1),
        ("both", "D2", alpha-gamma*(shi-amin)*h2/bmin, 1),
        ("both", "F2", -beta+gamma*(shi-amin)*(1-l2)/bmin, -1),
        ("both", "S", -gamma*(P-h2), -1),
        ("first", "D1", alpha-gamma*h1, 1),
        ("first", "F1", -beta+gamma*slo*(1-h1)/amax, 1),
        ("first", "D2", alpha, 1),
        ("first", "F2", -beta, -1),
        ("first", "S", -gamma*(P-h1), -1)]
    for region, coordinate, value, direction in tests:
        assert direction * value > 0
        yield dict(region=region, variable=coordinate,
                   bound="lower" if direction==1 else "upper", derivative=value)


def destinations():
    for margin in rows("margins.csv"):
        country, value = margin["country"], margin["us_exgr_2024_pct"]
        records = [r for r in rows("current.csv") if r["country"] == country]
        center = [(D(r["D"]), D(r["F"])) for r in records]
        main = joint_result(center, D(value))
        results = [joint_result(cells, us) for cells in product(*(box(x) for x in records))
                   for us in sensitivity(value)]
        if country == "ISR":
            assert len(list(display_check())) == 10
            assert all((P*(d1+f1+d2+f2)-f1-f2) > (P-FEE)*sensitivity(value)[1]
                       for (d1, f1), (d2, f2) in product(*(box(x) for x in records)))
        else:
            assert max(d+f for d, f in box(records[0])) < sensitivity(value)[0]
        limits = {}
        for key in ("min_uniform","min_flex","max_change"):
            limits[key+"_lo"] = min(r[key] for r in results)
            limits[key+"_hi"] = max(r[key] for r in results)
        yield dict(country=country, **main, **limits)


def marginal_sets():
    us = {r["country"]:r["us_exgr_2024_pct"] for r in rows("margins.csv")}
    for item in rows("current.csv"):
        d, f = D(item["D"]), D(item["F"])
        val = us[item["country"]]
        S = D(val)
        hi = min(S/(d+f), ONE)
        limit = min(sensitivity(val)[0]/max(a+b for a, b in box(item)), ONE)
        assert d+f+S < HUNDRED
        yield dict(**cell(item), industry_total=d+f, US=S, price_basis="current_value",
                   minimum=ZERO, maximum=hi, min_of_maxima=limit)


def rbi():
    for r in rows("rbi_scope.csv"):
        x = {k:D(v) for k, v in r.items() if k not in ("source","period","unit")}
        t, u, k, c = (x[var] for var in ("total","US","UK","computer"))
        check(t, x["mode1"]+x["mode2"]+x["mode4"])
        check(x["total_with_affiliates"], t+x["mode3"])
        assert u+k <= t and max(c, x["mode1"], x["offsite"]) <= t
        def lo(a, b):
            return max(ZERO, a+b-t)
        lower, upper = lo(u, c), min(u,c)
        yield dict(period=r["period"], unit=r["unit"], computer_us_min=lower, computer_us_max=upper,
                   min_pct=HUNDRED*lower/c, max_pct=HUNDRED*upper/c,
                   uk_mode1_min=lo(k,x["mode1"]), uk_mode1_max=min(k,x["mode1"]),
                   uk_offsite_min=lo(k,x["offsite"]), uk_offsite_max=min(k,x["offsite"]))


def t3_check():
    for unit in ("INR_crore", "USD_bn"):
        old, new = [r for r in rbi() if r["unit"] == unit]
        for x in ("uk_mode1", "uk_offsite"):
            yield dict(unit=unit, measure=x, lower=new[x+"_min"]-old[x+"_max"],
                       upper=new[x+"_max"]-old[x+"_min"])


def export(out):
    out.mkdir(exist_ok=True, parents=True)
    with localcontext() as context:
        context.prec = 48
        for name, fun in [("capacity", capacities), ("decisions", decisions), ("slopes", display_check),
                          ("joint", destinations), ("marginal_sets", marginal_sets),
                          ("rbi_bounds", rbi), ("scope_check", t3_check)]:
            data = list(fun())
            with (out/(name+".csv")).open("w", encoding="utf-8", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator="\n")
                writer.writeheader()
                for r in data:
                    writer.writerow({k: f"{v:.12f}" if isinstance(v,D) else v for k,v in r.items()})


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable Python assertions.")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, default=ROOT/"extension")
    export(p.parse_args().out)
