"""Cross-check TSMC's finer tables and test a group based on buyer location."""
import argparse
import csv
from fractions import Fraction as F
from supply import HERE, YEARS, csv_outputs, downstream, load, publish


def read():
    with (HERE/"fine.csv").open(encoding="utf8", newline="") as f:
        out = {}
        for row in csv.DictReader(f):
            y = int(row.pop("year"))
            if y in out:
                raise ValueError(y)
            out[y] = {k: F(v) for k, v in row.items() if k != "source"}
    if tuple(out) != YEARS:
        raise ValueError("year coverage")
    return out


def compute():
    raw = read()
    coarse = load("groups")
    check, region = [], []
    for y, r in raw.items():
        primary = {k: v for k, v in r.items() if k.startswith("tsmc_")}
        if set(primary) != {k for k in coarse[y] if k.startswith("tsmc_")}:
            raise ValueError("mismatched fields")
        for k, v in primary.items():
            gap = coarse[y][k]-v
            if abs(gap) > F(1, 2):
                raise ValueError("rounding incompatible")
            check.append(dict(year=y, item=k, summary_twdm=coarse[y][k], detail_twdm=v,
                              difference_twdm=gap))
        t, income = primary["tsmc_net_revenue_twdm"], primary["tsmc_operating_income_twdm"]
        if t != sum(v for k, v in r.items() if k not in primary):
            raise ValueError("geography sum")
        rev = r["United States"]
        floor = rev-t+income
        other_cost = income/2-floor
        if not (0 < other_cost < min(t-income, t-rev)):
            raise ValueError("check the interior half-income boundary")
        region.append(dict(year=y, us_sales_pct=100*rev/t, floor_twdm=floor,
                           floor_as_pct_of_income=100*floor/income,
                           other_cost_for_half_twdm=other_cost, radius_twdm=F(1, 8),
                           share_of_other_sales_pct=100*other_cost/(t-rev)))
    detail, main = downstream(raw), downstream(coarse)
    compare = []
    for category, name, radius, identifiers in [
        ("categories", "income_floor_twdm", "income_floor_outer_twdm", ("year", "scope")),
        ("categories", "share_cap_pct", "share_cap_outer_pct", ("year", "scope")),
        ("thresholds", "min_margin_drift", None, ("scope", "share_of_change")),
        ("frontier", "upper_growth_share_pct", None, ("scope", "max_margin_drift"))]:
        for c, d in zip(main[category], detail[category], strict=True):
            if not all(c[k] == d[k] for k in identifiers):
                raise ValueError("nonmatching case")
            if radius and (c[name]-c[radius])*(d[name]-c[radius]) < 0:
                raise ValueError("value outside one-sided rounding envelope")
            if name == "min_margin_drift":
                if not c["min_drift_outer_lo"] <= d[name] <= c["min_drift_outer_hi"]:
                    raise ValueError("value outside drift envelope")
            compare.append(dict(statistic=name, year=c.get("year"), scope=c["scope"],
                                growth_target=c.get("share_of_change"),
                                drift_ceiling=c.get("max_margin_drift"),
                                summary=c[name], detail=d[name], difference=c[name]-d[name]))
    return {"precision": check, "location": region, "finer_bounds": compare}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    publish(csv_outputs(compute()), p.parse_args().write)
    print("TSMC precision and grouping checks complete")
