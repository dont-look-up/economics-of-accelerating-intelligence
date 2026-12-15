"""Shared unit and rounding conventions for the WP01-B arithmetic."""
from __future__ import annotations
import csv
import io
import itertools
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def rows(name):
    with (ROOT / 'data' / (name + '.csv')).open(newline='', encoding='utf8') as stream:
        return list(csv.DictReader(stream))


def cell(x):
    if x is None:
        return ''
    if isinstance(x, float):
        if not math.isfinite(x):
            raise ArithmeticError(x)
        if x and abs(x) < 1e-7:
            return f'{x:.11g}'
        return f'{x:.10f}'.rstrip('0').rstrip('.') if x else '0'
    return str(x)


class Tables:
    """A deterministic in-memory result collection used both for replay and checking."""
    def __init__(self):
        self.values = {}
        self.fields = {}

    def sheet(self, name, fields):
        assert name not in self.fields
        self.values[name] = []
        self.fields[name] = fields.split()

        def append(*values):
            assert len(values) == len(self.fields[name]), (name, values)
            self.values[name].append(dict(zip(self.fields[name], values)))
        return append

    def csv(self, name):
        stream = io.StringIO(newline='')
        w = csv.writer(stream, lineterminator='\n')
        w.writerow(self.fields[name])
        for r in self.values[name]:
            w.writerow(cell(x) for x in r.values())
        return stream.getvalue()

    def write(self, target):
        target.mkdir(parents=True, exist_ok=True)
        for name in self.fields:
            (target / (name + '.csv')).write_text(self.csv(name), encoding='utf8', newline='')


def close(x, y, tol=1e-8):
    assert math.isclose(x, y, abs_tol=tol, rel_tol=1e-10), (x, y)


def box(p, half):
    return (max(0, p-half), min(100, p+half))


def vertices(values, half):
    """Vertices of a product of rounding intervals cut by a fixed sum of 100."""
    bounds = [box(v, half) for v in values]
    found = set()
    for k, (low, high) in enumerate(bounds):
        for chosen in itertools.product(*(bounds[:k] + bounds[k+1:])):
            missing = 100 - math.fsum(chosen)
            if low - 1e-10 <= missing <= high + 1e-10:
                found.add(tuple(round(v, 12) for v in chosen[:k]+(missing,)+chosen[k:]))
    if not found:
        raise ValueError(f'No normalized rates inside rounding intervals {values}')
    return sorted(found)


def factors(u0, u1, c0, c1):
    """Change in u*c/100, with midpoint charges to u and c."""
    change = (u1*c1 - u0*c0)/100
    use = (u1-u0)*(c0+c1)/200
    condition = (c1-c0)*(u0+u1)/200
    close(change, use+condition)
    return change, use, condition


def mean(x):
    return math.fsum(x)/len(x)


def weighted(x, w):
    return math.fsum(a*b for a, b in zip(x, w, strict=True))/math.fsum(w)
