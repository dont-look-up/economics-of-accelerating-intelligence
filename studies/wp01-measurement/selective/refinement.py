"""Post-review improvement. Keep the original outer projections intact."""
from analysis import times, write
from bridge import project, splits
from trial import gate, rows


def refined(data):
    output = []
    for review in ("arm_mean", "unbounded"):
        lo, hi = times(data, review)
        for b in (25, 0):
            labels = splits(len(data), sum(r.a for r in data), b)
            bands = project(data, lo, hi, b, all_zeros=True)
            separate = [project(data, lo, hi, b, split=g, all_zeros=True)
                        for g in labels]
            together = {k: (min if k.endswith("lo") else max)(x[k] for x in separate)
                        for k in bands}
            original = project(data, lo, hi, b)
            for k in bands:
                sign = 1 if k.endswith("hi") else -1
                assert sign*together[k] <= sign*bands[k] <= sign*original[k]
            for label, val in (("union_first", bands), ("shared_split", together)):
                output.append(dict(review=review, arbitrary=b, order=label, **val))
    write("refined", output)


if __name__ == "__main__":
    sample = rows()
    gate(sample)
    refined(sample)
