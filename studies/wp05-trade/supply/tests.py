"""Accounting identities, finite certificates and adversarial checks for T5."""
from fractions import Fraction as F
import csv
from hashlib import sha256
from itertools import product
from pathlib import Path
import unittest

import supply as s
import loss
from cash import calculate_extra, extra_rows

HERE = Path(__file__).resolve().parent
OUT = s.calculate()
EXTRA = calculate_extra()
A, G = s.load("associate"), s.load("groups")
Z = s.load("counterparty")
D = s.load("regions", "region")


def filterrow(table, **conditions):
    row, = (r for r in table if all(r[k] == v for k, v in conditions.items()))
    return row


def read(name):
    with (HERE / name).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


class Inputs(unittest.TestCase):
    def test_frozen(self):
        for name in ("DESIGN", "DATA", "CASH"):
            for row in (HERE/(name+".sha256")).read_text().splitlines():
                sha, path = row.split("  ")
                self.assertEqual(sha256((HERE/path).read_bytes()).hexdigest(), sha)

    def test_extracts(self):
        self.assertEqual([r["tsmc_accelerator_label"] for r in read("data/groups.csv")],
                         ["unused", "near mid-teens", "high teens"])
        self.assertEqual(len(D), 10)
        self.assertTrue(all(len(a) == 17 for a in A.values()))
        self.assertTrue(all(z["holding_revenue_eurk"] == 0 for z in Z.values()))

    def test_log(self):
        urls, hits, queries = map(read, ("screen.csv", "hits.csv", "queries.csv"))
        self.assertEqual({r["document_id"] for r in urls}, {h["document_id"] for h in hits})
        self.assertEqual(len(urls), len({r["url"] for r in urls}))
        self.assertTrue(all(r["url"].startswith("https://") or r["url"].startswith("http://")
                            for r in urls))
        for q in queries:
            self.assertEqual([int(h["rank"]) for h in hits if h["query"] == q["query"]],
                             list(range(1, 1+int(q["displayed_hits"]))))
        for doc in urls:
            self.assertEqual(doc["decision"] == "retained", bool(doc["source_key"]))

    def test_determinism(self):
        again = {**s.calculate(), **calculate_extra()}
        self.assertEqual(again, {**OUT, **EXTRA})
        s.publish(s.csv_outputs(again))


class Ownership(unittest.TestCase):
    def test_equations(self):
        for y, a in A.items():
            for k in ("net_share_contract", "net_share_rate_rounded", "recognition_bridge"):
                r = filterrow(OUT["ledger"], year=y, test=k)
                self.assertEqual(r["compatible"], 1)
            subtotal = a["proportionate_income_eurm"] + a["policy_alignment_eurm"]
            self.assertEqual(subtotal - a["recognized_income_eurm"],
                             -(a["intercompany_elimination_eurm"] + a["basis_adjustment_eurm"]))

    def test_perturbed_sign(self):
        altered = {y: dict(row) for y, row in A.items()}
        altered[2024]["intercompany_elimination_eurm"] *= -1
        alternative = s.ownership(altered, Z)
        self.assertEqual(filterrow(alternative["ledger"], year=2024,
                                   test="recognition_bridge")["compatible"], 0)

    def test_invalid_inputs(self):
        for key, val in (("ownership_pct", F(".249")), ("purchases_eurm", 0)):
            altered = {y: dict(row) for y, row in A.items()}
            altered[2025][key] = val
            with self.assertRaises(ValueError):
                s.ownership(altered, Z)
        with self.assertRaises(ValueError):
            s.ratio_range(F(3), F(".01"))
        self.assertEqual(s.quotient_range((1, 3), (-1, 1)), ("", ""))

    def test_ratio_sign_by_cross_product(self):
        for r in OUT["changes"]:
            if not r["per100_direction"]:
                continue
            a, b = A[r["start"]], A[r["end"]]
            k = r["item"]+"_eurm"
            for h1, h2, h3, h4 in product((-s.H, s.H), repeat=4):
                x, y = a[k]+h1, b[k]+h2
                p, q = a["purchases_eurm"]+h3, b["purchases_eurm"]+h4
                val = 100*(y*p - x*q)/(p*q)
                self.assertLessEqual(r["lo_per100"], val)
                self.assertLessEqual(val, r["hi_per100"])
                self.assertEqual(r["per100_direction"], "+" if y*p > x*q else "-")

    def test_ratio_change(self):
        for r in OUT["changes"]:
            if r["item"] == "recognized_income":
                share = filterrow(OUT["changes"], start=r["start"], end=r["end"],
                                  item="proportionate_income")
                self.assertEqual(r["share_change_ratio"]*share["delta_eurm"], r["delta_eurm"])
                self.assertLessEqual(r["lo_ratio"], r["share_change_ratio"])
                self.assertLessEqual(r["share_change_ratio"], r["hi_ratio"])

    def test_balance_sheet_sides(self):
        for y, a in A.items():
            row = filterrow(OUT["ownership"], year=y)
            self.assertEqual(row["assets_listed_eurm"] - a["investment_eurm"] - a["receivable_eurm"],
                             row["loans_plus_advances_eurm"])
            self.assertEqual(row["liabilities_listed_eurm"], a["payable_eurm"] + a["accrual_eurm"])

    def test_dividend_clocks(self):
        for y in (2024, 2025):
            self.assertEqual(Z[y]["paid_to_asml_eurk"], Z[y-1]["payable_to_asml_eurk"])
        for y in A:
            due = filterrow(OUT["ledger"], year=y, test="declared_due_vs_group_receipt")
            self.assertEqual(due["compatible"], int(y < 2025))
        self.assertEqual(due["difference_eurm"] - due["max_rounding_eurm"], F("0.0055"))

    def test_cash_flow_bridge(self):
        for r in EXTRA["supplement"]:
            self.assertTrue(r["compatible_extended"])
            self.assertGreater(abs(r["simple_gap_eurm"]), r["simple_rounding_eurm"])
            if r["year"] > 2023:
                old = filterrow(OUT["ledger"], test="carrying_change_vs_flows", year=r["year"])
                self.assertEqual(old["difference_eurm"], r["simple_gap_eurm"])
            self.assertLess(r["partial_sum_eurm"] + r["partial_sum_radius_eurm"], 0)
        last = EXTRA["supplement"][-1]
        self.assertEqual(last["identified_2025_originations_eurm"],
                         last["related_outflow_plus_discount_eurm"])

    def test_tax_proxy(self):
        bundle = extra_rows()[2025]["other_foreign_expense"]
        for r in EXTRA["tax"]:
            self.assertEqual(r["assumed_tax_2025_eurm"]+r["balance_bundle_eurm"], bundle)
            self.assertEqual(r["threshold_eurm"]-r["assumed_tax_2025_eurm"], r["change_eurm"])
        self.assertLess(min(r["change_eurm"] for r in EXTRA["tax"]), 0)
        self.assertGreater(max(r["change_eurm"] for r in EXTRA["tax"]), 0)


