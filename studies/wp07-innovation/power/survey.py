"""WP07-P. Public figures only. Monetary or causal conclusions are outside the calculation."""
from dataclasses import dataclass
from pathlib import Path
from fractions import Fraction as F
from csv import DictReader
from datetime import date

from bounds import check, hours, quarters, excess, overload_duration, with_quarters, annual_box

ROOT=Path(__file__).resolve().parent
CLOCKS=('calendar','civil')
GRID=tuple(range(25,1101,25))
KEYS=('q1_gwh','q2_gwh','q3_gwh','q4_gwh')


def read(name):
    with (ROOT/name).open() as stream:
        return list(DictReader(stream))


def mwh(r,k):
    check(k.endswith('_gwh') or k=='gwh')
    value=int(r[k])
    check(value>=0)
    return value*1000


def blocks():
    raw=read('inputs.csv')
    check([(r['id'],r['source']) for r in raw]==[('IE25','I'),('IE25Q4','I'),('SG24','S')])
    for r in raw:
        zone=r['id'][:2]
        C=int(r['stress_mw'])
        M=int(r['assumed_max_mw'])
        E=mwh(r,'gwh')
        for clock in CLOCKS:
            n=hours(date.fromisoformat(r['start']),date.fromisoformat(r['end_exclusive']),zone,clock)
            low,high=excess(E,n,C,M)
            L,U,attained=overload_duration(E,n,C,M)
            yield dict(id=r['id'],clock=clock,hours=n,mwh=E,cap_mw=C,assumed_peak_mw=M,
                       mean_mw=F(E,n),slack_mwh=n*C-E,excess_lower_mwh=low,
                       excess_upper_mwh=high,sup_no_peak_mwh=E,
                       duration_inf_hours=L,duration_sup_hours=U,sup_achieved=int(attained),
                       down_to_equal_pct=100*(1-F(C*n,E)),hours_to_equal=F(E,C),
                       mean_minus_half_gwh_mw=F(E-500,n) if zone=='IE' else None)


@dataclass(frozen=True)
class Year:
    source: str
    edition: int
    year: int
    Q: tuple
    A: int
    O: int
    N: int

    def box(self,clock):
        return with_quarters(self.A,self.O,self.N,self.Q,quarters(self.year,clock))

    def annual(self,clock):
        return F(self.A,sum(quarters(self.year,clock)))

    def means(self,clock):
        return tuple(F(q,n) for q,n in zip(self.Q,quarters(self.year,clock),strict=True))


def panel():
    values={}
    expected=[(v,y) for v in range(2020,2026) for y in range(2015,v+1)]
    for r in read('cso.csv'):
        s,v,y=r['source'],int(r['edition']),int(r['year'])
        check(s==('I' if v==2025 else 'I'+str(v%100)),(v,y) not in values)
        obs=Year(s,v,y,tuple(mwh(r,k) for k in KEYS),mwh(r,'dc_gwh'),mwh(r,'other_gwh'),
                 mwh(r,'total_gwh'))
        check(obs.A>0,obs.O>0,obs.N>0)
        for clock in CLOCKS:
            model=obs.box(clock)
            check((model.amin,model.amax)==annual_box(obs.A,obs.O,obs.N))
        values[v,y]=obs
    check(sorted(values.keys())==expected)
    return values


def comparisons(data):
    for key,z in data.items():
        for clock in CLOCKS:
            b=z.box(clock)
            avg=z.annual(clock)
            means=z.means(clock)
            k=means.index(max(means))
            amin,amax=F(b.amin,b.n),F(b.amax,b.n)
            lower,upper=b.minimum_peak(),b.largest_required_peak()
            yield dict(edition=z.edition,year=z.year,clock=clock,
                       annual_hours=b.n,dc_minus_sum_q_mwh=z.A-sum(z.Q),
                       total_minus_parts_mwh=z.N-z.A-z.O,mean_mw=avg,
                       q_max=k+1,q_max_mw=means[k],mean_min_mw=amin,mean_max_mw=amax,
                       block_peak_min_mw=lower,block_peak_max_mw=upper,
                       gap_mw=means[k]-avg,gap_robust_mw=max(0,lower-amax),
                       extra_caps=sum(avg<=c<max(means) for c in GRID),
                       extra_robust=sum(amax<=c<lower for c in GRID))


