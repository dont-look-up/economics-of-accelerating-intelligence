"""Independent ex post audit of four selected-set bounds. Pass chapter root.

No simplex calls or imported analysis code. Work in half people. The check
takes the 84 memberships as given and does not validate that interpretation.
"""
from fractions import Fraction as Q
from pathlib import Path
import csv
import json
import sys


root = Path(sys.argv[1])


def read(name, folder='inputs'):
    with (root/folder/(name+'.csv')).open(newline='', encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


area = {r['code'] for r in read('areas') if r['A']=='1'}
clean = {r['code'] for r in read('areas') if r['shared_earlier']=='0'}
occ = {r['code']:int(r['year']) for r in read('exposure')
       if r['quality'] in {'high','medium'}}
trade = {r['code'] for r in read('origins')
         if r['year']=='2022' and r['emp'] and r['sigma']=='1'}
ui = {}
for r in read('benefits'):
    if r['item']=='U' and r['pct'] and 2019<=int(r['year'])<=2024:
        ui[r['code']] = max(ui.get(r['code'],0),int(r['year']))
groups = {}
groups['AXTU'] = area & occ.keys() & trade & ui.keys()
groups['strict'] = {c for c in groups['AXTU'] & clean
                    if 2019<=occ[c]<=2025 and 2022<=ui[c]}
assert [len(g) for g in groups.values()]==[47,27]

people = sorted(c for r in read('roster') for c in r['members'].split())
n = len(people)
positions = {c:k for k,c in enumerate(people)}
assert n==len(positions)==189
records = {r['code']:r for r in read('model')}
lower = [0]*n
matrix = []


def add(coefs,limit):
    matrix.append((coefs,limit))


for j,c in enumerate(people):
    if records.get(c,{}).get('E'):
        lower[j] = 2*int(records[c]['E'])-1
        add({j:1},2)
    add({n+j:1,j:-1},lower[j])
assert len(matrix)==373
rows = {r['area']:r['members'].split() for r in read('hypotheses','results')
        if r['hypothesis']=='qualified'}
assert len(rows)==84
for g,mem in sorted(rows.items()):
    assert len(mem)==len(set(mem))
    jset = [positions[c] for c in mem]
    for field,offset,shift in [('E',0,sum(lower[j] for j in jset)),('I',n,0)]:
        tot = 2*int(records[g][field])-shift
        for sign in (1,-1):
            add({j+offset:sign for j in jset},1+sign*tot)
assert len(matrix)==709

cert = json.loads((root/'certificates/qualified.json').read_text())['cases']['0']
for group,selected in groups.items():
    index = [positions[c] for c in sorted(selected)]
    base = sum(lower[j] for j in index)
    # A positive lower denominator is needed for *all* feasible allocations.
    assert base>0
    for side,sgn in [('lo',-1),('hi',1)]:
        rec = cert[group+'_'+side]
        x = Q(rec['x'])
        v = list(map(Q,rec['v']))
        multipliers = {int(k):Q(t) for k,t in rec['y'].items()}
        assert len(v)==2*n and min(v)>=0 and min(multipliers.values())>=0
        assert set(multipliers)<=set(range(len(matrix)))
        e = base+sum(v[j] for j in index)
        i = sum(v[n+j] for j in index)
        assert x==1-i/e
        # Maximize signed deviations in formal mass relative to x*E.
        target = [Q(0)]*(2*n)
        for j in index:
            target[j],target[j+n] = sgn*(x.denominator-x.numerator),-sgn*x.denominator
        shift = sgn*(x.denominator-x.numerator)*base
        assert sum(t*p for t,p in zip(target,v))+shift==0
        dual = [Q(0)]*len(target)
        value = shift
        for k,(row,b) in enumerate(matrix):
            y = multipliers.get(k,Q(0))
            slack = b-sum(a*v[j] for j,a in row.items())
            assert slack>=0 and y*slack==0
            for j,a in row.items():
                dual[j] += a*y
            value += y*b
        assert value==0
        for d,t,u in zip(dual,target,v):
            assert d>=t and (d-t)*u==0
        diff = Q(4,5)*x-Q(1,2)
        funded = min(Q(4,5)*x,Q(8,21))-Q(1,3)
        show = lambda z:format(float(z*100),'.9f')
        print(group,side,'E',e/2,'I',i/2,'formal share',x,show(x),
              'reach gap',show(diff),'funded gap',show(funded))
