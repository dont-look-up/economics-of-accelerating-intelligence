"""Re-run the secondary calculation and compare every line, including overlaps and balances."""
from collections import Counter
import subprocess
import sys
from common import BASE, F, require, sha, verify
from cohorts import Frame, MASSES
from margins import model_rows, check_geography, policy, totals
from primary import payroll_sample, effect


def audit(c):
    r = BASE/'review'
    verify('review/FIRST.sha256', r)
    for line in (r/'BEFORE.sha256').read_text().splitlines():
        digest, name = line.split('  ',1)
        path = r/name
        require(sha(path) == digest, 'prior review lock')
    out = subprocess.check_output([sys.executable, '-B', 'check.py','../inputs'], cwd=r)
    require(out == (r/'first.txt').read_bytes(), 'independent regeneration')
    count = Counter()
    def same(seq, values):
        require(len(seq)==len(values), 'review row length')
        for word, value in zip(seq,values):
            require(abs(F(word)-value)<=F(1,2*10**10), 'review mismatch '+word)
    rows = model_rows(c)
    group = {row.name.removesuffix('_rest'):row for row in rows}
    bal, _, tests = check_geography(c)
    lookup = {(k,f):z for k,f,z,t in tests}
    for line in out.decode('utf-8').splitlines():
        tag, *v = line.split()
        count[tag] += 1
        if tag == 'gate':
            chosen = c.samples[v[0]]
            same(v[1:], [len(chosen)]+[c.amount(chosen,m) for m in MASSES])
        elif tag == 'labels':
            require(v == sorted(c.main),'review labels')
        elif tag == 'chain':
            year,s = map(int,v[:2])
            by = payroll_sample(c,year,s,'emp')
            same(v[2:],[len(by),sum(by.values()),len(c.main & set(by)),effect(by,c.main),by['USA']])
        elif tag == 'combined':
            same(v[1:],[-lookup['world',v[0]],-lookup['both',v[0]]])
        elif tag == 'identity':
            same(v[2:],[-lookup[v[0],v[1]]])
        elif tag == 'balance':
            d = v[0]
            same(v[1:3],[next(z for k,f,x,y,z,w,q in bal if (k,f)==(d,field))
                         for field in ('E','Unemployed')])
            require(v[3:] == sorted(group[d].missing), 'review missing members')
        elif tag == 'capacities':
            row = group[v[0]]
            low, high = row.available(c.main)
            a,b = row.endpoints(c.main)
            same(v[1:],[row.E,row.I,low,high,sum(a),sum(b)])
        elif tag == 'policy':
            a,b = totals(rows,c.codes if v[0]=='all' else c.main)
            f,i = b if v[0]=='upper' else a
            same(v[1:], [f+i,f,*policy(f,i)])
        else:
            raise ValueError('unknown review row '+tag)
    require(count == Counter(gate=32,labels=1,chain=12,combined=3,identity=4,
                             balance=20,capacities=22,policy=3),'review scope')
    return dict(count)


if __name__ == '__main__':
    print(audit(Frame()))
