"""Amended diagnostic using the ASML indirect cash-flow and tax reconciliations."""
import argparse
import csv
from fractions import Fraction as F
from supply import H, HERE, YEARS, clean, csv_outputs, load, publish


def extra_rows():
    with (HERE / "supplement.csv").open(encoding="utf8", newline="") as f:
        result = {}
        for row in csv.DictReader(f):
            year = int(row.pop("year"))
            result[year] = clean({k: F(v) for k, v in row.items()
                                  if v and k != "source"}, "_eurm")
    if tuple(result) != YEARS:
        raise ValueError("coverage mismatch")
    return result


def calculate_extra():
    a = {y: clean(row, "_eurm") for y, row in load("associate").items()}
    supplement = extra_rows()
    rows = []
    for y in YEARS:
        r, s = a[y], supplement[y]
        if y > 2023 and s["opening_investment"] != a[y-1]["investment"]:
            raise ValueError("opening stock changed")
        stock = r["investment"] - s["opening_investment"]
        cfo = s["associate_cfo_adjustment"]
        old = stock - (r["recognized_income"]+r["oci_share"]-r["dividend_received"])
        new = stock - (r["oci_share"]-cfo)
        net = r["dividend_received"] + s["repayment_inflow"] - s["related_loan_outflow"]
        gross = s["related_loan_outflow"] + s["excluded_discount"]
        if y == 2025:
            principal = sum(s[k+"_loan"] for k in ("june", "july", "november"))
            # June and July display whole millions. November and both constituents
            # of gross display tenths. Keep independent rounding bounds.
            if abs(gross-principal) > 1+3*H:
                raise ValueError("2025 principal comparison fails")
        else:
            principal = None
        rows.append(dict(year=y, change_eurm=stock, simple_gap_eurm=old,
                         simple_rounding_eurm=5*H, adjustment_eurm=cfo,
                         extended_gap_eurm=new, extended_rounding_eurm=4*H,
                         compatible_extended=int(abs(new) <= 4*H),
                         related_outflow_plus_discount_eurm=gross,
                         identified_2025_originations_eurm=principal,
                         partial_sum_eurm=net, partial_sum_radius_eurm=3*H,
                         partial_sum_full_principal_eurm=net-s["excluded_discount"],
                         full_principal_radius_eurm=4*H))
    before = a[2024]["recognized_income"] - supplement[2024]["associate_tax_expense"]
    parity = a[2025]["recognized_income"] - before
    bundle = supplement[2025]["other_foreign_expense"]
    split = []
    for amount in (supplement[2024]["associate_tax_expense"], parity, F(70)):
        after = a[2025]["recognized_income"]-amount
        split.append(dict(assumed_tax_2025_eurm=amount, balance_bundle_eurm=bundle-amount,
                          threshold_eurm=parity, threshold_radius_eurm=3*H,
                          proxy_2024_eurm=before, proxy_2025_eurm=after, change_eurm=after-before))
    return {"supplement": rows, "tax": split}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    publish(csv_outputs(calculate_extra()), p.parse_args().write)
    print("Cash and tax diagnostic complete")
