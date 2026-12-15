"""Adversarial and source-consistency checks for post-draft additions."""
from collections import Counter
from fractions import Fraction as Q
from itertools import product
import unittest

import certificate as cert
from review_checks import bank, population, routing, flow_extreme, literature


class Review(unittest.TestCase):
    def test_selection_boundary(self):
        # No pure excess payout in a region with zero selected/unselected weight.
        for r in cert.inputs():
            for group, frac in (("all", 1), ("all", 0), ("pair", 0)):
                arm = cert.solve(r, group, Q(frac), None, "edge", False)
                self.assertEqual([s["exact_bn"] for s in arm], [r.C*frac]*2)

    def test_proof_verifier_rejects_tampering(self):
        A = [[1, 1]]
        target = ([Q(1)], [Q(2), Q(3)])
        best, allocation, prices = cert.maximum(A, *target)
        self.assertEqual((best, allocation, prices), (3, [0, 1], [3]))
        for x, y, v in (([1, 1], prices, best), (allocation, [2], best),
                        (allocation, prices, best+1), ([-1, 2], prices, best)):
            with self.assertRaises(ValueError):
                cert.certify(A, *target, x, y, v)
        with self.assertRaises(cert.Infeasible):
            cert.maximum([[1], [1]], [1, 2], [0])
        with self.assertRaises(ArithmeticError):
            cert.maximum([[1, -1]], [0], [0, 1])

    def test_ceiling(self):
        for r in cert.inputs():
            floor, switch, high, total = cert.knots(r)
            with self.assertRaises(cert.Infeasible):
                cert.solve(r, "pair", Q(1, 10), floor-Q(1, 100), "below", False)
            with self.assertRaises(ValueError):
                cert.program(r, "pair", Q(1, 10), 99)
            for k in (floor+1, switch-1, switch+1, Q(500), high-1, high+1):
                ans = cert.solve(r, "pair", Q(1, 10), k, "extra")
                self.assertEqual([z["exact_bn"] for z in ans], [0, min(total, r.N*r.d*k)])
            # Conservative rounding-box result independent of corner monotonicity.
            # For any coherent assignment, even the cap floor implied by
            # national cash alone permits this worst exposure under the theorem.
            e = Q(".0005")
            conservative = 100*(r.d-e/5)*(1-(r.N+10*e)*(40*(r.l+3*e)+100*(r.m+e))/(r.C-10*e))/(r.t+e)
            self.assertGreater(conservative, 5)

    def test_finite_chain(self):
        # Small case checked by all possible rounded node paths.
        path = [Q(4), Q(7), Q(12), Q(21)]
        flows = [Q(4), Q(4), Q(9)]
        weights = [Q(1), Q(2), Q(3)]
        trial = []
        for offsets in product((Q(-1, 2), Q(0), Q(1, 2)), repeat=4):
            x = [p+h for p, h in zip(path, offsets)]
            increments = [b-a for a, b in zip(x, x[1:])]
            if all(abs(u-v) <= Q(1, 2) for u, v in zip(flows, increments)):
                trial.append(cert.dot(weights, increments))
        self.assertEqual(flow_extreme(path, flows, weights, False), min(trial))
        self.assertEqual(flow_extreme(path, flows, weights, True), max(trial))
        with self.assertRaises(ValueError):
            flow_extreme(path, [2, 10, 4], weights, True)
        for year in bank():
            self.assertGreater(Q(year["low_pct"]), 0)

    def test_assignment_and_population(self):
        observed, boundary, example, free = routing()
        self.assertEqual(Q(observed["change_low_m"]), Q("239.645"))
        self.assertEqual(Q(boundary["change_low_m"]), 0)
        self.assertEqual(Q(example["change_low_m"]), Q("-110.987"))
        self.assertEqual(Q(free["change_high_m"]), Q("35633.784"))
        counts, checks = population()
        self.assertEqual(Q(counts[1]["workers_low_m"]), Q("2.0465"))
        self.assertEqual(len(checks), 14)
        self.assertEqual(sum(Q(r["implied_control_weight_pct"]) for r in literature()), 100)

    def test_source_and_query_coverage(self):
        registry = cert.rows("sources.csv")
        ids = {row["id"] for row in registry}
        self.assertEqual(len(registry), len(ids))
        for file in ("survey", "checks", "bank_months", "bank_margins", "review_bank",
                     "income", "literature"):
            for row in cert.rows(file+".csv"):
                self.assertFalse(set(row["source"].split("+"))-ids)
        hits = Counter(x["query"] for x in cert.rows("review-hits.csv"))
        requests = cert.rows("review-searches.csv")
        self.assertEqual(sum(hits.values()), 43)
        self.assertEqual(len(requests), 12)
        for req in requests:
            self.assertEqual(hits[req["id"]], int(req["retained_headers"]))
        original = cert.rows("search_hits.csv")
        self.assertEqual(len({r["url"] for r in original}), 230)
        self.assertEqual(sum(int(r["new_distinct_urls"]) for r in cert.rows("searches.csv")), 230)


if __name__ == "__main__":
    unittest.main()
