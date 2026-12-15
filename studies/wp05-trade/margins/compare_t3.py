"""Optional cross-check with the neighboring WP05 T3 chapter. No files changed."""
import argparse
from decimal import Decimal as D
import hashlib
from pathlib import Path

from extension import ROOT, account, rows


def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def verify(base):
    for r in rows("review/t3.csv"):
        if digest(base/r["file"]) != r["sha256"]:
            raise ValueError(f"T3 {r['file']} changed. Reconcile its vintage before comparing.")
    count = 0

    def check(a, b, tol=D("5.1e-9")):
        nonlocal count
        if abs(D(a)-D(b)) > tol:
            raise ArithmeticError((a, b))
        count += 1

    def same_period(r, table):
        s, = [s for s in table if all(r[k]==s[k] for k in ("period", "unit"))]
        return s

    for r in rows("rbi_scope.csv"):
        s = same_period(r, rows(base/"margins.csv"))
        for k in ("total", "US", "UK", "computer", "offsite", "mode1"):
            check(s[k], r[k], 0)

    bounds = rows(base/"bounds.csv")
    for r in rows("extension/rbi_bounds.csv"):
        s = same_period(r, rows(base/"classification.csv"))
        for k, j in (("US_computer_lo","computer_us_min"), ("US_computer_hi","computer_us_max"),
                     ("share_of_computer_min_pct","min_pct"), ("share_of_computer_max_pct","max_pct")):
            check(s[k], r[j])
        for cls in ("offsite","mode1"):
            s, = [t for t in bounds if t["unit"]==r["unit"] and t["buyer"]=="UK" and t["classification"]==cls]
            prefix = "old" if r["period"]=="2024-25" else "new"
            check(s[prefix+"_lo"], r["uk_"+cls+"_min"])
            check(s[prefix+"_hi"], r["uk_"+cls+"_max"])
    for r in rows("extension/scope_check.csv"):
        s, = [t for t in bounds if t["unit"]==r["unit"] and t["buyer"]=="UK"
              and "uk_"+t["classification"]==r["measure"]]
        check(s["min_change"], r["lower"])
        check(s["max_change"], r["upper"])
    t, = [s for s in rows(base/"oecd_scope.csv") if s["year"]=="2024"]
    r, = [s for s in rows("extension/marginal_sets.csv") if s["country"]=="IND"]
    check(t["US_all_pct"], r["US"])
    check(t["industry_pct"], r["industry_total"])
    for endpoint in ("min","max"):
        check(t["share_of_industry_US_"+endpoint+"_pct"], 100*D(r[endpoint+"imum"]))

    # T3 hypothetical bundled offers at the common labor assumption, before
    # any purchase decision. Its volume is published to eight decimal places.
    probes = [x for x in rows(base/"decisions.csv")
              if x["separate"]=="0" and x["probe"] in ("base", "retire2", "retire_max")]
    if not probes:
        raise ValueError("Missing T3 offers")
    for x in probes:
        r = account(D(90),D(10),D(x["retired_per_unit"])/100,
                    bill=D(x["fee"])/100,p=D(".95"),e=D(0),k=D(x["Q_if_all"]),
                    c=D(".60"),saved=D(".30"))
        check(x["bundle_offer_gain"], r["profit_change"], D("3e-7"))
        check(x["bundle_offer_delta_Y_stake"], r["d_delta"], D("5e-7"))
        check(x["bundle_offer_delta_Y_full"],
              r["d_delta"]+D(".60")*D(x["fee"])*r["q"], D("6e-7"))
    return count, len(probes)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("chapter", type=Path, default=ROOT.parent/"network", nargs="?")
    n, size = verify(p.parse_args().chapter.resolve())
    print(f"Matched {n} T2/T3 quantities including {size} bundled offers.")
