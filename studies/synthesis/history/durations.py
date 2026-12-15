"""Finite-support duration bounds and calendar perturbations. No interpolation."""
from collections import defaultdict, Counter
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
from geography import read, save
from extract import MEASURES, OLD, STARTS

PROBES='USA CHN DEU GBR JPN KOR IND IDN PHL BRA MEX ZAF NGA EGY TUR SAU'.split()
EU27='AUT BEL BGR HRV CYP CZE DNK EST FIN FRA DEU GRC HUN IRL ITA LVA LTU LUX MLT NLD POL PRT ROU SVK SVN ESP SWE'.split()
CENTRAL=D('1')
MODES=('free','local','recorded')
WEIGHTS=('equal','region','population','employment','gdp')
def emit(dest,name,rows):
    assert rows, name
    save(dest/(name+'.csv'),rows[0].keys(),rows)
def number(x):
    if x is None: return ''
    return f'{float(x):.9f}'.rstrip('0').rstrip('.') or '0'

class Panel:
    def __init__(self,data):
        self.series = defaultdict(dict)
        self.frame = {r['code']:r for r in read(data/'frame.csv')}
        self.world = self.frame.pop('WLD')
        self.countries = sorted(r['code'] for r in read(data/'countries.csv') if r['code'])
        assert len(set(self.countries))==154
        for measure in MEASURES:
            for row in read(data/(measure+'.csv')):
                obs = self.series[measure,row['code']]
                year = int(row['year'])
                assert year not in obs and 1750<=year<=2008
                a,p=Q(row['activity_index']),Q(row['people_index'])
                assert p>0 and a>=0 and (obs or p==1)
                v = Q(D(row['intensity']))
                assert abs(a/p-v)<=Q(1,2*10**12)
                obs[year] = (a,p)
        for row in read(data/'coverage.csv'):
            obs=self.series[row['measure'],row['code']]
            assert int(row['paired'])==len(obs)
            assert int(row['zero'])==sum(a==0 for a,p in obs.values())
            assert len(obs)+sum(int(row[f]) for f in ('only_series','only_people','neither'))==259
            assert not obs or (min(obs)==int(row['start']) and max(obs)==int(row['end']))
        assert all(code in self.frame and self.frame[code]['region'] for code in self.countries)
    def weights(self,codes,kind):
        codes=sorted(codes)
        assert len(codes)==len(set(codes))
        if kind=='region':
            n=Counter(self.frame[c]['region'] for c in codes)
            raw={c:Q(1,n[self.frame[c]['region']]) for c in codes}
        elif kind=='equal':
            raw={c:Q(1) for c in codes}
        else:
            raw={c:Q(self.frame[c][kind]) for c in codes if self.frame[c][kind] and Q(self.frame[c][kind])>0}
        total=sum(raw.values(),Q(0))
        return {c:v/total for c,v in raw.items()}
    def region_n(self,codes):
        return len(set(self.frame[c]['region'] for c in codes))
    def reach(self,codes):
        codes=sorted(codes)
        r=dict(n=len(codes),regions=self.region_n(codes))
        for kind in WEIGHTS[2:]:
            v=[Q(self.frame[c][kind]) for c in codes if self.frame[c][kind] and Q(self.frame[c][kind])>0]
            r[kind+'_n']=len(v)
            r[kind+'_world']=number(sum(v,Q(0))/Q(self.world[kind]))
        return r

def status(lo,hi):
    with localcontext() as ctx:
        ctx.prec=50
        def classify(index):
            a,p=index
            ratio=a/p
            x=D(ratio.numerator)/D(ratio.denominator)
            z=int(x>=lo)+int(x>=hi)
            assert z==int(a>=Q(lo)*p)+int(a>=Q(hi)*p)
            return z
        return classify

def clock(z):
    """z maps years to 0, 1 or 2. Missing years are free to take all states."""
    t=sorted(z)
    L=next((j for j in t if z[j]>=1),None)
    U=next((j for j in t if z[j]==2),None)
    left=bool(t and z[t[0]]>0)
    right=bool(t and U is None)
    label=('absent' if not t else 'both' if left and right else
           'left' if left else 'right' if right else 'complete')
    out=dict(state=label,observations=len(t),begin=t[0] if t else None,end=t[-1] if t else None,
             left=int(left),right=int(right),L=L,U=U,
             prior_L=None if L is None or L-1 not in z else int(z[L-1]==0),
             lower_dip=None if L is None else int(any(z[j]==0 for j in t if j>L)),
             upper_dip=None if U is None else int(any(z[j]<2 for j in t if j>U)),
             gaps=None,free_L=None,free_U=None,local_L=None,local_U=None,
             free_min=None,free_max=None,local_min=None,local_max=None,
             recorded_min=None,recorded_max=None)
    if label!='complete':
        return out
    skipped=[j for j in range(t[0],U) if j not in z]
    m=min(skipped,default=U)
    out.update(gaps=len(skipped),free_L=min(m,L),free_U=m,
               local_L=1+max(j for j in t if j<L),
               local_U=1+max(j for j in t if j<U),
               recorded_min=U-L,recorded_max=U-L)
    for model in MODES[:2]:
        out[model+'_min']=max(0,out[model+'_U']-L)
        out[model+'_max']=U-out[model+'_L']
    assert 0<=out['free_min']<=out['local_min']<=U-L<=out['local_max']<=out['free_max']
    return out

