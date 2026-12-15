"""Independent global partition algorithm for the shared-year reporting exercise.

For a contiguous block j..t let C[j,t] be the minimum k^2 allowing all edges
in that block to avoid strict increases. It equals the largest ordered later /
earlier ratio in the block, floored at 1. A witness is the suffix maximum.
A partition into b blocks costs the maximum of their C values. Minimise this
cost over every possible last block, for each prefix and every b. A partition
with b blocks means at most b-1 increases, and any path with b-1 increases
defines such a partition. This gives necessity and sufficiency without using
the manuscript's earliest-violation cutting algorithm.

Every additional affordable block reduction drops the minimum required number
of strict rises by one. Thus the DP gives a multiset of exact rational jump
locations. Equalities count as no increase. Summing their weights gives the
whole right-continuous frontier for any chosen mixture.
"""
import math
from itertools import product
from collections import Counter,defaultdict
from fractions import Fraction as Q
from pathlib import Path

from blind import read,load
from compare import close,EU


def jumps(seq):
    n=len(seq)
    assert n>1 and min(seq)>0
    # cost[i,j] is a maximum over all ordered pairs, not just neighbours.
    cost={}
    for i in range(n):
        smallest=seq[i]
        z=Q(1)
        for j in range(i,n):
            z=max(z,seq[j]/smallest)
            smallest=min(smallest,seq[j])
            cost[i,j]=z
    dp={(0,0):Q(1)}
    for j in range(1,n+1):
        dp[j,1]=cost[0,j-1]
        for b in range(2,j+1):
            dp[j,b]=min(max(dp[k,b-1],cost[k,j-1]) for k in range(b-1,j))
    allcost=[dp[n,b] for b in range(1,n)]
    assert allcost==sorted(allcost,reverse=True)
    return allcost


def small():
    ncase=0
    for size in range(2,6):
        for seq in product([Q(1),Q(2),Q(3)],repeat=size):
            answer=jumps(seq)
            for z in [Q(1),Q(3,2),Q(2),Q(3)]:
                # Project every feasible value down to the greatest reported
                # lower endpoint below or equal to it. This keeps it inside its
                # own interval. The map is monotone so adds no strict rises.
                # Thus this finite enumeration gives the exact continuous answer.
                endpoints=sorted(set(seq))
                choices=[[p for p in endpoints if q<=p<=q*z] for q in seq]
                minimum=min(sum(r>l for l,r in zip(p,p[1:])) for p in product(*choices))
                assert minimum==sum(location>z for location in answer)
                ncase+=1
    return ncase


def components(profile,lag):
    seen=set()
    for y in sorted(profile):
        if y in seen: continue
        current=y
        seq=[]
        while current in profile:
            seen.add(current)
            seq.append(profile[current])
            current+=lag
        if len(seq)>1: yield seq


def profiles(root):
    frame,A,P=load(root)
    nonfarm={(r['code'],int(r['year'])):Q(r['nonfarm_over_farm'])
             for r in read(root/'data/labour.csv')}
    units=defaultdict(dict)
    unusual=set()
    for c in sorted(A['pc']):
        for v in ('pc','tractor'):
            denom={y:a*P[v,c,y] for y,a in A[v][c].items()}
            for y,val in denom.items():
                if y-1 not in denom: continue
                prev=denom[y-1]
                if val>4*prev or prev>4*val: unusual.add((c,v,y,'jump'))
                if y+1 in denom:
                    nxt=denom[y+1]
                    if (4*max(prev,nxt)<=5*min(prev,nxt) and
                        (val**2>4*prev*nxt or prev*nxt>4*val**2)):
                        unusual.add((c,v,y,'isolated'))
        for y in A['pc'][c].keys()&A['tractor'][c].keys():
            if not 1980<=y<=2002: continue
            z=A['pc'][c][y]/A['tractor'][c][y]
            units[c,'resident'][y]=z
            if (c,y) in nonfarm:
                units[c,'worker'][y]=z/nonfarm[c,y]
    assert unusual=={(r['code'],r['measure'],int(r['year']),r['flag']) for r in
                     read(root/'tables/unusual.csv')}
    isolated={(c,y) for c,v,y,k in unusual if k=='isolated'}
    results={}
    for label in ('balanced','fixed','open','open_clean'):
        worker=label in ('balanced','fixed')
        dates={1991,1996,2001} if label=='fixed' else set(range(1991,2002))
        for c in sorted(A['pc']):
            if worker and not dates<=units[c,'worker'].keys(): continue
            for basis in (('resident','worker') if worker else ('resident',)):
                selected={y:q for y,q in units[c,basis].items() if (not worker or y in dates)
                          and (label!='open_clean' or (c,y) not in isolated)}
                for lag in ([5] if label=='fixed' else [1,2,5]):
                    seqs=list(components(selected,lag))
                    if not seqs: continue
                    adjacent=[b/a for s in seqs for a,b in zip(s,s[1:])]
                    locations=[p for seq in seqs for p in jumps(seq)]
                    assert len(adjacent)==len(locations)
                    results[label,basis,lag,c]=(len(seqs),adjacent,locations)
    return results,frame


