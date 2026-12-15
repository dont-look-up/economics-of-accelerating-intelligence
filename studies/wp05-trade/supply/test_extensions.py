"""Post-review funding, precision and publication checks."""
from collections import Counter
import csv
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import re
import unittest

import cash
import exhibits
import financing
import loss
import precision
import supply as s

ROOT = Path(__file__).resolve().parent
COMPANIES = s.load("associate")
PRINCIPAL = cash.extra_rows()
FUNDS = financing.compute()
PRECISE = precision.compute()


def read(file):
    with (ROOT/file).open(encoding="utf8", newline="") as fp:
        return list(csv.DictReader(fp))


class Funding(unittest.TestCase):
    def test_cash_coverage_by_enumeration(self):
        # A tiny complete cash population, including unrelated receipts and
        # other draws, with all measures on an integer scale.
        for june, july, repaid, incl, net in product(range(1, 4), range(1, 5),
                                                    range(1, 7), (0, 1), (-2, -1)):
            available = repaid-incl*june
            feasible = [p+q for p in range(june+1) for q in range(july+1)
                        for r in range(available+1) for other in range(available+1)
                        if p+q+other-r == net]
            if not feasible:
                with self.assertRaises(ValueError):
                    financing.restrictions(june, july, repaid, net, incl)
                continue
            cap, left = financing.restrictions(june, july, repaid, net, incl)
            self.assertEqual(cap, max(feasible))
            self.assertEqual(left, june+july-max(feasible))
            self.assertEqual(set(feasible), set(range(max(feasible)+1)))

    def test_joint_rounding_and_whole_draws(self):
        z = financing.read("funding-lines.csv", "year")
        net = z["2025"]["loan_net_cash"]
        for row in FUNDS["coverage"]:
            flag = row["november_in_total"]
            bounds, assignments = [], []
            for a, b, c, d, e in product((-1, 1), (-1, 1), (0, 1), (-1, 1), (-1, 1)):
                p = PRINCIPAL[2025]["june_loan"]+a*financing.M
                q = PRINCIPAL[2025]["july_loan"]+b*financing.M
                early = (PRINCIPAL[2024]["repayment_inflow"]+c*s.H+
                         PRINCIPAL[2025]["repayment_inflow"]+d*s.H-flag*p)
                seen = net+e*s.Z
                bounds.append((min(early+seen, p+q), max(0, p+q-early-seen)))
                assignments.append({(i,j): early+seen-i*p-j*q for i,j in product((0,1), repeat=2)})
            self.assertEqual(max(z[0] for z in bounds), row["included_outer_hi_eurm"])
            self.assertEqual(min(z[1] for z in bounds), row["outside_outer_lo_eurm"])
            for choice in FUNDS["assignment"]:
                if flag != choice["november_in_total"]:
                    continue
                k = choice["june_in_column"], choice["july_in_column"]
                self.assertEqual(max(a[k] for a in assignments), choice["upper_slack_eurm"])
                self.assertEqual(choice["attainable"], choice["attainable_outer"])
                self.assertEqual(choice["attainable"], int(k[1] == 0 and k[0]*flag == 0))

    def test_residual_diagnostics(self):
        checks = {r["test"]: r for r in FUNDS["financing"]}
        for name in ["supplier_roll_forward", "prior_gross_vs_supplier_cash", "carrying_sum",
                     "supplier_attribution_vs_july", "supplier_noncurrent_order_prepayments_vs_july"]:
            self.assertTrue(checks[name]["exact"])
        self.assertTrue(checks["gross_balance_proxy"]["compatible"])
        november = checks["2025_November_draw_vs_book_plus_discount"]
        self.assertEqual(abs(november["difference_eurm"])-november["max_rounding_eurm"], F(".25"))
        prepaid, = FUNDS["prepaid"]
        self.assertLess(prepaid["outer_lo_pct"], prepaid["asml_share_pct"])
        self.assertLess(prepaid["asml_share_pct"], prepaid["outer_hi_pct"])

    def test_denominator_switch(self):
        before, after = COMPANIES[2024], COMPANIES[2025]
        ratio = before["recognized_income_eurm"]/before["purchases_eurm"]
        cutoff = after["recognized_income_eurm"]/ratio
        amount = after["purchases_eurm"]-cutoff
        self.assertEqual(exhibits.num(cutoff), "4,076.3")
        self.assertEqual(exhibits.num(amount), "330.6")
        self.assertGreater(amount, F("22.5"))  # A25 note 26 research funding scale
        self.assertLess(after["recognized_income_eurm"]/(cutoff+s.H), ratio)
        self.assertGreater(after["recognized_income_eurm"]/(cutoff-s.H), ratio)