def episode(panel,measure,c,start=CENTRAL,phase=None,anchor=None,cutoff=2003,website=False):
    obs=panel.series[measure,c]
    low=start*(100 if measure=='power' else 1)
    high=low*4
    if website:
        low,high=D(10),D(500)
    f=status(low,high)
    z={t:f((a,p if anchor is None else obs[anchor][1])) for t,(a,p) in obs.items()
       if t<=cutoff and (phase is None or t%5==phase)}
    return clock(z)

def compare(s,pc):
    if s['state']!='complete' or pc['state']!='complete':
        return None
    out=dict(older_L=s['L'],older_U=s['U'],pc_L=pc['L'],pc_U=pc['U'],
             older_years=s['U']-s['L'],pc_years=pc['U']-pc['L'],
             milestone_gap=pc['L']-s['L'],upper_gap=pc['U']-s['U'])
    for m in MODES:
        out[m+'_min']=s[m+'_min']-pc[m+'_max']
        out[m+'_max']=s[m+'_max']-pc[m+'_min']
    assert out['milestone_gap']-out['upper_gap']==out['recorded_min']
    assert out['free_min']<=out['local_min']<=out['recorded_min']<=out['local_max']<=out['free_max']
    return out

def classif(lower,upper,eligible):
    if not eligible: return 'thin'
    if lower>Q(1,2): return 'majority'
    if upper<=Q(1,2): return 'no_majority'
    return 'open'

def share(panel,sample,kind,model,hurdle):
    w=panel.weights(sample,kind)
    k=model+'_'
    lower=sum((v for c,v in w.items() if sample[c][k+'min']>=hurdle),Q(0))
    upper=sum((v for c,v in w.items() if sample[c][k+'max']>=hurdle),Q(0))
    nreg=panel.region_n(w)
    above=[c for c in w if sample[c][k+'min']>=hurdle]
    maybe=[c for c in w if sample[c][k+'max']>=hurdle]
    leader=max(w,key=w.get) if w else ''
    return dict(weight=kind,model=model,at_least=hurdle,n=len(w),regions=nreg,
                certain_n=len(above),possible_n=len(maybe),
                lower=number(lower) if w else '',upper=number(upper) if w else '',
                verdict=classif(lower,upper,len(w)>=6 and nreg>=3),
                largest=leader,largest_share=number(w[leader]) if w else '')

def perturb(panel,base,dest):
    def count(row,col):
        return sum(v[col] for v in row if v[col] is not None)
    rows=[]; counts=[]; retained={}; allpairs={}
    for phase in range(5):
        res={}; states={}
        for c in panel.countries:
            t=episode(panel,'tractor',c,phase=phase)
            p=episode(panel,'pc',c,phase=phase)
            d=compare(t,p)
            if d is not None:
                res[c]=d
            states[c]=(t['state'],p['state'])
        assert set(res)<=set(base)
        allpairs[phase]=res
        retained[phase]=states
    common=set(base).intersection(*(set(z) for z in allpairs.values()))
    for phase,res in allpairs.items():
        for c in panel.countries:
            b=base[c]['recorded_min'] if c in base else None
            r=res[c]['recorded_min'] if c in res else None
            both=b is not None and r is not None
            rows.append(dict(phase=phase,code=c,tractors=retained[phase][c][0],pc=retained[phase][c][1],
                             common=int(c in common),annual=b,coarse=r,
                             sign_flip=int(b*r<0) if both else None,
                             strict_switch=int((b>0)!=(r>0)) if both else None,
                             five_switch=int((b>=5)!=(r>=5)) if both else None))
        for risk in ('survivor','common'):
            r=[v for v in rows if v['phase']==phase and v['code'] in res and (risk=='survivor' or v['common'])]
            counts.append(dict(phase=phase,risk=risk,full_n=len(base),retained=len(res),lost=len(base)-len(res),
                   n=len(r),annual_five=sum(v['annual']>=5 for v in r),coarse_five=sum(v['coarse']>=5 for v in r),
                   sign_flip=count(r,'sign_flip'),strict_switch=count(r,'strict_switch'),
                   five_switch=count(r,'five_switch'),units=' '.join(v['code'] for v in r)))
    emit(dest,'phases',rows)
    emit(dest,'phase_counts',counts)

