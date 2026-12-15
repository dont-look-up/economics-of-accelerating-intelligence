"""Check WP01-A tables against the sealed second implementation.

Usage from the chapter, without any raw data:
python3 -B review/verify.py
To recompute the second pass as well, add --raw with archives in build/.
"""
import argparse
import csv
import hashlib
import io
import math
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
FIRST = HERE/'first'
CLOCK = {'B':'B','D':'D','P':'appendix','T':'long','all':'all','cap':'capped','timer':'edited'}
LOSS = {'same':'exact'}
COUNTS = {}


def original(path):
    if path.is_file():
        return path.read_bytes()
    if path.name=='thresholds.csv':
        head=(path.parent/'thresholds_pe1.csv').read_bytes()
        tail=(path.parent/'thresholds_pe2.csv').read_bytes()
        assert head.split(b'\n',1)[0]==tail.split(b'\n',1)[0]
        return head + tail.split(b'\n',1)[1]
    raise FileNotFoundError(path)


def data(path):
    rows = list(csv.DictReader(io.StringIO(original(path).decode('utf-8'))))
    correction=HERE/'corrected'/path.name
    if path.parent==FIRST and correction.is_file():
        with correction.open(encoding='utf8', newline='') as h:
            for row in csv.DictReader(h):
                i=int(row.pop('index'))-1
                assert path.stem in ['references','quantities'] or row.get('loss') in [
                    'external','paired','dual']
                if path.stem=='references':
                    assert row['reference']=='ref'
                assert rows[i]!=row and rows[i].keys()==row.keys()
                rows[i]=row
    return rows


def sealed(rawdir=None):
    assert hashlib.sha256((HERE/'FIRST.sha256').read_bytes()).hexdigest() == (
        'b285043a84c700ba8f8deb65a1f22c6a204d57c35102183bc7a2300b7e3b5d98')
    n = 0
    for s in (HERE/'FIRST.sha256').read_text().splitlines():
        digest, path = s.split(None,1)
        local = HERE / path
        if rawdir and path.startswith('first/'):
            local = rawdir / local.name
        assert hashlib.sha256(original(local)).hexdigest()==digest, path
        if path.endswith('.csv'):
            n += len(data(local))
    assert n==6648


