"""Reproduce the reviewer checks. Never execute the target implementation."""
from pathlib import Path
from subprocess import run
from hashlib import sha256
import sys

from monthly import HERE, source

TESTS = [('trial.py', 'trial.txt'), ('cohort.py', 'cohort.csv'),
         ('water_pre.py', 'water_pre.txt'), ('timing.py', 'timing.csv'),
         ('common.py', 'common.csv'), ('bridge.py', 'bridge.csv'),
         ('variation.py', 'variation.csv'), ('stress.py', 'stress.txt'),
         ('compare.py', 'comparison.txt')]


def verify(root):
    for manifest in ('STAGE1.sha256', 'STAGE2.sha256', 'SHA256SUMS'):
        for line in (HERE/manifest).read_text(encoding='utf-8').splitlines():
            digest, name = line.split()
            raw = (HERE/name).read_bytes()
            if manifest.startswith('STAGE') and name in ('trial.py', 'water_pre.py'):
                raw += b'\n'  # original snapshot before trailing blank line cleanup
            assert sha256(raw).hexdigest() == digest, name
    for script, expected in TESTS:
        result = run([sys.executable, '-B', str(HERE/script), str(root)], cwd=HERE,
                     stdout=-1, encoding='utf-8', text=True, check=True)
        assert result.stdout == (HERE/expected).read_text(encoding='utf-8'), script
        print(script, 'matched', expected, flush=True)
    print('All review checks passed.')


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    verify(source())
