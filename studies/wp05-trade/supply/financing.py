"""Bilateral loan classification check, added after the independent review."""
import argparse
import csv
from fractions import Fraction as F
from itertools import product

from supply import H, HERE, Z, csv_outputs, diagnostic, load, publish
from cash import extra_rows

M = F(1, 2)  # EUR million tolerance on a whole-million disclosure


def read(name, key):
    with (HERE/name).open(encoding="utf-8", newline="") as f:
        out = {}
        for r in csv.DictReader(f):
            k = r.pop(key)
            if k in out:
                raise ValueError("duplicate funding line")
            out[k] = {col[:-5]: F(val) / (1000 if col.endswith("_eurk") else 1)
                      for col, val in r.items() if val and col != "source"}
        return out


def restrictions(u, v, repayments, cash, inclusion):
    """All June/July receipts included in the named line must fit its cash change.

    u is the short loan, repaid after the September close. v is the July loan.
    Repayments is a generous ceiling from the two full calendar totals.
    inclusion means that u's November repayment already uses up that much of
    the ceiling. Otherwise retain the whole ceiling for possible earlier use.
    """
    available = repayments - inclusion*u
    cap = min(u+v, cash+available)
    if cap < 0:
        raise ValueError("even zero cannot satisfy the net movement")
    return cap, max(F(0), u+v-cap)


def compute():
    z = read("funding-lines.csv", "year")
    loans = read("loans.csv", "draw")
    s = extra_rows()
    a = load("associate")
    checks = []
    for label, row in z.items():
        checks.append(diagnostic(int(label), "supplier_roll_forward",
                                 row["closing_loan"], row["opening_loan"]+row["loan_net_cash"]
                                 + row["loan_noncash"], 4*Z))
    old, new = z["2024"], z["2025"]
    if old["closing_loan"] != new["opening_loan"]:
        raise ValueError("nonmatching supplier opening")
    checks.append(diagnostic(2024, "prior_gross_vs_supplier_cash",
                             s[2024]["related_loan_outflow"]+s[2024]["excluded_discount"],
                             old["loan_net_cash"], 2*H+Z))
    checks.append(diagnostic(2024, "prior_gross_vs_carrying_plus_discount",
                             old["closing_loan"], a[2024]["loans_eurm"]
                             + s[2024]["excluded_discount"], Z+2*H))
    # Test amounts, without treating a matched amount as a payment identifier.
    u, v = s[2025]["june_loan"], s[2025]["july_loan"]
    reported = new["asml_attribution"]
    long = new["order_prepaid"]-new["within_year"]
    checks.extend([
        diagnostic(2025, "supplier_attribution_vs_july", reported, v, 2*M),
        diagnostic(2025, "supplier_noncurrent_order_prepayments_vs_july", long, v, M+2*Z)])
    total = new["order_prepaid"]-old["order_prepaid"]
    prepay = [dict(year=2025, order_prepayment_gain_eurm=total, noncurrent_eurm=long,
                   asml_contribution_eurm=reported, asml_share_pct=100*reported/total,
                   outer_lo_pct=100*(reported-M)/(total+2*Z),
                   outer_hi_pct=100*(reported+M)/(total-2*Z))]
    for name, r in loans.items():
        if name.startswith("2025"):
            month = name[5:].lower()
            if r["start_or_cumulative"] != s[2025][month+"_loan"]:
                raise ValueError("two extracts of draw disagree")
        tol = M if name in ("2025_June", "2025_July") else H
        checks.append(diagnostic(2025, name+"_draw_vs_book_plus_discount",
                                 r["start_or_cumulative"], r["carrying"]+r["end_discount"],
                                 tol + (0 if name == "2025_June" else 2*H)))
    book = sum(r["carrying"] for r in loans.values())
    checks.append(diagnostic(2025, "carrying_sum", book, a[2025]["loans_eurm"], 5*H))
    implied = old["closing_loan"]+s[2025]["related_loan_outflow"]+s[2025]["excluded_discount"]
    implied -= s[2025]["repayment_inflow"]
    checks.append(diagnostic(2025, "gross_balance_proxy", a[2025]["loans_eurm"]
                             + sum(r["end_discount"] for r in loans.values()), implied, 7*H+Z))

    repayments = s[2024]["repayment_inflow"] + s[2025]["repayment_inflow"]
    cash = new["loan_net_cash"]
    choices, bounds = [], []
    for incl in (1, 0):
        cap, gap = restrictions(u, v, repayments, cash, incl)
        # June can matter twice. Its drawn and repaid quantities are the same.
        # The best case for inclusion has smallest June and July, largest
        # repayments and most positive supplier cash. Verify it separately.
        cap_outer, gap_outer = restrictions(u-M, v-M, repayments+2*H, cash+Z, incl)
        if cap_outer == u+v-2*M:
            raise ValueError("reassess monotonicity if the cap no longer binds")
        bounds.append(dict(november_in_total=incl, dated_draws_eurm=u+v,
                           earlier_repayment_ceiling_eurm=repayments-incl*u,
                           supplier_net_eurm=cash, at_most_included_eurm=cap,
                           at_least_outside_eurm=gap, included_outer_hi_eurm=cap_outer,
                           outside_outer_lo_eurm=gap_outer))
        for ju, jl in product((0, 1), repeat=2):
            ask = ju*u + jl*v
            need = ask-cash
            slack = repayments - incl*u - need
            rad = 2*H+Z+(incl+ju+jl)*M
            choices.append(dict(november_in_total=incl, june_in_column=ju, july_in_column=jl,
                                needed_repayment_eurm=need, repayment_slack_eurm=slack,
                                upper_slack_eurm=slack+rad, attainable=int(slack >= 0),
                                attainable_outer=int(slack+rad >= 0)))
    return {"financing": checks, "prepaid": prepay, "assignment": choices, "coverage": bounds}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    publish(csv_outputs(compute()), p.parse_args().write)
    print("Classification and monthly coverage checks complete")
