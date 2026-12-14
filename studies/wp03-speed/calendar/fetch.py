"""Optional live cross-check. Never overwrite the pinned release."""
import csv
from io import StringIO
from decimal import Decimal
from urllib.request import urlopen
from flows import HERE


def decode(raw):
    rows=csv.reader(StringIO(raw))
    dates,series=next(rows)
    if dates.strip('\ufeff').lower() not in ('date','observation_date'):
        raise ValueError('unexpected header')
    data={}
    for dt,value in rows:
        key=dt[:7]
        if key in data or dt!=key+'-01':
            raise ValueError(dt)
        if value in ('','.'):
            data[key]='.'
        else:
            x=Decimal(value)
            if x!=int(x) or x<0:
                raise ValueError(value)
            data[key]=str(int(x))
    return series,data


def main():
    with (HERE/'data/manifest.csv').open() as f:
        ids=list(csv.DictReader(f))
    with (HERE/'data/flows.csv').open() as f:
        saved=list(csv.DictReader(f))
    changed=0
    for series in ids:
        key=series['cell']
        url='https://fred.stlouisfed.org/graph/fredgraph.csv?id='+series['id']
        with urlopen(url,timeout=45) as f:
            code,data=decode(f.read().decode('utf-8-sig'))
        if series['id']!=code:
            raise ValueError('wrong series')
        diff=[(r['month'],r[key],data.get(r['month'])) for r in saved if data.get(r['month'])!=r[key]]
        print(code,len(diff),'different or missing entries. First three',diff[:3])
        changed+=len(diff)
    if changed:
        raise SystemExit('Reconcile live revisions before updating the archived vintage.')


if __name__=='__main__':
    main()
