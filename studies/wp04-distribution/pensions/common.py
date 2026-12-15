"""Common exact inputs, assertions and deterministic report writer."""
from __future__ import annotations
import csv
import hashlib
import io
from decimal import Decimal, localcontext
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HALF = F(1, 2)
PCT = F(1, 100)
BN = 10**9
TYPES = 'ABCDE'
CORE = ('VUG', 'VOO', 'IVV')
PROVIDERS = dict(VUG='VG', VOO='VG', VTV='VG', IVV='BR', VGT='VG',
                 smallcap='BR', EWT='BR', BNP='BNP')


def require(test, note):
    if not test:
        raise AssertionError(note)


def verify(lock):
    for row in (ROOT / lock).read_text(encoding='utf8').splitlines():
        expected, name = row.split('  ', 1)
        actual = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
        require(expected == actual, 'Lock mismatch in ' + name)


def read(name):
    with (ROOT / 'data' / (name + '.csv')).open(encoding='utf8', newline='') as src:
        return list(csv.DictReader(src))


def panel(name, *keys):
    rows = read(name)
    data = {}
    for r in rows:
        key = tuple(r[k] for k in keys)
        if len(key) == 1:
            key = key[0]
        require(key not in data, (name, 'duplicate', key))
        data[key] = r
    return data


def fmt(value, n=9):
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, F):
        if value.denominator == 1:
            return str(value.numerator)
        with localcontext() as c:
            c.prec = 70
            s = format(Decimal(value.numerator) / Decimal(value.denominator),
                       '.' + str(n) + 'f').rstrip('0').rstrip('.')
            return '0' if s == '-0' else s
    require(not isinstance(value, float), 'Binary number leaked into report')
    return value


class Reports:
    def __init__(self):
        self.headers = {}
        self.rows = {}

    def add(self, name, header, *values):
        fields = header.split()
        require(fields == self.headers.setdefault(name, fields), name + ' header drift')
        require(len(values) == len(fields), (name, fields, values))
        self.rows.setdefault(name, []).append(values)

    def emit(self, save=False):
        dst = ROOT / 'results'
        if save:
            dst.mkdir(exist_ok=True)
        for name, rows in self.rows.items():
            out = io.StringIO()
            writer = csv.writer(out, lineterminator='\n')
            writer.writerow(self.headers[name])
            writer.writerows([[fmt(v) for v in line] for line in rows])
            data = out.getvalue().encode()
            target = dst / (name + '.csv')
            if save:
                target.write_bytes(data)
            else:
                require(target.is_file() and data == target.read_bytes(),
                        'Replay failed for ' + name)
        require(set(self.rows) == {p.stem for p in dst.glob('*.csv')}, 'Unexpected result file')
        print(('Wrote' if save else 'Checked'), len(self.rows), 'files and',
              sum(map(len, self.rows.values())), 'result rows.')
