"""Additional diagnostics after the initial analysis. All inputs are local."""
from decimal import Decimal, localcontext
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
from pathlib import Path
from math import prod
import argparse,csv
from smoothing import Shares,Failure

BASE=Path(__file__).resolve().parent
GROUPS=('helc','code','hehc')
AGES=('m','o')
ERR=Q(1,20)
STEPS=[1,3,6,12]
HASH='119ebaab43b770a7fd50665d12a4e531e21127a448900813b2018f576d363114'


def records(f):
    with f.open(encoding='utf-8',newline='') as src:
        return list(csv.DictReader(src))


def read_data():
    source=BASE/'canada.csv'
    if sha256(source.read_bytes()).hexdigest()!=HASH:
        raise ValueError('input checksum')
    cells=records(source)
    months=tuple(r.pop('date') for r in cells)
    assert months==tuple(f'{2006+j//12}-{j%12+1:02d}' for j in range(248))
    labels=[a+'_'+g for a in ('y','m','o') for g in ('hehc','helc','le','code')]
    assert all(list(k)==labels for k in cells)
    assert all(0<=Q(h)<=100 and (Q(h)*10).denominator==1 for r in cells for h in r.values())
    # The native unit of storage and all graph equations is 1/20 percentage point.
    return months,{k:tuple(int(Q(r[k])*20) for r in cells) for k in labels}


def show(x):
    if isinstance(x,Q):
        with localcontext() as ctx:
            ctx.prec=35
            return format(Decimal(x.numerator)/x.denominator,'.8f')
    return x


def write(path,name,fields,rows):
    with (path/(name+'.csv')).open('w',encoding='utf-8',newline='') as f:
        cols=fields.split()
        w=csv.writer(f,lineterminator='\n')
        w.writerow(cols)
        for row in rows:
            assert len(row)==len(cols)
            w.writerow([show(x) for x in row])


def keys(g,a):
    # T = change(key 0) - change(key 1) - change(key 2) + change(key 3)
    return ('y_'+g,'y_le',a+'_'+g,a+'_le')


def level_ratio(x,y):
    """Returns 100 times (numerator product / denominator product − 1)."""
    if min(y)<=0:
        return ''
    return 100*(Q(prod(x),prod(y))-1)


def contrast(data,i,j,g,a):
    h,l,m,n=keys(g,a)
    up=[data[h][j],data[l][i],data[m][i],data[n][j]]
    down=[data[h][i],data[l][j],data[m][j],data[n][i]]
    change=Q(sum(up)-sum(down),20)
    # Scalar bounds around individual displayed levels. A zero entry is
    # clipped at zero. A zero denominator leaves the ratio unreported.
    plus=lambda y:[min(2000,v+1) for v in y]
    minus=lambda y:[max(0,v-1) for v in y]
    a1=Q(sum(minus(up))-sum(plus(down)),20)
    b1=Q(sum(plus(up))-sum(minus(down)),20)
    return change,a1,b1,level_ratio(up,down),level_ratio(minus(up),plus(down)),level_ratio(plus(up),minus(down))


def joint(targets,ks):
    intervals=[targets[k] for k in ks]
    if None in intervals:
        return None
    lo,hi=zip(*intervals)
    return (lo[0]-hi[1]-hi[2]+lo[3],hi[0]-lo[1]-lo[2]+hi[3])


def factor(x,y):
    return Q(x,y) if y>0 else ''


def series(dates,data,folder):
    n=len(dates)
    first=dates.index('2022-01')
    main=dates.index('2022-11')
    starts=range(first,n-45)
    assert len(starts)==11 and main+45==n-1
    pair=[]
    history=[]
    for g,a in product(GROUPS,AGES):
        for i in range(main-45):
            j=i+45
            v=contrast(data,i,j,g,a)
            history.append([g,a,dates[i],dates[j],*v[:3]])
        for i in starts:
            j=i+45
            pair.append([g,a,dates[i],dates[j],*contrast(data,i,j,g,a)])
    hdr='group ref start end T_pp T_lo T_hi'
    write(folder,'fixed45',hdr+' ratio_pct ratio_lo ratio_hi',pair)
    write(folder,'history45',hdr,history)
    factors=[]
    for g in (*GROUPS,'le'):
        p,q=data['y_'+g][main],data['y_'+g][-1]
        for change in (80,90,100,110,120):
            # Threshold s1/s0 under employee ratio E1/E0=change/100
            factors.append([g,change,factor(100*p,change*q),
                            factor(100*(p-1),change*(q+1)),factor(100*(p+1),change*(q-1))])
    write(folder,'entry_factors','group employee_index break_even lower upper',factors)
    outcomes,paths,failed,margins=[],[],[],[]
    for lead,floor in product([False,True],[0,-2000]):
        graphs={}
        for k,col in data.items():
            try:
                graphs[k]=Shares(col,leading=lead,floor=floor)
            except Failure as exc:
                failed.extend([int(lead),floor//20,k,*e] for e in exc.cycle)
        for i,width in product(starts,STEPS):
            j=i+45
            common=[int(lead),floor//20,dates[i],dates[j],width]
            found={}
            for k,col in data.items():
                if k not in graphs:
                    found[k]=None
                    continue
                limits,witness=graphs[k].interval(i,j,width,True)
                found[k]=limits
                if i==main:
                    margins.append([*common,k,*limits])
                    if not lead and not floor:
                        for name,path in zip(['min','max'],witness):
                            paths.append([k,width,name,*path])
            for g,a in product(GROUPS,AGES):
                group=keys(g,a)
                limits=joint(found,group)
                if limits is None:
                    outcomes.append([*common,g,a,'','','','infeasible'])
                    continue
                center=''
                if width%6==0:
                    center=sum(contrast(data,i-z,j-z,g,a)[0] for z in range(0,width,6))/(width//6)
                outcomes.append([*common,g,a,center,*limits,'feasible'])
    head='leading floor_pct start end months'
    write(folder,'windows',head+' group ref center_pp min_pp max_pp status',outcomes)
    write(folder,'margins',head+' series min_pp max_pp',margins)
    write(folder,'witnesses','series months goal '+' '.join(dates),paths)
    write(folder,'failures','leading floor_pct series from_index to_index weight_ticks',failed)
    # Plot inputs. The full interval of dates is retained for the coding comparison.
    write(folder,'timing','month helc_m helc_o code_m code_o hehc_m hehc_o',
      [[i-first+1,*[contrast(data,i,i+45,g,a)[0] for g,a in product(GROUPS,AGES)]] for i in starts])
    write(folder,'trend','month date y_code y_helc y_le m_code m_helc m_le',
      [[i,d,*[Q(data[t+'_'+g][i],20) for t,g in product(['y','m'],['code','helc','le'])]]
       for i,d in enumerate(dates)])
    print('fixed',len(pair),'historical',len(history),'joint',len(outcomes),'cycles',len(failed),
          'witnesses',len(paths))


def run(folder):
    if not __debug__:
        raise RuntimeError("Run Python with assertions")
    folder.mkdir(parents=True,exist_ok=True)
    series(*read_data(),folder)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',type=Path,default=BASE/'results')
    run(cli.parse_args().out)
