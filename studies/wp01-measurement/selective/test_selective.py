"""Independent finite enumerations, structural identities and source checks."""
import csv
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import comb, expm1, inf, log
import unittest

import analysis as a
import bridge as b
import pairing as p
import supplement as s
import trial as t
import verify_source as v


def labels(n, h):
    for one in combinations(range(n), h):
        yield tuple(int(i in one) for i in range(n))


def maxima(n, h):
    for seq in labels(n, h):
        u = [h*j-n*sum(seq[:j]) for j in range(n+1)]
        yield max(map(abs, u)), max(u)


def brute(x, y, pct=20, cap=240):
    """Enumerate all pairings, including unequal empirical masses."""
    from math import lcm
    m = lcm(len(x), len(y))
    xx = x*(m//len(x))
    distribution = defaultdict_list()
    for yy in set(permutations(y*(m//len(y)))):
        count = sum((yy[i] < xx[i] if pct == 0 else
                     F(yy[i], xx[i]) <= 1-F(pct, 100)) for i in range(m))
        savings = [min(cap, u)-min(cap, w) for u, w in zip(xx, yy)]
        distribution["share"].append(F(count, m))
        distribution["gain"].append(F(sum(max(0, z) for z in savings), m))
        distribution["loss"].append(F(sum(max(0, -z) for z in savings), m))
        distribution["net"].append(F(sum(savings), m))
    return {k+"_"+end: f(vv) for k, vv in distribution.items()
            for end, f in (("lo", min), ("hi", max))}


def defaultdict_list():
    return {"share": [], "gain": [], "loss": [], "net": []}


class Pairing(unittest.TestCase):
    def test_equal(self):
        for x in ([1, 4, 5], [2, 2, 4], [3, 3, 3]):
            for y in ([2, 3, 4], [1, 5, 5]):
                for pct in (0, 20, 30):
                    self.assertEqual(p.envelope(x, x, y, y, pct, 4),
                                     brute(x, y, pct, 4))

    def test_unequal(self):
        for x, y in [([1, 5], [1, 4, 8]), ([1, 5, 8], [1, 4])]:
            self.assertEqual(p.envelope(x, x, y, y), brute(x, y))

    def test_exact_ties(self):
        self.assertTrue(p.favorable(F(5, 3), F(4, 3), 20))
        self.assertFalse(p.favorable(7, 7, 0))
        self.assertFalse(p.favorable(0, 0, 20))

    def test_invalid(self):
        for pair in [([], [1]), ([1], [])]:
            with self.assertRaises(ValueError):
                p.max_event(*pair, 20, True)
        with self.assertRaises(ValueError):
            p.envelope([3], [2], [4], [4])

    def test_intervals(self):
        regions = [brute([x, 2], [y, 1]) for x in range(1, 7) for y in range(1, 8)]
        both = p.envelope([1, 2], [6, 2], [1, 1], [7, 1])
        for k in both:
            f = min if k.endswith("_lo") else max
            self.assertEqual(both[k], f(vv[k] for vv in regions))

    def test_unbounded(self):
        z = p.envelope([5], [inf], [4], [inf], 20, inf)
        self.assertEqual(z["share_lo"], 0)
        self.assertEqual(z["share_hi"], 1)
        self.assertEqual(z["gain_hi"], inf)
        self.assertEqual(z["net_lo"], -inf)

    def test_population_pair_within(self):
        for x in product((3, 7), repeat=3):
            for y in product((3, 7), repeat=3):
                actual = F(sum(t1 < t0 for t0, t1 in zip(x, y)), 3)
                z = p.envelope(x, x, y, y)
                self.assertLessEqual(z["share_lo"], actual)
                self.assertLessEqual(actual, z["share_hi"])

    def test_monotonic(self):
        x, y = [9, 35, 71], [2, 26]
        r = [p.envelope(x, x, y, y, k, 5+k) for k in (0, 10, 20, 30)]
        for z, w in zip(r, r[1:]):
            for end in ("lo", "hi"):
                self.assertGreaterEqual(z["share_"+end], w["share_"+end])
                self.assertLessEqual(z["gain_"+end], w["gain_"+end])


class Bridge(unittest.TestCase):
    def test_exhaustive_paths(self):
        for n in range(1, 10):
            for h in range(n+1):
                mx = list(maxima(n, h))
                for d in range(-1, h*(n-h)+1):
                    self.assertEqual(b.paths(n, h, d), sum(x <= d for x, _ in mx))
                    self.assertEqual(s.ucount(n, h, d), sum(y <= d for _, y in mx))

    def test_path_quantile(self):
        for n in (6, 9, 10):
            for h in range(n+1):
                mx = list(maxima(n, h))
                for inv in (2, 15, 120):
                    i = b.ceildiv(len(mx)*(inv-1), inv)-1
                    self.assertEqual(b.critical(n, h, inv), sorted(mx)[i][0])
                for eps in (0, 10, 50):
                    i = b.ceildiv(len(mx)*(1000-eps), 1000)-1
                    self.assertEqual(s.uquantile(n, h, eps), sorted(y for _, y in mx)[i])

    def test_assignment_coverage(self):
        """Enumerate fair labels and unknown block labels sorted by true outcome."""
        for n, k in [(6, 0), (7, 2), (7, 3)]:
            m = n-k
            for blockpos in combinations(range(n), k):
                for arbitrary in product((0, 1), repeat=k):
                    for h in range(m+1):
                        a_count = h+sum(arbitrary)
                        valid = 0
                        for fair in labels(m, h):
                            r = list(fair)
                            for i, val in zip(blockpos, arbitrary):
                                r.insert(i, val)
                            selected = [i+1 for i in range(n) if r[i]]
                            lo, hi = b.quantiles(n, k, selected, selected, n,
                                                 inv_alpha=5)
                            valid += all(lo[i] <= i+1 <= hi[i] for i in range(n))
                        self.assertGreaterEqual(5*valid, 4*comb(m, h))

    def test_zeros_and_ties(self):
        lo, hi = b.quantiles(8, 2, [0, 2, 2, 3], [0, 2, 3, 5], 6, zeros=3)
        self.assertEqual(hi[:3], [0, 0, 0])
        self.assertTrue(all(0 <= u <= w <= 6 for u, w in zip(lo, hi)))

    def test_full_arm(self):
        lo, hi = b.quantiles(3, 0, [1, 2, 3], [1, 2, 3])
        self.assertEqual(lo, hi)

    def test_relaxation(self):
        true = [1, 4, 4, 7]
        p0, p1 = b.quantiles(6, 1, true, true)
        i0, i1 = b.quantiles(6, 1, [1, 2, 4, 7], [2, 4, 4, inf])
        self.assertTrue(all(x <= y <= z <= w for x, y, z, w in zip(i0, p0, p1, i1)))


class Supplement(unittest.TestCase):
    def test_hypergeometric(self):
        for n in range(2, 9):
            for h in range(n+1):
                for r in range(n+1):
                    counts = Counter(sum(vv[:r]) for vv in labels(n, h))
                    self.assertEqual(s.hyper_counts(n, h, r),
                                     [counts[i] for i in range(min(h, r)+1)])

    def test_all_51_splits(self):
        for n, h in [(7, 3), (11, 6), (14, 5)]:
            u = sorted(y for _, y in maxima(n, h))
            for r in range(n+1):
                k = sorted(sum(vv[:r]) for vv in labels(n, h))
                vals = [u[b.ceildiv(len(u)*(1000-q), 1000)-1]+
                        (n-h)*k[b.ceildiv(len(k)*(950+q), 1000)-1]
                        for q in range(51)]
                self.assertEqual(min(vals), s.directional_critical(n, h, r)[0])

    def test_score_floor(self):
        x, y = [3, 3, 8, 10, 11], [2, 7, 7, 12]
        for count in range(4):
            for g in range(count+1):
                scores = [s.observed_score(a0, a1)
                          for a0 in combinations(x, len(x)-count+g)
                          for a1 in combinations(y, len(y)-g)]
                self.assertEqual(min(scores), s.score_floor(x, y, count, g))

    def test_directional_coverage(self):
        x = [2, 2, 5, 6, 7, 9, 13, 20, 25, 30]
        for h in (3, 5, 7):
            for y in (x, sorted(x, reverse=True), [1]*10, [6]*10, [30]*10):
                failures = sum(u < w for u, w in zip(x, y))
                invalid = 0
                for z in labels(10, h):
                    d = s.observed_score([u for u, a0 in zip(x, z) if not a0],
                                         [w for w, a1 in zip(y, z) if a1])
                    invalid += s.invert(10, h, d)["min_failures"] > failures
                self.assertLessEqual(20*invalid, comb(10, h))

    def test_null_calibration_enumeration(self):
        for values in ([4, 4, 5, 5], [1, 2, 4, 5, 8, 10], [1, 1, 1, 2, 4, 5, 7]):
            for h in range(1, len(values)):
                hist = Counter()
                for mask in labels(len(values), h):
                    x = [v0 for v0, a0 in zip(values, mask) if not a0]
                    y = [v1 for v1, a1 in zip(values, mask) if a1]
                    hist[1-p.max_event(x, y, 20, False)] += 1
                self.assertEqual(s.null_peaks(values, h), dict(hist))


def table(name):
    with (a.TABLES/(name+".csv")).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


class Structural(unittest.TestCase):
    @staticmethod
    def synthetic():
        return [t.Issue(i//4, i, F(10), F(7 if i % 4 < 2 else 9),
                        i % 2, F(i+1), F(0)) for i in range(8)]

    def test_forecast(self):
        s0 = self.synthetic()[0]
        self.assertTrue(s0._replace(f1=F(8)).eligible())
        self.assertFalse(s0._replace(f1=None).eligible())
        self.assertFalse(s0._replace(f1=F(81, 10)).eligible())

    def test_rule(self):
        s0 = self.synthetic()
        y = t.totals(s0)
        value = a.policy(s0, y, y)
        self.assertEqual(value["vs_never_lo"], F(-1, 2))
        self.assertEqual(value["vs_always_hi"], F(1, 2))
        self.assertEqual(value["vs_never_std_hi"], F(-1, 2))
        self.assertEqual(value["cost_limit_hi"], -1)

    def test_conditional_omission(self):
        s0 = self.synthetic()[1:]
        y = t.totals(s0)
        val = a.conditional(s0, y, y, "developer_rule")
        self.assertEqual(val["omitted_n"], 1)
        self.assertEqual(val["overlap_n"], 6)
        self.assertLessEqual(val["outer_share_lo"], val["share_lo"])
        self.assertGreaterEqual(val["outer_gain_hi"], val["gain_hi"])

    def test_tighter_zeros(self):
        for seq in labels(7, 3):
            val = [0, 0, 0, 1, 2, 2, 4]
            selected = [u for u, z in zip(val, seq) if z]
            # A split may be outside its nominal band. Check containment
            # whenever the actual path is in the band.
            d = b.critical(7, 3)
            if max(abs(7*sum(seq[:j])-3*j) for j in range(8)) > d:
                continue
            lo, hi = b.quantiles(7, 0, selected, selected, 5, 3, all_zeros=True)
            self.assertTrue(all(l <= u <= h for l, u, h in zip(lo, val, hi)))

    def test_reference_rule_hull(self):
        s0 = self.synthetic()
        y = t.totals(s0)
        free = b.project(s0, y, y, 2)
        for split in range(3):
            fixed = b.project(s0, y, y, 2, split=split, all_zeros=True)
            for k in fixed:
                if k.endswith("lo"):
                    self.assertLessEqual(free[k], fixed[k])
                else:
                    self.assertGreaterEqual(free[k], fixed[k])

    def test_negative(self):
        with self.assertRaises(ValueError):
            v.check(b"changed")
        with self.assertRaises(ValueError):
            b.maps(10, 7, 1, arbitrary_in_arm=2)
        with self.assertRaises(ValueError):
            b.critical(100, -3)

    def test_release_identity(self):
        v.validate_design()
        self.assertEqual(v.pin()["bytes_utf8"], "8819")

    def test_asymmetric_missing(self):
        r = self.synthetic()
        r[0] = r[0]._replace(review=None)
        r[3] = r[3]._replace(review=None)
        lower, upper = a.times(r, "unbounded")
        value = a.policy(r, lower, upper)
        self.assertGreater(value["vs_never_hi"], value["vs_never_lo"])
        self.assertGreater(value["vs_always_hi"], value["vs_always_lo"])

    def test_stress(self):
        x = {"gain_lo": F(0), "share_hi": F(1, 2), "net_lo": F(-5)}
        answer = a.widening(x, 2, 1)
        self.assertEqual(answer["share_hi"], F(2, 3))
        self.assertEqual(answer["net_lo"], F(-250, 3))


class PublishedTables(unittest.TestCase):
    """All tests here also run without the provider CSV."""

    def test_gates(self):
        targets = table("replication")
        self.assertEqual(len(targets), 7)
        for r in targets:
            self.assertLessEqual(abs(float(r["recovered"])-float(r["displayed"])),
                                 float(r["tolerance"]))

    def test_level_ratio(self):
        for r in table("regressions"):
            self.assertAlmostEqual(float(r["raw_ratio"]),
                                   float(r["mean_1"])/float(r["mean_0"])-1, places=8)
            self.assertAlmostEqual(float(r["log_transform"]),
                                   expm1(float(r["beta"])), places=8)

    def test_witnesses(self):
        for r in table("witness_cuts"):
            x = int(r["control_at_most"])/int(r["control_n"])
            y = int(r["permission_at_most"])/int(r["permission_n"])
            self.assertAlmostEqual(1-x+y, float(r["incidence_upper"]), places=8)
            target = next(vv for vv in table("marginals") if vv["review"] == r["review"]
                          and vv["threshold"] == "20" and vv["cap"] == "240")
            self.assertEqual(target["share_hi"], r["incidence_upper"])
            parts = [x for x in table("witness_areas") if x["review"] == r["review"]]
            self.assertEqual(len(parts), 4)
            for end, column in (("lo", "low_contribution"), ("hi", "high_contribution")):
                self.assertAlmostEqual(sum(float(u[column]) for u in parts),
                                       float(target["gain_"+end]), places=8)

    def test_marginal_identity(self):
        for r in table("marginals"):
            if r["review"] not in ("arm_mean", "initial"):
                continue
            for end in ("lo", "hi"):
                self.assertAlmostEqual(float(r["gain_"+end])-float(r["loss_"+end]),
                                       float(r["net_"+end]), places=8)

    def test_rule_identity(self):
        for r in table("selector"):
            self.assertEqual(int(r["vs_never_n0"])+int(r["vs_never_n1"]), int(r["eligible"]))
            if r["review"] in ("arm_mean", "initial"):
                self.assertAlmostEqual(float(r["vs_never_lo"])-float(r["vs_always_lo"]),
                                       float(r["never_lo"])-float(r["always_lo"]), places=8)

    def test_count_mass(self):
        for row in table("critical_values"):
            total = comb(int(row["fair"]), int(row["fair_allowed"]))
            self.assertEqual(int(row["paths_total"]), total)
            self.assertLess(120*int(row["paths_before"]), 119*total)
            self.assertGreaterEqual(120*int(row["paths_in_band"]), 119*total)

    def test_refinement(self):
        for r in table("refined"):
            initial = next(x for x in table("projection") if
                           x["review"] == r["review"] and x["arbitrary"] == r["arbitrary"])
            for name, value in r.items():
                if name.endswith(("_lo", "_hi")):
                    sign = -1 if name.endswith("lo") else 1
                    self.assertLessEqual(sign*float(value), sign*float(initial[name]))

    def test_supplementary_inversion(self):
        for row in table("directional_splits"):
            self.assertGreaterEqual(int(row["critical_at_r"]), int(row["score"]))
            if row["previous_bound"]:
                self.assertLess(int(row["previous_bound"]), int(row["score"]))