def cells(data):
    for y in range(2015,2026):
        z=data[2025,y]
        fixed={clock:z.box(clock) for clock in CLOCKS}
        stats={clock:(z.annual(clock),max(z.means(clock)),b.minimum_peak()) for clock,b in fixed.items()}
        for C in GRID:
            out=dict(year=y,cap_mw=C)
            for clock,b in fixed.items():
                A,Q,p=stats[clock]
                out[clock+'_annual_reject']=int(A>C)
                out[clock+'_quarterly_reject']=int(Q>C)
                out[clock+'_extra']=int(A<=C<Q)
                out[clock+'_robust']=int(b.amax<=C*b.n and C<p)
                out[clock+'_possible']=int(b.annual_only_possible(C))
            out['always_extra']=int(all(out[k+'_robust'] for k in CLOCKS))
            out['ever_extra']=int(any(out[k+'_possible'] for k in CLOCKS))
            check(out['always_extra']<=out['ever_extra'])
            yield out


def revisions(data):
    for v,y in sorted(data):
        if (v-1,y) not in data:
            continue
        r,s=data[v-1,y],data[v,y]
        Q=[a-b for a,b in zip(s.Q,r.Q,strict=True)]
        row=dict(first=v-1,next_edition=v,year=y,annual_revision_mwh=s.A-r.A,
                 other_revision_mwh=s.O-r.O,total_revision_mwh=s.N-r.N)
        for j,d in enumerate(Q,1):
            row[f'q{j}_revision_mwh']=d
        for clock in CLOCKS:
            a,b=r.annual(clock),s.annual(clock)
            c,d=max(r.means(clock)),max(s.means(clock))
            row[clock+'_annual_shift_mw']=b-a
            row[clock+'_q_shift_mw']=d-c
            row[clock+'_annual_flips']=sum((a>x)!=(b>x) for x in GRID)
            row[clock+'_q_flips']=sum((c>x)!=(d>x) for x in GRID)
            row[clock+'_extra_flips']=sum((a<=x<c)!=(b<=x<d) for x in GRID)
        yield row


def growth(data):
    """Nominal annual decomposition and conservative marginal intervals.
    Preserve the direct remainder as printed. Use outer ratios, not tight joint inverse bounds.
    """
    for v in range(2020,2026):
        for start in sorted(set((2015,v-1))):
            a,b=data[v,start],data[v,v]
            dA=b.A-a.A
            dO=b.O-a.O
            dN=b.N-a.N
            lo_a,hi_a=annual_box(a.A,a.O,a.N)
            lo_b,hi_b=annual_box(b.A,b.O,b.N)
            y0,y1=annual_box(a.O,a.A,a.N)
            z0,z1=annual_box(b.O,b.A,b.N)
            check(dN>1000,b.A>a.A,lo_b>hi_a)
            yield dict(edition=v,base=start,end=v,dc_change_mwh=dA,other_change_mwh=dO,
                       net_change_mwh=dN,net_minus_parts_mwh=dN-dA-dO,
                       dc_growth_pct=100*F(dA,a.A),other_growth_pct=100*F(dO,a.O),
                       dc_growth_lower_pct=100*(F(lo_b,hi_a)-1),
                       other_growth_upper_pct=100*(F(z1,y0)-1),
                       share_of_net_pct=100*F(dA,dN),
                       share_outer_lower_pct=100*F(lo_b-hi_a,dN+1000),
                       share_outer_upper_pct=100*F(hi_b-lo_a,dN-1000),
                       equal_rate_counter_mwh=F(a.A*b.O,a.O),
                       above_equal_rate_mwh=F(b.A)-F(a.A*b.O,a.O))