class Geography(unittest.TestCase):
    def test_margin_basis(self):
        for y in A:
            for r in [v for v in OUT["operating"] if v["year"] == y]:
                self.assertLess(r["lo_pct"], r["margin_pct"])
                self.assertLess(r["margin_pct"], r["hi_pct"])
                self.assertEqual(r["margin_pct"]*r["sales"], 100*r["reported_operating_income"])

    def test_region_omissions(self):
        for row in OUT["geography"]:
            block = row["region"].split(" + ")
            rest = [D[r] for r in D if r not in block and r != "Total"]
            def level(y):
                return sum(d[f"sales_{y}_eurm"] for d in rest)
            self.assertEqual(row["change_outside_eurm"], level(row["end"])-level(row["start"]))
            self.assertLessEqual(row["cutoff_lo"], row["fraction_erasing_growth"])
            self.assertLessEqual(row["fraction_erasing_growth"], row["cutoff_hi"])

    def test_rerouting(self):
        for row in OUT["geography"]:
            k = row["fraction_erasing_growth"]
            if row["feasible"]:
                for affected in (k, (1+k)/2, F(1)):
                    rerouted = 1-k/affected
                    lost = row["end_sales_eurm"]*affected*(1-rerouted)
                    self.assertEqual(row["global_change_eurm"]-lost, 0)
            else:
                self.assertLess(row["end_sales_eurm"], row["global_change_eurm"])

    def test_wrong_scope(self):
        d = {k: dict(r) for k, r in D.items()}
        d["EMEA"]["sales_2024_eurm"] += d["Netherlands"]["sales_2024_eurm"]
        with self.assertRaises(ValueError):
            s.geography(d, G)


