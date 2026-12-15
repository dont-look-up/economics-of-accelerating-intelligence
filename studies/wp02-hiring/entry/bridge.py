"""Full chronological bridge and later disjoint years, after history.py."""
from fractions import Fraction as Q
from pathlib import Path
import argparse
from extend import BASE, GROUPS, AGES, read_data, write, contrast


def run(folder):
    if not __debug__:
        raise RuntimeError("Run Python with assertions")
    folder.mkdir(parents=True,exist_ok=True)
    dates,x=read_data()
    complete,late,trend=[],[],[]
    for g in GROUPS:
        count=0
        def values(i,j):
            return tuple((contrast(x,i,j,g,a)[0]+contrast(x,i-6,j-6,g,a)[0])/2
                         for a in AGES)
        for i in range(11,len(dates)-45):
            j=i+45
            pair=values(i,j)
            upper=max(pair)+Q(2,5)
            count=(count+1) if upper<0 else 0
            group='prior' if dates[j]<'2022-11' else ('focus' if dates[i]>='2022-01' else 'bridge')
            complete.append([group,g,dates[i],dates[j],*pair,upper,count])
            if g=='code':
                trend.append([i,j,*pair,upper])
        j=len(dates)-1
        for i in range(dates.index('2023-11'),j-12+1):
            pair=values(i,j)
            late.append([g,dates[i],dates[j],j-i,*pair,max(pair)+Q(2,5),min(pair)-Q(2,5)])
        sample=[r for r in complete if r[1]==g]
        tests=[r for r in late if r[0]==g]
        print(g,'longest',max(sample,key=lambda r:r[-1]),'bridge dates',
            sum(r[-1]>0 and r[0]=='bridge' for r in sample),'of',
            sum(r[0]=='bridge' for r in sample),'late',len(tests),
            'ranges',[(min(r[a] for r in tests),max(r[a] for r in tests)) for a in (4,5)],
            'strictly negative both',sum(r[6]<0 for r in tests),
            'strictly positive both',sum(r[7]>0 for r in tests))
    write(folder,'chronology','period group start end T_m T_o upper_both ending_streak',complete)
    write(folder,'later','group start end gap T_m T_o upper_both lower_both',late)
    write(folder,'chronoplot','month end_month code_m code_o upper_both',trend)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',type=Path,default=BASE/'results')
    run(cli.parse_args().out)
