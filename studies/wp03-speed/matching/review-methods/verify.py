"""Replay the independent post-result review. No third-party dependencies."""
from pathlib import Path
from fractions import Fraction as Q
from decimal import Decimal, localcontext
from hashlib import sha256
import argparse
import csv
import io

import bounds
import crossing
import matched
import peaks

HERE = Path(__file__).resolve().parent


def hashes(name, base):
    for line in (HERE/name).read_text().splitlines():
        expected, rel = line.split(None,1)
        if sha256((base/rel).read_bytes()).hexdigest() != expected:
            raise ValueError(f"changed bytes for {rel} in {name}")


def pack(rows):
    stream = io.StringIO()
    csv.writer(stream, lineterminator='\n').writerows(rows)
    return stream.getvalue().encode()


def records(data):
    return list(csv.DictReader(io.StringIO(pack(data).decode())))


def check_peak(data,reference):
    def subset(left,right,lower,upper):
        a,b,c,d = map(Q,(left,right,lower,upper))
        assert max(a,c) <= min(b,d)
        return int(c<=a and b<=d)
    per = {(r['T'],r['date']):r for r in reference['tube']}
    assert len(per)==len(reference['tube'])==len(data['months'])-1==72
    enclosed = 0
    for r in records(data['months']):
        row = per[r['T'],r['date']]
        enclosed += subset(r['U_lo'],r['U_hi'],row['lower'],row['upper'])
        assert min(Q(row['min_derivative_so_far']),Q(r['minimum_velocity_bound']))>0
    assert [r['T'] for r in reference['interval']]==['12','60']
    for r,row in zip(records(data['peaks']),reference['interval']):
        assert r['T']==row['T']
        subset(r['U_lo'],r['U_hi'],row['lower'],row['upper'])
        assert Q(row['impaired_upper']) >= Q(r['a_lo'])
        assert Q(row['X_upper']) >= Q(r['X_lo'])
        assert Q(row['margin_lower'])>0 and Q(row['min_derivative'])>0
    contrast, = reference['peak_sign']
    a,b = data['contrast'][1]
    subset(a,b,contrast['low'],contrast['high'])
    assert max(Q(b),Q(contrast['high']))<0
    print('72 monthly stocks overlap,',enclosed,'inside primary bands. Both peaks and contrast overlap.')


def check_singular(data,reference):
    rates = records(data['rate'])
    chapters = reference['singular']
    paired = records(data['matched'])
    compact = {(r['law'],r['q']):r for r in records(data['crossing'])}
    assert len(rates)==len(chapters)==len(paired)==13
    half_unit = Q(1,2*10**12)
    for row,r,m in zip(chapters,rates,paired):
        assert row['q']==m['q']==r['q']
        q = int(r['q'])
        c,l = Q(row['spare_flow']),Q(row['leading'])
        limit,gap = Q(row['gap_limit']),Q(row['gap'])
        assert limit==Q(12,5)
        f,s = Q(row['fast_W']),Q(row['slow_W'])
        assert abs(f-s-gap)<=3*half_unit
        assert f>Q(m['W_fast_hard']) and s>Q(m['W_slow_hard'])
        assert Q(r['c_lo'])-half_unit<=c<=Q(r['c_hi'])+half_unit
        assert Q(r['q_limit_minus_gap_lo'])-q*half_unit<=q*(limit-gap)<=Q(r['q_limit_minus_gap_hi'])+q*half_unit
        if q>2:
            # Leading is D^2/(2c). A broad common-cell error bound, independent of qE.
            for value,T,k in ((f,12,'qEf'),(s,60,'qEs')):
                excess = value - l + Q(T,20)
                assert Q(r[k+'_lo'])/q-2*half_unit<=excess
                assert excess<=Q(r['F_minus_leading_upper'])+Q(r[k+'_hi'])/q+2*half_unit
        if q<=16:
            for law,v in (('smooth',(f,s,gap)),('hard',(Q(m['W_fast_hard']),Q(m['W_slow_hard']),Q(m['hard_gap'])))):
                test = compact[law,r['q']]
                for key,x in zip(('W12','W60','gap'),v):
                    assert Q(test[key+'_lo'])-half_unit<=x<=Q(test[key+'_hi'])+half_unit
        else:
            # Uniform real-q result applies from q=32. Check the printed comparison.
            assert q*(Q(m['hard_gap'])-gap)>Q('0.9245')
    print('13 singular rows within finite inequalities, including 5 direct comparison pairs.')


def check_reserve(reference):
    errors = [('K','column','chapter','reconstructed','difference','outside_half_unit')]
    with localcontext() as ctx:
        ctx.prec = 55
        one = Decimal('1e-12')
        for row in reference['reserve']:
            K = Decimal(row['reserve'])
            fields = {'spare_flow':K/4}
            for T,side in ((12,'fast'),(60,'slow')):
                for name,value in zip(('hit','peak','W'),matched.reserve(K,T)):
                    fields[side+'_'+name] = value
            fields['gap'] = fields['fast_W']-fields['slow_W']
            for key,x in fields.items():
                if x is None:
                    assert row[key]==''
                    continue
                r = Decimal(row[key])
                delta = x-r
                errors.append((str(K),key,str(r),str(x),str(delta),int(abs(delta)>one/2)))
    assert len(reference['reserve'])==8
    worst = max(abs(Decimal(e[4])) for e in errors[1:])
    flagged = sum(r[-1] for r in errors[1:])
    print(len(errors)-1,'reserve cells,',flagged,'outside half a final printed unit. Maximum',worst)
    return errors


def main():
    if not __debug__:
        raise RuntimeError("run without -O so arithmetic assertions remain active")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--chapter',type=Path,default=HERE.parent,help='matching folder')
    p.add_argument('--without-chapter',action='store_true',help='run only independent computations and local hashes')
    p.add_argument('--write',type=Path,help='also export replayed tables to this directory')
    args = p.parse_args()
    hashes('PLAN.sha256',HERE)
    all_rows = {}
    for engine in (peaks,bounds,matched,crossing):
        all_rows.update(engine.run())
    if not args.without_chapter:
        hashes('CHAPTER.sha256',args.chapter)
        ref = {}
        for name in ('interval','tube','peak_sign','singular','reserve'):
            with (args.chapter/'calculated'/'challenges'/(name+'.csv')).open(newline='') as f:
                ref[name] = list(csv.DictReader(f))
        check_peak(all_rows,ref)
        check_singular(all_rows,ref)
        all_rows['reserve_delta'] = check_reserve(ref)
    if args.write:
        args.write.mkdir(parents=True,exist_ok=True)
    for name,rows in all_rows.items():
        csvname = name+'.csv'
        if args.write:
            (args.write/csvname).write_bytes(pack(rows))
        assert (HERE/'checked'/csvname).read_bytes()==pack(rows),csvname
    hashes('RESULTS.sha256',HERE)
    hashes('SHA256SUMS',HERE)
    print('Matched',len(all_rows),'tables.')


if __name__=='__main__':
    main()
