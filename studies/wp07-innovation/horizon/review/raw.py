"""Optional independent audit of four pinned raw files. Emits only aggregate counts."""
from collections import Counter, defaultdict
from decimal import Decimal as D, localcontext
from hashlib import sha1, sha256
import json
from pathlib import Path
import sys

from csv import DictReader


def read(folder,file):
    with (folder/file).open(encoding="utf-8",newline="") as f:
        return list(DictReader(f))


def validate_score(fit,group,penalty):
    # Read recorded decimal weights without rescaling. Recompute gradients
    # by human duration at the published pair of coefficients.
    a,b = D(fit['intercept']), D(fit['slope'])
    cells = defaultdict(lambda:[D(0),D(0)])
    for _,_,minutes,w,y,_,_ in group:
        cells[minutes][0] += w
        cells[minutes][1] += w*y
    g,h = D(0),penalty*b
    A,B,C = D(0),D(0),penalty
    width = D(1)
    for minutes,(mass,hits) in cells.items():
        x = minutes.ln()/D(2).ln()
        p = 1/(1+(-a-b*x).exp())
        e,f = mass*p-hits,mass*p*(1-p)
        g,h = g+e,h+e*x
        A,B,C = A+f,B+f*x,C+f*x*x
        width = max(width,1+abs(x))
    # The log of logistic curvature has derivative bounded in absolute
    # value by one. The Hessian inside this ball dominates the centre's
    # Hessian times exp(-radius*width). lambda_min >= det/trace.
    radius = D('1e-8')
    lower = (-radius*width).exp()*(A*C-B*B)/(A+C)
    grad = (g*g+h*h).sqrt()
    assert 0<lower and grad<lower*radius
    return grad/lower


def load_raw(directory,meta):
    data = (directory/meta['file']).read_bytes()
    assert len(data)==int(meta['bytes']) and sha256(data).hexdigest()==meta['sha256']
    header = b'blob '+str(len(data)).encode()+b'\0'
    assert sha1(header+data).hexdigest()==meta['git_blob']
    grouped = defaultdict(list)
    ids = set()
    for line in data.splitlines():
        row = json.loads(line,parse_float=D)
        if row['alias']=='human':
            continue
        name = row['alias'].removesuffix(' (Inspect)')
        ident = row['run_id']
        assert ident not in ids
        ids.add(ident)
        weight,minutes,y = D(row['invsqrt_task_weight']),D(row['human_minutes']),int(row['score_binarized'])
        assert weight>0 and minutes>0 and y in (0,1)
        grouped[name].append((row['task_id'],row['task_family'],minutes,weight,y,ident,bool(row.get('cloned'))))
    return grouped


def compare(january,march,archive):
    assert set(january)==set(march)==set(archive)
    changes = Counter()
    affected = set()
    for name,old in january.items():
        current = march[name]
        meta = archive[name]
        assert len(old)==len(current)==int(meta['runs'])
        before,after = Counter(),Counter()
        m0 = m1 = mass = D(0)
        n=0
        for a,b in zip(old,current):
            assert a[:4]==b[:4]
            before[a[0]] += a[4]
            after[b[0]] += b[4]
            mass += a[3]
            m0 += a[3]*a[4]
            m1 += b[3]*b[4]
            if a[5]==b[5]:
                assert not b[6] and a[4]==b[4]
                changes['same'] += 1
            else:
                n+=1
                assert b[6]
                changes['replaced'] += 1
                if a[4]!=b[4]:
                    changes['up'] += int(b[4]>a[4])
                    changes['down'] += int(b[4]<a[4])
                    affected.add((name,a[0]))
        assert int(meta['flagged'])==n
        assert len({t[5] for t in old}&{t[5] for t in current})==len(old)-n
        assert all(after[k]>=v for k,v in before.items())
        assert abs(m0/mass-D(meta['old_success']))<D('1e-11')
        assert abs(m1/mass-D(meta['new_success']))<D('1e-11')
    assert (changes['same'],changes['replaced'],changes['up'],changes['down'],len(affected))==(40440,396,5,0,2)
    print('Matched 33 weighted fractions per vintage. 40440 unchanged IDs, 396 replacements, five additional successes on two tasks.')


def validate(base,directory):
    inputs = {r['file']:r for r in read(base,'inputs.csv')}
    profiles = [r for r in read(base/'data','profiles.csv') if r['scope']=='all' and r['spec']=='archive']
    history = {r['key']:r for r in read(base/'data','january.csv')}
    with localcontext() as ctx:
        ctx.prec = 36
        peak = D(0)
        count = cases = 0
        for stage in ('M','L1','J','L0'):
            raw = load_raw(directory,inputs[stage+'.jsonl'])
            fits = history if stage=='J' else {r['key']:r for r in profiles if r['vintage']==stage}
            assert set(raw)==set(fits)
            if stage=='J':
                earlier = raw
            if stage=='L0':
                compare(earlier,raw,history)
            for name,group in raw.items():
                fit = fits[name]
                assert len(group)==int(fit['runs'])
                penalty = D(fit['compared_penalty' if stage=='J' else 'penalty'])
                assert penalty==(D('.1') if stage=='M' else D('.00001'))
                peak=max(peak,validate_score(fit,group,penalty))
                count += len(group)
                cases += 1
        assert cases==100 and count==123078
        print('Verified four blobs, 123078 machine rows and 100 score equations. Largest local distance bound %.3E.'%peak)


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    validate(Path(sys.argv[1]),Path(sys.argv[2]))
