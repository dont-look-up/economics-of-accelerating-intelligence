"""Exploratory eligibility and precision calculations for Brazil."""
import csv
from itertools import product
from math import sqrt
from common import ROOT, rows


def reconstruct(out):
    with (ROOT/'sources'/'br_fields.csv').open(newline='', encoding='utf8') as handle:
        meta = {int(r['year']):r for r in csv.DictReader(handle)}
    r = {int(v['year']):v for v in rows('br_enterprises') if v['size']=='all'}
    gate = out.sheet('br_fieldwork','year fraction eligible_min eligible_max conditional_min conditional_max')
    stress = out.sheet('br_support','fraction0 fraction1 gain_min gain_max')
    scales = out.sheet('br_precision','series start end midpoint gain srs_se half_width size_multiplier')
    c = {}
    for y in (2024,2025):
        for z in (0,2/3,1):
            total = float(r[y]['ai'])
            yes = float(r[y]['it_yes'])
            specialist = float(r[y]['it_no'])*float(r[y]['specialist_if_no'])/100
            a = yes+z*specialist
            b = a-(100-float(meta[y]['internet_pct']))
            assert 0<total<=b<=a<=100
            c[y,z] = 100*total/a, 100*total/b
            gate(y,z,b,a,*c[y,z])
    for a,b in product((0,2/3,1), repeat=2):
        stress(a,b,c[2025,b][0]-c[2024,a][1],c[2025,b][1]-c[2024,a][0])
    for item in ('ai','hr','workflow','movement'):
        p = [float(r[y]['ai'])*(float(r[y][item])/100 if item!='ai' else 1) for y in (2024,2025)]
        se = sqrt(sum(v*(100-v)/int(meta[y]['interviews']) for v,y in zip(p,(2024,2025))))
        gap = p[1]-p[0]
        scales(item,*p,sum(p)/2,gap,se,1.96*se,(1.96*se/gap)**2)