def run(panel,dest):
    events={}; records=[]; support=[]; pairs={}; fin=[]; marks=[]; fixed=[]; fsum=[]
    for start in STARTS:
        for m in ('pc',*OLD):
            v={c:episode(panel,m,c,start) for c in panel.countries}
            assert v=={c:episode(panel,m,c,start,cutoff=2008) for c in panel.countries}
            events[start,m]=v
            records.extend(dict(start=start,measure=m,code=c,**obs) for c,obs in v.items())
            a=Counter(o['state'] for o in v.values())
            complete=[r for r in v.values() if r['state']=='complete']
            support.append(dict(start=start,measure=m,**{k:a[k] for k in ('absent','left','right','both','complete')},
               gaps=sum(r['gaps']>0 for r in complete),lower_dip=sum(r['lower_dip'] for r in complete),
               upper_dip=sum(r['upper_dip'] for r in complete),previous_low=sum(r['prior_L']==1 for r in complete),
               first_year=min((r['begin'] for r in v.values() if r['observations']),default=''),
               last_year=max((r['end'] for r in v.values() if r['observations']),default='')))
        for old in OLD:
            key=start,old
            pairs[key]={}
            for c in panel.countries:
                s=events[key][c]; p=events[start,'pc'][c]
                d=compare(s,p)
                if d is None: continue
                pairs[key][c]=d
                fin.append(dict(start=start,older=old,code=c,**d))
                h=episode(panel,old,c,start,anchor=s['L'])
                i=episode(panel,'pc',c,start,anchor=p['L'])
                v=compare(h,i)
                fixed.append(dict(start=start,older=old,code=c,raw=d['recorded_min'],
                             fixed_old=h['state'],fixed_pc=i['state'],fixed=v['recorded_min'] if v else None,
                             dates_changed=int(any(d[k]!=v[k] for k in ('older_L','older_U','pc_L','pc_U'))) if v else None,
                             strict_switch=int((d['recorded_min']>0)!=(v['recorded_min']>0)) if v else None,
                             five_switch=int((d['recorded_min']>=5)!=(v['recorded_min']>=5)) if v else None))
            a=[r for r in fixed if r['start']==start and r['older']==old]
            h=[r for r in a if r['fixed'] is not None]
            fsum.append(dict(start=start,older=old,original=len(a),retained=len(h),
                dates_changed=sum(r['dates_changed'] for r in h),
                strict_switch=sum(r['strict_switch'] for r in h),
                five_switch=sum(r['five_switch'] for r in h)))
    emit(dest,'episodes',records)
    emit(dest,'support',support)
    emit(dest,'differences',fin)
    emit(dest,'fixed',fixed)
    emit(dest,'fixed_counts',fsum)
    for m,target in (('line',70),('net',10)):
        s=episode(panel,m,'USA',website=True)
        a,p=panel.series[m,'USA'][s['begin']]
        marks.append(dict(measure=m,first_per100=number(a/p/10),target=target,
                         delta=s['recorded_min']-target,within_two=int(abs(s['recorded_min']-target)<=2),**s))
    emit(dest,'website',marks)
    allthree=set.intersection(*(set(pairs[CENTRAL,m]) for m in OLD))
    shares=[]; reach=[]; drops=[]
    for (start,old),full in pairs.items():
        same=set.intersection(*(set(pairs[t,old]) for t in STARTS))
        schemes={'full':set(full),'same_threshold_members':same,'without_DEU_RUS':set(full)-{'DEU','RUS'},
                 'without_USA_CHN':set(full)-{'USA','CHN'}}
        if start==CENTRAL:
            schemes.update(same_technologies=allthree,EU27=set(full)&set(EU27))
        for name,ids in schemes.items():
            members={c:full[c] for c in sorted(ids)}
            lead=dict(start=start,older=old,sample=name)
            reach.append(dict(**lead,**panel.reach(members),members=' '.join(members)))
            for k in WEIGHTS:
                for model in MODES:
                    for limit in (5,1):
                        shares.append(dict(**lead,**share(panel,members,k,model,limit)))
        for k in WEIGHTS:
            w=panel.weights(full,k)
            largest=sorted(c for c in w if w[c]==max(w.values()))
            for out in largest:
                cut={c:x for c,x in full.items() if c!=out}
                for h in (5,1):
                    drops.append(dict(start=start,older=old,excluded=out,tied=len(largest),
                             **share(panel,cut,k,'free',h)))
    emit(dest,'shares',shares)
    emit(dest,'reach',reach)
    emit(dest,'drop_largest',drops)
    probes=[]
    for c in PROBES+sorted(set(EU27)-set(PROBES)):
        row=dict(code=c,EU27=int(c in EU27),probe=int(c in PROBES))
        for m in ('pc',*OLD):
            o=events[CENTRAL,m].get(c,{})
            row[m]=o.get('state','no match')
            for k in ('L','U','free_min','free_max'):
                row[m+'_'+k]=o.get(k)
        probes.append(row)
    emit(dest,'probes',probes)
    perturb(panel,pairs[CENTRAL,'tractor'],dest)
    return events,pairs
