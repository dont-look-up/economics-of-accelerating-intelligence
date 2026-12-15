"""T2 excerpt of the prior independent check. See check.py.txt for the initial cross-study file."""
from decimal import Decimal as D, getcontext
from itertools import product, permutations
from pathlib import Path
import csv
getcontext().prec=40
BASE=Path(__file__).resolve().parent.parent

def read(path):
    with (BASE/path).open() as fp:
        return list(csv.DictReader(fp))

def close(a,b):
    if abs(D(a)-D(b))>D("0.000000000501"):
        raise ValueError((a,b))

def trade():
    old=[('IND','computer','16.6','1.5'),('ISR','computer','19.7','1.8'),('ISR','professional','11.6','1.4'),('CRI','professional','11.8','1.2')]
    current=[('IND','computer','18.7','1.2'),('ISR','computer','21','1.9'),('ISR','professional','12.8','1.4'),('CRI','professional','13.7','1.2')]
    records=read('scenario.csv')
    assert len(records)==16
    p=D('.9')
    z=D('.05')
    for vintage,rows in [('2022',old),('2024',current)]:
        for country,sector,h,j in rows:
            d,f=D(h),D(j)
            x=d+f
            def change(d,f,u,k=1):
                return (d-(1-p+z*(1-u))*(d+f))*k/p**D('1.5')-d
            half=D('.5') if h=='21' else D('.05')
            corners=[(d+i*half,f+j*D('.05')) for i,j in product((-1,1),repeat=2)]
            assert all(y>z*(x+y) for x,y in corners)
            threshold=lambda x,y:-change(x,y,0)/(change(x,y,1)-change(x,y,0))
            limits=[threshold(*v) for v in corners]
            print(vintage,country,sector,*(f'{v:.6f}' for v in (change(d,f,0),change(d,f,1),threshold(d,f),min(limits),max(limits))))
            if vintage!='2022': continue
            for u,k in product([0,1],[D('.8'),D(1)]):
                r,=[r for r in records if r['country']==country and r['sector']==sector and D(r['u'])==u and D(r['k'])==k]
                q=k/p**D('1.5')
                delta=change(d,f,u,k)
                du=change(d,f,1,k)-change(d,f,0,k)
                lo=[change(a,b,u,k) for a,b in corners]
                for col,v in [('quantity',q),('delta',delta),('domestic_after',d+delta),('foreign_legacy',q*f-u*du),
                              ('foreign_ai',du),('embedded_foreign_pct',100*f/x),('break_u',u-delta/du),
                              ('break_k',d*k/(delta+d)),('break_r_if_b0',-delta/du),
                              ('break_r_if_b20',-D('.8')*delta/du),('min_delta',min(lo)),('max_delta',max(lo))]:
                    close(r[col],v)
    print('T2 all 16 trade rows verified')
    l,h=D(187),D(68)
    wages=l*25042+h*33885
    tax=l*5438+h*9072
    print('salary share, tax share, annual taxes, NIS bn',h*33885/wages,h*9072/tax,l*5438*12/10**6,h*9072*12/10**6)
    for r in read('incidence.csv'):
        f=D(r['foreign_lost_thousands'])
        local=(l+h)/10-f
        lost=local*25042+f*33885
        foregone=local*5438+f*9072
        close(r['wage_bill_loss_share'],lost/wages)
        close(r['tax_loss_share'],foregone/tax)
        close(r['net_pay_loss_share'],(lost-foregone)/(wages-tax))
        close(r['residual_if_80pct_replaced'],lost/(5*wages))
if __name__=='__main__':
    trade()
