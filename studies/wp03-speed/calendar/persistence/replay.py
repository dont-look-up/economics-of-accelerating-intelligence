"""Verify all numerical outputs in a temporary directory, including peak cover."""
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
import argparse
import subprocess
import sys
import band
import certify
import enclose
import history_chain as h
import linked
import peak
import pooled
import robust
import study


def main(fast=False):
    if not __debug__:
        raise RuntimeError('Please enable Python assertions')
    names = set()
    copy = {'bands.csv', 'peak-cover.csv', 'peak-min.csv', 'onset.csv', 'switch.csv', 'switch-paths.csv'}
    with TemporaryDirectory() as root:
        d = Path(root)
        for module in (study,linked,robust,enclose,pooled,certify,peak,band):
            if fast and module in (peak,band):
                continue
            t = perf_counter()
            if module == certify:
                certify.check(d)
            else:
                module.run(d)
            for p in sorted(d.iterdir()):
                if p.name not in names:
                    if p.read_bytes() != (h.HERE/p.name).read_bytes():
                        raise ArithmeticError('replay mismatch in '+p.name)
                    names.add(p.name)
            print(module.__name__,f'{perf_counter()-t:.2f}s',flush=True)
        want = {p.name for p in h.HERE.iterdir() if p.suffix in ('.csv','.json')} - {'published.csv','screen.csv'}
        if fast:
            want -= copy
        if names != want:
            raise ArithmeticError('output set changed '+str(names^want))
        print(len(names), 'outputs matched')
    subprocess.run([sys.executable,'-B','-m','unittest','-v'], cwd=h.HERE, check=True)


if __name__ == '__main__':
    args = argparse.ArgumentParser()
    args.add_argument('--quick', action='store_true', help='Skip full peak search and band regeneration')
    main(args.parse_args().quick)
