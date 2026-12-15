"""Replay WP01-S or check the public tables without provider data."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import csv
import math
import unittest

import analysis
import refinement
import supplement
import test_selective
import verify_source as source
import witnesses


def verify(f):
    for line in (source.HERE/f).read_text(encoding="utf-8").splitlines():
        digest, filename = line.strip().split(maxsplit=1)
        if sha256((source.HERE/filename).read_bytes()).hexdigest() != digest:
            raise ValueError("Archived file changed: "+filename)


def compare(tmp):
    expected = sorted(p.name for p in analysis.TABLES.glob("*.csv"))
    actual = sorted(p.name for p in tmp.glob("*.csv"))
    if actual != expected:
        raise AssertionError((actual, expected))
    # Last-place variation in logs across libm implementations is allowed.
    diffs, largest = 0, 0.0
    for name in actual:
        paths = (tmp/name, analysis.TABLES/name)
        if paths[0].read_bytes() == paths[1].read_bytes():
            continue
        with paths[0].open(encoding="utf-8") as a, paths[1].open(encoding="utf-8") as b:
            for i, pair in enumerate(zip(csv.reader(a), csv.reader(b), strict=True), 1):
                for x, y in zip(*pair, strict=True):
                    if x == y:
                        continue
                    if not ("." in x and "." in y):
                        raise ValueError((name, i, x, y))
                    delta = abs(float(x)-float(y))
                    if not math.isfinite(delta) or delta > 1e-8:
                        raise ArithmeticError((name, i, x, y))
                    diffs += 1
                    largest = max(largest, delta)
    print(len(actual), "aggregate tables verified.", diffs,
          "rounded cells differing within tolerance. Max deviation", largest)


def tests():
    suite = unittest.defaultTestLoader.loadTestsFromModule(test_selective)
    if not unittest.TextTestRunner(verbosity=0).run(suite).wasSuccessful():
        raise SystemExit(1)


def main():
    if not __debug__:
        raise RuntimeError("Run without Python optimization. Assertions are part of the audit.")
    p = ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--audit", action="store_true",
                      help="public aggregate checks and exhaustive examples only")
    mode.add_argument("--fetch", action="store_true",
                      help="download pinned METR CSV if absent, then replicate")
    flags = p.parse_args()
    for f in ("DESIGN.sha256", "BASELINE.sha256", "SUPPLEMENT.sha256", "TABLES.sha256"):
        verify(f)
    tests()
    if flags.audit:
        print("Offline audit only. No source records, no fresh empirical estimation.")
        return
    if flags.fetch:
        source.fetch()
    source.records()
    old = analysis.TABLES
    with TemporaryDirectory(dir=source.HERE/"build", prefix="replay-") as temp:
        temp = Path(temp)
        try:
            analysis.TABLES = temp
            sample = analysis.calculate()
            supplement.directional(sample)
            supplement.calibration(sample)
            refinement.refined(sample)
            witnesses.certificates(sample)
        finally:
            analysis.TABLES = old
        compare(temp)


if __name__ == "__main__":
    main()
