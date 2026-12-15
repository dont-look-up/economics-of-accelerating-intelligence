"""Descriptive Canadian contrasts on tenths-of-a-point data. No dependencies."""
import csv
from datetime import date
from pathlib import Path
from statistics import median

def read():
    with Path('canada.csv').open() as f:
        rows = list(csv.DictReader(f))
    out = {}
    for i, row in enumerate(rows):
        month = row.pop('date')
        assert month == date(2006+i//12,i%12+1,1).strftime('%Y-%m')
        assert len(row) == 12
        out[month] = {k:round(float(v)*10) for k,v in row.items()}
    assert len(out) == 248
    return out

def gap(r,age,g):
    return r[age+'_'+g] - r[age+'_le']

def contrasts(r0,r1,ref,g):
    young = gap(r1,'y',g)-gap(r0,'y',g)
    older = gap(r1,ref,g)-gap(r0,ref,g)
    return young/10,older/10,(young-older)/10

def write(file,header,rows):
    with open(file+'.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)

def main():
    a=read()
    end='2026-08'
    starts = [k for k in a if k.startswith('2022-')]
    hist = [(f'{i}-11',f'{i+4}-08') for i in range(2006,2019)]
    rows=[]
    for group in ('helc','code','hehc'):
        for age in ('m','o'):
            for start,stop in hist+[(k,end) for k in starts]:
                rows.append([group,age,start,stop,*contrasts(a[start],a[stop],age,group)])
    write('contrasts','group reference start end youth_pp comparator_pp difference_pp',rows)
    summary=[]
    for group in ('helc','code','hehc'):
        for age in ('m','o'):
            part=[r for r in rows if r[:2]==[group,age]]
            base=[r for r in part if r[2]=='2022-11'][0]
            dates=[r[-1] for r in part if r[3]==end]
            past=[r[-1] for r in part if r[3]!=end]
            summary.append(base+[min(dates),max(dates),min(past),median(past),max(past)])
    write('summary','group ref start end youth_pp comparator_pp difference_pp date_min date_max hist_min hist_median hist_max',summary)
    stress=[]
    for group in ('helc','code','hehc','le'):
        h0,h1 = [a[t]['y_'+group] for t in ('2022-11',end)]
        for s in (25,50,75):
            for d in (-15,-5,0,5,15):
                stress.append([group,s,s+d,(h1*(s+d)-h0*s)/1000,round(s*h0/h1,4)])
    write('composition','group initial_share_pct end_share_pct change_component_pp break_even_end_pct',stress)

if __name__=='__main__':
    main()
