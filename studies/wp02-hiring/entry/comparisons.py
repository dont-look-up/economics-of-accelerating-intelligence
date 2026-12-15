"""Post hoc scale checks for published summary statistics. See comparisons.md."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
from itertools import combinations
from extend import BASE, records, write
import argparse


def run(folder):
    if not __debug__:
        raise RuntimeError('Run with assertions')
    folder.mkdir(parents=True,exist_ok=True)
    f=BASE/'comparisons.csv'
    assert sha256(f.read_bytes()).hexdigest()==(BASE/'COMPARISONS.sha256').read_text().splitlines()[1].split()[0]
    x={r['id']:r for r in records(f)}
    assert tuple(x)==('SA0','SA5','SA10','HI','OTHER')
    gaps=[]
    for i,j in [*combinations(['SA0','SA5','SA10'],2),('HI','OTHER')]:
        assert x[i]['term']==x[j]['term']
        b=Q(x[i]['beta'])-Q(x[j]['beta'])
        s,t=Q(x[i]['se']),Q(x[j]['se'])
        for z in [Q('1.96'),Q('2.58')]:
            # The two rounding errors in each pair can add to 0.001.
            rad=Q('0.001')+z*(s+t+Q('0.001'))
            gaps.append([i,j,b,abs(s-t),s+t,z,b-z*(s+t),b+z*(s+t),b-rad,b+rad])
    hdr='left right gap se_min se_max z lo hi lo_outer hi_outer'
    write(folder,'published_gaps',hdr,gaps)
    with localcontext() as ctx:
        ctx.prec=40
        def pct(log):
            return format((D(log).exp()-1)*100,'.8f')
        checks=[
            ('US_stock_relative_pct',100*(Q(89,110)-1)),
            ('US_stock_growth_gap_pp',Q(-11)-Q(10)),
            ('US_Q5_min_pct',pct('-.068')),
            ('US_event_pp',100*Q('-.005')),
            ('US_event_lo',100*(Q('-.005')-Q('1.96')*Q('.009'))),
            ('US_event_hi',100*(Q('-.005')+Q('1.96')*Q('.009'))),
            ('HI_posting_pct',pct(x['HI']['beta'])),
            ('OTHER_posting_pct',pct(x['OTHER']['beta'])),
            ('BR_total_change_pct',100*(Q(167,194)-1)),
            ('BR_fixed_youth_21_start_thousands',194*Q('.21')),
            ('BR_fixed_youth_21_end_thousands',167*Q('.21')),
            ('BR_required_end_share_pct',21*Q(194,167))]
    write(folder,'published_checks','diagnostic value',checks)
    print('summary diagnostics',len(checks),'contrasts',len(gaps))


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',type=Path,default=BASE/'results')
    run(cli.parse_args().out)
