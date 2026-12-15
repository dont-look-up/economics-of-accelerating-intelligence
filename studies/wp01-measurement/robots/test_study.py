"""New integration checks. Run via python3 -B replicate.py."""
from collections import Counter
from fractions import Fraction as F
import hashlib
from itertools import combinations, permutations, product
import json
import os
from pathlib import Path
import random
import tempfile
import unittest

from analysis import HERE, csvrows, sign, RATES
from audit import reconstruct
import comparisons as c
import recover
import report


def sorted_possible(bounds, groups):
    """Independent exact grid for integer-endpoint intervals and ties."""
    scale = len(bounds) + 1
    prev = min(l for l, h in bounds) * scale - 1
    for g in groups:
        prev = max(prev + 1, max(scale * bounds[i][0] for i in g))
        if prev > min(scale * bounds[i][1] for i in g):
            return False
    return True


class Audit(unittest.TestCase):
    def test_locked_records(self):
        for file in HERE.glob("*.sha256"):
            for line in file.read_text().splitlines():
                digest, name = line.split()
                self.assertEqual(digest, hashlib.sha256((HERE / name).read_bytes()).hexdigest(), name)

    def test_strict_by_enumeration(self):
        rng = random.Random(841239)
        for i in range(28):
            n = 1 + i % 7
            b = [(x, x + rng.randint(1, 6)) for x in rng.choices(range(5), k=n)]
            x = rng.choices(range(5), k=n)
            w = rng.choices(range(1, 11), k=n)
            score = lambda p: sum(w[j]*w[k]*sign(x[k]-x[j]) for j, k in combinations(p, 2))
            options = [score(p) for p in permutations(range(n)) if sorted_possible(b, [(j,) for j in p])]
            results = c.extremes(x, w, c.edges(b))
            self.assertEqual([r[0] for r in results], [min(options), max(options)])
            for value, order in results:
                self.assertTrue(sorted_possible(b, [(j,) for j in order]))
                self.assertEqual(score(order), value)

    def test_tied_orders_exhaustive(self):
        for bounds in [[(0, 2), (2, 3), (1, 4), (2, 5), (0, 1 + 1)],
                       [(1, 6), (6, 9), (3, 7), (6, 7), (2, 9)]]:
            n = len(bounds)
            for ref in ([4, 0, 3, 2, 1], [1, 2, 0, 3, 4], [2, 0, 4, 3, 1]):
                for w in ([1, 1, 1, 1, 1], [1, 10, 8, 2, 3]):
                    values = []
                    for rank in product(range(n), repeat=n):
                        if set(rank) != set(range(max(rank) + 1)):
                            continue
                        groups = [[i for i in range(n) if rank[i] == j] for j in range(max(rank)+1)]
                        if sorted_possible(bounds, groups):
                            values.append(sum(w[j]*w[i]*sign((ref[i]-ref[j])*(rank[i]-rank[j]))
                                              for i, j in combinations(range(n), 2)))
                    results = c.endpoint_scores(ref, w, bounds)
                    self.assertEqual([v for v, trace in results], [min(values), max(values)])
                    for _, trace in results:
                        self.assertTrue(sorted_possible(bounds, trace))

    def test_adding_up_and_hierarchy(self):
        data, e = c.panel_data("broad")
        check = csvrows("audit/hierarchy.csv")
        self.assertEqual(len(check), 21)
        raw = {r["code"]: r for r in csvrows("manufacturing_totals.csv")}
        self.assertEqual(set(raw), {r["prefix"] for r in check})
        codes = [k for r in check for k in r["oes"].split()]
        self.assertEqual(len(set(codes)), len(codes))
        self.assertEqual(len(codes), 69)
        self.assertEqual(set(e), {r["group"] for r in check})
        for k in e:
            self.assertEqual(e[k]["oes_jobs"], sum(int(r["sum_units"]) for r in check if r["group"] == k))
        for r in check:
            self.assertEqual(raw[r["prefix"]]["all_occupations"], r["jobs"])
            self.assertLessEqual(abs(int(r["sum_units"]) - int(r["jobs"])), 5 * (1 + len(r["oes"].split())))
        for tech, b in data.items():
            self.assertEqual(sum(r["companies"] for r in b.values()), 206907)
            for r in b.values():
                for value in c.rounding(r):
                    lower = sum(max(F(0), r[k] - F(".05")) for k in RATES if k != "used")
                    upper = sum(r[k] + F(".05") for k in RATES if k != "used")
                    self.assertLessEqual(lower + value, 100)
                    self.assertGreaterEqual(upper + value, 100)
        self.assertEqual(sum(v["matched_jobs"] for v in e.values()), 10139140)
        self.assertEqual(Counter(r["round_order_fixed"] for r in csvrows("audit/ability_rounding.csv")),
                         {"1": 306})

    def test_reconstruction(self):
        data = json.loads((HERE / "audit/reconstruction.json").read_text())
        for r in csvrows("tables/association.csv"):
            t = r["tech"]
            scope = {"all":"all", "across":"between", "manufacturing":"M", "services":"S"}[r["scope"]]
            if int(r["company_weights"]):
                if scope != "all":
                    continue
                x = data[t]["weighted"]
            else:
                x = data[t]["primary"][scope]
            self.assertEqual([x[k] for k in ("C", "D", "T")],
                             [int(r[k]) for k in ("concordant", "discordant", "tied")])
            self.assertAlmostEqual(x["tau"], float(r["tau_b"]), places=8)

    def test_orders_and_strict_comparison(self):
        old = csvrows("tables/strict_ranges.csv")
        checks = 0
        for r in csvrows("audit/bounds.csv"):
            panel, tech, metric = (r[k] for k in ("panel", "tech", "metric"))
            data, e = c.panel_data(panel)
            b = data[tech]
            weights = {k: b[k]["companies"] if metric == "companies" else 1 for k in e}
            for end in ("low", "high"):
                order = r[end + "_order"].split()
                self.assertEqual(sorted(order), sorted(e))
                if r["case"] == "occupation":
                    ref = {k: b[k]["used"] for k in e}
                    for k in e:
                        self.assertTrue(e[k][tech + "_forced_below"] <= set(order[:order.index(k)]))
                else:
                    ref = {k: v[tech + "_rank"] for k, v in e.items()}
                    values = list(map(F, r[end + "_use"].split()))
                    self.assertEqual(len(values), len(e))
                    self.assertTrue(all(i < j for i, j in combinations(values, 2)))
                    for k, value in zip(order, values):
                        q = F(r["level"])
                        if r["case"].startswith("unknown"):
                            self.assertTrue(b[k]["used"] <= value <= b[k]["used"] + b[k]["unknown"] * q)
                        else:
                            lo, hi = c.rounding(b[k])
                            self.assertTrue(max(0, lo-q) <= value <= min(100, hi+q))
                total = sum(weights[i]*weights[j]*sign(ref[j]-ref[i]) for i, j in combinations(order, 2))
                self.assertEqual(total, int(r[end+"_score"]))
            if panel == "detail" and metric == "pairs" and r["case"].startswith("unknown"):
                matched, = [a for a in old if a["technology"] == tech and a["cap"] == r["level"]]
                self.assertAlmostEqual(float(r["low"]), float(matched["min_tau"]))
                self.assertAlmostEqual(float(r["high"]), float(matched["max_tau"]))
                checks += 1
        self.assertEqual(checks, 14)

    def test_label_decomposition(self):
        for panel in c.PANELS:
            data, e = c.panel_data(panel)
            for metric in c.WEIGHTS:
                def signed(index, use):
                    return sum(sign(e[j][index+"_rank"] - e[i][index+"_rank"])
                               * sign(data[use][j]["used"] - data[use][i]["used"])
                               * (1 if metric == "pairs" else data[use][i]["companies"]*data[use][j]["companies"])
                               for i, j in combinations(e, 2))
                adv = signed("ai", "ai") + signed("robots", "robots") - signed("ai", "robots") - signed("robots", "ai")
                row, = [r for r in csvrows("audit/labels.csv") if r["panel"]==panel and r["metric"]==metric
                        and r["stratum"] == "all"]
                self.assertEqual(int(row["advantage"]), adv)

    def test_published_inputs(self):
        m = {r["item"]:F(r["value"]) for r in csvrows("marginals.csv")}
        for r in csvrows("published.csv"):
            if r["source"] == "R11":
                key = "employment" if r["column"] == "1" else "average_weekly_hours"
                self.assertEqual(m[key], F(r["coef"]))
                self.assertEqual(m[key+"_se"], F(r["se"]))
        values = list(report.covariances())
        self.assertEqual([r["sum"] for r in values], [.25,.015,.0084,.0084])
        self.assertTrue(all(r["ratio_ceiling"] < .61 for r in values))
        self.assertAlmostEqual(values[2]["rho_implied"], -.71023, places=5)
        self.assertAlmostEqual(values[3]["rho_implied"], .40217, places=5)
        self.assertEqual(len(csvrows("audit/search-results.csv")), 120)
        self.assertEqual(sum(int(r["returned_blocks"]) for r in csvrows("audit/searches.csv")), 120)

    def test_new_outputs(self):
        with tempfile.TemporaryDirectory(dir=HERE) as folder:
            out = Path(folder)
            reconstruct.run(out)
            c.export(out)
            report.export(out)
            self.assertEqual(len(list(out.iterdir())), 13)
            for file in out.iterdir():
                self.assertEqual(file.read_bytes(), (HERE/"audit"/file.name).read_bytes(), file.name)

    @unittest.skipUnless(os.getenv("ROBOT_INPUTS"), "Set ROBOT_INPUTS for raw-file checks.")
    def test_secondary_parser(self):
        with tempfile.TemporaryDirectory(dir=HERE) as folder:
            out = Path(folder)
            recover.calculate(Path(os.environ["ROBOT_INPUTS"]), out)
            self.assertEqual(len(list(out.iterdir())), 3)
            for file in out.iterdir():
                self.assertEqual(file.read_bytes(), (HERE/"audit"/file.name).read_bytes(), file.name)
