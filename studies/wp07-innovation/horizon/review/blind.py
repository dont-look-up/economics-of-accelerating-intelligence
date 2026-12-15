"""Independent re-derivation from the supplied fitted profiles only."""
import csv
from decimal import Decimal as D, getcontext
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import median
import sys

getcontext().prec = 42
HERE = Path(__file__).resolve().parent
LOG2 = D(2).ln()
LOG4 = 2*LOG2
TARGET = {50: 212, 80: 213}
THRESHOLD = D('0.5')


def directory():
    if len(sys.argv) == 2:
        return Path(sys.argv[1]).resolve()
    return next(p for p in HERE.parents if (p/'data/profiles.csv').exists())


def read(folder, name):
    with (folder/'data'/name).open(encoding='utf-8',newline='') as stream:
        return list(csv.DictReader(stream))


def out(*items):
    print(' | '.join(f'{x:.9f}' if isinstance(x,D) else str(x) for x in items))


def day(date):
    y,m,d = (int(x) for x in date.split('-'))
    leap = int(y%4==0 and (y%100!=0 or y%400==0))
    months = [31,28+leap,31,30,31,30,31,31,30,31,30,31]
    assert y>0 and 1<=m<=12 and 1<=d<=months[m-1]
    t = y-1
    return 365*t+t//4-t//100+t//400+sum(months[:m-1])+d


def duration(row,p):
    a,b = D(row['intercept']), D(row['slope'])
    assert b<0 and a.is_finite() and b.is_finite()
    return ((LOG4 if p==80 else D(0))-a)/b


def minutes(h):
    return (h*LOG2).exp()


def avg(xs):
    xs=list(xs)
    return sum(xs,D(0))/len(xs)


def mae(errors):
    return avg(map(abs,errors))


def fit(training,p):
    # OLS with a free intercept via the covariance identity on all unordered pairs.
    data = [(day(r['released']),duration(r,p)) for r in training.values()]
    pairs = [(d-e,h-k) for (d,h),(e,k) in combinations(data,2)]
    slope = sum(delta*diff for delta,diff in pairs)/sum(delta**2 for delta,diff in pairs)
    last,Y = max(data)
    assert sum(d==last for d,_ in data)==1
    at_last = avg(y+(last-d)*slope for d,y in data)
    return slope,last,at_last,Y


def score(training,test,p):
    slope,l,t,Y = fit(training,p)
    errors,flat,published = [],[],[]
    for r in test.values():
        gap = day(r['released'])-l
        h = duration(r,p)
        errors.append(h-t-slope*gap)
        flat.append(h-Y)
        published.append(h-Y-D(gap)/TARGET[p])
    return errors,flat,published


def provider(name):
    if name.startswith('Claude'): return 'Anthropic'
    for prefix,owner in [('DeepSeek','DeepSeek'),('Gemini','Google'),('Grok','xAI'),('Kimi','Moonshot')]:
        if name.startswith(prefix): return owner
    assert name.startswith(('GPT','gpt','davinci','o1','o3','o4'))
    return 'OpenAI'


def omit(data,key):
    return {n:r for n,r in data.items() if n!=key}


def deletion_cases(train,test):
    for k in train:
        yield 'omit-training',k,omit(train,k),test
    for k in test:
        yield 'omit-test',k,train,omit(test,k)
    for vendor in sorted(set(map(provider,test))):
        kept = {n:r for n,r in test.items() if provider(n)!=vendor}
        if kept:
            yield 'omit-test-provider',vendor,train,kept


def frontier(train,test,tag):
    # Interpolate signed errors by normalized log-odds t = logit(p)/log(4).
    # Forecast advantage is piecewise affine with kinks only at residual zeros.
    r50,r80 = score(train,test,50), score(train,test,80)
    knots = {D(0),D(1)}
    lines = [list(zip(r50[i],r80[i])) for i in range(2)]
    for sample in lines:
        for a,b in sample:
            if a*b<0:
                knots.add(a/(a-b))
    def reliability(t):
        return 1/(1+(-t*LOG4).exp())
    curve = []
    for t in sorted(knots):
        predicted,flat = (mae(a+(b-a)*t for a,b in sample) for sample in lines)
        curve.append((t,flat-predicted))
    out('range-pass',tag,len(test),len(knots),min(v for _,v in curve),max(v for _,v in curve))
    for z in [D(0),THRESHOLD]:
        for (x0,y0),(x1,y1) in zip(curve,curve[1:]):
            if (y0-z)*(y1-z)<0:
                t = x0+(x1-x0)*(z-y0)/(y1-y0)
                out('crossing',tag,z,reliability(t))


