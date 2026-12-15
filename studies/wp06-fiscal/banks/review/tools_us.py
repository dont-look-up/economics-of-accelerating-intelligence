"""Separate US review utilities. Python 3.10+, standard library only."""
from __future__ import annotations

import csv
import hashlib
from fractions import Fraction as Q
from math import sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
YEARS = (2024, 2025, 2026)
FILES = ("ffiec", "loan-summary", "stress", "totals")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inputs(root):
    for name in ("BENCHMARK.sha256", "US.sha256"):
        for line in (root/name).read_text(encoding="utf-8").splitlines():
            sha, file = line.split()
            assert digest(root/file) == sha, file
    result = {}
    for name in FILES:
        with (root/"data"/(name+".csv")).open(encoding="utf-8", newline="") as f:
            result[name] = list(csv.DictReader(f))
    return result


def write(root, name, rows):
    assert rows and all(tuple(rows[0]) == tuple(x) for x in rows)
    with (root/(name+".csv")).open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(rows[0])
        for row in rows:
            w.writerow(f"{float(x):.12f}" if isinstance(x, (Q, float)) else x
                       for x in row.values())


def scale(x, unit):
    n = Q(x)*unit
    assert n.denominator == 1
    return n.numerator


def average(values):
    return sum(values, Q(0))/len(values)


def fit(x, y):
    num = sum(a*b for a, b in zip(x, y, strict=True))
    den = sum(a*a for a in x)
    assert den > 0
    return min(Q(1), max(Q(0), Q(num, den)))


def report(err, wt, threshold):
    return dict(n=len(err), mae=average([abs(z) for z in err]),
                rmse=sqrt(average([z*z for z in err])), bias=average(err),
                weighted_mae=sum(w*abs(z) for w, z in zip(wt, err, strict=True))/sum(wt),
                maximum=max(abs(z) for z in err),
                material=sum(abs(z) >= threshold for z in err))


def clip(lines):
    """Intersection of the unit interval and all a+b*x <= 0."""
    lower, upper = Q(0), Q(1)
    for a, b in lines:
        if b > 0:
            upper = min(upper, Q(-a, b))
        elif b < 0:
            lower = max(lower, Q(-a, b))
        elif a > 0:
            return None
    return None if lower > upper else (lower, upper)