def aligned(rawdir=None):
    for line in (HERE/'ALIGNED.sha256').read_text().splitlines():
        s,p=line.split(None,1)
        if rawdir:
            blob=(rawdir/p).read_bytes()
        else:
            q=io.StringIO()
            rows=data(FIRST/p)
            w=csv.DictWriter(q,fieldnames=rows[0].keys(),lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
            blob=q.getvalue().encode()
        assert hashlib.sha256(blob).hexdigest()==s,p


def index(name, keys):
    keys=keys.split()
    rs = data(FIRST/(name+'.csv'))
    def key(row, k):
        if k=='key' and 'group' not in keys and row.get('group','').startswith('without_'):
            return row['group']+'_'+row[k]
        return row[k]
    ans={tuple(key(row,k) for k in keys):row for row in rs}
    assert len(ans)==len(rs),name
    return ans


def compare(table, observed, expected, scale=None):
    key=(table,)
    cnt, nums, maximum = COUNTS.get(key,(0,0,0))
    for field, ref in expected.items():
        actual=observed[field]
        if ref=='' or ref is None:
            assert actual=='',(table,field,actual,ref)
            err=0.
        else:
            num=float(ref)
            if scale and field in scale:
                num *= 100
            if field in INTEGER:
                assert int(actual)==num,(table,field,actual,ref)
            err=abs(float(actual)-num)
            assert err <= max(1e-8, abs(num)*1e-10),(table,field,actual,ref,observed)
        maximum=max(maximum,err)
        nums+=1
    COUNTS[key]=(cnt+1,nums,maximum)


INTEGER = set('n documents h e words chars reproduced large untouched raw no_edits any_keys revisits positive unchanged drafts n0 n1 n2 n3 all_pairs disagreement ht reference draft final both_inputs new_after_edit reviewed_correction guaranteed possible guaranteed_full possible_full fit force bypass_n bypass_h bad_h bad_e bypass_e passes'.split())


def run(folder):
    def load(table):
        return data(folder/(table+'.csv'))
    v=index('durations','clock key mode')
    for table in ['baskets','omit']:
        for r in load(table):
            tag=CLOCK[r['sample']] if table=='baskets' else 'B'
            label=r['group'] if table=='baskets' else 'without_'+r['omit']+'_'+r['name']
            k=(tag,label,r['engine'])
            if k not in v:
                assert k[1].startswith('wiki') and tag!='B'
                continue
            x=v[k]
            out=dict(h=x['ht_ms'],e=x['pe_ms'],release=x['saved'],productivity=x['growth'])
            if table=='baskets':
                out.update(n=x['count'],words=x['words'],chars=x['chars'])
            compare(table,r,out,{'release','productivity'})
    w=index('benchmark','clock language mode')
    s=index('worker_weights','language mode')
    for r in load('timing'):
        clock,m,lang=CLOCK[r['sample']],r['engine'],r['lang']
        z=w[clock,lang,m]
        h=w[clock,lang,'ht']
        x=v[clock,lang,m]
        expected=dict(med_h=h['wpm'],med_e=z['wpm'],median_growth=z['paired_pct'],
            reproduced=int(all(t=='1' for t in (h['wpm_match'],z['wpm_match'],z['gain_match']))),
            growth_ratio_medians=z['raw_pct'], printed_release=z['implied_save'],
            fixed_release=x['saved'], difference=z['order_gap'], large=z['material'])
        if clock=='B':
            k=s[lang,m]
            expected.update(equal_editors_B=k['equal_worker_saving'],
                            omit_editor_min_B=k['delete_low'], omit_editor_max_B=k['delete_high'])
        compare('timing',r,expected,{'printed_release','fixed_release','difference',
            'equal_editors_B','omit_editor_min_B','omit_editor_max_B'})
    y=index('wording','key mode')
    s=index('editor_weights','language mode')
    for r in load('acceptance'):
        k=r['group'],r['engine']
        x=y[k]
        pct=dict(raw_pct=float(x['literal'])/int(x['count']),token_pct=float(x['zero'])/int(x['count']),
            item_pct=x['share'],word_pct=x['words'],hour_pct=x['human'],editor_pct=x['edited'],
            review_pct=x['review_over_ht'],release_same=x['saved_ok'],release_changed=x['saved_changed'])
        if k in s:
            pct['token_equal_editor']=s[k]['equal_zero']
        ans=dict(n=x['count'], untouched=x['unchanged'],raw=x['literal'],no_edits=x['zero'],
            unchanged_ht_hours=x['unchanged_h'], unchanged_pe_hours=x['unchanged_e'],
            any_keys=x['recorded_keys'],revisits=x['revisit'],positive=x['positive'],**pct)
        compare('acceptance',r,ans,pct)
    d=index('articles','key mode')
    for r in load('documents'):
        k=r['group'],r['engine']
        if k not in d:
            continue
        x=d[k]
        compare('documents',r,dict(n=x['docs'],unchanged=x['unchanged'],hour_pct=x['mass_h']),{'hour_pct'})
    u=index('warmup','mode omit_ita')
    for r in load('reviewers'):
        if r['engine']=='pooled' or r['group'] not in {'all','without_ita'}:
            continue
        x=u[r['engine'],str(int(r['group']=='without_ita'))]
        compare('reviewers',r,dict(drafts=x['n'],n0=x['zero'],n1=x['one'],n2=x['two'],n3=x['three'],
            all_pairs=x['ordered_pairs'], disagreement=x['modified'],disagree_pct=x['rate']),{'disagree_pct'})
    y=index('quantities','key mode support')
    for r in load('years'):
        if r['fold']!='all':
            continue
        x=y[r['group'],r['engine'],'any' if r['support']=='src_year' else 'both']
        compare('years',r,dict(n=x['n'],ht=x['mismatched_ht'],reference=x['mismatched_ref'],
            draft=x['mismatched_raw'],final=x['mismatched_edited'],both_inputs=x['shared_mismatch'],
            new_after_edit=x['introduced'],reviewed_correction=x['corrected']))
    q=index('references','key rule reference text')
    for r in load('quality'):
        if r['state']!='all':
            continue
        expected={}
        for rule, suf in [('ordinary',''),('plain','_z')]:
            for version,state in [('ht','ht'),('mt',r['engine']),('pe',r['engine']+'final')]:
                for ref in ['ht','ref']:
                    if version!=ref:
                        expected[version+'_'+ref+suf]=q[r['group'],rule,ref,state]['dice_points']
        compare('quality',r,expected)
    cash=index('headroom','clock language mode wage tariff')
    for r in load('budget'):
        if r['group'].startswith('wiki'):
            continue
        m=r['engine']
        k=(CLOCK[r['sample']],r['group'],m,r['percentile'])
        x=cash[k+('meter' if m=='pe1' else 'unknown',)]
        expected=dict(per_thousand=x['per_kw'],max_word_discount=x['gross_pay_cut'])
        if m=='pe1':
            free=cash[k+('credit',)]['slack']
            expected.update(labour=free,with_credit=free,metered=x['fee'],budget=x['slack'])
        else:
            expected.update(labour=x['slack'])
        compare('budget',r,expected,{'max_word_discount'})
    p=index('pricing','clock language mode wage tariff service price')
    for r in load('tariff'):
        x=p[CLOCK[r['sample']],r['group'],'pe1',r['percentile'],'meter',r['service'],r['statistic']]
        compare('tariff',r,dict(sale=x['order'], maximum_pct=x['ceiling'],
            guaranteed=x['certain34'],possible=x['possible34'],guaranteed_full=x['certain44'],
            possible_full=x['possible44'],hourly_20=x['need20'],hourly_35=x['need35']),{'maximum_pct'})
    for r in load('mix'):
        a,=[x for x in data(FIRST/'mixtures.csv') if x['policy']=='meter'
            and abs(float(x['share_ara'])-float(r['witness_ara'])) < 1e-8]
        compare('mix',r,dict(maximum_pct=a['ceiling'],guaranteed=a['certain34'],
                             possible=a['possible34']),{'maximum_pct'})
    compare_policies(load)


def compare_policies(load):
    learned=index('actions','task part loss rule')
    scores=index('thresholds','task part loss k')
    opt=index('dual','task basket loss type')
    cuts=index('heldout','task basket group key')
    def report(name, r, w):
        h=int(w['H_ms'])
        e=int(w['e_ms'])
        restore=int(w['restore_ms'])
        pct=dict(coverage=w['coverage'],mismatch=w['discrepancy'],
                 nonconforming=int(w['failure_ms'])/h,conforms=w['verified_skip'],
                 review_removed=e/h,perfect_saving=(e-restore)/h)
        compare(name,r,dict(n=w['items'],h=h,e=w['E_ms'],bypass_n=w['skipped'],
            bypass_h=w['h_ms'],bad_h=w['failure_ms'],bad_e=restore,bypass_e=e,
            passes=w['passes'],review_hours=e/3600000,restore_hours=restore/3600000,**pct),pct)
    for m in ['pe1','pe2']:
        for r in load('fitted_'+m):
            loss=LOSS.get(r['loss'],r['loss'])
            compare('fitted',r,dict(fit=learned[m,'train',loss,'selected']['k'],
                                    force=learned[m,'train',loss,'forced']['k']))
        for r in load('curve_'+m):
            loss=LOSS.get(r['loss'],r['loss'])
            x=scores[m,r['fold'],loss,r['cutoff']]
            report('curve',r,x)
        for r in load('grid_'+m):
            loss=LOSS.get(r['loss'],r['loss'])
            valid=[k for k in range(101)
                   if (int(scores[m,r['fold'],loss,str(k)]['h_ms'])>0 and
                       int(scores[m,r['fold'],loss,str(k)]['failure_ms'])*100 <=
                       int(scores[m,r['fold'],loss,str(k)]['h_ms'])*int(r['limit']))]
            k=min(valid,default=101)
            assert int(r['cutoff'])==k
            report('grid',r,scores[m,r['fold'],loss,str(k)])
        for r in load('policies_'+m):
            name=LOSS.get(r['loss'],r['loss'])
            if r['group']=='all' and r['basket']=='B' and r['method'] in ('fit','force'):
                x=learned[m,r['fold'],name,{'fit':'selected','force':'forced'}[r['method']]]
                report('policies',r,x)
            elif name=='exact' and r['fold']=='test' and r['method']=='fit':
                g=r['group']
                group='all' if g=='all' else ('domain' if g.startswith('wiki') else 'language')
                report('policies',r,cuts[m,r['basket'],group,g])
        for r in load('deletions_'+m):
            if r['method']=='fit':
                report('deletions',r,cuts[m,'B','without_doc',r['omit_doc']])
        for r in load('oracle_'+m):
            loss=LOSS.get(r['loss'],r['loss'])
            kind='item' if r['oracle']=='perfect' else r['oracle']
            if r['tolerance']!='5' or r['group']!='all' or r['fold']!='test':
                continue
            x=opt[m,r['basket'],loss,kind]
            expected=dict(max_coverage=x['max_coverage'],min_loss_at_10=x['min_discrepancy'])
            compare('oracle',r,expected,expected)


def main():
    if not __debug__:
        raise SystemExit('ordinary Python required')
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=Path('.'))
    parser.add_argument('--raw',action='store_true')
    args=parser.parse_args()
    sealed()
    aligned()
    if args.raw:
        with tempfile.TemporaryDirectory() as d:
            subprocess.run([sys.executable,'-B',str(HERE/'blind.py'),'--root',str(args.root),
                            '--out',d],check=True)
            sealed(Path(d))
            subprocess.run([sys.executable,'-B',str(HERE/'aligned.py'),'--root',str(args.root),
                            '--out',d],check=True)
            aligned(Path(d))
    run(args.root/'tables')
    for key,(n,m,v) in sorted(COUNTS.items()):
        print('%s %d records %d numeric or missing fields, max difference %.5g'%(key[0],n,m,v))
    assert sum(r[0] for r in COUNTS.values())==4665
    assert sum(r[1] for r in COUNTS.values())==63222
    print('Verified 6648 sealed rows, %d comparisons over %d records.' % (
        sum(r[1] for r in COUNTS.values()),sum(r[0] for r in COUNTS.values())))


if __name__=='__main__':
    main()
