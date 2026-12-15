"""Exclude three calendar years after seeing the original limiting dates."""
import csv
from control import HERE, UNIT, Q, DATES
from search import check
from produce import CASES, family, paths
from separate import bound
from hull import partial


def eligible(s):
    return all(t[:4] not in ('2008','2009','2020') for t in DATES[s:s+60])


KEEP = [i for i in range(251) if eligible(i)]
GOAL = UNIT//100
assert len(KEEP) == 158


def test(k,flag,sets):
    return min((check(k,s,flag,p),s,p) for s,p in sets)


def scan(flag):
    paths0=[tuple(map(int,row[4])) for row in CASES if row[0]==flag]
    choices=[(s,p) for p in set(paths0) for s in KEEP]
    hi=Q
    for n in range(30):
        lo=0
        assert test(hi,flag,choices)[0] < -GOAL
        while hi-lo>1:
            mid=(hi+lo)//2
            if test(mid,flag,choices)[0] < -GOAL:
                hi=mid
            else:
                lo=mid
        g,pivot,seq=test(hi,flag,choices)
        print('attempt',flag,n,lo,hi,hi/Q,DATES[pivot],g/UNIT,''.join(map(str,seq)),flush=True)
        failed=[]
        for s in [pivot]+[j for j in KEEP if j!=pivot]:
            y=partial(lo,True,s) if flag else bound(lo,s,GOAL)
            if y[0] <= -GOAL:
                failed.append((y[1],s,y[-1]))
                if y[1] < -GOAL and s==pivot:
                    break
        if not failed:
            return lo,hi,pivot,seq
        val,s,p=min(failed)
        print('   refine',len(failed),DATES[s],val/UNIT,flush=True)
        if val >= -GOAL:
            raise ArithmeticError('unresolved')
        choices.append((s,p))
        hi=lo
    raise ArithmeticError('pilot limit')


def outputs(folder=HERE):
    from pathlib import Path
    rows=['family start lower_gap lower_early lower_late'.split()]
    verify=['family lower upper denominator witness_start witness_controls witness_gap_upper slow_date fast_date min_slack mass_denominator'.split()]
    for flag,k,s,p in ((False,10645207,239,'1'*24+'5'*7+'4'*4+'1'*24),
                       (True,13777469,180,'0'*24+'2'*11+'000000200020022002002000')):
        assert s in KEEP
        gaps=[]
        for j in KEEP:
            y=partial(k,True,j) if flag else bound(k,j,GOAL)
            if not flag:
                assert not y[4]['blocked']
            assert y[0]==min(y[2:4]) and y[0]>-GOAL
            gaps.append(y[0])
            rows.append([family(flag),DATES[j],y[0],y[2],y[3]])
        z=paths(k+1,flag,p,s,s)
        assert z[1]<-GOAL
        verify.append([family(flag),k,k+1,Q,DATES[s],p,z[1],z[-2],z[-1],min(gaps)+GOAL,UNIT])
    for key,values in [('exclusion',rows),('exclusion-result',verify)]:
        with (Path(folder)/(key+'.csv')).open('w',newline='') as f:
            csv.writer(f,lineterminator='\n').writerows(values)
    print('Excluded three calendar years. Remaining starts',len(KEEP))


if __name__=='__main__':
    for case in (False,True):
        l,h,p,w=scan(case)
        print('result',case,l,h,p,''.join(map(str,w)),flush=True)