def january(progress,history):
    assert len(progress)==len(history)==33 and {r['key'] for r in history}==set(progress)
    unchanged,changed = 0,0
    for r in history:
        n = progress[r['key']]
        assert r['runs']==n['runs'] and D(r['compared_penalty'])==D(n['penalty'])
        dh = [duration(n,p)-duration(r,p) for p in TARGET]
        ds = D(r['new_success'])-D(r['old_success'])
        if not ds and all(not value for value in dh):
            assert not int(r['changed_scores'])
            unchanged += 1
            continue
        changed += 1
        out('revision',r['key'],r['runs'],r['same_id'],r['flagged'],r['changed_scores'],
            r['from_zero'],r['changed_tasks'],r['max_minutes'],ds)
        for p,h in zip(TARGET,dh):
            old = duration(r,p)
            out('revision-horizon',p,minutes(old),minutes(old+h),h,100*(minutes(h)-1))
        old_a, new_a = map(D,(r['intercept'],n['intercept']))
        old_b, new_b = map(D,(r['slope'],n['slope']))
        if old_b!=new_b:
            x = (old_a-new_a)/(new_b-old_b)
            odds = (old_a+x*old_b).exp()
            out('revision-crossing',x,minutes(x),odds/(1+odds))
    out('revision-counts',unchanged,changed)


def run(folder):
    for row in (HERE/'inputs.sha256').read_text(encoding='utf-8').splitlines():
        expected, name = row.split(maxsplit=1)
        assert sha256((folder/name).read_bytes()).hexdigest()==expected,name
    records = read(folder,'profiles.csv')
    def subset(v,kind='archive',scope='all'):
        group = [r for r in records if (r['vintage'],r['spec'],r['scope'])==(v,kind,scope)]
        result = {r['key']:r for r in group}
        assert len(group)==len(result)>0
        for k,r in result.items():
            assert r['alias'].removesuffix(' (Inspect)')==k
            assert 0<D(r['minimum'])<=D(r['maximum'])
        return result
    train = {k:r for k,r in subset('M').items() if not int(r['listed_exclusion'])}
    end = day('2025-03-19')
    later,transfer = subset('L0'),subset('L1')
    assert len(train)==11 and max(day(r['released']) for r in train.values())<=end
    assert all(r['released']==later[k]['released'] for k,r in train.items())
    assert all(r['released']==later[k]['released'] for k,r in transfer.items() if k in later)
    broad = {k:r for k,r in later.items() if day(r['released'])>end}
    core = {k:r for k,r in broad.items() if not int(r['listed_exclusion'])}
    recent = {k:r for k,r in train.items() if r['released']>='2023-01-01'}
    out('counts',len(train),len(recent),len(broad),len(core))
    def select(data,roster): return {k:data[k] for k in roster}
    for p in TARGET:
        for v,expected in [('M',TARGET[p]),('L0',207 if p==50 else 204)]:
            for kind in ('archive','late','equal','early'):
                rows = select(subset(v,kind),train)
                s,l,at,Y = fit(rows,p)
                unsupported = [k for k,r in rows.items()
                               if not D(r['minimum'])<=minutes(duration(r,p))<=D(r['maximum'])]
                out('fit',v,kind,p,1/s,1/s-expected,minutes(at),minutes(Y),len(unsupported))
        out('since2023',p,1/fit(recent,p)[0])
        for title, cohort in [('primary',core),('broad',broad)]:
            for kind in ('archive','early','late','equal'):
                fitset = select(subset('M',kind),train)
                exam = select(subset('L0',kind),cohort)
                err,flat,pub = score(fitset,exam,p)
                out('score',title,kind,p,len(cohort),mae(err),avg(err),median(err),mae(flat),
                    mae(pub),mae(err)/mae(flat),mae(flat)-mae(err))
            e,b,a = score(train,cohort,p)
            for k,u,v,w in zip(cohort,e,b,a):
                out('item',title,p,k,minutes(duration(cohort[k],p)),u,v,w)
            for cat,key,t,g in deletion_cases(train,cohort):
                e,b,_ = score(t,g,p)
                out(cat,title,p,key,len(g),mae(e),mae(b),mae(b)-mae(e))
            for v in ('L0','L1'):
                for selection in ('full','pair'):
                    eligible = [k for k in cohort if k in transfer]
                    g = select(subset(v) if selection=='full' else subset(v,'late','pair'),eligible)
                    e,b,_ = score(train,g,p)
                    out('transfer',title,v,selection,p,len(g),mae(e),avg(e),mae(b))
        for v in ('L0','L1'):
            for scope,kind in [('all','archive'),('anchors','late'),('anchors','equal')]:
                pair = subset(v,kind,scope)
                gap = duration(pair['GPT-5'],p)-duration(pair['Claude 3.5 Sonnet (Old)'],p)
                out('anchors',v,scope,kind,p,gap,gap-4,20/gap)
    for name,test in [('primary',core),('broad',broad)]:
        frontier(train,test,name)
    january(later, read(folder,'january.csv'))


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Run without optimization')
    run(directory())
