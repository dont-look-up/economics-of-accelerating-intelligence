"""Partial identification of affiliate sales to India by host and activity.
Reserve Bank of India, survey of software and ITES exports FY2024-25 and FY2025-26,
Tables 9 and 10, 'To India' only. See sources.md for provenance and rights.
"""
import csv
from hashlib import sha256
from pathlib import Path
from fractions import Fraction as F
import sys

from independent import get_path, get

SERVICES = ('IT', 'products', 'BPO', 'engineering', 'other_services')
HOSTS = ('US', 'UK', 'DE', 'CA', 'NL', 'SG', 'other_hosts')
GROUPS = {'UK': ('UK',), 'US': ('US',), 'combined': HOSTS[:2], 'rest': HOSTS[2:]}
DIGEST = 'a116dd5c45caf58ed13970e6c62c54be7de831106f1139ff8563dc7048975e9f'


def extract(base):
    file = Path(__file__).with_name('reverse.csv')
    assert sha256(file.read_bytes()).hexdigest() == DIGEST
    with file.open(encoding='utf-8', newline='') as source:
        raw = list(csv.DictReader(source))
    assert [x['period'] for x in raw] == ['2024-25', '2025-26']
    years = []
    for row, version in zip(raw, ['affiliate_prior', 'affiliate']):
        y = {key: int(value) for key, value in row.items() if key != 'period'}
        assert sum(y[x] for x in SERVICES) == y['total'] == sum(y[x] for x in HOSTS)
        for h in get(base, version):
            assert h['reverse_to_India'] == y['total' if h['host'] == 'all' else h['host']]
        years.append(y)
    return years


def intervals(y, order):
    left = 0
    spans = {}
    for item in order:
        spans[item] = (left, left+y[item])
        left += y[item]
    assert left == y['total']
    return spans


def witness(y, group, service, high):
    """Selected hosts at the left. Selected activity at left or right.
    Intervals are in rupees crore. Intersections give the entire host-by-activity table.
    """
    rows = intervals(y, sorted(HOSTS, key=lambda h: h not in group))
    cols = intervals(y, sorted(SERVICES, key=lambda j: (j == service) != high))
    table = {(h, j): max(0, min(b, d)-max(a, c))
             for h, (a, b) in rows.items() for j, (c, d) in cols.items()}
    assert all(sum(table[h, j] for j in SERVICES) == y[h] for h in HOSTS)
    assert all(sum(table[h, j] for h in HOSTS) == y[j] for j in SERVICES)
    x = sum(table[h, service] for h in group)
    g = sum(y[h] for h in group)
    assert x == (min(g, y[service]) if high else max(g+y[service]-y['total'], 0))
    return x, table


def results(years):
    for j in ('other_services', 'BPO'):
        for key, hosts in GROUPS.items():
            a, b, c, d = [witness(y, hosts, j, high)[0]
                          for y in years for high in [False, True]]
            change = sum(years[1][h]-years[0][h] for h in hosts)
            yield j, key, a, b, c, d, c-b, d-a, change


def run(base):
    years = extract(base)
    out = list(results(years))
    uk, us, combined, rest, bpo = out[:5]
    assert uk[-3:] == (-32985, -30820, -32517)
    assert us[-3:] == (-4665, -173, -1870)
    assert combined[-3:] == (-37182, -32690, -34387)
    assert rest[-3:] == (832, 5324, 3627)
    assert bpo[-3:] == (-76, 128, -32517)
    assert F(uk[-2], uk[-1]) > F('.9478') and F(bpo[-3], bpo[-1]) < F('.00234')
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(['activity', 'host_group', 'old_lo', 'old_hi', 'new_lo', 'new_hi',
                     'min_change', 'max_change', 'all_activity_change'])
    writer.writerows(out)


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    run(get_path())
