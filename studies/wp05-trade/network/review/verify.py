"""One command runs every archive check. No target solver is executed."""
from pathlib import Path
from subprocess import run
import csv
import hashlib
import sys

from independent import get_path

HERE = Path(__file__).resolve().parent


def checksum(manifest):
    for line in (HERE/manifest).read_text(encoding='utf-8').splitlines():
        digest, name = line.split(maxsplit=1)
        assert hashlib.sha256((HERE/name).read_bytes()).hexdigest() == digest, name


def readcsv(file):
    with (HERE/file).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def replay(base):
    checksum('FIRST.sha256')
    checksum('SHA256SUMS')
    mapping = (('independent.py', 'arithmetic.txt'), ('compare.py', 'comparison.txt'),
               ('contracts.py', 'contracts.txt'), ('reverse.py', 'reverse_bounds.csv'))
    for script, file in mapping:
        job = run([sys.executable, '-B', str(HERE/script), str(base.resolve())],
                  check=True, capture_output=True, text=True, encoding='utf-8')
        assert job.stdout == (HERE/file).read_text(encoding='utf-8'), script
        print(script, 'matched', file)
    rows = readcsv('queries.csv')
    hits = readcsv('hits.csv')
    assert len(rows) == 23 and len({r['bundle'] for r in rows}) == 13
    assert len(hits) == 125 and len({r['duplicate_key'] for r in hits}) == 84
    for r in rows:
        ranks = [int(h['rank']) for h in hits if h['bundle'] == r['bundle']]
        assert ranks == list(range(1, int(r['returned_in_bundle'])+1)), r
    print('Search-log counts and archive hashes verified.')


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    replay(get_path())
