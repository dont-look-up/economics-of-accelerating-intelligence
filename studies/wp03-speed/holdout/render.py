"""Format the frozen output tables and figure data. No estimation or tuning."""
import csv
import lzma
from pathlib import Path

BASE=Path(__file__).resolve().parent
def load(name):
    path=BASE/'results'/(name+'.csv')
    packed=path.with_suffix('.csv.xz')
    # The publication stores large source tables as XZ. A full rerun
    # in a clean tree produces their ordinary CSV counterparts instead.
    if packed.is_file():
        with lzma.open(packed,mode='rt',encoding='utf-8',newline='') as f:
            return list(csv.DictReader(f))
    with path.open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))
def lines(name,rows):
    (BASE/name).write_text(''.join(' & '.join(r)+r'\\'+'\n' for r in rows))
def num(v):
    return f"{float(v):.3f}"

def build():
    by={(r['task'],r['model'],r['window']):r for r in load('scores')}
    names={'fixed':'Fixed 1995--2007','last':'Last month','pool3':'Trailing 3 months',
        'pool12':'Trailing 12 months','damped':'Damped','ridge':'Ridge, all rows',
        'ridge_un':'Ridge, U and N inputs','blend':'Equal blend'}
    scores=[]
    for m,label in names.items():
        q,d=[by[t,m,'all'] for t in ('UE','D12')]
        scores.append([label]+list(map(num,[q['mae'],q['rmse'],q['all9_mae_pp'],
                                             d['mae'],d['rmse'],d['worst']])))
    lines('score_rows.tex',scores)
    bands=[]
    for k,name in [('2008_09','2008--09'),('2010_17','2010--17'),('2018_19','2018--19'),
                   ('2020_21','2020--21'),('2022_25','2022--Sep 2025')]:
        row=[name]
        for task in ('UE','D12'):
            r=[by[task,m,'inside_'+k] for m in ('fixed','pool3','pool12','ridge')]
            row.extend([r[0]['n']]+[num(x['mae']) for x in r])
        bands.append(row)
    lines('period_rows.tex',bands)
    chart={}
    for r in load('durations'):
        if r['task']=='D12':
            x=chart.setdefault(r['origin'],{'target':r['actual']})
            if x['target']!=r['actual']: raise ValueError('inconsistent targets')
            x[r['model']]=r['prediction']
    if len(chart)!=203: raise ValueError('incomplete chart')
    with (BASE/'figure.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(('origin','index','target','fixed','pool3'))
        for j,(date,values) in enumerate(sorted(chart.items())):
            w.writerow((date,j,values['target'],values['fixed'],values['pool3']))

if __name__=='__main__':
    build()
