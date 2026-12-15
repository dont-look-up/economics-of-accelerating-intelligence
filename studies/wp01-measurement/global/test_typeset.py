"""Test every result row of the 11 typeset tables against versioned numeric files."""
from decimal import Decimal as D
import re
from unittest import TestCase
from figure_data import G, table, get


def fields(row, keys):
    return [row[k] for k in keys.split()]


def unique(items,**f):
    out=[r for r in items if all(r[k]==v for k,v in f.items())]
    if len(out)!=1:
        raise AssertionError(f"Not unique: {f}")
    return out[0]


class Tables(TestCase):
    def test_typeset(self):
        src=(G/'paper.tex').read_text(encoding='utf-8')
        parts=src.split(r'\begin{table}[h]')[1:]
        self.assertEqual(len(parts),11)
        tabs=[[[c.strip().replace('$','') for c in line.strip()[:-2].split('&')]
               for line in t.split(r'\end{table}')[0].splitlines() if line.strip().endswith(r'\\')][1:]
              for t in parts]
        self.assertEqual(list(map(len,tabs)),[5,11,6,4,6,9,2,4,4,5,7])
        def check(t,n,offset,values):
            cols=tabs[t-1][n][offset:]
            cells=[s for x in cols for s in x.split(' to ')]
            self.assertEqual(len(cells),len(values),(t,n))
            for s,y in zip(cells,values):
                if y=='':
                    self.assertEqual(s,'---')
                else:
                    self.assertLessEqual(abs(D(s)-D(y)),D('0.5')*D(10)**D(s).as_tuple().exponent,
                                         (t,n,s,y))
        for n,k in enumerate(['all_labels','frame','strict','tails','frame_without_repeats']):
            r=[unique(table('results/coverage.csv'),sample=k,mass=m)
               for m in ['population','age','employment','gdp']]
            check(1,n,1,[r[0]['n']]+[a['share_pct'] for a in r])
        frame=table('data/frame.csv')
        for n,k in enumerate('NGA IND IDN BRA CHN ZAF JPN KOR GBR DEU USA'.split()):
            x,y=map(D,fields(unique(frame,code=k),'q1_26 q2_26'))
            check(2,n,2,[x,y,y-x,100*(y/x-1)])
        starts=[(w,'q1_26') for w in ('equal','population','age','employment')]
        for n,(k,t) in enumerate(starts+[('equal','h2_25'),('equal','h1_25')]):
            r=unique(table('results/contrasts.csv'),case='earlier' if n>3 else 'primary',
                     weight=k,start=t)
            check(3,n,1,fields(r,'low_start low_end high_start high_end change ratio_change_pct'))
        for n,k in enumerate(['direct','world','geography','geography']):
            f={'sample':'tails'} if n<3 else {'radius_pp':'0.05','source':'csv'}
            rows=table('employment/'+('bounds.csv' if n<3 else 'sensitivity.csv'))
            check(4,n,1,[v for met in ('gap_change_pp','ratio_change_pct') for v in
                         fields(unique(rows,case=k,metric=met,**f),'min' if n==0 else 'min max')])
        marker=get()
        for n,r in enumerate(tabs[4]):
            p={x['code']:x for x in frame if x['repeated']==r[0]}
            self.assertEqual(set(p),set(re.findall('[A-Z]{3}',r[1]+' '+r[2])))
            for code,x in p.items():
                check(5,n,3,[marker[code],x['q1_26'],x['q2_26']])
        for n,r in enumerate(tabs[5]):
            a=unique(table('results/pools.csv'),estimate_weight=r[0].lower(),remove='',
                     scenario='example' if r[1]=='C2' else 'all',pool_weight=r[2].lower(),
                     assumption='free' if r[3]=='Free' else 'monotone')
            check(6,n,4,fields(a,'minimum maximum radius_allowing_zero'))
        plans=table('disclosure/robust.csv')
        for n,k in enumerate(['age','equal']):
            for i,m in enumerate(['age','revealed','hidden']):
                opt=min((r for r in plans if r['target']==k and r['mode']==m
                         and D(r['error'])==0 and D(r['diameter'])==0),key=lambda x:int(x['budget']))
                self.assertEqual(tabs[6][n][i+1],opt['budget']+' ('+opt['minimizers']+')')
        for n,r in enumerate(tabs[7]):
            rows=[unique(plans,target='age',budget='7',error=f'{D(r[0]):.10f}',mode=m)
                  for m in ['age','revealed','hidden']]
            check(8,n,1,[x['diameter'] for x in rows]+[rows[-1]['prior_plan']])
        for n,r in enumerate(tabs[8]):
            check(9,n,2,[unique(table('display/joint.csv'),target='age',mode=m,
                                e1=f'{D(r[0]):.10f}',e2=f'{D(r[1]):.10f}')['minimum']
                         for m in ['age','hidden']])
        pairs=[('h1_25','persons'),('h2_25','persons'),('h1_25','firms'),
               ('persons','firms'),('small','large')]
        for n,(x,y) in enumerate(pairs):
            check(10,n,1,fields(unique(table('results/survey.csv'),sample='complete_EU',x=x,y=y),
                                'rho rho_min rho_max partial'))
        for n,row in enumerate(tabs[10]):
            check(11,n,1,fields(unique(table('results/work.csv'),age=row[0].replace('--','–')),
                                'use work_given_user work_population'))
