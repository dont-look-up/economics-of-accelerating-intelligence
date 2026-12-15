"""Map CHAT names to individual WDI 2024 identifiers by spelling only."""
from pathlib import Path
import csv

SPECIAL = {
    'Bosnia-Herzegovina':'BIH','Burma':'MMR','Czech Republic':'CZE',
    'Democratic Republic of the Congo':'COD','Egypt':'EGY','Gambia':'GMB',
    'Hong Kong':'HKG','Iran':'IRN','Ivory Coast':'CIV','Kyrgyzstan':'KGZ',
    'Laos':'LAO','Macedonia':'MKD','Republic of the Congo':'COG',
    'Russia':'RUS','Somalia':'SOM','South Korea':'KOR','Swaziland':'SWZ',
    'Syria':'SYR','Turkey':'TUR','Venezuala':'VEN','Vietnam':'VNM','Yemen':'YEM',
}
OUT = {
    'Czechoslovakia':'predecessor overlaps more than one modern unit',
    'Indochina':'historical territory overlaps several current units',
    'North Vietnam':'subterritory overlaps Vietnam series',
    'South Vietnam':'subterritory overlaps Vietnam series',
    'South Yemen':'subterritory overlaps Yemen series',
    'Taiwan':'TWN absent as separate WDI unit in WP01-G',
    'French Guiana':'GUF absent as separate WDI unit in WP01-G',
}
BOUNDARY = {
    'RUS':'source combines USSR and Russia',
    'DEU':'source combines West Germany and Germany',
    'KOR':'use South Korea only',
    'CZE':'use Czech Republic only',
    'SVK':'use Slovak Republic only',
    'VNM':'use Vietnam only',
    'YEM':'use Yemen only',
    'SDN':'history predates independence of South Sudan',
    'SRB':'historical boundary may differ from current Serbia',
    'MNE':'historical boundary may differ from current Montenegro',
    'PAK':'partition and secession may alter historical series',
    'IND':'partition may alter historical series',
    'BGD':'historical coverage may start after secession',
    'ETH':'historical border with Eritrea may shift',
    'ERI':'historical coverage may start after independence',
    'CHN':'use China series separately from Hong Kong',
    'HKG':'use Hong Kong separately',
    'IRL':'historical coverage may differ from current Ireland',
    'GBR':'earlier series may include Ireland',
    'VEN':'unique spelling variant in the source',
}
def save(path, fields, rows):
    path = Path(path)
    path.parent.mkdir(exist_ok=True,parents=True)
    with path.open('w',encoding='utf-8',newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=fields,lineterminator='\n',extrasaction='ignore')
        writer.writeheader()
        writer.writerows(rows)

def read(path):
    with Path(path).open(encoding='utf-8',newline='') as handle:
        yield from csv.DictReader(handle)

def match(source, dest):
    names = sorted(set(r['country_name'] for r in read(source / 'historical-adoption-of-technology.csv')))
    wdi = [r for r in read(source/'frame.csv') if r['wdi']]
    assert len(wdi)==218 and len(names)==161
    save(dest/'frame.csv', 'code wdi region wdi_income_group population employment gdp'.split(),wdi)
    codes = {r['wdi']:r['code'] for r in wdi if r['code']!='WLD'}
    assert len(codes)==217
    matchlist = []
    for name in names:
        code = SPECIAL.get(name) or codes.get(name) or ''
        method = 'variant' if name in SPECIAL else 'identical' if code else 'out'
        assert (name in OUT) == (not code), name
        assert not code or code in codes.values(), code
        matchlist.append(dict(name=name,code=code,method=method,remark=OUT.get(name,BOUNDARY.get(code,''))))
    matched = [row['code'] for row in matchlist if row['code']]
    assert len(matched) == len(set(matched)) == 154
    save(dest/'countries.csv','name code method remark'.split(),matchlist)

if __name__=='__main__':
    from sys import argv
    match(Path(argv[1]),Path(argv[2]))
