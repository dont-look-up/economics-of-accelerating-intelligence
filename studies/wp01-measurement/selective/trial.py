"""Source checks and independent Frisch–Waugh–Lovell replication."""
from collections import defaultdict
from fractions import Fraction as F
from math import expm1, fsum, log, sqrt
from statistics import NormalDist
from typing import NamedTuple

from verify_source import records


class Issue(NamedTuple):
    dev: int
    key: int
    f0: F
    f1: F | None
    a: int
    initial: F
    review: F | None

    def eligible(self, pct=20):
        return self.f1 is not None and 100*self.f1 <= (100-pct)*self.f0


def maybe(s):
    return F(s) if s else None


def rows():
    issues = []
    for r in records():
        z = F(r["ai_treatment"])
        assert z in (0, 1)
        row = Issue(int(r["dev_id"]), int(r["issue_id"]),
                    F(r["predicted_time_no_ai"]), maybe(r["predicted_time_ai_allowed"]),
                    int(z), F(r["initial_implementation_time"]),
                    maybe(r["post_review_implementation_time"]))
        assert row.initial > 0 and (row.review is None or row.review >= 0)
        assert row.f0 > 0 and (row.f1 is None or row.f1 > 0)
        issues.append(row)
    assert len(issues) == len({r.key for r in issues}) == 246
    assert len({r.dev for r in issues}) == 16
    assert sum(r.a for r in issues) == 136
    return issues


def mean(v):
    return sum(v, F(0))/len(v)


def fills(data):
    return tuple(mean([r.review for r in data if r.a == a and r.review is not None])
                 for a in (0, 1))


def totals(data, method="arm_mean"):
    if method == "initial":
        return [r.initial for r in data]
    values = fills(data) if method == "arm_mean" else method
    return [r.initial + (r.review if r.review is not None else values[r.a])
            for r in data]


def estimate(data, method="arm_mean"):
    """Independent calculation with orthogonalized score and direct influence sums."""
    y0 = totals(data, method)
    y = list(map(log, y0))
    x = [log(r.f0) for r in data]
    n = len(x)
    mu_x, mu_y, mu_d = fsum(x)/n, fsum(y)/n, sum(r.a for r in data)/n
    x = [u-mu_x for u in x]
    xx = fsum(u*u for u in x)
    dx = fsum(r.a*u for r, u in zip(data, x))/xx
    yx = fsum(v*u for v, u in zip(y, x))/xx
    d = [r.a-mu_d-dx*u for r, u in zip(data, x)]
    dd = fsum(t*t for t in d)
    beta = fsum(t*v for t, v in zip(d, y))/dd
    e = [v-mu_y-yx*u-beta*t for v, u, t in zip(y, x, d)]
    h = [1/n+u*u/xx+t*t/dd for u, t in zip(x, d)]
    assert abs(fsum(h)-3) < 1e-11
    scores = [t*err/dd for t, err in zip(d, e)]
    groups = defaultdict(float)
    for r, s in zip(data, scores):
        groups[r.dev] += s
    g = len(groups)
    se = {
        "classical": sqrt(fsum(err**2 for err in e)/((n-3)*dd)),
        "hc3": sqrt(fsum((s/(1-lev))**2 for s, lev in zip(scores, h))),
        "cluster": sqrt(fsum(s**2 for s in groups.values())*g/(g-1)*(n-1)/(n-3)),
    }
    result = {"n": n, "developers": g, "beta": beta,
              "log_transform": expm1(beta)}
    q = NormalDist().inv_cdf(.975)
    for k, sigma in se.items():
        result[k+"_se"] = sigma
        result[k+"_lo"] = expm1(beta-q*sigma)
        result[k+"_hi"] = expm1(beta+q*sigma)
    if g == 16:
        t15 = 2.131449545559323
        result.update(cluster_t_lo=expm1(beta-t15*se["cluster"]),
                      cluster_t_hi=expm1(beta+t15*se["cluster"]))
    means = [mean([v for r, v in zip(data, y0) if r.a == z]) for z in (0, 1)]
    result.update(mean_0=means[0], mean_1=means[1], raw_ratio=means[1]/means[0]-1)
    return result


def gate(data):
    computed = estimate(data)
    targets = {"log_transform": .188, "classical_lo": .013, "classical_hi": .395,
               "hc3_lo": .013, "hc3_hi": .394, "cluster_lo": .016, "cluster_hi": .390}
    checks = []
    for name, target in targets.items():
        actual = computed[name]
        error = abs(actual-target)
        if error > .0005:
            raise ArithmeticError((name, target, actual, error))
        checks.append(dict(quantity=name, displayed=target, recovered=actual,
                           abs_difference=error, tolerance=.0005))
    return checks


if __name__ == "__main__":
    sample = rows()
    for check in gate(sample):
        print(check["quantity"], round(check["recovered"], 7))
    print("Review means", list(map(float, fills(sample))))
