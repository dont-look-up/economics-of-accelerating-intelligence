"""Layout of the interval chart. Rows are looked up by complete keys."""
import csv
import sys
from pathlib import Path
from common import ROOT, F, fmt, require

rows = (('Habitat', '0', '0'), ('Habitat', '0', '1'),
        ('AllFour', '0', '0.01'), ('AllFour', '0', '0.5'),
        ('AllFour', '0', '1'), ('AllFour', '0.05', '1'))


def intervals(path):
    with (ROOT / 'results/entitlement_overlap.csv').open(newline='', encoding='utf8') as f:
        data = list(csv.DictReader(f))
    with path.open('w', newline='', encoding='utf8') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(('row', 'measure', 'low', 'high', 'center', 'radius'))
        for i, key in enumerate(rows):
            matches = [r for r in data if (r['source'], r['cap'], r['retained']) == key
                       and r['measure'] == 'gross_bp'
                       and r['width'] == '0' and r['price_scale'] == '1']
            r, = matches
            lo, hi = (F(r[k]) for k in ('low', 'high'))
            require(lo < hi, 'Expected non-singleton interval')
            out.writerow((len(rows)-i, '_'.join(key), r['low'], r['high'],
                          fmt((lo+hi)/2, 10), fmt((hi-lo)/2, 10)))


if __name__ == '__main__':
    intervals(Path(sys.argv[1]))
