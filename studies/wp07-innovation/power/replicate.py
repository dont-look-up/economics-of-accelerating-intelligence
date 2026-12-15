"""Run python3 -B replicate.py to verify the archived calculations and current chapter."""
import argparse
import csv
import io
from decimal import Decimal, localcontext
from fractions import Fraction as F

import audit
import bounds
import mobility as m
import survey as s


def data_tables():
    p=s.panel()
    out=s.all_tables()
    out.update(deferral=list(m.deferral(p)),gains=list(s.gains(p)),timing=list(s.timing(p)),trend=list(s.trend(p)),
               tariff=list(s.tariff(p)),profiles=list(s.profiles()),
               mobility=list(m.mobility()),efficiency=list(m.efficiency()),
               windows=list(m.windows()),destination=list(m.destination()),
               enumeration=list(bounds.enumerated()),paired=list(m.enumerate_dispatch()))
    out['checks']=audit.test(out)
    return out


def number(v,places=9,group=False):
    if v is None:
        return ''
    if isinstance(v,str):
        return v
    bounds.check(type(v) in (int,F))
    with localcontext() as ctx:
        ctx.prec=48
        x=Decimal(v.numerator)/Decimal(v.denominator)
        return format(x,(',' if group else '')+'.'+str(places)+'f')


def csv_text(rows,sep=','):
    fields=list(rows[0])
    stream=io.StringIO()
    writer=csv.writer(stream,delimiter=sep,lineterminator='\n')
    writer.writerow(fields)
    for row in rows:
        bounds.check(list(row)==fields)
        writer.writerow([number(x).rstrip('0').rstrip('.') if isinstance(x,F) else x
                         for x in row.values()])
    return stream.getvalue()


def main():
    from typeset import tables
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true',help='regenerate derived files only')
    options=parser.parse_args()
    print(audit.clocks())
    t=data_tables()
    exported={'results/'+k+'.csv':csv_text(rows) for k,rows in t.items()}
    exported.update(tables(t,number,csv_text))
    for name,data in sorted(exported.items()):
        path=s.ROOT/name
        encoded=data.encode('utf8')
        if options.write:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(encoded)
        elif not path.is_file() or encoded!=path.read_bytes():
            raise SystemExit('Mismatch or missing generated output in '+name)
    for folder in ('results','tables'):
        stale=[v.name for v in (s.ROOT/folder).iterdir() if v.is_file() and
               v.suffix in ('.tex','.csv') and folder+'/'+v.name not in exported]
        if stale:
            raise SystemExit(f'Untracked generated file in {folder} {stale}')
    for row in t['checks']:
        print(f"{row['test']:<32}{row['count']:>10,}")
    print('Regenerated' if options.write else 'Verified',len(exported),'derived files')


if __name__=='__main__':
    main()
