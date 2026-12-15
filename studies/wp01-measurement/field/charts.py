"""Plot data for the three PDF figures. No input beyond this directory."""
from argparse import ArgumentParser
import csv
from pathlib import Path
import destinations
from quality import H, ARMS, F, gain, bonferroni, tidy_rows, standardize

ROOT=destinations.ROOT
LABELS={'journalist':'Journalists','software':'Software developers','legal':'Legal professionals',
        'accounting':'Accountants','service':'Customer service','marketing':'Marketing',
        'finance':'Financial advisers','hr':'HR professionals','office':'Office clerks',
        'teacher':'Teachers','support':'IT support','all':'All, aggregate alone'}


def run(out):
    out.mkdir(exist_ok=True,parents=True)
    rows=[]
    for r in range(0,61,5):
        row={'repair':r}
        for j,g in enumerate(ARMS,1):
            a,sa,b,sb=H[g]
            est=gain(a/60,sa/60,b,sb,r,0,bonferroni(4))
            for key in ('gain','low','high'):
                row[key+str(j)]=est[key]
            row['extra'+str(j)]=est['gain']-5
        rows.append(row)
    destinations.dump(out/'plot-repair.csv',tidy_rows(rows))
    rows=[]
    for q in range(0,101,5):
        R,S=F['ratings']['eligible']
        r,s=F['ratings']['ineligible']
        value=r+(R-r)*q/100
        radius=bonferroni(2)*(s+(S-s)*q/100)
        rows.append(dict(share=q,rating=value,low=value-radius,high=value+radius))
    destinations.dump(out/'plot-rating.csv',tidy_rows(rows))

    bounds={r['case']:100*r['negative_above'] for r in standardize()}
    (out/'plot-crossings.tex').write_text(
        r'\def\pointcross{%.8f}' % bounds['plugin']+'\n'+
        r'\def\jointcross{%.8f}' % bounds['joint']+'\n')

    # All intervals use independent rows, with the final two rows
    # incorporating joint restrictions on the occupational weights.
    data=destinations.load()
    def read(file):
        with (out/file).open(encoding='utf-8') as f:
            return list(csv.DictReader(f))
    rows=[(r['group'],float(r['minimum_pct']),float(r['maximum_pct']))
          for r in read('isolated.csv') if r['scale']=='1']
    rows=sorted((x for x in rows if x[0]!='all'),key=lambda x:-x[1])+[
          x for x in rows if x[0]=='all']
    labels=dict(LABELS,primary='All, seven columns',extra='All, ten columns')
    for r in read('destination.csv'):
        if (r['target'],r['widening'],r['restriction'])==('different','1','all'):
            rows.append(('primary',float(r['minimum_pct']),float(r['maximum_pct'])))
    for r in read('extensions.csv'):
        if r['case']=='all_E3_1':
            rows.append(('extra',float(r['minimum_pct']),float(r['maximum_pct'])))
    tex=[]
    for i,(k,x,y) in enumerate(rows):
        group=data[k] if k in data else data['all']
        person_pct=group['saves']*group['different']/10000
        tex.append(r'\fieldrow{%s}{%s}{%.6f}{%.6f}{%.6f}{%s}'%(
                   14-i,labels[k],x,y,person_pct,'ink' if i>=11 else 'sea'))
    if len(rows)!=14: raise ValueError('check plot selection')
    (out/'plot-people.tex').write_text('\n'.join(tex)+'\n')


if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('--out',type=Path,default=ROOT/'results')
    run(p.parse_args().out)
