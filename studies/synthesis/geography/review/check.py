"""Independent join and arithmetic given the sealed pre-join tables.

python3 -B check.py PATH_TO_INPUT_DIRECTORY
"""
import csv
from decimal import Decimal as D, getcontext
from itertools import product
import sys
from pathlib import Path

getcontext().prec = 40
folder = Path(sys.argv[1])


def rows(stem):
    with (folder/(stem+'.csv')).open(encoding='utf-8-sig', newline='') as src:
        return list(csv.DictReader(src))


def show(tag, *vals):
    print(tag, *(str(round(v,10)) if isinstance(v,D) else v for v in vals))


frame = {r['code']:r for r in rows('areas') if r['code']!='WLD'}
pools = {r['area']:set(r['members'].split()) for r in rows('roster')}
universe = set.union(*pools.values())
assert len(universe)==sum(map(len,pools.values()))
universe |= set(frame)
for table in ['exposure', 'origins', 'history']:
    universe.update(r['code'] for r in rows(table))
universe.discard('ROW')
assert 'WLD' not in universe

# Encode actual available outcomes before projecting onto requests.
gates = {c:set() for c in universe}
for c,r in frame.items():
    if r['A']=='1':
        gates[c].add('A')
for r in rows('exposure'):
    if r['quality'] in ['high','medium']:
        gates[r['code']].add('X')
for r in rows('history'):
    if r['first']:
        gates[r['code']].add('H')
for r in rows('benefits'):
    if r['code'] in universe and r['item']=='U' and 2019<=int(r['year'])<=2024 and r['pct']:
        gates[r['code']].add('U')
raw = rows('origins')
for c in universe:
    ok = [r['emp']!='' for r in raw if r['year']=='2022' and r['code']==c]
    assert not ok or (len(ok)==6 and all(ok)==any(ok))
    if any(ok):
        gates[c].add('T')
groups = {}
for c in sorted(universe):
    groups.setdefault(frozenset(gates[c]),[]).append(c)
for want in product([True,False], repeat=5):
    name = ''.join(l for l,y in zip('AXTUH', want) if y)
    area = [c for s in groups if s.issuperset(name) for c in groups[s]]
    if name=='AXTU':
        core = set(area)
    show('gate', name or 'all', len(area), *(sum(D(frame[c][m]) for c in area
                  if c in frame and frame[c][m]) for m in ['population','employment','gdp']))
show('labels', *sorted(core))
for yr, sig in product([2019,2022],[0,1,2,4,8,12]):
    known = {r['code']:D(r['emp']) for r in raw if r['code']!='ROW' and r['emp']
             and (int(r['year']),int(r['sigma']))==(yr,sig)}
    show('chain', yr, sig, len(known), sum(known.values()),
         len(core&known.keys()), sum(known[k] for k in sorted(core&known.keys())), known['USA'])

old = {r['code']: r for r in rows('model')}
mass = lambda c, item='E': D(old[c][item])
for item in ['E','I','Unemployed']:
    residual = sum(mass(x,item) for x in pools)-mass('X01',item)
    check = mass('X03',item)+mass('X04',item)-mass('X99',item)-mass('XA1',item)
    check -= mass('X01',item)-mass('X98',item)
    show('combined',item,residual,check)
    assert abs(residual)<=11 and abs(check)<=3
cuts = {}
for c, large, small in [('CHN','X04','XA1'),('IND','X03','X99')]:
    for item in ['E','Unemployed']:
        residual = mass(c,item)-mass(large,item)+mass(small,item)
        show('identity', c, item, residual)
        assert abs(residual)<=1
    cuts[c] = (mass(c),mass(large,'I')-mass(small,'I'))

def reach(p):
    return D('.80')*p-D('.50'),min(D('.80')*p,D('.4')/D('1.05'))-D(1)/3

def extremes(code, e, i, low, high):
    assert 0 <= low <= high <= e and 0<=i<=e
    s = min(high,max(low,i))
    t = min(high,max(low,e-i))
    show('capacities',code,e,i,low,high,s,t)
    return s, max(0,s-i), t, min(t,e-i)

ranges = []
for region, members in sorted(pools.items()):
    e,i = mass(region),mass(region,'I')
    left = members-set(cuts)
    for c in sorted(members-left):
        y,z = cuts[c]
        e -= y
        i -= z
        s = y if c in core else 0
        ranges.append(extremes(c,y,z,s,s))
    known = {c for c in left if c in old and old[c]['E']}
    missing = left-known
    supplied = sum(mass(c) for c in known)
    selected = sum(mass(c) for c in known&core)
    resid = e-supplied
    un = mass(region,'Unemployed')-sum(mass(c,'Unemployed') for c in members
                                      if c in old and old[c]['Unemployed'])
    show('balance', region, resid, un, *sorted(missing))
    if not missing or resid<0:
        assert 2*abs(resid)<=len(members)+1
        if not missing:
            assert 2*abs(un)<=len(members)+1
        low = high = selected*e/supplied
    else:
        low = selected if missing-core else selected+resid
        high = selected+resid if missing&core else selected
    ranges.append(extremes(region,e,i,low,high))
s,f,t,g = map(sum,zip(*ranges))
e = sum(mass(k) for k in pools)
i = sum(mass(k,'I') for k in pools)
for name,pop,formal in [('all',e,e-i),('lower',s,f),('upper',t,g)]:
    x = formal/pop
    show('policy',name,pop,formal,x,*reach(x))
