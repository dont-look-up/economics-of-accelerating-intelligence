"""Independent constructive checks of the released-margin bounds. No external library."""
from fractions import Fraction as Q
import unittest
import compute as model

Z = Q(0)
MIN = (Z, Z, Q(40), Q(100))
MAX = (Z, Q(40), Q(100), Q(250))


def exact(r):
    return {k: Q(v) for k, v in r.items() if k not in ("source", "status", "year")}


def dot(x, y):
    return sum(i * j for i, j in zip(x, y))


def fill(group, mass):
    """Cheapest bins first. Does not use either formula in the manuscript."""
    out, left = [], []
    for available in group:
        take = min(mass, available)
        out.append(take)
        left.append(available - take)
        mass -= take
    if mass != 0:
        raise ValueError("Infeasible mass")
    return out, left


class Checks(unittest.TestCase):
    def assertNear(self, x, y, tol=1e-9):
        self.assertLessEqual(abs(float(x) - float(y)), tol)

    def test_sorted_extrema_and_feasible_witnesses(self):
        """Construct distributions with all foreign non-Asian weights in the top band."""
        for raw, target in zip(model.read("survey.csv"), model.survey()):
            r = exact(raw)
            n = r["workers_m"]
            a, s, u, z, b, t = (r[k + "_pct"] / 100 for k in
                                ("asia", "saudi", "uae", "no_cash", "mid", "top"))
            o = 1 - a
            outside = (r["cash_bn"] - r["asia_cash_bn"]) / n
            inside = r["asia_cash_bn"] / n
            bins = (z, 1 - z - b - t, b, t - o)
            self.assertEqual(sum(bins), a)
            self.assertGreater(min(bins), 0)
            self.assertTrue(100 < outside / o < 250)
            self.assertTrue(dot(bins, MIN) < inside < dot(bins, MAX))
            # At any endpoint the group assigned its infimum can have zero
            # on the low-positive cell only as a limit. The top cell in
            # the other group has slack to finance an epsilon perturbation.
            for h in (s, u, s + u):
                for x in (h, h / 10):
                    lo, hi = model.within_asia(target, float(x))
                    for mass, baseline in ((x, lo), (a - x, float(n * inside) - hi)):
                        small, big = fill(bins, mass)
                        self.assertEqual(sum(small), mass)
                        self.assertEqual(sum(big), a - mass)
                        cost = dot(small, MIN)
                        self.assertNear(cost * n, baseline)
                        self.assertGreater(big[-1], 0)
                        slack = inside - cost - dot(big, MIN)
                        self.assertGreater(slack, 0)
                        prices = list(MIN)
                        prices[-1] += slack / big[-1]
                        self.assertEqual(dot(big, prices) + cost, inside)
                        self.assertEqual(n * (dot(big, prices) + cost + outside), r["cash_bn"])
                d = h / 10
                # Zero loss uses only the zero band. For the capped upper,
                # allocate the entire affected subset 250 each, then fill
                # the remaining cells by interpolation strictly inside limits.
                self.assertLess(d, z)
                self.assertLess(d, bins[-1])
                for j in (0, 3):
                    remaining = list(bins)
                    remaining[j] -= d
                    cost = d * MAX[j]
                    ratio = (inside - cost - dot(remaining, MIN)) / (
                        dot(remaining, MAX) - dot(remaining, MIN))
                    self.assertTrue(0 < ratio < 1)
                    price = [x + ratio * (y - x) for x, y in zip(MIN, MAX)]
                    self.assertEqual(dot(remaining, price) + cost, inside)
                    self.assertEqual(n * (inside + outside), r["cash_bn"])
            # National extreme uses half of affected mass in each region's
            # top cell. Equality of the remaining mass times its bin floors
            # proves the numerical optimum, and both regions can pay the cap.
            d = Q(1, 20)
            self.assertLess(2 * d, z)
            self.assertLess(d, min(o, bins[-1]))
            remaining_asia = (*bins[:-1], bins[-1] - d)
            remain_o = (o - d) * 100
            floor_asia = dot(remaining_asia, MIN)
            self.assertGreater(inside - floor_asia, 250 * d)
            self.assertGreater(outside - remain_o, 250 * d)
            self.assertLess(inside - 250 * d, dot(remaining_asia, MAX))
            self.assertLess(outside - 250 * d, (o - d) * 250)
            self.assertNear(model.nationwide(target, .1)[1],
                            (inside + outside - remain_o - floor_asia) * n)

    def test_order_statistics_on_all_breaks(self):
        for raw, target in zip(model.read("survey.csv"), model.survey()):
            r = exact(raw)
            z, b, t = (r[k + "_pct"] / 100 for k in ("no_cash", "mid", "top"))
            bins = (z, 1 - z - b - t, b, t)
            for i in range(1001):
                group, rest = fill(bins, Q(i, 1000))
                self.assertNear(model.cash_floor(target, i / 1000),
                                dot(group, MIN) * r["workers_m"])
                self.assertEqual(sum(group) + sum(rest), 1)

    def test_endpoints_and_recovery(self):
        for r in model.survey():
            for f, max_mass, total in ((model.nationwide, 1, r["cash_bn"]),
                                        (model.within_asia, model.shares(r)[0], r["asia_cash_bn"])):
                self.assertEqual(f(r, 0), (0, 0))
                self.assertEqual(f(r, max_mass), (total, total))
                with self.assertRaises(ValueError):
                    f(r, max_mass + .01)
            rows = model.exposure(r)
            for zero, half in zip(rows[::2], rows[1::2]):
                for k in ("equal_lo_bn", "equal_hi_bn", "sorted_hi_bn", "capped_hi_bn"):
                    self.assertNear(zero[k], 2 * half[k])
                self.assertLessEqual(zero["capped_hi_bn"], zero["sorted_hi_bn"])
                self.assertNear(zero["capped_hi_bn"], zero["affected_k"] * .25)
                self.assertEqual(zero["sorted_lo_bn"], 0)
                self.assertLessEqual(zero["equal_hi_bn"], zero["sorted_hi_bn"])
                self.assertNear(model.loss(zero["sorted_hi_bn"], 1), 0)
            self.assertEqual(rows[0]["base_lo_bn"], rows[2]["base_lo_bn"])
            self.assertGreater(rows[4]["base_lo_bn"], 0)

    def test_survey_identities_and_rounding(self):
        rs = model.survey()
        checks = {(r["variable"], r["year"]): float(r["value"]) for r in model.read("checks.csv")}
        for r in rs:
            yr = r["year"]
            self.assertNear(100 * r["asia_cash_bn"] / r["cash_bn"], checks["asia_cash_share", yr],
                            .005 if yr == "2024" else .05)
            self.assertNear(100 * r["bank_mode_bn"] / r["cash_bn"], checks["bank_mode_share", yr], .05)
            for x in model.pairs([r, r]):
                self.assertNear(x["count_effect_bn"], 0)
                self.assertNear(x["mean_effect_bn"], 0)
        self.assertNear(1000 * (rs[1]["workers_m"] - rs[0]["workers_m"]),
                        checks["survey_worker_change", "2025"], 10)
        a, s, u, *_ = model.shares(rs[1])
        service = checks["service_and_sales", "2025"] / 100
        self.assertLess(service + s + u, 1)
        self.assertGreater(service, .1 * (s + u))
        d = model.pairs(rs)
        self.assertNear(d[0]["delta_bn"], d[2]["delta_bn"] + d[3]["delta_bn"])
        for row in d:
            self.assertNear(row["count_effect_bn"] + row["mean_effect_bn"], row["delta_bn"])
        self.assertNear(model.components(rs)[1]["delta"], d[0]["delta_bn"])

    def test_bank_index(self):
        months, windows = model.monthly()
        for w in windows:
            block = [x for x in months if x["year"] == w["year"]]
            self.assertNear(sum(x["weight"] for x in block), 1)
            self.assertNear(sum(x["weight"] * x["real_growth_pct"] for x in block), w["matched_pct"])
            self.assertNear((100 + w["matched_pct"]) * (100 - w["break_even_net_loss_pct"]), 10000)
            self.assertTrue(w["corner_lo_pct"] < w["matched_pct"] < w["corner_hi_pct"])
        self.assertLess(windows[0]["one_pct_loss_pct"], 0)
        self.assertGreater(windows[1]["one_pct_loss_pct"], 0)
        annual = {x["source"]: x for x in model.ledger()}
        for k in ("old_usd_m", "new_usd_m", "delta_usd_m", "new_share_pct", "change_share_pct"):
            self.assertNear(annual["total"][k], sum(annual[j][k] for j in ("saudi", "uae", "usa", "other")))
            self.assertNear(annual["total"][k] - annual["usa"][k], annual["ex_usa"][k])

    def test_literature(self):
        results, groups = model.literature()
        lo, avg, hi = groups
        self.assertNear(lo["control_weight"] + hi["control_weight"], 1)
        self.assertNear(sum(g["control_weight"] * g["lost_pct"] for g in (lo, hi)), avg["lost_pct"])
        self.assertTrue(lo["lost_pct"] < avg["lost_pct"] < hi["lost_pct"])
        for g in groups:
            self.assertNear((100 - g["lost_pct"]) * (100 + g["breakeven_survivor_gain_pct"]), 10000)
        self.assertTrue(results[2]["lower95"] < 0 < results[2]["upper95"])


if __name__ == "__main__":
    unittest.main()
