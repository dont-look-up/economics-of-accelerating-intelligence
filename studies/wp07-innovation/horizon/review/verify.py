"""Run frozen profile review, compare with paper tables, optionally check local raw inputs."""
from argparse import ArgumentParser
from contextlib import redirect_stdout
from decimal import Decimal as D
from hashlib import sha256
from io import StringIO
from pathlib import Path

import blind
from raw import read, validate


HERE = Path(__file__).resolve().parent


def checksum(name):
    for row in (HERE/name).read_text(encoding='utf-8').splitlines():
        digest,path = row.split(maxsplit=1)
        assert sha256((HERE/path).read_bytes()).hexdigest()==digest,path


def verify(base):
    checksum('FIRST.sha256')
    checksum('SHA256SUMS')
    capture = StringIO()
    with redirect_stdout(capture):
        blind.run(base)
    text = capture.getvalue()
    assert text==(HERE/'blind.txt').read_text(encoding='utf-8')
    print('Frozen first pass reproduced exactly.')
    tables = {}
    diffs = []
    def lookup(name,**filters):
        if name not in tables:
            tables[name] = read(base/'tables',name+'.csv')
        hits = [r for r in tables[name] if all(r[k]==str(v) for k,v in filters.items())]
        assert len(hits)==1,(name,filters)
        return hits[0]
    def match(r,columns,numbers):
        for k,v in zip(columns.split(),numbers,strict=True):
            d = abs(D(r[k])-D(v))
            assert d<D('1e-6'),(k,r[k],v)
            diffs.append(d)
    frozen = [line.split(' | ') for line in text.splitlines()]
    for tag,*z in frozen:
        if tag in ('fit','since2023'):
            if tag=='since2023':
                v,s,p,days = 'M','archive',*z
            else:
                v,s,p,days = z[:4]
            period = 'all' if tag=='fit' else 'from_2023'
            r = lookup('trends',vintage=v,spec=s,p=p,period=period)
            match(r,'days',[days])
            if tag=='fit' and s=='archive':
                match(r,'delta',[z[4]])
        elif tag=='score':
            group,s,p,n,a,b,c,d,e,f,g = z
            extra = {} if s=='archive' else dict(spec=s)
            name = 'scores' if s=='archive' else 'common'
            r = lookup(name,group=group,p=p,method='ols',**extra)
            match(r,'n mae signed_mean signed_median flat_mae ratio gain',[n,a,b,c,d,f,g])
            match(lookup(name,group=group,p=p,method='published',**extra),'mae',[e])
        elif tag=='item':
            group,p,k,actual,*numbers = z
            for method,val in zip(('ols','flat','published'),numbers,strict=True):
                r = lookup('errors',group='broad',method=method,p=p,key=k)
                match(r,'actual error',[actual,val])
                assert group=='broad' or r['primary']=='1'
        elif tag.startswith('omit-'):
            group,p,k,*numbers = z
            omit = {'omit-training':'train','omit-test':'test','omit-test-provider':'provider'}[tag]
            # name is an output field as well as this helper's selector.
            r, = [r for r in read(base/'tables','omissions.csv')
                  if (r['group'],r['p'],r['method'],r['omit'],r['name'])==(group,p,'ols',omit,k)]
            match(r,'n mae flat_mae gain',numbers)
        elif tag=='anchors':
            v,scope,s,p,*numbers = z
            r = lookup('translation',vintage=v,scope=scope,spec=s,p=p)
            match(r,'doublings delta points',numbers)
        elif tag=='transfer' and z[2]=='full':
            group,v,scope,p,*numbers = z
            label = ('paired_primary_' if group=='primary' else 'paired_')+v
            r = lookup('scores',group=label,p=p,method='ols')
            match(r,'n mae signed_mean flat_mae',numbers)
        elif tag=='revision-horizon':
            p,old,new,change,pct = z
            r = lookup('crossing',p=p)
            match(r,'january march percent',[old,new,pct])
            for method in ('ols','flat','published'):
                r = lookup('vintage',p=p,method=method)
                match(r,'january march',[old,new])
        elif tag=='revision-crossing':
            _,minutes,probability = z
            r = lookup('crossing',pivot=1)
            match(r,'january march p',[minutes,minutes,100*D(probability)])
    # The 12-system and common-slope checks below follow access to the appendix.
    src = read(base/'data','profiles.csv')
    trainkeys = {r['key'] for r in src if r['vintage']=='M' and r['listed_exclusion']=='0'}
    for r in read(base/'tables','revision.csv'):
        cohort = {v['key']:v for v in src if v['vintage']=='L0' and v['scope']=='all'
                  and v['spec']==r['spec'] and v['key'] in trainkeys|{'o3'}}
        assert len(cohort)==12
        p = int(r['p'])
        days = 1/blind.fit(cohort,p)[0]
        match(r,'figure_days extra_minutes',[days,blind.minutes(blind.duration(cohort['o3'],p))])
    earlier, = read(base/'data','offset.csv')
    later, = [r for r in read(base/'data','shared.csv') if r['key']==earlier['key']]
    assert earlier['slope']==later['slope']
    rel = 100*(blind.minutes((D(earlier['intercept'])-D(later['intercept']))/D(later['slope']))-1)
    for row in read(base/'tables','crossing.csv'):
        match(row,'shared_percent',[rel])
    print(f'{len(diffs)} comparisons passed, largest discrepancy {max(diffs):.3E}.')
    # A second derivation using only projected levels at the mean date.
    gains = []
    for p in (50,80):
        a = {r['key']:r for r in src if r['vintage']=='M' and r['key'] in trainkeys
             and r['spec']=='archive'}
        b = {r['key']:r for r in src if r['vintage']=='L0' and r['scope']=='all'
             and r['spec']=='archive' and r['listed_exclusion']=='0' and r['released']>'2025-03-19'}
        err,base_err,_ = blind.score(a,b,p)
        assert min(err+base_err)>0
        slope,last,fit,level = blind.fit(a,p)
        days = blind.avg(blind.day(r['released'])-last for r in b.values())
        gains.append(fit+slope*days-level)
        assert abs(gains[-1]-blind.mae(base_err)+blind.mae(err))<D('1e-32')
    t = gains[0]/(gains[0]-gains[1])
    p = 1/(1+(-t*blind.LOG4).exp())
    crossing, = [row for row in frozen if row[:2]==['crossing','primary']]
    assert abs(p-D(crossing[-1]))<D('1e-9')
    print(f'Six systems. Mean lag {days:.3f} days from last release, crossover {100*p:.5f}%.')


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('directory',nargs='?',type=Path,default=HERE.parent)
    parser.add_argument('--inputs',type=Path)
    args = parser.parse_args()
    verify(args.directory)
    if args.inputs:
        validate(args.directory,args.inputs)
