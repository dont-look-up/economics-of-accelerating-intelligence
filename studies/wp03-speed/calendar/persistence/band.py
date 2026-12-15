"""A conservative protection radius. It is not necessary for preservation."""
import csv
from peak import bound, Q, SCALE, clash
from history_chain import DATES, HERE


def run(folder=HERE):
    hits = {}
    def evaluate(j):
        if j not in hits:
            hits[j] = bound(-j, j)
        return hits[j][0] > 0
    for i in range(5):
        evaluate(Q*i//4)
    lo, hi = 0, Q
    assert evaluate(lo) and not evaluate(hi)
    for _ in range(16):
        m = (lo+hi)//2
        if evaluate(m):
            lo = m
        else:
            hi = m
    rows = ['b_numerator b_denominator minimum_bound denominator limiting_start lower upper'.split()]
    prev = SCALE
    for q,(v,j) in sorted(hits.items()):
        assert v <= prev
        prev = v
        rows.append([q,Q,v,SCALE,DATES[j],int(q == lo),int(q == hi)])
    with (folder/'bands.csv').open('w', newline='') as f:
        csv.writer(f,lineterminator='\n').writerows(rows)
    with (folder/'switch-paths.csv').open() as f:
        item = min((r for r in csv.DictReader(f) if r['rule']=='switch' and float(r['amplitude']) == 1),
                   key=lambda r:float(r['gap']))
    t = DATES.index(item['start'])
    with (folder/'onset.csv').open('w', newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow('start numerator denominator gap slow_date fast_date'.split())
        for a in range(65):
            lower,upper,sd,fd,*_ = clash(a*Q//64,t,t)
            assert lower>0 or upper<0
            w.writerow([item['start'],a,64,round((lower+upper)/2,10),DATES[t+sd],DATES[t+fd]])
    return lo/Q, hi/Q


if __name__ == '__main__':
    print(run())
