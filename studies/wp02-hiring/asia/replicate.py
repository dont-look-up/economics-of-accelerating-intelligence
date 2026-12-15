#!/usr/bin/env python3
"""Offline integrity checks, edge cases and two full reconstructions for WP02-A."""
import csv
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import exhibits
import japan
import korea
import precision
from tables import ROOT, require, same, index, midpoint


def seal(path):
    records = set()
    for line in path.read_text(encoding='utf-8').splitlines():
        wanted, name = line.split(maxsplit=1)
        item = path.parent / name
        require(not Path(name).is_absolute() and '..' not in Path(name).parts, name)
        require(name not in records and not item.is_symlink(), name)
        require(item.is_file(), name)
        require(sha256(item.read_bytes()).hexdigest() == wanted, name)
        records.add(name)
    return records


def package(root):
    recorded = seal(root / 'SHA256SUMS')
    observed = set()
    for p in root.rglob('*'):
        require(not p.is_symlink(), p)
        if not p.is_file() or p == root / 'SHA256SUMS':
            continue
        rel = p.relative_to(root)
        if '__pycache__' in rel.parts or p.name == '.DS_Store':
            continue
        if rel.parts[0] == 'build' and p.name in [
                'compiler.log', 'paper.log', 'paper.out', 'paper.aux', 'paper.pdf']:
            continue
        observed.add(rel.as_posix())
    require(recorded == observed, sorted(recorded ^ observed))
    return len(observed)


def reader(path):
    with path.open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def compare(temp, folder):
    source = ROOT / folder
    actual = {p.name: p.read_bytes() for p in temp.iterdir()}
    wanted = {p.name: p.read_bytes() for p in source.iterdir()}
    require(set(actual) == set(wanted), folder)
    for name in actual:
        require(actual[name] == wanted[name], name)
    return len(actual)


def reject(callback):
    try:
        callback()
    except ValueError:
        return
    raise RuntimeError('invalid test fixture accepted')


def tests():
    p = index('kr_15_29')
    # Reversal of the exact allocation must reverse each component.
    for s, t in [(2017, 2018), (2022, 2026), (2025, 2026)]:
        forward, reverse = [korea.decomposition(a, b)
                            for a, b in [(p[s], p[t]), (p[t], p[s])]]
        for k in forward:
            if k not in ['start', 'end']:
                same(forward[k], -reverse[k])
        same(korea.compare(p[s], p[t])[3]['change_pp'],
             100 * ((2*p[t]['N']-p[t]['U'])/p[t]['G'] -
                    (2*p[s]['N']-p[s]['U'])/p[s]['G']))
    # Experience can change without any change in current employment.
    before = dict(may=1, P=150, T=95, G=100, U=20, E=80, H=95, N=5)
    after = dict(before, may=2, H=90, N=10)
    d = korea.decomposition(before, after)
    same(d['never'], -5)
    same(d['experienced_out'], 5)
    same(d['all_employed_change'], 0)
    same(d['outside'], 0)
    require(midpoint(4, 6, 7, 1) == (10.5, -27.5), 'product rule')
    # A total fixed at ten and complement fixed at four override the box on part.
    require(precision.compatible((10, 10), (2, 9), (4, 4)) ==
            ((6, 6), (60, 60)), 'constrained share')
    reject(lambda: precision.compatible((3, 4), (1, 1), (0, 1)))
    for y in (2022, 2025):
        for h in range(1, 6):
            base, last = precision.timing(p[y], h), precision.timing(p[2026], h)
            for series, (a, b) in enumerate(zip(base, last)):
                lo, hi = precision.diff(a, b)
                rise = y == 2025 and (series == 0 or h == 1)
                require(lo > 0 if rise else hi < 0, (y, h, series))
    lo, hi = precision.diff(precision.rate(p[2025]), precision.rate(p[2026]))
    require(1.99 < lo <= hi < 2.05, (lo, hi))
    info = dict(starts=5, cum_1=2, cum_2=2, cum_3=None, extract_june=2026)
    def test_rows(**change):
        return list(japan.profiles(2026, {(2024, 'information'): dict(info, **change)}))
    require([r['K'] for r in test_rows()] == [3, 3], 'flat losses')
    reject(lambda: test_rows(cum_2=1))
    reject(lambda: test_rows(cum_2=6))
    reject(lambda: test_rows(cum_3=3))
    reject(lambda: japan.read(2027))
    for vintage in (2025, 2026):
        sectors, duration = japan.read(vintage)
        # Early conflicts must be reported, a conflict at maturity is fatal.
        exits = [r for r in japan.audit(vintage, sectors, duration) if r['march'] == 2022]
        require([r['duration_less_industry'] for r in exits] == [397, 267, 0], exits)
        sectors[2022, 'all']['cum_3'] -= 1
        reject(lambda: list(japan.audit(vintage, sectors, duration)))
    claims = reader(ROOT / 'claims.csv')
    require([r['id'] for r in claims] == [f'A{k:02d}' for k in range(1, 18)], 'claims')
    for row in claims:
        require((ROOT / row['artifact']).is_file() and all(row.values()), row)
    coverage = reader(ROOT / 'insurance.csv')
    require([r['key'] for r in coverage] == ['I22', 'I23', 'I24', 'I25', 'I26'], 'dates')
    require([r['key'] for r in coverage if r['magnitude_evidence'] == 'press only']
            == ['I22', 'I25'], 'authority')


def main():
    n = package(ROOT)
    package(ROOT / 'review')
    for name in ['DESIGN', 'AGE', 'VINTAGE', 'PRECISION', 'INPUTS']:
        seal(ROOT / (name + '.sha256'))
    tests()
    with TemporaryDirectory() as d:
        results, checks = Path(d) / 'results', Path(d) / 'checks'
        results.mkdir()
        checks.mkdir()
        korea.run(results)
        japan.run(results)
        precision.run(checks)
        exhibits.run(results, checks)
        a = compare(results, 'results')
        b = compare(checks, 'checks')
    subprocess.run([sys.executable, '-B', 'review/verify.py'], check=True, cwd=ROOT)
    print(f'WP02-A verified {n} files, rebuilt {a} result and {b} display files. Edge cases passed.')


if __name__ == '__main__':
    main()
