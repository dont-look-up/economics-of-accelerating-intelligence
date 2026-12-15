"""Manuscript tables for the post-analysis cross-check. Python 3.10+."""
from pathlib import Path
from fractions import Fraction as Q
import argparse,csv
from analyze import read, ranked, bins, weights, write, groups
from bounds import optimize
from imputation.compare import get

G=Path(__file__).resolve().parent


def table(p):
    with (G/p).open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))


def joint(data,w):
    """Pre-disclosure. A fresh evaluation via the two-level allocation solver."""
    low,high=(weights(data,j,w) for j in bins(ranked(data)))
    c={i:high.get(i,0)-low.get(i,0) for i in data if data[i]['label']}
    block={g:list(ids) for g,ids in groups(data).items()}
    block.update({i:[i] for i in c if not data[i]['repeated']})
    assert len(block)==117 and set(c)==set().union(*map(set,block.values()))
    # A common display perturbation within each block, independent across dates.
    assert sum(abs(sum(c[k] for k in ids)) for ids in block.values())==2
    W=table('disclosure/robust.csv')
    center=sum(c[k]*(data[k]['q2_26']-data[k]['q1_26']) for k in c)
    for mode in ('age','hidden'):
        width=next(Q(x['diameter']) for x in W if x['target']==w and x['mode']==mode
                   and not int(x['budget']) and not Q(x['error']))
        for s,t in [(Q(0),Q(0)),(Q(1,200),Q(1,20)),(Q(1,20),Q(1,20)),(Q(1,4),Q(1,4))]:
            bottom=center-width/2-2*(s+t)
            top=center+width/2+2*(s+t)
            for sign,goal in [(-1,bottom),(1,top)]:
                total=0
                for ids in block.values():
                    v=[c[k] for k in ids]
                    m=[data[k]['age'] for k in ids]
                    k=ids[0]
                    direction=sign*(1 if sum(v)>0 else -1)
                    start=data[k]['q1_26']-direction*s
                    end=data[k]['q2_26']+direction*t
                    assert 0<=start<=100 and 2<=end<=98
                    if len(ids)==1:
                        total+=v[0]*(end-start)
                        continue
                    if None in m:
                        # Without an age mass, the display is only a reference.
                        # Flexible changes in this group need not preserve its level.
                        choices=[None]
                    else:
                        choices=[m] if mode=='age' else [m,[1]*len(ids)]
                    total+=(min if sign<0 else max)(optimize(v,mi,start,end,
                                    maximize=sign>0,radius=Q(2))[0] for mi in choices)
                assert abs(total-goal)<Q(3,10**11)
            yield dict(target=w,mode=mode,e1=s,e2=t,mid=center,
                       minimum=bottom,maximum=top,common_error_to_zero=max(0,center-width/2)/4)


def run(folder):
    folder.mkdir(exist_ok=True,parents=True)
    data=read()
    mark=get()
    w=table('disclosure/robust.csv')
    curves=[]
    for b in range(37):
        xs=[x for x in w if x['target']=='age' and int(x['budget'])==b]
        values={'budget':b}
        for tag,rule,e,field in [
            ('known','age',0,'diameter'),('revealed','revealed',0,'diameter'),
            ('hidden','hidden',0,'diameter'),('noisy','hidden',Q(1,4),'diameter'),
            ('transfer','hidden',0,'prior_plan'),('size','age',0,'population_first')]:
            values[tag]=next(x[field] for x in xs if x['mode']==rule and Q(x['error'])==e)
        curves.append(values)
    write(folder/'frontier.csv',curves)
    write(folder/'joint.csv',[row for w in ('age','equal') for row in joint(data,w)])
    for flag in [False,True]:
        write(folder/('marked.csv' if flag else 'other.csv'),
              [dict(rank=j,code=k,level=data[k]['q2_26'],
                    change=data[k]['q2_26']-data[k]['q1_26'])
               for j,k in enumerate(ranked(data),1) if (k in mark)==flag])
    allpairs=[r for r in table('results/ranks.csv') if r['sample']=='complete_EU'
               and r['x']=='h1_25' and r['y']=='persons']
    assert len(allpairs)==22
    write(folder/'survey.csv',[dict(code=x['code'],vendor=x['rank_x'],person=x['rank_y'])
                               for x in allpairs])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,default=G/'display')
    run(parser.parse_args().out)
