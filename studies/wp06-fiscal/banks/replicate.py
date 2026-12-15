#!/usr/bin/env python3
"""Replay WP06-B tables and internal review offline. Python 3.10+."""
import argparse
from collections import defaultdict
import subprocess
import sys
from core import ROOT, check, compare, digest, encode, validate
import history,stress,diagnostics,experiment,stability
import external,extensions,groups,critical,certificate,crossover,lending,macro,currency,revision


def snapshots():
    validate()
    out=defaultdict(list)
    history.run(out)
    stress.run(out)
    diagnostics.refine(out)
    for module in (experiment,stability,external,extensions,groups,critical,certificate,
                   crossover,lending,macro,currency,revision):
        module.run(out)
    return out


def package():
    manifest=ROOT/"SHA256SUMS"
    for entry in manifest.read_text(encoding="utf-8").splitlines():
        key,name=entry.split(maxsplit=1)
        check(key==digest(ROOT/name),"changed package file "+name)


def main():
    if not __debug__ or sys.version_info<(3,10):
        raise RuntimeError("Use Python 3.10 or newer with assertions enabled.")
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true",help="replace generated CSV and TeX snapshots")
    p.add_argument("--main-only",action="store_true",help="skip the reviewer's separate replay")
    a=p.parse_args()
    if not a.write:
        package()
    results=snapshots()
    compare(ROOT/"results",{k+".csv":encode(v) for k,v in results.items()},a.write)
    from checks import test
    test(results)
    from report import tables
    generated=tables(results)
    compare(ROOT/"tables",generated,a.write)
    print("WP06-B |",sum(map(len,results.values())),"records in",len(results),
          "tables |",len(generated),"typesetting inputs | main checks passed",flush=True)
    if not a.main_only:
        subprocess.run([sys.executable,"-B",str(ROOT/"review"/"verify.py")],check=True)
    if not a.write:
        package()


if __name__=="__main__":
    main()