class Precision(unittest.TestCase):
    def test_threshold_sign_and_units(self):
        detail = precision.read()
        for row in PRECISE["location"]:
            r = detail[row["year"]]
            y, t, us = r["tsmc_operating_income_twdm"], r["tsmc_net_revenue_twdm"], r["United States"]
            required = row["other_cost_for_half_twdm"]
            for direction in (-1, 0, 1):
                other = required+direction
                self.assertEqual(us-((t-y)-other), y/2+direction)
                self.assertTrue(0 <= t-y-other <= us)
                self.assertTrue(0 <= other <= t-us)
            for a, b, c in product((-s.H, s.H), repeat=3):
                boundary = t+a-(us+b)-(y+c)/2
                self.assertLessEqual(abs(boundary-required), row["radius_twdm"])
        self.assertGreater(F(6317), required+row["radius_twdm"])
        self.assertLess(F(6316), required-row["radius_twdm"])

    def test_revised_digits(self):
        self.assertEqual(len(PRECISE["precision"]), 12)
        for r in PRECISE["finer_bounds"]:
            if r["statistic"] == "income_floor_twdm":
                self.assertLessEqual(abs(r["difference"]), F(3, 2))
                continue
            scale = 100 if r["statistic"] == "min_margin_drift" else 1
            self.assertLess(abs(scale*r["difference"]), F(".001"))
            self.assertEqual(exhibits.num(r["summary"]*scale, 2),
                             exhibits.num(r["detail"]*scale, 2))


class Communication(unittest.TestCase):
    def test_screen_and_source_keys(self):
        register = (ROOT/"sources.md").read_text(encoding="utf8")
        retained = [r for r in read("screen.csv") if r["source_key"]]
        self.assertEqual(len(retained), 34)
        for doc in retained:
            self.assertIn("["+doc["source_key"]+",", register)
            self.assertIn("]("+doc["url"]+")", register)
        keys = {r["source_key"] for r in retained}
        for f in {r["file"] for r in read("schema.csv") if r["layer"] == "extract"}:
            for row in read(f):
                self.assertTrue(set(row["source"].split("+")) <= keys)
        for url in re.findall(r'\\href\{([^}]+)\}', (ROOT/"paper.tex").read_text()):
            self.assertIn(url.replace(r"\%", "%"), {r["url"] for r in retained})

    def test_map_and_files(self):
        rows = read("claims.csv")
        self.assertEqual(len(rows), len({r["claim_id"] for r in rows}))
        for row in rows:
            self.assertTrue(all(row.values()))
            for file in (row["implementation"]+" "+row["reproduction"]).split():
                self.assertTrue((ROOT/file).is_file(), file)
        for f in ROOT.glob("*.md"):
            for path in re.findall(r'\]\(([^)]+)\)', f.read_text(encoding="utf8")):
                if not path.startswith(("http", "#")):
                    self.assertTrue((ROOT/path).exists(), (f, path))

    def test_machine_dictionary(self):
        index = read("schema.csv")
        files = {r["file"] for r in index}
        self.assertEqual(len(files), 28)
        for f in files:
            contents = read(f)
            fields = [r for r in index if r["file"] == f]
            self.assertEqual(list(contents[0]), [r["column"] for r in fields])
            for r in fields:
                self.assertEqual(int(r["observed_missing"]),
                                 sum(c[r["column"]] == "" for c in contents))
                self.assertTrue(r["unit"])
        results = {r["file"] for r in index if r["layer"] == "result"}
        expected = [s.calculate(), cash.calculate_extra(), loss.compute(), FUNDS, PRECISE]
        self.assertEqual(Counter(k for g in expected for k in s.csv_outputs(g)),
                         Counter(results))
        self.assertEqual(sum(len(read(f)) for f in results), 418)
        self.assertEqual(results, {str(f.relative_to(ROOT)) for f in (ROOT/"results").glob("*.csv")})

    def test_all_generated_files(self):
        for g in (s.calculate(), cash.calculate_extra(), loss.compute(), FUNDS, PRECISE):
            s.publish(s.csv_outputs(g))
        files = exhibits.tables()
        self.assertEqual({str(f.relative_to(ROOT)) for f in (ROOT/"tables").glob("*.tex")}, set(files))
        s.publish(files)

    def test_paper_references(self):
        text = (ROOT/"paper.tex").read_text(encoding="utf8").replace(r"\%", "%")
        for token in ("7.54%", "39.35%", "48.94 percentage", "83.51 points", "26.70%",
                      "46.27%", "76.80%", "444", "70.129", "542.871", "541.2705", "74.42%",
                      "49.67%", "6.317", "319.9684", "4{,}076.3", "330.6", "689.854"):
            self.assertIn(token, text)
        self.assertEqual(text.count(r"\record{["), 14)
        self.assertEqual(text.count(r"\mt{"), 8)
        for file in exhibits.tables():
            self.assertIn("{"+Path(file).stem+"}", text.replace("tables/", "").replace(".tex}", "}"))
        german = (ROOT/"summary_de.md").read_text(encoding="utf8")
        for token in ("7,54", "39,35", "48,94", "60,73", "83,51", "26,70", "76,80",
                      "70,129", "542,871", "74,42", "49,67"):
            self.assertIn(token, german)


if __name__ == "__main__":
    unittest.main()
