"""Extract the international panel from hashed, public inputs. No network."""
import argparse
import csv
import io
import sys
import zipfile
from collections import Counter
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "shared/data"))
from source import checked  # noqa: E402

VINTAGES = ('h1_25', 'h2_25', 'q1_26', 'q2_26')
LABELS = ['H1 2025', 'H2 2025', 'Q1 2026', 'Q2 2026']
ALIASES = {
    'South Korea': 'KOR', 'Taiwan': 'TWN', 'Czech Republic': 'CZE',
    'Vietnam': 'VNM', 'Slovakia': 'SVK', 'Bosnia And Herzegovina': 'BIH',
    'Türkiye': 'TUR', 'Egypt': 'EGY', "Cote D'Ivoire": 'CIV', 'Iran': 'IRN',
    'Gambia': 'GMB', 'French Guiana': 'GUF', 'Venezuela': 'VEN', 'Kyrgyzstan': 'KGZ',
    'Russia': 'RUS', 'Congo': 'COG', 'Congo (DRC)': 'COD', 'Laos': 'LAO',
    'Somalia': 'SOM', 'Syria': 'SYR',
}


def dicts(path, enc='utf-8-sig'):
    with path.open(encoding=enc, newline='') as f:
        yield from csv.DictReader(f)


def save(path, records):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(records[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(records)


def unique(a, k, v):
    if k in a:
        raise ValueError(f"duplicate key: {k}")
    a[k] = v


def age_projection(archive, dest):
    """Keep 2024 and classification only. Country notes are not copied."""
    z = zipfile.ZipFile(archive)
    def table(prefix, skip):
        name, = [name for name in z.namelist() if name.startswith(prefix)]
        with io.TextIOWrapper(z.open(name), encoding="utf-8-sig", newline="") as src:
            for _ in range(skip):
                next(src)
            yield from csv.DictReader(src)
    regions = {}
    for r in table('Metadata_Country_', 0):
        unique(regions, r['Country Code'], (r['Region'], r['IncomeGroup']))
    rows = {}
    for r in table('API_', 4):
        k = r['Country Code']
        if r['Indicator Code'] != 'SP.POP.1564.TO':
            raise ValueError('unexpected WDI series')
        if k == 'INX' and r['Country Name'] == 'Not classified':
            continue  # aggregate lacking a country metadata entry in this vintage
        reg, group = regions[k]
        if reg or k == 'WLD':
            unique(rows, k, dict(code=k, wdi_name=r['Country Name'], region=reg,
                                 wdi_income_group=group, age=r['2024']))
    save(dest, [rows[k] for k in sorted(rows)])
    z.close()


def vendor(path, end):
    ans = {}
    for r in dicts(path, "mac_roman"):
        if list(r) != ['Economy'] + [v+' AI Diffusion' for v in LABELS[:end]]:
            raise ValueError("unexpected headings")
        values = []
        for v in list(r.values())[1:]:
            if not v.endswith('%') or not 0 <= Decimal(v[:-1]) <= 100:
                raise ValueError("unexpected units or support")
            values.append(Decimal(v[:-1]))
        unique(ans, r["Economy"], tuple(values))
    return ans


def main(folder, dest, live):
    age = HERE / 'data/age2024.csv'
    if live:
        age = dest / 'age2024.csv'
        age_projection(checked(folder, "age.zip"), age)
    universe = {}
    for r in dicts(age):
        unique(universe, r['code'], r)
    names = {}
    pop, gdp, emp = {}, {}, {}
    for file, series in [('population.csv', pop), ('gdp.csv', gdp)]:
        for r in dicts(checked(folder, file)):
            if r['Year'] == '2024':
                key = r['Country Code']
                unique(series, key, Decimal(r['Value']))
                if series is pop and key in universe:
                    unique(names, r['Country Name'], key)
    for r in dicts(checked(folder, 'employment.csv')):
        if (r['year'], r['sex'], r['sector']) == ('2024', 'total', 'total'):
            if r['area_type'] == 'country' or (r['area_code'], r['area_type']) == ('X01','world'):
                k = 'WLD' if r['area_type'] == 'world' else r['area_code']
                if r['provisional'] != 'false':
                    raise ValueError("provisional employment weight")
                unique(emp, k, int(Decimal(r['employment_thousands']) * 1000))
    ms, old = vendor(checked(folder,'ms26q2.csv'),4), vendor(checked(folder,'ms26q1.csv'),3)
    if 'Czechia' in old:
        unique(old, 'Czech Republic', old.pop('Czechia'))
    if set(old) != set(ms):
        raise ValueError(f"changed label set: {set(ms) ^ set(old)}")
    labels = {}
    for label in ms:
        k = ALIASES.get(label) or names[label]
        unique(labels, k, label)
        if k not in universe and k not in ('TWN','GUF'):
            raise ValueError(f"aggregate or unmatched region: {k}")
    frequencies = Counter(ms.values())
    paths = sorted([key for key, n in frequencies.items() if n > 1])
    rows = []
    for k in sorted(set(universe) | set(labels)):
        name = labels.get(k,'')
        meta = universe.get(k,{})
        if k == 'WLD':
            status = 'denominator'
        elif not name:
            status = 'no use series'
        elif k not in pop:
            status = 'no WDI population'
        elif k not in gdp:
            status = 'no 2024 GDP'
        else:
            status = 'in frame'
        row = dict(code=k, label=name, mapping=('alias' if name in ALIASES else 'exact') if name else '',
                   wdi=meta.get('wdi_name',''), region=meta.get('region',''),
                   wdi_income_group=meta.get('wdi_income_group',''), status=status,
                   population=pop.get(k), age=meta.get('age'), employment=emp.get(k), gdp=gdp.get(k),
                   repeated='C'+str(paths.index(ms[name])+1) if name and ms[name] in paths else '')
        row.update(zip(VINTAGES, ms.get(name, ('',)*4)))
        row.update(zip(['prior_'+v for v in VINTAGES[:3]],old.get(name, ('',)*3)))
        rows.append(row)
    save(dest / 'frame.csv', rows)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder', type=Path)
    p.add_argument('destination', type=Path)
    p.add_argument('--live-age', action='store_true', help='Re-extract from matching WDI archive')
    a = p.parse_args()
    main(a.folder, a.destination, a.live_age)
