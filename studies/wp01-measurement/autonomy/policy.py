"""Release policies and exact fractional upper envelopes at fixed HT hours."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product

from core import HERE, ENGINES, GROUPS, LANG, MS, data, fold, share, write
from measure import rows
from extract import LOSSES


TOLS = (0, 1, 5, 10, 20)
FIELDS = ("n", "h", "e", "bn", "bh", "be")


def collect(lines, loss, full=False):
    out = Counter()
    for r in lines:
        if full:
            out.update(n=1, h=r["h"], e=r["e"])
            if not r["same"]:
                out.update(bn=1, bh=r["h"], be=r["e"])
        else:
            out.update(n=r["n"], h=r["h"], e=r["e"],
                       bn=r[loss+"_n"], bh=r[loss+"_h"], be=r[loss+"_e"])
    return out


def hist(lines, loss, full=False):
    masses = defaultdict(Counter)
    for r in lines:
        masses[r["bucket"]].update(collect([r], loss, full))
    z = {101: Counter()}
    for k in range(100, -1, -1):
        z[k] = z[k+1] + masses[k]
    return z


def fit(z):
    return min((k for k, q in z.items() if q["h"] and 20*q["bh"] <= q["h"]), default=101)


def force(z):
    return max(k for k, q in z.items() if 10*q["h"] >= z[0]["h"])


def metric(q, baseline):
    n, h, e = [baseline[x] for x in FIELDS[:3]]
    assert n > 0 and h > 0 and e > 0
    return dict(n=n, h=h, e=e,
                bypass_n=q["n"], bypass_h=q["h"], bypass_e=q["e"],
                bad_n=q["bn"], bad_h=q["bh"], bad_e=q["be"],
                coverage=share(q["h"], h), mismatch=share(q["bh"], q["h"]),
                nonconforming=share(q["bh"], h), conforms=share(q["h"]-q["bh"], h),
                review_removed=share(q["e"], h), perfect_saving=share(q["e"]-q["be"], h),
                review_hours=q["e"]/MS, restore_hours=q["be"]/MS,
                passes=int(q["h"]*10 >= h and 20*q["bh"] <= q["h"]))


def cases(z):
    yield "all", z
    for group in LANG + GROUPS:
        yield group, [r for r in z if group in (r["lang"], r["genre"])]


def optimum(sorted_cells, tolerance):
    """Return exact task mass at a risk ceiling, plus type of marginal cell."""
    total = F(0)
    margin = F(0)
    for h, d in sorted_cells:
        credit = tolerance*h - d
        if credit + margin >= 0:
            margin += credit
            total += h
        else:
            alpha = margin / -credit
            assert 0 <= alpha < 1
            return total + h*alpha, F(d, h), alpha
    return total, None, None


def fixed_volume(ordered_cells):
    """A uniform fraction of the last group delivers exactly 10 percent of HT."""
    cap = F(sum(h for h, _ in ordered_cells), 10)
    left = cap
    total = F(0)
    for h, d in ordered_cells:
        count = min(left, h)
        total += F(d, h)*count
        left -= count
        if left == 0:
            break
    assert left == 0
    return total / cap


def feasible(z, loss, full, target):
    """All threshold-independent oracles, including an arbitrarily informed selector."""
    bins = defaultdict(lambda: [0, 0])
    for q in z:
        h = q["h"]
        bad = h * (1-q["same"]) if full else q[loss + "_h"]
        if target == "perfect":
            bins[0][0] += h - bad
            bins[1][0] += bad
            bins[1][1] += bad
        else:
            signal = q["bucket"]
            label = (q["lang"], signal) if target == "language" else signal
            bins[label][0] += h
            bins[label][1] += bad
    return {s: tuple(cell) for s, cell in bins.items() if cell[0]}


def bounds(z, m, loss, fold_name, basket):
    for context, x in cases(z):
        if context != "all" and loss != "same":
            continue
        for model in ("perfect", "score", "language"):
            bins = feasible(x, loss, basket == "D", model)
            assert bins
            ordered = sorted(bins.values(), key=lambda t: F(t[1], t[0]))
            h, d = map(sum, zip(*ordered))
            min_loss = fixed_volume(ordered)
            actual_loss = fixed_volume([bins[s] for s in sorted(bins, reverse=True)]) if model == "score" else None
            for tol in TOLS:
                t = F(tol, 100)
                volume, price, part = optimum(ordered, t)
                assert (volume*10 >= h) == (min_loss <= t)
                if model == "perfect":
                    assert volume == min(h, F(h-d, 1-t))
                yield dict(engine=m, basket=basket, fold=fold_name, group=context,
                           loss=loss, oracle=model, tolerance=tol, groups=len(ordered),
                           h=h, bad_h=d, impossible_10=int(10*volume < h),
                           max_coverage=float(100*volume/h), min_loss_at_10=float(100*min_loss),
                           ranked_loss_at_10=None if actual_loss is None else float(100*actual_loss),
                           marginal_loss=None if price is None else float(100*price),
                           marginal_fraction=None if part is None else float(part))


def evaluate(m, dest):
    src = rows("signals_" + m)
    docs = rows("complete_" + m)
    articles = rows("articles_" + m)
    chosen, curves, tests, oracles, best, deletions = [], [], [], [], [], []
    original = next(r for r in data(HERE / "training.csv") if r["release"] == m)
    for label in LOSSES:
        train = [r for r in src if r["fold"] == "train"]
        test = [r for r in src if r["fold"] == "test"]
        z = hist(train, label)
        k = fit(z)
        if label == "same":
            assert k == int(original["threshold"]) and z[k]["h"] == int(original["bypass_ms"])
            assert z[k]["bh"] == int(original["changed_ms"]) and z[0]["h"] == int(original["reference_ms"])
        forced = force(z)
        local = {l: force(hist((r for r in train if r["lang"] == l), label)) for l in LANG}
        chosen.append(dict(engine=m, loss=label, fit=k, force=forced, **local))
        rules = {"fit": k, "force": forced, "by_lang": None, "identical": 100, "all": 0, "none": 101}
        for f, x in (("train", train), ("test", test)):
            if label == "same":
                oracles.extend(bounds(x, m, label, f, "B"))
            elif f == "test":
                oracles.extend(bounds(x, m, label, f, "B"))
            u = hist(x, label)
            for cut in range(102):
                curves.append(dict(engine=m, fold=f, loss=label, cutoff=cut,
                                   **metric(u[cut], u[0])))
            for epsilon in TOLS:
                cut = min((c for c, v in u.items() if v["h"] and 100*v["bh"] <= epsilon*v["h"]),
                          default=101)
                best.append(dict(engine=m, fold=f, loss=label, limit=epsilon, cutoff=cut,
                                 **metric(u[cut], u[0])))
            for code, recs in cases(x):
                if code != "all" and label != "same":
                    continue
                cc = hist(recs, label)
                for rule, threshold in rules.items():
                    active = (collect([q for q in recs if q["bucket"] >= local[q["lang"]]], label)
                              if threshold is None else cc[threshold])
                    tests.append(dict(engine=m, fold=f, basket="B", group=code,
                                      loss=label, method=rule, k=threshold, **metric(active, cc[0])))
        if label != "same":
            continue
        records = [r for r in articles if fold(r["doc"]) == "test"]
        all_test = hist(records, label)
        assert all_test == hist(test, label)
        for doc in sorted({q["doc"] for q in records}):
            rem = hist((q for q in records if q["doc"] == doc), label)
            for rule in ("fit", "force", "identical", "all"):
                cut = rules[rule]
                deletions.append(dict(engine=m, method=rule, omit_doc=doc, k=cut,
                                      **metric(all_test[cut]-rem[cut], all_test[0]-rem[0])))
        for f in ("train", "test"):
            full = [r for r in docs if fold(r["doc"]) == f]
            oracles.extend(bounds(full, m, label, f, "D"))
            for code, group in cases(full):
                cc = hist(group, label, True)
                for rule, threshold in rules.items():
                    active = (collect([q for q in group if q["bucket"] >= local[q["lang"]]], label, True)
                              if threshold is None else cc[threshold])
                    tests.append(dict(engine=m, fold=f, basket="D", group=code,
                                      loss=label, method=rule, k=threshold, **metric(active, cc[0])))
    for file_, tab in [("fitted", chosen), ("curve", curves), ("policies", tests),
                       ("oracle", oracles), ("grid", best), ("deletions", deletions)]:
        write(dest / f"{file_}_{m}.csv", tab)


def run(dst):
    for m in ENGINES:
        evaluate(m, dst)
