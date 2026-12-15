"""Geographic reach under contemporary WP01-G labels. No historical weighting."""
from collections import defaultdict
from durations import PROBES,EU27,emit,number,CENTRAL
from fractions import Fraction as Q
from geography import read

def run(panel,events,windows,hs,dest):
    balanced={c for c in panel.countries if all(set(range(1991,2002))<=set(hs[u,c]) for u in ('resident','worker'))}
    conditions={'historical':set(panel.countries),
         'anyPC':{c for c in panel.countries if panel.series['pc',c]},
         'anyTractor':{c for c in panel.countries if panel.series['tractor',c]},
         'pcComplete':{c for c in panel.countries if events[CENTRAL,'pc'][c]['state']=='complete'},
         'tractorComplete':{c for c in panel.countries if events[CENTRAL,'tractor'][c]['state']=='complete'},
         'together':set(windows['tractor','date']),
         'separateBands':set(windows['tractor','band']),
         'sameBandAndYear':set(windows['tractor','date_band']),
         'balanced':balanced}
    groups={('frame','all'):set(panel.frame),('group','EU27'):set(EU27)}
    for kind in ('region','wdi_income_group'):
        for c,r in panel.frame.items():
            groups.setdefault((kind,r[kind] or 'unclassified'),set()).add(c)
    rows=[]
    for (level,label),codes in sorted(groups.items()):
        for stage,included in conditions.items():
            matched=codes&included
            row=dict(level=level,label=label,stage=stage,total=len(codes),**panel.reach(matched))
            for weight in ('population','employment','gdp'):
                w=panel.weights(codes,weight)
                row[weight+'_in_group']=number(sum(w[c] for c in matched if c in w)) if w else ''
            rows.append(row)
    emit(dest,'coverage_by_group',rows)
    coded={r['code']:r for r in read(dest/'probes.csv')}
    dates={r['code']:r for r in read(dest/'probe_radius.csv') if r['lag']=='5' and r['unit']=='worker'}
    rows=[]
    for c in PROBES+sorted(set(EU27)-set(PROBES)):
        v=panel.frame[c]
        t=windows['tractor','date'].get(c,{})
        u=windows['tractor','date_band'].get(c,{})
        r=coded[c]; d=dates[c]
        rows.append(dict(code=c,EU27=r['EU27'],probe=r['probe'],region=v['region'],income=v['wdi_income_group'],
                pc=r['pc'],tractor=r['tractor'],line=r['line'],power=r['power'],
                separate_bands=int(c in conditions['separateBands']),year=t.get('pc_year'),
                gap=t.get('difference'),band_year=u.get('pc_year'),band_gap=u.get('difference'),
                in_balanced=d['member'],worker_lower20=d['lower_at_20'],worker_radius=d['pct']))
    emit(dest,'geography',rows)
