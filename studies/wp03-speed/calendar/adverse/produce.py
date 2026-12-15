"""Full deterministic sign covers, witness schedules and population diagnostics."""
import csv
from pathlib import Path
from control import HERE, DATES, Q, S, UNIT, ZERO, vertices, choices, apply
from hull import partial
from separate import bound, simulate
from history_chain import P, references, hazards

# These are proposed bounds only. Check each by proving the lower result for
# every start and reproducing a strict counterexample at the next grid point.
CASES = (
    (False,0,10284055,244,'1'*24+'5'*6+'4'*5+'1'*24),
    (False,1,10555414,244,'1'*24+'5'*7+'4'*4+'1'*24),
    (True,0,13139603,120,'0'*24+'2'*11+'000202002002222220000200'),
    (True,1,13459928,120,'0'*24+'2'*11+'000202002002222220000200'),
)


def family(coupled):
    return 'common' if coupled else 'separate'


def sequence(coupled, path):
    seq = tuple(map(int, path))
    assert len(seq) == 59
    return tuple(choices(coupled)[j] for j in seq)


def paths(k, coupled, path, s, at):
    """Run one schedule at start s with the 59 controls anchored at at."""
    seq = sequence(coupled, path)
    def trace(up):
        tables = {a:vertices(a, coupled, up) for a in (0,k)}
        slow = fast = ZERO
        d = f = 0
        lines = []
        for i in range(60):
            dy = S+sum(slow)
            fy = 5*(S+sum(fast)) if 24 <= i <= 35 else 0
            d,f = max(d,dy),max(f,fy)
            lines.append((dy,fy))
            if i==59:
                break
            j = s+i-at
            on = 0 <= j < len(seq)
            row = tables[k if on else 0][s+i][int(path[j]) if on else 0]
            slow = apply(row,slow,up)
            if 24 <= i < 35:
                fast = apply(row,fast,up)
        return d,f,lines
    a,b,lo = trace(False)
    c,d,hi = trace(True)
    assert a <= c and b <= d and c-a+d-b < 10**5
    def date(i,best):
        # All maxima reported below are strictly unique. These checks
        # compare outward bounds, rather than breaking computational ties.
        index = next(j for j,z in enumerate(lo) if z[i]==best)
        assert all(i0==index or z[i]<best for i0,z in enumerate(hi))
        return DATES[s+index]
    return b-c, d-a, a, c, b, d, date(0,a), date(1,b)


def diagnostics(k, coupled, path, at):
    ref = references('linked')
    for i,(u,n) in enumerate(sequence(coupled,path)):
        t = at+i
        denom, shifted = 0.,0.
        group = []
        for j,param in enumerate((u,n),1):
            r = ref[t].recent[j-1]
            p = P[t+1][j][0]
            w = ref[t].mass[j]
            rrate,orate = hazards(r,p,k*param/Q)
            assert abs(r*rrate+(1-r)*orate-p)<1e-14
            ag = w*r*abs(rrate-p)
            shifted += ag
            denom += w*p
            group.append([param,w,r,p,rrate,orate,ag])
        for j, row in zip('UN',group):
            yield [DATES[t],DATES[t+1],j,row[0],
                   *[f'{x*100:.10f}' for x in row[1:]+[shifted,shifted/denom]]]


def output(folder=HERE):
    cover = ['family margin_pp start lower_numerator early late nodes leaves reduced other aborted max_pre max_common max_post'.split()]
    result = ['family margin_pp lower_k upper_k denominator minimum_slack_num limiting_start witness_start witness_gap_upper_num mass_denominator'.split()]
    control = ['family margin_pp origin next status direction stock_pct recent_pct base_pct hazard_recent_pct hazard_other_pct reallocated_pp total_pp share_returns_pct'.split()]
    tests = ['family margin_pp calendar start gap_lower gap_upper slow_lower slow_upper fast_lower fast_upper slow_date fast_date'.split()]
    counts = ['family margin_pp calendar opposite beyond_margin min_pp min_start max_pp max_start'.split()]
    for flag,pts,k,at,path in CASES:
        name = family(flag)
        key = [name,pts]
        goal=UNIT*pts//100
        lo = []
        for s in range(251):
            if flag:
                y = partial(k,True,s)
                data = ['.']*5+list(y[4:7])
            else:
                y = bound(k,s,goal)
                stats = y[4]
                data = [stats[x] for x in ['nodes','leaves','reduced','other','blocked']]+['.']*3
                assert not stats['blocked']
            assert y[0] == min(y[2:4]) and y[0]+goal > 0
            lo.append((y[0]+goal,s))
            cover.append([*key,DATES[s],y[0],y[2],y[3],*data])
        gap = paths(k+1,flag,path,at,at)
        a,b = min(lo)
        assert gap[1] < -goal
        both=[vertices(k+1,flag,up)[at:at+59] for up in (False,True)]
        assert gap[1] == simulate(*both,tuple(map(int,path)))
        result.append([*key,k,k+1,Q,a,DATES[b],DATES[at],gap[1],UNIT])
        control.extend([*key,*row] for row in diagnostics(k+1,flag,path,at))
        print(*key, 'threshold',k/Q,(k+1)/Q,'witness',DATES[at],gap[1]/UNIT,flush=True)
        for mode in ('fixed','shifted'):
            vals=[]
            for s in range(251):
                z=paths(k+1,flag,path,s,at if mode=='fixed' else s)
                assert all(z[1]<-g or z[0]>-g for g in (0,goal))
                tests.append([*key,mode,DATES[s],*z])
                vals.append((z[1],s))
            v,i=min(vals)
            w,j=max(vals)
            counts.append([*key,mode,sum(a<0 for a,_ in vals),sum(a<-goal for a,_ in vals),
                           f'{100*v/UNIT:.10f}',DATES[i],f'{100*w/UNIT:.10f}',DATES[j]])
    for n,rows in [('cover',cover),('threshold',result),('hazards',control),
                   ('transport',tests),('counts',counts)]:
        with (Path(folder)/(n+'.csv')).open('w',newline='') as f:
            csv.writer(f,lineterminator='\n').writerows(rows)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    output()
