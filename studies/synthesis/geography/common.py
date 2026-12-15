"""Shared, offline input and exact reporting helpers for SYN-G."""
import csv
import hashlib
import io
import json
from decimal import Decimal
from fractions import Fraction as F
from pathlib import Path

BASE = Path(__file__).resolve().parent
INPUT, RESULTS = BASE / 'inputs', BASE / 'results'
RAW = json.loads((BASE / 'raw.json').read_text(encoding='utf-8'))
OLD = 'emp_2emp_sex_age_nb'
JOBLESS = 'une_2une_sex_age_nb'
INFORMAL = 'emp_2ifl_sex_nb'
RATE = 'emp_2ifl_sex_rt'
SDG1 = 'sdg_0131_sex_soc_rt'
SDG8 = 'sdg_0831_sex_eco_rt'
SIGMAS = [0, 1, 2, 4, 8, 12]


def require(ok, why):
    if not ok:
        raise ValueError(why)


def sha(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def verify(manifest, directory=BASE):
    lines = (BASE / manifest).read_text(encoding='utf-8').splitlines()
    for line in lines:
        digest, rel = line.split('  ', 1)
        require(sha(directory / rel) == digest, 'digest mismatch ' + rel)


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as fp:
        return list(csv.DictReader(fp))


def index(rows, key='code'):
    out = {x[key]: x for x in rows}
    require(len(rows) == len(out) and '' not in out, 'duplicate or empty key ' + key)
    return out


def code(s):
    return {'CHA': 'CHI', 'KOS': 'XKX'}.get(s.upper(), s.upper())


def dec(value, places=9):
    if value is None or value == '':
        return ''
    x = F(value)
    n = round(x * 10**places)
    if not places:
        return str(n)
    a, b = divmod(abs(n), 10**places)
    return ('-' if n < 0 else '') + str(a) + '.' + str(b).zfill(places)


def exact_quantity(value):
    x = F(value) * 1000
    require(x.denominator == 1, 'unexpected ILO resolution')
    return int(x)


def make(rows, keys=None):
    if keys is None:
        keys = list(rows[0])
    if isinstance(keys, str):
        keys = keys.split()
    f = io.StringIO(newline='')
    out = csv.DictWriter(f, fieldnames=keys, lineterminator='\n')
    out.writeheader()
    for r in rows:
        require(set(r) == set(keys), 'wrong column list')
        out.writerow(r)
    return f.getvalue().encode('utf-8')


def compare(path, data, write=False):
    if write:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    else:
        require(path.read_bytes() == data, f'differs: {path.name}')