class Categories(unittest.TestCase):
    def test_nonnegative_cost_bound(self):
        # Exhaust every allocation of integer costs in a small economy.
        for t, y in ((12, 1), (12, 6), (12, 11)):
            for a in range(t+1):
                revenues = F(a, t)
                all_values = [a-cost for cost in range(t-y+1)]
                positive = [u for u in all_values if 0 <= u <= y]
                self.assertEqual(s.bounds(t, y, revenues),
                                 (min(all_values), max(all_values), min(positive), max(positive)))

    def test_annual_classification(self):
        group = G[2025]
        hpc = filterrow(OUT["categories"], year=2025, scope="HPC")
        narrow = filterrow(OUT["categories"], year=2025, scope="outer")
        self.assertGreater(hpc["income_floor_outer_twdm"], 0)
        self.assertLess(narrow["share_cap_outer_pct"], 50)
        self.assertLess(narrow["cap_with_other_net_twdm"], group["tsmc_operating_income_twdm"]/2)
        self.assertGreater(narrow["sales_share_for_half_outer"], F(".20"))

    def test_margin_vertices(self):
        # Enumeration over a lattice containing all extreme points.
        for s0, s1, step in product((0, 3, 8), (0, 3, 8), range(11)):
            d = F(step, 10)
            feasible = [F(b*s1-a*s0, 10) for a, b in product(range(11), repeat=2)
                        if abs(a-b) <= step]
            for upper in (False, True):
                v, m0, m1 = s.profit_extreme(s0, s1, d, upper)
                self.assertEqual(v, (max if upper else min)(feasible))
                self.assertEqual(v, s1*m1 - s0*m0)
                self.assertLessEqual(abs(m1-m0), d)

    def test_margin_feasibility(self):
        for row in OUT["frontier"]:
            for side in ("low", "high"):
                profits = []
                for time, year in (("start", 2024), ("end", 2025)):
                    margin = row[side+"_"+time+"_margin"]
                    share = row[side+"_"+time+"_sales_frac"]
                    revenue = G[year]["tsmc_net_revenue_twdm"]
                    income = G[year]["tsmc_operating_income_twdm"]
                    profit = margin*share*revenue
                    self.assertGreaterEqual(income-profit, 0)
                    self.assertLessEqual(income-profit, (1-share)*revenue)
                    profits.append(profit)
                self.assertEqual(profits[1]-profits[0],
                                 row[("lower" if side == "low" else "upper")+"_twdm"])

    def test_threshold(self):
        for r in OUT["thresholds"]:
            s0 = s.BANDS[r["scope"]][0][0]*G[2024]["tsmc_net_revenue_twdm"]
            s1 = s.BANDS[r["scope"]][1][1]*G[2025]["tsmc_net_revenue_twdm"]
            d = r["min_margin_drift"]
            self.assertLessEqual(r["min_drift_outer_lo"], d)
            self.assertLessEqual(d, r["min_drift_outer_hi"])
            self.assertGreaterEqual(s.profit_extreme(s0, s1, d)[0], r["target_twdm"])
            if d > 0:
                self.assertLess(s.profit_extreme(s0, s1, d-F(1, 10**9))[0], r["target_twdm"])

    def test_threshold_edges(self):
        self.assertIsNone(s.first_d(F(4), F(1), F(2)))
        self.assertEqual(s.first_d(F(0), F(0), F(0)), 0)
        self.assertEqual(s.first_d(F(2), F(1), F(1)), 1)
        self.assertEqual(s.first_d(F(1), F(2), F(1)), 0)
        with self.assertRaises(ValueError):
            s.profit_extreme(F(1), F(2), F(-1))

    def test_failed_losses_counterexample(self):
        # The proposed constant-loss allocation clears the change equation,
        # but exceeds the cost available in the first year.
        t, u = (G[y]["tsmc_net_revenue_twdm"] for y in (2024, 2025))
        m, n = (G[y]["tsmc_operating_income_twdm"] for y in (2024, 2025))
        a, b = t/5, u/10
        margin = (n-m)/(b-a)
        self.assertLess(margin, 0)
        self.assertEqual(margin*(b-a), n-m)
        self.assertGreater(a*(1-margin), t-m)
        self.assertLessEqual(b*(1-margin), u-n)

    def test_clipped_residual_guard(self):
        g = {k: dict(r) for k, r in G.items()}
        g[2024]["tsmc_operating_income_twdm"] /= 100
        with self.assertRaises(ValueError):
            s.downstream(g)