def confirm_grid(root,results):
    expected=set()
    for key in results:
        for rate in [0,5,10,20,30,50]:
            expected.add((*key,rate))
    aggregate=defaultdict(list)
    for r in read(root/'tables/chains.csv'):
        lag,rate=int(r['lag']),int(r['rate'])
        key=r['sample'],r['unit'],lag,r['code']
        expected.remove((*key,rate))
        count,ratios,jump=results[key]
        z=Q(100+rate,100-rate)**2
        observed=sum(q>1 for q in ratios)
        separate=sum(q>z for q in ratios)
        joint=sum(q>z for q in jump)
        a=(count,len(ratios),observed,separate,joint,joint-separate)
        assert a==tuple(int(r[f]) for f in ('chains','edges','observed','separate','joint','gain')),(a,r)
        aggregate[key[:3]+(rate,)].append(a)
    assert not expected
    totals=read(root/'tables/joint.csv')
    assert len(aggregate)==len(totals)
    for r in totals:
        vals=aggregate[r['sample'],r['unit'],int(r['lag']),int(r['rate'])]
        assert len(vals)==int(r['economies'])
        for i,k in enumerate(('chains','edges','observed','separate','joint','gain')):
            assert int(r[k])==sum(a[i] for a in vals)
        assert int(r['economies_gain'])==sum(a[5]>0 for a in vals)
        assert int(r['economies_forced'])==sum(a[4]>0 for a in vals)
        close(sum(a[4] for a in vals)/sum(a[1] for a in vals),r['joint_share'])
    print('joint tests',len(results)*6,'country rows and',len(totals),'totals')


def weights(countries,kind,frame):
    areas=Counter(frame[c]['region'] for c in countries)
    if kind=='equal': w={c:Q(1) for c in countries}
    elif kind=='region': w={c:Q(1,areas[frame[c]['region']]) for c in countries}
    else: w={c:Q(frame[c][kind]) for c in countries if frame[c][kind]}
    return w


def summary(series,w):
    losses=Counter()
    movers=defaultdict(set)
    for c,x in w.items():
        for p in series[c]:
            losses[p]+=x/len(series[c])
            movers[p].add(c)
    norm=sum(w.values())
    assert sum(losses.values())==norm
    lhs=norm
    start=sum(weight for p,weight in losses.items() if p>Q(9,4))/norm
    for p in sorted(losses):
        if 2*(lhs-losses[p])<=norm:
            return p,lhs/norm,(lhs-losses[p])/norm,movers[p],start
        lhs-=losses[p]
    raise ArithmeticError('no cutoff')


def percent(z):
    s=math.sqrt(z)
    return 100*(s-1)/(s+1)


def confirm_frontier(root,results,frame):
    cutoff=read(root/'tables/thresholds.csv')
    probes=read(root/'tables/probe_radius.csv')
    function=read(root/'tables/frontier.csv')
    expected=set()
    for basis,lag in product(('resident','worker'),(1,2,5)):
        s={k[3]:v[2] for k,v in results.items() if k[:3]==('balanced',basis,lag)}
        assert len(s)==54 and all(len(j)==11-lag for j in s.values())
        allcodes=set(s)
        for kind in ('equal','region','population','employment','gdp'):
            w=weights(allcodes,kind,frame)
            names=['all','EU27','without_DEU_RUS','without_USA_CHN']
            names.extend('drop_'+c for c,x in w.items() if x==max(w.values()))
            expected.update((basis,lag,kind,name) for name in names)
        def active(r): return r['unit']==basis and int(r['lag'])==lag
        drops=Counter(v for series in s.values() for v in series)
        sequence=[r for r in function if active(r)]
        prior=sum(drops.values())
        assert set(drops)=={Q(r['ratio']) for r in sequence}
        for row in sequence:
            p=Q(row['ratio'])
            prior-=drops[p]
            assert int(row['forced'])==prior
            close(row['error_pct'],percent(p))
            close(row['pct'],100*prior/(len(s)*(11-lag)))
        assert prior==0
        for row in (r for r in cutoff if active(r)):
            name,kind=row['sample'],row['kind']
            expected.remove((basis,lag,kind,name))
            if name=='all': keep=allcodes
            elif name=='EU27': keep=allcodes&EU
            else: keep=allcodes-set(name.split('_')[1:])
            w=weights(keep,kind,frame)
            p,left,at,who,at20=summary(s,w)
            assert len(w)==int(row['n']) and len(w)*(11-lag)==int(row['windows'])
            assert Q(row['q_ratio'])==p and left>Q(1,2)>=at
            assert who==set(row['binding'].split())
            assert bool(int(row['above_half_at_20']))==(at20>Q(1,2))
            for a,b in [(percent(p),'pct'),(left,'left'),(at,'at'),(at20,'lower_at_20')]:
                close(a,row[b])
        for row in (r for r in probes if active(r)):
            c=row['code']
            assert bool(int(row['member']))==(c in s)
            if c in s:
                p,left,at,who,at20=summary(s,{c:Q(1)})
                close(percent(p),row['pct'])
                close(at20,row['lower_at_20'])
            else: assert row['pct']==row['lower_at_20']==''
    assert not expected
    print('weighted radius cases',len(cutoff),'individual rows',len(probes),
          'frontier knots',len(function))


def check(root):
    print('exact small-box tests',small())
    results,frame=profiles(root)
    confirm_grid(root,results)
    confirm_frontier(root,results,frame)


if __name__=='__main__':
    import sys
    check(Path(sys.argv[1]))
