"""WP06-F2 internal referee. Independent decimal budgets, no series imports.
Local replay copy. Run python3 referee_audit.py [optional path to synthetic_pace.csv].
The original review code is unchanged except for the input path and fail-closed checks.
"""
from decimal import Decimal as D, getcontext
from pathlib import Path
import csv
import sys

getcontext().prec = 55
Z = D(0)
claim = D('.054')*D('.45')
e = D('.45')-claim-D('.00675')


def run(mass,n,regime,shared=True,stress=False,offset=0):
    xs = [Z,Z]
    a,eta = (D('.5'),D('.004')) if stress else (Z,Z)
    cover = Z if regime=='private' else D('.8')
    replacement = D('.2475') if regime in ('both','late') else Z
    prev = cost = calls = summ = prem = Z
    out = {'worker_floor':D(1)}
    for t in range(4000):
        u = prev*D('.85') + (mass/n if offset<=t<offset+n else Z)
        transfer = replacement*(prev if regime=='late' else u)
        # Reconstruct the fiscal accounts from gross taxes and debt service.
        x = xs[-1]
        tax = D('.04')*(xs[-2] if stress else x)
        wages = D('.6')*(1-u)
        primary_receipts = D('.25')*wages+D('.15')*(1-wages)+tax
        wage_net = D('.75')*wages+transfer-a*tax
        if shared:
            paid = min(claim,max(Z,wage_net-e))
        else:
            assert not stress and regime=='guarantee'
            paid = claim*(1-u)   # employed pay in full, others pay zero
        call = cover*(claim-paid)
        issue = D('.20')+transfer+call+(D('.005')+eta*x)*(D(2)+x)-primary_receipts
        assert wage_net-paid>=0 and D('.8')-wage_net+paid>=0
        out['worker_floor']=min(out['worker_floor'],wage_net-paid)
        xs.append(x+issue)
        summ+=x
        prev=u
        calls+=call
        cost+=D('.06')*u+transfer+call
        prem+=eta*x*x
        if t in (3,19,3999):
            correction = -xs[-1]+(D('.04')*x if stress else Z)
            assert abs((D('.035')-2*eta)*summ-cost-prem-correction)<D('1e-48')
            out['area'+str(t+1)] = summ
            out['boundary'+str(t+1)] = correction
            out['direct'+str(t+1)] = cost+prem
    out.update(area=summ,calls=calls,convex_cost=prem)
    return out


path = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().with_name('synthetic_pace.csv')
if not __debug__:
    raise RuntimeError('Run the decimal review with assertions enabled')
with path.open() as file:
    rows = list(csv.DictReader(file))
assert len(rows) == 480
count = 0


def pair(D0,regime,stress=False,shared=True):
    global count
    f,s = (run(D(D0),n,regime,shared,stress) for n in (4,20))
    if shared and rows:
        for n,actual in [(4,f),(20,s)]:
            row, = [v for v in rows if D(v['D'])==D(D0) and D(v['claim_ratio'])==D('.054')
                   and v['regime']==regime and int(v['quarters'])==n and int(v['levy_lag'])==int(stress)
                   and D(v['worker_incidence'])==D('.5')*stress and D(v['eta'])==D('.004')*stress]
            for k in ('area','area20','calls','worker_floor','convex_cost'):
                assert abs(actual[k]-D(row[k]))<D('1e-12'),(k,actual[k],row[k])
            count+=1
    print(D0,regime,'stress' if stress else 'base','pool' if shared else 'individual',
          'delta4,delta20,deltaLife,fastCalls,slowCalls',
          *(f'{x:.10f}' for x in [f['area4']-s['area4'], f['area20']-s['area20'],
                                 f['area']-s['area'],f['calls'],s['calls']]))
    return f,s


f,s=pair('.10','private')
assert abs(f['area']-D(8)/7)<D('1e-48') and abs(f['area4']-5*s['area4'])<D('1e-48')
for mass in ['.10','.30']:
    p,_=pair(mass,'both')
    l,_=pair(mass,'late')
    assert (p['calls']<l['calls'])==(mass=='.10')
f,s=pair('.30','guarantee',True)
for k in ('direct20','boundary20','direct4000','boundary4000','worker_floor'):
    print(k,'fast minus slow',f"{f[k]-s[k]:.12f}")
for offset in (8,16):
    alt=run(D('.30'),4,'guarantee',stress=True,offset=offset)
    print('offset',offset,'delta20',f"{alt['area20']-s['area20']:.10f}")
    assert abs(alt['area']-f['area'])<D('1e-48')
pair('.30','guarantee')
f,s=pair('.30','guarantee',shared=False)
assert abs(f['area']-s['area'])<D('1e-48')
assert count == 14
print(count,'rows compared with source table')
