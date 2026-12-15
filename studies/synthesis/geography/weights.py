"""Coverage by alternative denominators and macro-area omission."""
from common import F, make, dec, require
from cohorts import MASSES, PRIMARY
from primary import percent
from margins import model_rows, quantities


def output(c):
    rebased, gaps, weighted, ties = [], [], [], []
    for name, excluded in c.drops.items():
        for mask, selected in [('AXTU',c.main), ('strict',c.alternatives['strict'])]:
            for m in ('count',)+MASSES:
                world = len(c.codes) if m=='count' else c.world[m]
                full = c.amount(c.codes,m)
                lost = c.amount(excluded,m)
                val = c.amount(selected-excluded,m)
                rebased.append(dict(omission=name,mask=mask,mass=m,old_weight=dec(lost,3),
                                    fixed=percent(F(val)/world),rest_world=percent(F(val)/(world-lost)),
                                    rest_named=percent(F(val)/(full-lost))))
    for m in MASSES:
        n, w, v = len(c.mass[m]), c.world[m], c.amount(c.codes,m)
        gaps.append(dict(mass=m,n=n,missing=len(c.codes)-n,known=dec(v,6),published=dec(w,6),
                         difference=dec(w-v,6),pct_missing=percent((w-v)/w),
                         without_level=' '.join(sorted(c.codes-c.mass[m].keys()))))
    old = model_rows(c)
    modern = model_rows(c,'modern')
    for key, group in c.masks().items():
        for tag, data in (('model',old), ('modern',modern)):
            lo,hi=quantities(data,group)
            all_=sum(r.E for r in data)
            weighted.append(dict(mask=key, issue=tag, mass=all_, lower=dec(lo,5),upper=dec(hi,5),
                                 lower_pct=percent(lo/all_), upper_pct=percent(hi/all_)))
    for mask, chosen in [('AXT', c.samples['AXT']), ('AXTU',c.main),
                         ('strict', c.alternatives['strict']), ('outside',c.codes-c.main)]:
        for label, by in c.nat.items():
            for case in ('no_record','zero','zero_to_100_exclusive','hundred'):
                def classify(v):
                    if v is None:
                        return 'no_record'
                    return {0:'zero',100:'hundred'}.get(v[1],'zero_to_100_exclusive')
                group = {k for k in chosen if classify(by.get(k)) == case}
                ties.append(dict(mask=mask,item=label,category=case,n=len(group),
                                 employment_n=len(group&c.mass['employment'].keys()),
                                 employment=dec(c.amount(group,'employment'),0),
                                 employment_pct=percent(c.amount(group,'employment')/c.amount(chosen,'employment'))))
    return dict(dominance=make(rebased), gaps=make(gaps), reconciled=make(weighted), coded=make(ties))