class LossSensitivity(unittest.TestCase):
    def test_witness(self):
        data = loss.compute()
        s.publish(s.csv_outputs(data))
        for r in data["loss"]:
            profit = []
            for k, y in (("start", 2024), ("end", 2025)):
                t, n = G[y]["tsmc_net_revenue_twdm"], G[y]["tsmc_operating_income_twdm"]
                revenue, m = r[k+"_sales_twdm"], r[k+"_margin"]
                cost = revenue*(1-m)
                lo, hi = s.BANDS[r["scope"]][y-2024]
                self.assertTrue(lo*t <= revenue <= hi*t)
                self.assertTrue(0 <= cost <= t-n)
                profit.append(m*revenue)
            self.assertLessEqual(abs(r["start_margin"]-r["end_margin"]), r["max_margin_drift"])
            self.assertEqual(profit[1]-profit[0], r["change_twdm"])

    def test_continuous_certificates_against_blind_review(self):
        data = loss.compute()
        count = 0
        for line in (HERE/"review/first.txt").read_text().splitlines():
            if "| nonnegative, then losses |" not in line:
                continue
            name, _, drift, _, nlo, nhi, lo, hi = line.split(" | ")
            name = "outer" if name == "wide" else name
            ref = filterrow(OUT["frontier"], scope=name, max_margin_drift=F(drift))
            for key, nval, other in (("lower", nlo, lo), ("upper", nhi, hi)):
                self.assertLessEqual(abs(ref[key+"_twdm"]-F(nval)), F("0.00000001"))
                val = filterrow(data["loss"], scope=name, max_margin_drift=F(drift),
                                bound=key)["change_twdm"]
                self.assertLessEqual(abs(F(other)-val), F("0.00000001"))
            count += 1
        self.assertEqual(count, 12)

    def test_interior_strict(self):
        r = filterrow(loss.compute()["loss"], scope="outer", max_margin_drift=0, bound="lower")
        x = r["start_sales_twdm"]
        c = G[2025]["tsmc_net_revenue_twdm"]-G[2025]["tsmc_operating_income_twdm"]
        for z in s.BANDS["outer"][1]:
            y = G[2025]["tsmc_net_revenue_twdm"]*z
            self.assertLess(r["change_twdm"], (1-c/y)*(y-x))
        self.assertLess(abs(r["end_sales_twdm"]**2-x*c), F(".00000001"))

    def test_equal_regional_loss(self):
        for row in loss.compute()["persistent"]:
            r = filterrow(OUT["geography"], start=row["start"], end=row["end"], region=row["region"])
            goal = r["global_change_eurm"]
            if row["feasible_common"]:
                self.assertEqual(goal, row["common_fraction_needed"]*r["block_change_eurm"])
            else:
                self.assertGreater(goal, r["block_change_eurm"])


class Substitution(unittest.TestCase):
    def test_full_block_accounting(self):
        for r in OUT["substitution"]:
            h, x, w, m = r["theta"], r["x"], r["reroute"], r["margin"]
            q, p, k = r["q"], r["premium"], r["fixed"] if r["q"] else 0
            # Financial transfers with final customer, all other supplier
            # shareholders, other factors/taxes, new supplier and outside buyer.
            price = [-r["incumbent_price_loss"], -r["rho"]*x, (1-h)*r["alpha"]*x,
                     x*(1-r["alpha"])]
            self.assertEqual(sum(price), 0)
            other = [-(1-h)*(1-w)*m, -(1-w)*(100-m), -100*w]
            self.assertEqual(-r["outage_loss"] + 100+r["lost"] + sum(other), 0)
            self.assertEqual(-r["part_switch_loss"] + (1-q)*sum(price[1:])
                             + q*(100+p+sum(other)) + k, 0)
            self.assertEqual(-r["part_restore_loss"] + (1-q)*(100+r["lost"])
                             + q*(100+p) + sum(other)+k, 0)

    def test_full_grid(self):
        for r in OUT["substitution"]:
            q = r["q"]
            if not q:
                self.assertIsNone(r["switch_premium_cutoff"])
                self.assertEqual(r["switch_advantage"], 0)
                self.assertEqual(r["restore_advantage"], 0)
            else:
                self.assertEqual(r["choose_switch"], r["premium"] < r["switch_premium_cutoff"])
                self.assertEqual(r["restore_advantage"], q*(r["lost"]-r["premium"])-r["fixed"])

    def test_indifference(self):
        arg = dict(x=F(10), theta=s.RATE, margin=F(10), reroute=F(0),
                   rho=F(0), alpha=F(1), q=F(".5"), fixed=F(1))
        for beta in (F(0), F(".5")):
            k = s.block(**arg, premium=F(0), alt_pass=beta)["switch_premium_cutoff"]
            self.assertEqual(s.block(**arg, premium=k, alt_pass=beta)["choose_switch"], 0)
            self.assertEqual(s.block(**arg, premium=k-F(".0001"), alt_pass=beta)["choose_switch"], 1)
        self.assertIsNone(s.block(**arg, premium=F(6), alt_pass=F(1))["switch_premium_cutoff"])

    def test_ownership_reversal(self):
        arg = dict(x=F(10), margin=F(10), reroute=F(0), rho=F(0),
                   alpha=F(1), q=F(1), fixed=F(0), premium=F(6))
        no = s.block(**arg, theta=F(0))
        own = s.block(**arg, theta=s.RATE)
        self.assertGreater(no["switch_advantage"], 0)
        self.assertLess(own["switch_advantage"], 0)
        self.assertGreater(own["outage_loss"], no["outage_loss"])
        self.assertEqual(own["restore_advantage"], no["restore_advantage"])

    def test_invalid_block(self):
        for q in (F(-1), F(2)):
            with self.assertRaises(ValueError):
                s.block(F(1), F(1), F(0), F(1), F(0), F(0), F(0), q, F(0))


if __name__ == "__main__":
    unittest.main()