def seasons(data):
    """Extra check of the aggregate quarterly timing against the centre group."""
    for entry in read('cso-overall.csv'):
        y=int(entry['year'])
        z=data[2025,y]
        total=tuple(mwh(entry,k) for k in KEYS)
        check(z.N==mwh(entry,'total_gwh'),entry['source']=='T',abs(sum(total)-z.N)<=2500)
        for clock in CLOCKS:
            h=quarters(y,clock)
            A=z.means(clock)
            N=tuple(F(x,n) for x,n in zip(total,h))
            O=tuple(a-b for a,b in zip(N,A))
            check(min(O)>0)
            for j,(a,b,c) in enumerate(zip(A,O,N,strict=True)):
                yield dict(year=y,quarter=j+1,clock=clock,hours=h[j],dc_mean_mw=a,
                           residual_mean_mw=b,total_mean_mw=c,
                           dc_highest=int(a==max(A)),residual_highest=int(b==max(O)),
                           total_highest=int(c==max(N)),share_pct=100*a/c,
                           sum_of_peaks_gap_mw=max(A)+max(O)-max(N))


def stresses(data):
    p=data[2025,2025]
    for clock in CLOCKS:
        b=p.box(clock)
        q=p.Q[3]
        for C in (850,875,900,925,950):
            annual=max(0,p.A-C*b.n)
            lower=b.min_excess(C)
            for M in (925,950,1000,1100,1300,1600):
                lo,hi=b.range_excess(C,M)
                yield dict(clock=clock,cap_mw=C,assumed_peak_mw=M,
                           annual_only_central_mwh=annual,
                           q4_central_mwh=max(0,q-C*b.h[3]),
                           quarterly_central_mwh=sum(max(0,x-C*t) for x,t in zip(p.Q,b.h)),
                           min_over_rounding_mwh=lower,min_bounded_mwh=lo,
                           max_bounded_mwh=hi,required_transfer_floor_mw=max(0,b.minimum_peak()-C))


def singapore():
    r=read('inputs.csv')[-1]
    E=mwh(r,'gwh')
    H=hours(date.fromisoformat(r['start']),date.fromisoformat(r['end_exclusive']),'SG','calendar')
    for pct in (-10,-5,-1,0,1,5,10):
        for C in (650,700,750,800):
            v=F(E*(100+pct),100)
            a,b=excess(v,H,C,int(r['assumed_max_mw']))
            yield dict(change_pct=pct,cap_mw=C,energy_mwh=v,mean_mw=v/H,lower_mwh=a,upper_mwh=b)


def all_tables():
    panel_rows=panel()
    return dict(blocks=list(blocks()),thresholds=list(comparisons(panel_rows)),
                cells=list(cells(panel_rows)),revisions=list(revisions(panel_rows)),
                growth=list(growth(panel_rows)),seasons=list(seasons(panel_rows)),
                stresses=list(stresses(panel_rows)),singapore=list(singapore()))


def trend(data):
    """Compare Q4 with the line through Q3 and following Q1 mean powers
    at the three elapsed-time midpoints. The error margins are outer ranges.
    """
    other={int(v['year']):tuple(mwh(v,k) for k in KEYS) for v in read('cso-overall.csv')}
    for clock in CLOCKS:
        for year in range(2015,2025):
            t,u=quarters(year,clock)[-2:]
            v=quarters(year+1,clock)[0]
            w=F(t+u,t+2*u+v)
            data_centre=data[2025,year].Q[-2:]+data[2025,year+1].Q[:1]
            series={'centres':data_centre}
            if year in other:
                series['total']=other[year][-2:]+other[year+1][:1]
                series['residual']=tuple(x-y for x,y in zip(series['total'],data_centre))
            for name,(x,y,z) in series.items():
                radius=1000 if name=='residual' else 500
                predicted=F(x,t)*(1-w)+F(z,v)*w
                gap=F(y,u)-predicted
                margin=F(radius,t)*(1-w)+F(radius,v)*w+F(radius,u)
                yield dict(year=year,clock=clock,series=name,q1_weight=w,
                           q3_mw=F(x,t),q4_mw=F(y,u),next_q1_mw=F(z,v),trend_mw=predicted,
                           gap_mw=gap,outer_lower_mw=gap-margin,outer_upper_mw=gap+margin,
                           sign_certain=1 if gap>margin else -1 if gap<-margin else 0)


