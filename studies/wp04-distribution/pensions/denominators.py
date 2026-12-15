"""Explore whether missing means alone could reconcile three aggregate ledgers."""
from __future__ import annotations

from math import ceil, floor
from common import F, HALF, PCT, TYPES, panel, require


def bounds(n, mean, usd, fx, width, fwidth=0):
    """Outer bounds on omissions, allowing each rate to move independently."""
    lo = (usd-width)*10**6*(fx-fwidth)
    hi = (usd+width)*10**6*(fx+fwidth)
    k_min = max(1,ceil(lo/(mean+width)))
    k_max = min(n,floor(hi/(mean-width)))
    return n-k_max,n-k_min


def inner(n, mean, usd, fx):
    """Inner box. Every total rounding strictly to mean fits the USD line."""
    lo = (usd-HALF)*10**6*fx
    hi = (usd+HALF)*10**6*fx
    return max(0, n-ceil(hi/(mean+HALF))+1), min(n-1,n-floor(lo/(mean-HALF))-1)


def moment_witness(groups, omissions, overall):
    """Find integer group omissions with centred overall total.

    Start with the lowest total obtained by removing high means, then switch
    exclusions from high- to low-mean rows until we can absorb the difference
    inside individual rounding cells. No claim of sharpness for this search.
    """
    names = sorted(groups,key=lambda j: groups[j][1],reverse=True)
    limits = {j:groups[j][2:] for j in names}
    drop = {j:limits[j][0] for j in names}
    left = omissions-sum(drop.values())
    for j in names:
        more = min(limits[j][1]-drop[j],left)
        if more<0:
            return None
        drop[j]+=more
        left-=more
    if left:
        return None
    k = sum(groups[j][0] for j in names)-omissions
    target = k*overall
    while True:
        count = {j:groups[j][0]-drop[j] for j in names}
        center = {j:count[j]*groups[j][1] for j in names}
        flex = {j:(count[j]-1)//2 for j in names}
        gap = target-sum(center.values())
        if abs(gap)<=sum(flex.values()):
            for j in names:
                move = max(-flex[j],min(flex[j],gap))
                center[j]+=move
                gap-=move
            require(gap==0 and sum(count.values())==k and sum(center.values())==target,
                    'Count or value mismatch')
            for j in names:
                require(abs(F(center[j],count[j])-groups[j][1])<HALF,'Row rounding slack')
            return {j:(count[j],center[j],drop[j]) for j in names}
        if gap<0:
            return None
        high = next((j for j in names if drop[j]>limits[j][0]),None)
        low = next((j for j in reversed(names) if drop[j]<limits[j][1]),None)
        if high is None or low is None:
            return None
        step = groups[high][1]-groups[low][1]
        if step<=0:
            return None
        transfer = min(drop[high]-limits[high][0],limits[low][1]-drop[low],ceil(F(gap,step)))
        drop[high]-=transfer
        drop[low]+=transfer


def transport(row, col):
    require(sum(row.values())==sum(col.values()), 'Transport margins differ')
    a,b = row.copy(),col.copy()
    values = {}
    for i in a:
        for j in b:
            v = min(a[i],b[j])
            a[i]-=v
            b[j]-=v
            values[i,j] = v
    require(not any(a.values()) and not any(b.values()), 'Transport failed')
    return values


def common_table(rows, columns, out):
    # Construct nonnegative integer cells respecting common counts and CLP
    # totals. Synthetic contributions per record lie in [1,4,298,866].
    cap = 4298866
    flow = transport({i:v-k for i,(k,v,_) in rows.items()},
                     {j:v-k for j,(k,v,_) in columns.items()})
    missing = transport({i:w for i,(_,_,w) in rows.items()},
                        {j:w for j,(_,_,w) in columns.items()})
    needed = {(i,j):ceil(F(v,cap-1)) for (i,j),v in flow.items()}
    rem_rows = {i:q[0]-sum(needed[i,j] for j in columns) for i,q in rows.items()}
    rem_cols = {j:q[0]-sum(needed[i,j] for i in rows) for j,q in columns.items()}
    require(min([*rem_rows.values(), *rem_cols.values()])>=0, 'Record capacity')
    residual = transport(rem_rows,rem_cols)
    data = {}
    for i,j in flow:
        n = needed[i,j]+residual[i,j]
        value = flow[i,j]+n
        require(n<=value<=n*cap,'Cell support')
        data[i,j] = n,value,missing[i,j]
        out.add('moment_witness','afp status included synthetic_clp excluded',
                i,j,n,value,missing[i,j])
    for axis, groups in enumerate((rows,columns)):
        for g,v in groups.items():
            require(tuple(map(sum,zip(*(x for keys,x in data.items() if keys[axis]==g))))==v,
                    'Joint witness')


def run(out):
    afps = panel('../extra/admin','afp')
    breakdown = panel('../extra/payment','kind')
    status = panel('cl_status','kind','status')
    managers = [i for i in afps if i!='All']
    for kind in ('req','paid'):
        label = 'requested' if kind=='req' else 'paid'
        fund = breakdown[kind]
        fx = F(fund['clp_per_usd'])
        unit = 10**6*fx
        rows = {g: tuple(int(line[kind+'_'+name]) for name in ('n','mean','musd'))
                for g,line in afps.items()}
        n, mean, usd = rows['All']
        require(n==int(status[label,'All']['n']) and mean==int(status[label,'All']['mean_clp'])
                and usd==int(fund['total']), 'Repeated margins')
        requested = sum(rows[i][0]*rows[i][1] for i in managers)
        require(n==sum(rows[i][0] for i in managers), 'Manager headcount')
        m_units = sum(rows[i][2] for i in managers)
        t_units = sum(int(fund[t]) for t in TYPES)
        out.add('overid','kind n times_mean afp_moments nominal_usd_converted '
                'afp_gap_clp afp_nearest_compatible total_musd afp_sum_musd type_sum_musd',
                kind,n,n*mean,requested,unit*usd,requested-n*mean,abs(requested-n*mean)<=n,
                usd,m_units,t_units)
        for t in TYPES:
            amount, pct = int(fund[t]), F(fund[t+'_pct'])
            small,large = 100*(amount-HALF)/(usd+HALF),100*(amount+HALF)/(usd-HALF)
            out.add('fund_shares','kind type amount_musd printed_pct scaled_pct '
                    'lo_pct hi_pct compatible_half',
                    kind,t,amount,pct,F(100*amount,usd),small,large,
                    small<=pct+F('.05') and large>=pct-F('.05'))
        for width, fwidth in [(HALF,0),(HALF,HALF*PCT),(F(1),0),(F(1),PCT)]:
            boxes = {}
            for g,(q,m,u) in rows.items():
                low,high = bounds(q,m,u,fx,width,fwidth)
                boxes[g]=(low,high)
                out.add('effective_counts','kind width fx_width group n gap_musd '
                        'min_excluded max_excluded full_compatible',
                        kind,width,fwidth,g,q,F(q*m,unit)-u,low,high,low<=0<=high)
            lower = sum(boxes[g][0] for g in managers)
            upper = sum(boxes[g][1] for g in managers)
            lo,hi = boxes['All']
            out.add('effective_totals','kind width fx_width all_low all_high '
                    'manager_low manager_high necessary_overlap',
                    kind,width,fwidth,lo,hi,lower,upper,
                    max(lo,lower)<=min(hi,upper))
        if kind=='req':
            ag = {g:(q,m,*inner(q,m,u,fx)) for g,(q,m,u) in rows.items() if g!='All'}
            roles = {g:(int(r['n']),int(r['mean_clp']),0,int(r['n'])-1)
                     for (s,g),r in status.items() if s=='requested' and g!='All'}
            lo,hi = inner(n,mean,usd,fx)
            witnesses = []
            for d in range(lo,hi+1):
                p,q = moment_witness(ag,d,mean),moment_witness(roles,d,mean)
                if p and q:
                    require(all(abs(F(v,unit)-rows[g][2])<HALF for g,(_,v,_) in p.items()),
                            'Manager USD totals')
                    require(abs(F(sum(v for _,v,_ in p.values()),unit)-usd)<HALF,
                            'System USD total')
                    witnesses.append((d,p,q))
            require(witnesses,'No simultaneous count witness')
            omissions,p,q = witnesses[len(witnesses)//2]
            common_table(p,q,out)
            out.add('moment_set','kind min_constructed max_constructed number_constructed '
                    'example_excluded example_included example_total_clp',
                    kind,witnesses[0][0],witnesses[-1][0],len(witnesses),
                    omissions,n-omissions,(n-omissions)*mean)
