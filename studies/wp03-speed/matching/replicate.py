"""Replay a complete WP03-L copy. No network or third-party Python modules."""
from __future__ import annotations

import argparse
from contextlib import ExitStack
import csv
import hashlib
import math
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

import allocation
import batch
import clock_tests
import experiments
import local
import peak_bound
import timing

ROOT = Path(__file__).resolve().parent
OBS = ROOT/'observations'
PROOFS = {'interval.csv', 'peak_sign.csv', 'tube.csv', 'pruning.csv',
          'balanced.csv', 'whole_years.csv'}
TOKEN = re.compile(r'-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?\Z')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sealed(root, *names):
    for name in names:
        for line in (root/name).read_text().splitlines():
            want, rel = line.split(maxsplit=1)
            if digest(root/rel) != want:
                raise ValueError(f'Changed {rel} listed in {root/name}')


def check_table(expected, actual):
    # Identifiers (including bit strings), integer counts and rational
    # witnesses are exact. Only floating representation has slack.
    if expected.read_bytes() == actual.read_bytes():
        return 0.
    if expected.name in PROOFS:
        raise ValueError(f'Certificate bytes changed in {expected}')
    maxerr = 0.
    with ExitStack() as scope:
        streams = [csv.reader(scope.enter_context(p.open(newline='')))
                   for p in (expected, actual)]
        for i, (x, y) in enumerate(zip(*streams, strict=True)):
            if i == 0:
                assert x == y, expected
                columns = x
            for k, a, b in zip(columns, x, y, strict=True):
                if a == b:
                    continue
                ident = (expected, i, k, a, b)
                assert TOKEN.fullmatch(a) and TOKEN.fullmatch(b), ident
                assert re.search(r'[eE.]', a+b), ident
                err = abs(float(a)-float(b))
                ratio = expected.name == 'finite.csv' and k in {'scaled_W', 'scaled_X'}
                assert math.isfinite(err) and err <= (2e-5 if ratio else 2e-9), ident
                maxerr = max(maxerr, err)
    return maxerr


def check_tree(expected, actual):
    def names(d):
        return {f.relative_to(d) for f in d.rglob('*.csv')}
    paths = names(expected)
    assert paths and paths == names(actual), paths ^ names(actual)
    diffs = [check_table(expected/f, actual/f) for f in sorted(paths)]
    print(expected.name, len(paths), 'tables. Maximum nonidentical numeric difference',
          max(diffs), flush=True)


def call(root, *args, capture=False):
    return subprocess.run([sys.executable, '-B', *args], cwd=root,
                          stdout=subprocess.PIPE if capture else None,
                          check=True, text=True).stdout


def observations(folder):
    sealed(OBS, 'DESIGN.sha256', 'INPUTS.sha256', 'EXTENSION.sha256',
           'FIRST.sha256', 'ROBUST.sha256')
    call(OBS, 'tests.py')
    call(OBS, 'pressure.py', folder/'results')
    check_tree(OBS/'results', folder/'results')
    for script in ('adaptive.py', 'removal.py'):
        call(OBS, script, folder/'robustness')
    call(OBS, 'seal.py', folder/'robustness', '--review', 'review')
    check_tree(OBS/'robustness', folder/'robustness')
    call(OBS, 'review/verify.py', '--frontier')


def dynamics(folder):
    sealed(ROOT, 'DESIGN.sha256', 'LIMITS.sha256', 'POST.sha256',
           'ALLOCATION.sha256', 'initial/FIRST.sha256')
    call(ROOT, 'review/paths.py')
    call(ROOT, 'compare.py')
    call(ROOT/'theory', 'independent.py')
    proof = call(ROOT/'theory', 'audit.py', capture=True)
    for original, current in zip((ROOT/'theory/checks.txt').read_text().splitlines(),
                                 proof.splitlines(), strict=True):
        for a, b in zip(original.split(), current.split(), strict=True):
            assert a == b or ('.' in a and abs(float(a)-float(b)) < 1e-12), (a, b)
    exe = folder/'solver'
    batch.compile_model(exe)
    out = folder/'calculated'
    experiments.run_all(exe, folder, out, ['factorial', 'technical', 'rivals'])
    timing.check(out/'reference', exe, folder)
    peak_bound.run(out/'challenges')
    clock_tests.run(exe, folder, out/'challenges')
    allocation.compute(out/'challenges', out/'reference')
    check_tree(ROOT/'calculated', out)
    sealed(ROOT, 'LOCAL.sha256', 'LOCAL-FIRST.sha256')
    local.compute(exe, folder, folder/'local')
    check_tree(ROOT/'local', folder/'local')
    for script in ('verify.py', 'compare.py', 'stress.py'):
        call(ROOT/'review-local', script)


def advice(folder):
    place = ROOT/'advice'
    sealed(place, 'DESIGN.sha256', 'INPUTS.sha256', 'WEIGHTS.sha256',
           'OUTCOMES.sha256', 'MISSING.sha256')
    call(place, 'examine.py', folder/'advice')
    call(place, 'weights.py', folder/'advice')
    call(place, 'outcomes.py', folder/'advice')
    call(place, 'missing.py', folder/'advice')
    check_tree(place/'results', folder/'advice')
    sealed(place/'review', 'SHA256SUMS')
    call(place, 'review/compare.py')


def main():
    if not __debug__:
        raise RuntimeError('Do not disable Python assertions')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--only', choices=['observations', 'dynamics', 'advice'])
    args = p.parse_args()
    with TemporaryDirectory() as temp:
        start = time.monotonic()
        for phase in (observations, dynamics, advice):
            if not args.only or args.only == phase.__name__:
                phase(Path(temp).resolve())
                print(phase.__name__, 'complete after',
                      round(time.monotonic()-start, 1), 'seconds', flush=True)


if __name__ == '__main__':
    main()
