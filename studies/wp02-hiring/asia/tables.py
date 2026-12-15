"""Small deterministic CSV helpers. Use explicit failures even with -O."""
from pathlib import Path
import csv
from math import isclose, isfinite

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / 'inputs'


def require(test, detail):
    if not test:
        raise ValueError(str(detail))


def same(a, b):
    require(isclose(a, b, rel_tol=0, abs_tol=1e-8), (a, b))


def parse(s):
    if s == '':
        return None
    try:
        return int(s)
    except ValueError:
        try:
            return float(s)
        except ValueError:
            return s


def rows(table):
    with (INPUT / (table + '.csv')).open(encoding='utf-8', newline='') as f:
        raw = csv.DictReader(f)
        require(len(raw.fieldnames) == len(set(raw.fieldnames)), table)
        return [{k: parse(v) for k, v in row.items()} for row in raw]


def index(table, key='may'):
    records = rows(table)
    result = {row[key]: row for row in records}
    require(len(records) == len(result), table)
    return result


def present(value):
    if isinstance(value, float):
        require(isfinite(value), value)
        if abs(value) < 0.5e-9:
            value = 0.
        return f'{value:.9f}'
    return value


def write(out, name, records):
    records = list(records)
    fields = list(records[0])
    with (out / (name + '.csv')).open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator='\n')
        w.writeheader()
        for r in records:
            require(set(fields) == set(r), f'{name} column mismatch')
            w.writerow({k: present(v) for k, v in r.items()})


def midpoint(a, b, c, d):
    """Changes due to first and second factors for a*b changing to c*d."""
    first, second = (c-a)*(b+d)/2, (d-b)*(a+c)/2
    same(first+second, c*d-a*b)
    return first, second
