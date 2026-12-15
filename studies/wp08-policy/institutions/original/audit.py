"""WP08 comparative institutions. Offline arithmetic only. Python 3.10+."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
FAMILIES = {
    "01": ["H1", "H2"], "02": ["T"], "03": ["W1", "W2"],
    "04": ["J"], "05": ["U"], "06": ["N"], "07": ["S"], "08": ["F"],
    "09": ["O"], "10": ["R", "K"], "11": ["C"], "12": ["I"],
    "13": ["X"], "14": ["D", "A"],
}


def check(p, message):
    if not p:
        raise ValueError(message)


def near(x, y, tol=1e-9):
    return math.isclose(x, y, abs_tol=tol, rel_tol=0)


def read_csv(name):
    with (HERE / name).open(encoding="utf-8", newline="") as h:
        return list(csv.DictReader(h))


def inputs():
    return json.loads((HERE / "inputs.json").read_text(encoding="utf-8"))


def supplement(d):
    add = json.loads((HERE/"followup.json").read_text(encoding="utf-8"))
    j, s = add["P04"], add["synthetic"]
    y0, m0 = j["printed_start"]
    y1, m1 = j["printed_end"]
    cal = 12*(y1-y0)+m1-m0+1
    months = j["initial_months"]+j["third_interaction_months"]
    b = d["P01"]
    upper = b["baseline_days"] + 1.96*b["days_se"]
    break_daily = b["cost_case"] / (upper*b["workers_per_case"])
    h = 1+s["individual_hours_change"]
    g, t = s["income_guarantee"], s["taper"]
    check(h > 0 and 0 < t < 1 and g > 0, "hours or taper assumptions")
    incomes = []
    for y in s["earnings"]:
        universal = y+g-t*y
        tapered = y+max(g-t*y,0)-max(t*y-g,0)
        check(near(universal,tapered),"schedule identity")
        incomes.append({"earnings":y, "net_either_schedule":tapered})
    check(j["pooled_ci95_pp"][0] < j["pooled_employment_pp"] < j["pooled_ci95_pp"][1],
          "Jordan interval")
    return {"upper_break_even_chf_day":break_daily,
            "pct_above_printed_daily":100*(break_daily/b["daily_chf"]-1),
            "hours_to_headcount_change_pct":[100*((1+v)/h-1) for v in s["total_hours_changes"]],
            "experience_months_table4":months,
            "jd_per_added_month_table4":d["P04"]["outlay_jd"]/(d["P04"]["offers"]*months),
            "printed_calendar_inclusive":cal,
            "calendar_discrepancy_months":cal-j["stated_months"],
            "schedule_identity":incomes}


def diagnostic(b, se):
    """Pointwise normal sensitivity using published SEs, not a re-estimation."""
    check(se > 0, "standard error must be positive")
    return [b - 1.96 * se, b + 1.96 * se]


def swiss(d, surcharge=0):
    k = d["daily_chf"] * d["workers_per_case"]
    c = d["cost_case"]
    n = d["cases"]
    check(min(c, k, n) > 0, "Swiss denominators")
    rows = []
    cost_gap = c * n / 1e6 - d["published_cost_millions"]
    check(abs(cost_gap) <= 1, "Swiss gross cost total")
    for i, days in enumerate(d["days_saved"]):
        saved = days * k
        net = saved - c
        diff = [saved - d["published_savings_case"][i],
                net - d["published_net_case"][i],
                saved * n / 1e6 - d["published_savings_millions"][i],
                net * n / 1e6 - d["published_net_millions"][i]]
        check(max(map(abs, diff)) <= 1.000000001, "Swiss source gap")
        rows.append({"days_saved": days, "saved_chf_case": saved,
                     "net_chf_case": net, "net_chf_million": n * net / 1e6,
                     "saved_chf_million": saved * n / 1e6, "computed_minus_print": diff,
                     "net_chf_case_surcharge": net - c * surcharge})
    b = d["baseline_days"]
    bounds = diagnostic(b, d["days_se"])
    implied = d["gross_dismissal_pp"] - d["hires_pp"]
    check(abs(implied - d["net_dismissal_pp"]) <= 0.15, "Swiss rounding")
    return {"rounded_table9": rows, "cost_gap_chf_million": cost_gap,
            "break_even_days": c / k, "break_even_surcharge_days": c * (1+surcharge) / k,
            "table3_days_normal95": bounds, "table3_net_chf_case": b * k - c,
            "table3_net_normal95_chf_case": [x * k - c for x in bounds],
            "gross_less_hires_pp": implied,
            "reported_net_normal95_pp": diagnostic(d["net_dismissal_pp"], d["net_se_pp"])}


def jordan(d, displacement):
    hist = d["by_month_count"]
    check(len(hist) == d["max_months"], "duration categories")
    known = sum(hist)
    months = sum(t * people for t, people in enumerate(hist, 1))
    unknown = d["users"] - known
    short = d["outlay_jd"] / d["monthly_jd"] - months
    check(0 <= unknown <= d["users"] <= d["offers"], "use histogram")
    check(unknown <= short <= unknown * d["max_months"], "full month reconciliation")
    check(min(displacement) >= 0 and max(displacement) < 1, "finite positive months required")
    effects = [d["initial_employment_pp"]] + [
        d["initial_employment_pp"] + shift for shift in d["interaction_pp"]]
    check(len(effects) == len(d["followup_months"]), "follow-up dates")
    cost = d["outlay_jd"] / (d["offers"] * d["added_months"])
    return {"uptake": d["users"] / d["offers"], "recorded_users": known,
            "users_missing_duration": unknown, "recorded_months": months,
            "residual_months_if_full_payments": short, "employment_effects_pp": effects,
            "initial_normal95_pp": diagnostic(effects[0], d["initial_se_pp"]),
            "jd_per_offered_person": d["outlay_jd"] / d["offers"],
            "implied_added_months": d["offers"] * d["added_months"],
            "cost_jd_per_net_month_scenarios":
                [{"displaced_share": x, "jd": cost / (1 - x)} for x in displacement]}


def work(d):
    c, k, u, a = (d[x] for x in ("P05", "P07", "P08", "P11"))
    check(near(sum(k["hours_wage_nonagself_agself"]), k["total_h"]), "Kenya components")
    check(len(c["formal_control"]) == len(c["formal_earnings_effect"]) == 2, "cohort counts")
    return {"P05": [{"effect_pct_control": 100 * b / m,
                     "monthly_normal95_cop2013": diagnostic(b, se)}
                    for b, m, se in zip(c["formal_earnings_effect"], c["formal_control"],
                                        c["formal_earnings_se"], strict=True)],
            "P07": {"sum_h": sum(k["hours_wage_nonagself_agself"]),
                    "normal95_h": diagnostic(k["total_h"], k["se"]),
                    "pct_of_control": 100 * k["total_h"] / k["control_total"]},
            "P08": {"annual_offer_difference_usd": 12 * (u["treated_usd"] - u["control_usd"]),
                    "pooled_normal95_pp": diagnostic(u["pooled_employment_pp"], u["se_pp"]),
                    "survey_normal95_pp": diagnostic(u["survey_employment_pp"], u["survey_se_pp"]),
                    "ui_normal95_pp": diagnostic(u["ui_employment_pp"], u["ui_se_pp"]),
                    "weekly_survey_hours_normal95": diagnostic(u["hours_per_week"], u["hours_se"])},
            "P11": {name + "_pp": [100 * val for val in [a[name + "_rate"]] + a[name + "_perm95"]]
                    for name in ("employment", "part_time")}}


def alaska(a, s):
    series = a["fy20_to_fy25"]
    check(len(series) == 6, "six Alaska observations required")
    base, wrong = sum(series[1:]) / 5, sum(series[:-1]) / 5
    rate = a["rate"]
    check(near(round(base / 1000, 1), a["published_fy27_base_billions"]), "Alaska base")
    check(near(round(base * rate / 1000, 1), a["published_fy27_draw_billions"]), "Alaska draw")
    level = s["initial_fund_value"]
    def value(t):
        return level * (1 + s["fund_shock"] if t >= 0 else 1)
    path = []
    for y in range(8):
        lagged = sum(value(i) for i in range(y - 6, y - 1)) / 5
        path.append({"year": y, "market": value(y), "current_draw": value(y)*rate,
                     "smoothed_draw": lagged * rate, "smoothed_over_market": rate*lagged/value(y)})
    return {"base_usd_million": base, "draw_usd_million": base * rate,
            "one_year_early_draw_usd_million": wrong * rate,
            "early_minus_correct_usd_million": rate * (wrong - base), "synthetic_path": path}


def rent(s):
    k, x, r, t = [s[a] for a in ("cost", "receipt", "private_discount", "tax")]
    check(r > -1 and 0 <= t < 1 and k > 0, "tax inputs")
    v = x / (1 + r) - k
    v_now = x * (1 - t) / (1 + r) - k * (1 - t)
    grid = []
    for g in s["credit_growth"]:
        for u in s["usable_share"]:
            check(0 <= u <= 1 and g > -1, "credit assumptions")
            pv_tax = t * (x - u*k*(1 + g)) / (1 + r)
            net = v - pv_tax
            wedge = t*k*(u*(1 + g)/(1 + r) - 1)
            check(near(net, v_now+wedge), "tax wedge")
            hurdle_x = (k*(1 + r)-t*u*k*(1 + g)) / (1 - t)
            grid.append({"growth":g, "usable":u, "npv":net, "pv_tax":pv_tax,
                         "npv_less_immediate":wedge, "minimum_receipt":hurdle_x})
    return {"pretax_npv":v, "immediate_npv":v_now, "initial_refund":k*t,
            "future_tax":x*t, "pv_tax_immediate":v-v_now, "deferred":grid}


def sharing(s):
    r, t, loss, f = [s[a] for a in ("rent", "levy", "exporter_gap", "transfer_cost_rate")]
    check(0 <= f < 1 and loss > 0 and r > 0 and 0 < t <= 1, "sharing parameters")
    rows = []
    for c in s["collection_share"]:
        check(0 <= c <= 1, "collection rate")
        collected = c * t * r
        for b in s["donor_commitment"]:
            check(b >= 0 and b <= collected, "unfunded donor commitment")
            residual = collected - b
            max_delivered = (1-f)*residual
            minshare = loss/max_delivered if max_delivered else None
            fee = f*residual
            check(near((r-collected)+b+max_delivered+fee,r), "cross-border flow")
            rows.append({"collection":c, "domestic_commitment":b, "private_retention":r-collected,
                         "max_delivery":max_delivered, "gap_if_all_residual_sent":max(0, loss-max_delivered),
                         "required_residual_share":minshare, "minimum_collection":(b+loss/(1-f))/(t*r),
                         "feasible":max_delivered >= loss})
    return rows


def delay(h, d):
    check(h > 0 and 0 <= d < h, "positive deployment window required")
    return {"compressed_over_uniform_peak":h/(h-d), "pushed_end_month":h+d,
            "completion_at_old_end_if_shifted":(h-d)/h}


def compute(d):
    s = d["synthetic"]
    return {"followup":supplement(d), "P01":swiss(d["P01"],s["surcharge"]),
            "P04":jordan(d["P04"],s["displacement_share"]), **work(d),
            "P10":alaska(d["P10"],s), "R_synthetic":rent(s), "X_synthetic":sharing(s),
            "D_synthetic":delay(s["fixed_window_months"], s["delay_months"])}


def verify_records():
    m, e, q, h = [read_csv(k+".csv") for k in ("matrix","evidence","searches","screens")]
    keys = {x["source_id"] for x in e}
    check(len(keys) == len(e), "repeated source key")
    check({x["source_id"] for x in h if x["source_id"]} == keys, "screen linkage")
    for row in e + m:
        check(all(x and x.strip() for x in row.values()), "empty matrix or evidence field")
    check(len(m) == sum(map(len,FAMILIES.values())), "matrix length")
    check({x["instrument_id"]:x["family"] for x in m} ==
          {i:k for k,v in FAMILIES.items() for i in v}, "instrument coverage")
    check({k for x in m for k in x["source_ids"].split()} == keys, "evidence coverage")
    check(set(inputs()) - {"synthetic"} <= keys, "input linkage")
    qids = {x["query_id"] for x in q}
    check(len(qids) == len(q), "duplicate query key")
    check({x["query_id"] for x in h} <= qids, "stray results")
    hits = set()
    for x in h:
        check(x["decision"] in ("use", "version", "exclude", "screen", "related", "inaccessible"),
              "unknown decision")
        check((x["decision"] in ("use","version")) == bool(x["source_id"]), "screen decision")
        check(x["hit"] not in hits and (not x["first_equal_url"] or x["first_equal_url"] in hits),
              "duplicate hit id or missing earlier location")
        hits.add(x["hit"])
    for x in q:
        ranks = [int(y["rank"]) for y in h if y["query_id"] == x["query_id"]]
        check(ranks == list(range(1, int(x["returned_results"])+1)), "result counts")
    for row in e:
        check(set(row["hit_ids"].split()) == {x["hit"] for x in h if x["source_id"]==row["source_id"]},
              "unlinked selected source")
        check(row["url"].startswith("https://"),"missing public source URL")
    claims = read_csv("claims.csv")
    check([x["claim_id"] for x in claims] == [f"I.{i}" for i in range(1,19)], "claim registry")
    computed = compute(inputs())
    allowed = {x["instrument_id"] for x in m}
    check({i for x in claims for i in x["instrument_ids"].split()} == allowed, "claim instruments")
    check({k for x in claims for k in x["source_ids"].split()} == keys, "claim evidence")
    for x in claims:
        check(set(x["check_keys"].split()) <= set(computed) | {"none"}, "claim calculation")
    return {"claims":len(claims), "instruments":len(m), "families":len(FAMILIES), "sources":len(e),
            "queries":len(q), "returned":len(h), "repeat_urls":sum(bool(x["first_equal_url"]) for x in h)}


def tidy(o):
    if isinstance(o, float):
        return round(o, 9)
    if isinstance(o, list):
        return [tidy(v) for v in o]
    if isinstance(o, dict):
        return {k:tidy(v) for k,v in o.items()}
    return o


def render(d):
    return json.dumps(tidy(d),sort_keys=True,indent=2,allow_nan=False)+"\n"


def hashes(name):
    for line in (HERE/name).read_text(encoding="utf-8").splitlines():
        digest, rel = line.split("  ",1)
        check(hashlib.sha256((HERE/rel).read_bytes()).hexdigest()==digest, "changed "+rel)


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true", help="rebuild checks.json")
    cli.add_argument("--hashes", action="store_true", help="also verify SHA256SUMS")
    args=cli.parse_args()
    hashes("DESIGN.sha256")
    hashes("AMENDMENT.sha256")
    observed=render(compute(inputs()))
    out=HERE/"checks.json"
    if args.write:
        out.write_text(observed, encoding="utf-8")
    check(observed==out.read_text(encoding="utf-8"),"checks.json mismatch")
    summary=verify_records()
    if args.hashes:
        hashes("SHA256SUMS")
    print("PASS arithmetic and record integrity",json.dumps(summary,sort_keys=True))


if __name__=="__main__":
    main()
