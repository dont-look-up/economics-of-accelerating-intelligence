"""Report denominators and intersections independently of comparison tables."""
from collections import Counter
from fractions import Fraction
import csv
from pathlib import Path
import sys


def read(f):
    with f.open() as f:
        return list(csv.DictReader(f))


def main(folder,inputs):
    e=read(folder/'events.csv')
    g=read(folder/'growth.csv')
    frame={r['code']:r for r in read(inputs/'data/frame.csv')}
    eligible={}
    for v in ('pc','tractor','line','power'):
        records=[r for r in e if r['measure']==v and r['threshold']=='1']
        eligible[v]={r['code'] for r in records if r['state']=='eligible'}
        print(v,dict(sorted(Counter(r['state'] for r in records).items())))
        if v=='pc':print('pc eligible',','.join(sorted(eligible[v])))
    print('all comparison support',len(set.intersection(*eligible.values())))
    for v in ('tractor','line','power'):
        for name in ('band','near','band_full','first','shared_band'):
            rows=[r for r in g if r['measure']==v and r['sample']==name]
            countries=[r['code'] for r in rows]
            act=eligible[v]&eligible['pc']
            pop=sum(Fraction(frame[c]['population']) for c in countries)/Fraction(frame['WLD']['population'])
            print(v,name,'count',len(rows),'also-eligible',len(act.intersection(countries)),
                  'quadruple PC',sum(int(r['pc_ge4']) for r in rows),
                  'other',sum(int(r['other_ge4']) for r in rows),
                  'regions',len({frame[c]['region'] for c in countries}),
                  'present pop',round(float(pop),6))
            if v=='tractor' and name=='band': print('band sample',','.join(countries))
    print('PC-eligible with tractor records')
    for row in e:
        if row['measure']=='tractor' and row['threshold']=='1' and row['code'] in eligible['pc']:
            print(row['code'],row['state'])

if __name__=='__main__': main(Path(sys.argv[1]),Path(sys.argv[2]))