def timing(data):
    """Test whether Q4 (centres) and Q1 (other and total) lead each year.
    The minimum margins are conservative, treating each rounding box separately.
    """
    samples=list(seasons(data))
    for clock in CLOCKS:
        for year in range(2015,2026):
            obs=data[2025,year]
            h=quarters(year,clock)
            D=obs.Q
            group=[v for v in samples if v['clock']==clock and v['year']==year]
            def margin(arr,i,radius):
                return ((arr[i]-radius)/F(h[i])
                        -max((x+radius)/F(n) for j,(x,n) in enumerate(zip(arr,h)) if j!=i))
            d=margin(D,3,500)
            o=t=u=v=None
            if year>=2016:
                check(len(group)==4)
                O=tuple(row['residual_mean_mw']*row['hours'] for row in group)
                T=tuple(row['total_mean_mw']*row['hours'] for row in group)
                check(all(x>=1000 for x in O),all(x+y==z for x,y,z in zip(D,O,T)))
                t,o=margin(T,0,500),margin(O,0,1000)
                # National quarters are rounded in addition to annual amounts.
                # The quarterly boxes admit a nonnegative residual in each quarter.
                check(sum(T)-2000<=obs.N-500<=obs.N+500<=sum(T)+2000)
                u=group[0]['sum_of_peaks_gap_mw']
                v=F(D[3],h[3])-F(D[0],h[0])
            yield dict(year=year,clock=clock,q4_centre_margin_min_mw=d,
                       q1_total_margin_min_mw=t,q1_other_margin_min_mw=o,
                       sum_max_minus_max_sum_mw=u,q4_minus_q1_centre_mw=v)



def tariff(data):
    """Marginal sector and broad tariff totals. Cross-classification unknown."""
    old=None
    seen=[]
    for v in read('cso-tariff.csv'):
        y=int(v['year'])
        z=data[2025,y]
        L=mwh(v,'large_gwh')
        seen.append(y)
        check(v['source']=='T',0<L<=z.N)
        lower=max(0,z.A+L-z.N)
        upper=min(z.A,L)
        yield dict(year=y,tariff_mwh=L,dc_mwh=z.A,total_mwh=z.N,
                   intersection_floor_mwh=lower,intersection_ceiling_mwh=upper,
                   dc_growth_pct=(100*(F(z.A,old[0])-1) if old else None),
                   tariff_growth_pct=(100*(F(L,old[1])-1) if old else None),
                   dc_lower_pct=(100*(F(z.A-500,old[0]+500)-1) if old else None),
                   tariff_upper_pct=(100*(F(L+500,old[1]-500)-1) if old else None))
        old=z.A,L
    check(seen==list(range(2016,2026)))


def profiles():
    """Ratios from published hourly profile bins, retained in display units."""
    v=read('cso-profile.csv')
    check([int(r['starting_hour']) for r in v]==list(range(24)),all(r['source']=='H' for r in v))
    eps=F(1,20)
    for y in range(2022,2026):
        series=[F(x['v'+str(y)]) for x in v]
        hi,lo=max(series),min(series)
        check(lo>eps)
        yield dict(year=y,min_bin=lo,max_bin=hi,first_low_hour=series.index(lo),
                   first_high_hour=series.index(hi),high_over_low_minus_one_pct=100*(hi/lo-1),
                   outer_lower_pct=max(0,100*((hi-eps)/(lo+eps)-1)),
                   outer_upper_pct=100*((hi+eps)/(lo-eps)-1))



def gains(data):
    """Selected increments for single-period and linked 2025 annual energy."""
    from bounds import Blocks, gain
    for v in blocks():
        E,H,C,M=(v[k] for k in ('mwh','hours','cap_mw','assumed_peak_mw'))
        boxes={'single':Blocks((H,),(E,),(E,),E,E)}
        if v['id']=='IE25':
            boxes['joint']=data[2025,2025].box(v['clock'])
        for kind,b in boxes.items():
            for delta in (1,10,50,100,200,250):
                lo,hi=gain(b,C,delta,M)
                yield dict(id=v['id'],clock=v['clock'],scope=kind,cap_mw=C,
                           increment_mw=delta,lower_mwh=lo,upper_mwh=hi)
