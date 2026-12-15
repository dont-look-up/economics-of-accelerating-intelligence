"""Generate compact empirical and theoretical cross-checks, independent of the model-grid output."""
import csv
import math
from income import BASE, observed, market


def report():
    components, direct, reach = observed()
    total = sum(components)
    with (BASE/'observed.csv').open() as fp:
        data=list(csv.DictReader(fp))
    r=data[0]
    median=float(r['conditional_median_thousand'])
    participation=float(r['participation_pct'])/100
    lines=[f'SCF subgroup sum (USD thousands per family) {total:.4f}',
           f'SCF overall row (USD thousands per family) {direct:.4f}',
           f'SCF subgroup minus overall (% of overall) {100*(total/direct-1):.4f}']
    for group,component in zip(data[:3],components):
        lines.append(f"{group['group']} estimated share (%) {100*component/total:.4f}")
    for source in ('SCF22','HFCS21'):
        rows=[r for r in data if r['source']==source and r['group']!='all']
        share=sum(float(r['weight'])*float(r['participation_pct']) for r in rows)
        lines.append(f'{source} reconstructed participation (%) {share:.4f}')
    for source,group,low,high in reach:
        lines.append(f'{source} {group} excluded at 10% exposure (pp): {100*low:.2f} {100*high:.2f}')
    gap,cap,at_risk=2,.05,.25
    if median*cap<gap:
        lines.append(f'SCF minimum uncompensated as share of bottom half (%) {100*max(0,at_risk-participation/2):.4f}')
    s=(1.25,1.5,.4,.15)
    p,q=market(s,False),market(s)
    threshold=(q['index']*p['wages']-q['wages'])/(q['rent']-q['index']*p['rent'])
    lines.append(f'Benefit threshold ratio {threshold:.6f}')
    lines.append(f'Co-ranked middle payout threshold {(threshold*.19/.4-.03)/.15:.6f}')
    lines.append(f'No-equity threshold budget share {math.log(.8/.42)/-math.log(q["p"])-1.5:.6f}')
    return '\n'.join(lines)+'\n'


if __name__=='__main__':
    (BASE/'derived.txt').write_text(report())
