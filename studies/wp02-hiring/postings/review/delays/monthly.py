"""Reviewer reconstruction of monthly levels. No target solver imported."""
import argparse
import calendar
import csv
import hashlib
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
MARKETS = ('AU', 'CA', 'DE', 'FR', 'GB', 'US')
OCC = ('50', '26')
DAYS = ('mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun')


def source():
    p = argparse.ArgumentParser()
    p.add_argument('postings', type=Path, nargs='?')
    root = p.parse_args().postings
    if root is not None:
        return root.resolve()
    return next(x for x in HERE.parents if (x/'data/categories.csv').exists())


def mid(year, month):
    return 12*year+month-1


def days(t):
    return calendar.monthrange(t//12, t%12+1)[1]


def windows(period, n=3, last=9):
    if period == 'pre':
        assert (n, last) == (3, 9)
        a, b = mid(2022, 3), mid(2022, 9)
    else:
        assert period == 'main'
        a, b = mid(2022, last), mid(2026, last)
    return range(a-n+1, a+1), range(b-n+1, b+1)


def data(root):
    folder = root/'data'
    for line in (HERE/'inputs.sha256').read_text().splitlines():
        digest, name = line.split()
        assert hashlib.sha256((folder/name).read_bytes()).hexdigest() == digest, name
    with (folder/'categories.csv').open(newline='', encoding='utf-8') as f:
        categories = {r['sector']: r for r in csv.DictReader(f)}
    assert [categories[x]['label'] for x in OCC] == ['Software Development', 'Installation & Maintenance']
    assert all(categories[x][m] == '1' for x in OCC for m in MARKETS)
    output = {}
    for market in MARKETS:
        output[market] = {x: {} for x in OCC}
        with (folder/(market+'.csv')).open(newline='', encoding='utf-8') as f:
            for row in csv.DictReader(f):
                if row['series'] != 'n' or row['sector'] not in OCC:
                    continue
                t = mid(*map(int, row['month'].split('-')))
                if not mid(2020, 4) <= t <= mid(2026, 10):
                    continue
                samples = [int(row[k]) for k in DAYS]
                assert min(samples) > 0 and int(row['bad']) == 0, (market, row)
                target = output[market][row['sector']]
                assert t not in target
                target[t] = F(sum(samples), days(t))
        assert all(sorted(output[market][x]) == list(range(mid(2020, 4), mid(2026, 10)+1))
                   for x in OCC)
    return output
