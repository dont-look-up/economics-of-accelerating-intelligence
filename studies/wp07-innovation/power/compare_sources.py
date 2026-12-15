"""Optional recheck with local pipe-separated extracts of the public CSO tables.

Usage: python3 -B compare_sources.py DIRECTORY
Supply I20.txt ... I24.txt, I.txt, T.txt, H.txt. Use one line per row with
year or row label in the first field and | separators between cells, in the
same order as the respective publication. This reader makes no web requests.
"""
import argparse
from fractions import Fraction as F
from pathlib import Path
import re

from bounds import check
from survey import KEYS, read


def rows(folder,name):
    data=(folder/(name+'.txt')).read_text(encoding='utf8')
    for line in data.splitlines():
        if '|' not in line:
            continue
        text=re.sub(r'^L[0-9]+:\s*','',line).strip().strip('|')
        fields=[v.strip().replace(',','') for v in text.split('|')]
        yield fields[0],fields[1:]


def match(entries,label,count):
    values=[v for k,v in entries if k==label and len(v)==count]
    check(len(values)==1)
    return values[0]


def compare(folder):
    t=list(rows(folder,'T'))
    h=list(rows(folder,'H'))
    n=0
    for key in ('I20','I21','I22','I23','I24','I'):
        data=list(rows(folder,key))
        for r in read('cso.csv'):
            if r['source']!=key:
                continue
            # Tables in two releases have an additional plot with four
            # quarterly fields. Only Table 1 ends in a percentage.
            annual=[(k,v) for k,v in data if k.isdigit() and len(v)==4 and v[-1].isdigit() and 0<=int(v[-1])<=100]
            a=match(annual,r['year'],4)
            q=match(data,r['year'],5)
            check(a[:3]==[r[k] for k in ('dc_gwh','other_gwh','total_gwh')],
                  q==[r[k] for k in KEYS+('dc_gwh',)])
            n+=8
    for r in read('cso-overall.csv'):
        row=match(t,r['year'],9)
        check(row[:5]==[r[k] for k in KEYS+('total_gwh',)])
        n+=5
    check(n==458)
    tariff=match(t,'Large Energy Users',10)
    check(tariff==[v['large_gwh'] for v in read('cso-tariff.csv')])
    n+=10
    for r in read('cso-profile.csv'):
        i=int(r['starting_hour'])
        v=match(h,f'{i:02d}:00<{(i+1)%24:02d}:00',4)
        check([F(x) for x in v]==[F(r['v'+str(y)]) for y in range(2022,2026)])
        n+=4
    check(n==564)
    return n


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory',type=Path)
    print('Source display comparisons passed',compare(parser.parse_args().directory))
