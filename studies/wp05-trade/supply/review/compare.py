"""Post-freeze comparison against the analyst's reported outputs and addendum."""
from csv import DictReader
from pathlib import Path
from fractions import Fraction as Q
from independent import BASE,read,fmt

assert __debug__
archive=Path(__file__).resolve().parent
first=[s.split(' | ') for s in (archive/'first.txt').read_text().splitlines()]


def lookup(*key):
    entries=[line[len(key):] for line in first if line[:len(key)]==list(key)]
    assert len(entries)==1
    return entries[0]


def rows(file):
    with (BASE/file).open(encoding='utf-8-sig',newline='') as f:return list(DictReader(f))


def data(name):
    return rows('results/'+name+'.csv')


def close(x,y,tol=Q(1,10**8)):
    assert abs(Q(x)-Q(y))<=tol,(x,y)


def check():
    labels={'outer':'wide','example':'example','narrow':'narrow'}
    for line in data('frontier'):
        block=lookup(labels[line['scope']],'d',fmt(Q(line['max_margin_drift'])),'nonnegative, then losses')
        close(line['lower_twdm'],block[0])
        close(line['upper_twdm'],block[1])
    for line in data('thresholds'):
        tag=labels[line['scope']]
        z,=lookup(tag,'minimum cap for',fmt(Q(line['target_twdm'])))
        close(line['min_margin_drift'],z)
        x,y,u,v=map(Q,lookup(tag,'level bounds allowing losses, 2024 then 2025'))
        close(u-y,line['unrestricted_losses_lo_twdm'])
        close(v-x,line['unrestricted_losses_hi_twdm'])
    for line in data('categories'):
        if line['scope']=='HPC':continue
        values=lookup(labels[line['scope']],'level bounds allowing losses, 2024 then 2025')
        j=0 if line['year']=='2024' else 2
        close(line['income_floor_twdm'],values[j])
        close(line['income_cap_twdm'],values[j+1])
    order=lookup('EUR m. Flows in order')
    for line in data('changes'):
        i,j,k=[line[h] for h in ('start','end','item')]
        raw=lookup(i,j,'flow changes')
        idx=order.index(k) if k in order else 7
        close(line['delta_eurm'],raw[idx])
        if line['delta_per100']:
            close(line['delta_per100'],lookup(i,j,'per 100 changes')[idx])
        if line['share_change_ratio']:close(line['share_change_ratio'],Q(raw[-1])/100)
    for line in data('geography'):
        t,u=line['start'],line['end']
        k=line['region'] if ' + ' not in line['region'] else 'pair'
        idx=lookup('Omissions').index(k)
        val=lookup(t,u,'growth, leave-out growth')
        close(line['change_outside_eurm'],val[idx+1])
        if k in ('pair','China'):
            close(line['fraction_erasing_growth'],lookup(t,u,k,'minimum net haircut, end year or both years')[0])
            s,a=lookup(u,k,'sales and assets %')
            close(line['end_sales_pct'],s)
            close(line['end_asset_pct'],a)
    for line in data('operating'):
        i=['ASML','ZEISS','TSMC'].index(line['group'])
        close(line['margin_pct'],lookup(line['year'],'operating % ASML, ZEISS, TSMC, investee net %, HPC sales %')[i])
    for line in data('ownership'):
        raw=lookup(line['year'],'per 100 purchases')
        for i,k in [(0,'pro_rata_per100'),(4,'recognized_per100'),(5,'receipt_per100')]:
            close(line[k],raw[i])
    for line in data('ledger'):
        y,k=line['year'],line['test']
        if k in ('net_share_contract','recognition_bridge','same_year_payment_vs_group_receipt','declared_due_vs_group_receipt'):
            j=['net_share_contract','recognition_bridge','same_year_payment_vs_group_receipt','declared_due_vs_group_receipt'].index(k)
            raw=lookup(y,'share minus prediction, bridge, dividend less paid or due')[j]
            factor=1 if j==0 else -1
        elif k in ('opening_payable_vs_paid','carrying_change_vs_flows'):
            j=int(k=='opening_payable_vs_paid')
            raw=lookup(y,'roll-forward residue, settlement less prior due')[j]
            factor=1-2*j
        elif k in ('summary_vs_gmbh_sales','summary_vs_holding_profit'):
            j=2+int(k=='summary_vs_holding_profit')
            raw=lookup(y,'ownership rounded, implied share %, lagged sales less GmbH sales, lagged profit less holding profit')[j]
            factor=1
        else: continue
        number,status=raw.split()
        close(factor*Q(line['difference_eurm']),number)
        assert (status!='outside')==bool(int(line['compatible']))
    for line in data('substitution'):
        p,x,q,f,theta,m,r,rho,alpha,L=(Q(line[k]) for k in
            ('premium','x','q','fixed','theta','margin','reroute','rho','alpha','lost'))
        keep=-x+x*rho+theta*(m+alpha*x)
        swap=theta*m*r-p
        fee=f if q else 0
        unavailable=-L+theta*m*r
        for col,val in [('switch_advantage',q*(swap-keep)-fee),('restore_advantage',q*(swap-unavailable)-fee)]:
            close(line[col],val)
        if q:close(line['switch_premium_cutoff'],theta*m*r-keep-f/q)
    print('Common reported fields match. Checked all nonnegative frontiers, changes, threshold rows, geography, three-company margins and synthetic choices.')


def extra():
    # Separate, constant unrounded percentage across the three years.
    common=(Q('24.85'),Q('24.95'))
    for table,k,z,e in [('associate','proportionate_income_eurm','lagged_net_income_eurm',Q('.05')),
                        ('counterparty','payable_to_asml_eurk','holding_profit_eurk',Q('.5'))]:
        low,high=common
        for year,r in read(table).items():
            l=100*(r[k]-e)/(r[z]+e)
            h=100*(r[k]+e)/(r[z]-e)
            assert l<=common[1] and h>=common[0]
            print(year,k,'percentage between',fmt(l),fmt(h))
            low,high=max(low,l),min(high,h)
        if table=='associate':
            assert low<Q('24.9')<high
            print('Common rate interval',fmt(low),fmt(high))
        else:
            assert low>high
            print('No constant rate for all three due/profit ratios.')
    a=read('associate')
    new={int(line['year']):line for line in rows('supplement.csv')}
    for line in data('supplement'):
        t=int(line['year'])
        s={k.removesuffix('_eurm'):Q(v) for k,v in new[t].items() if v and k!='source'}
        r=a[t]
        residual=s['opening_investment']+r['oci_share_eurm']-s['associate_cfo_adjustment']-r['investment_eurm']
        close(line['extended_gap_eurm'],-residual)
        assert abs(residual)<=Q('.2')
        gross=s['related_loan_outflow']+s['excluded_discount']
        if t==2025:assert gross==sum(s[j+'_loan'] for j in ('june','july','november'))
        close(line['partial_sum_full_principal_eurm'],r['dividend_received_eurm']+s['repayment_inflow']-gross)
    for line in data('tax'):
        charge=Q(line['assumed_tax_2025_eurm'])
        close(line['threshold_eurm'],a[2025]['recognized_income_eurm']-a[2024]['recognized_income_eurm']+Q(new[2024]['associate_tax_expense_eurm']))
        close(line['change_eurm'],Q(line['threshold_eurm'])-charge)
        close(new[2025]['other_foreign_expense_eurm'],charge+Q(line['balance_bundle_eurm']))
    print('Post-freeze cash and tax identities checked.')


if __name__=='__main__':
    check()
    extra()
