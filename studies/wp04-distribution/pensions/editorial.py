"""Check transcribed paper tables against the reconstructed ledger."""
import csv
import re
from collections import Counter
from decimal import Decimal as D
from functools import lru_cache

from common import ROOT, require


@lru_cache(None)
def rows(relative):
    with (ROOT / relative).open(encoding='utf8', newline='') as handle:
        out = list(csv.DictReader(handle))
    require(out and all(None not in r and None not in r.values() for r in out), relative)
    return out


def results(key, **filters):
    return [r for r in rows('results/' + key + '.csv')
            if all(r[k] == str(v) for k, v in filters.items())]


def one(key, **filters):
    selected, = results(key, **filters)
    return selected


def tables(tex):
    source = tex.split(r'\begin{table}[h!]')[1:]
    require(len(source) == 10, 'Expected ten tables')
    printed = []
    for block in source:
        body = block.split(r'\midrule', 1)[1].split(r'\bottomrule', 1)[0]
        printed.append([[s.strip().replace('$','').replace(r'\%','').replace(',','')
                         for s in line.strip()[:-2].split('&')]
                        for line in body.splitlines() if '&' in line and line.rstrip().endswith('\\\\')])
    require(list(map(len, printed)) == [7,7,4,3,8,6,2,3,4,4], 'Table row count')
    count = 0

    def check(i, j, expected, start=1):
        nonlocal count
        values = [v for cell in printed[i-1][j][start:] for v in cell.split(' to ')]
        require(len(values) == len(expected), (i, j, values, expected))
        for actual, true in zip(values, expected):
            if isinstance(true, str) and ('(' in true or 'B' in true):
                require(actual == true, (i, j, actual, true))
            else:
                # Check actual rounding to the last decimal printed.
                digits = len(actual.partition('.')[2])
                require((digits > 0 or D(true) == D(actual)) and round(D(true), digits) == D(actual),
                        (i, j, actual, true))
            count += 1

    for j, row in enumerate(results('exposure')):
        check(1, j, [row[k] for k in ('total_mn','etf_mn','core_mn','direct_mn',
                                      'stock_mn','times_direct','gross_bp')])
    def debit_vector(group):
        return [D(one('accruals',manager='Combined',types=group,end=d)[k])/10**6
                for k in ('programmed','premiums') for d in ('2025-09-30','2026-09-30')]
    for j, group in enumerate((*'ABCDE','ABCDE')):
        check(2, j, debit_vector(group))
    check(2, 6, [a*100/b for a,b in zip(debit_vector('AB'), debit_vector('ABCDE'))])
    for j, (model, cap) in enumerate((('gross','0'),('gross','0.05'),('wide','0'),('pooled','0'))):
        check(3, j, [one('debit_overlap', model=model, cap=cap, measure=m)[k]
                     for m in ('programmed','net','contrast') for k in ('low_bp','high_bp')])
    for j, ticker in enumerate(('VOO','VUG','VTV')):
        p = one('etf_marks',ticker=ticker)
        check(4,j, [p['distribution'],p['unique_cents_rate'],p['count']] +
              [one('entitlement_amount',source=s,width=0,group='ABCDE',ticker=ticker)['sum_mn']
               for s in ('Habitat','AllFour')])
    for j, field in enumerate(('shares','marked_bn','listed_foreign_bn','portfolio_foreign_bn',
                               'trust_close_yen','pct_list','pct_trust','shock_bp_trust')):
        if field == 'marked_bn':
            expected = [f"{D(r[field]):.1f} ({r['rank']})" for r in results('securities')]
        elif field == 'trust_close_yen':
            expected = [D(r[field])/10**9 for r in results('trust')]
        else:
            expected = [r[field] for r in results('securities')]
        check(5,j,expected)
    for j, r in enumerate(results('pension_accounts')):
        check(6,j,[D(r[k])/10**9 for k in ('profit','treasury','principal_out','principal_in',
                                             'outward_gross','outward_net')],2)
    for j, record in enumerate(('2026-03-11','2026-06-04')):
        entries = [one('cash_rate',record=record,plan=p) for p in ('AFP','GPIF')]
        check(7,j, [entries[0]['usd_per_share']] + [D(r['gross_dollars'])/10**6 for r in entries],2)
    for j, lag in enumerate((0,6,12)):
        check(8,j,[D(one('annual',divisor=15,lag=lag,months=m,fee_pct=0)['payments'])*100
                   for m in (6,12,24,60)])
    branches = [('B',1,1),(35,0,0),('0.1B','0.1',1),(150,0,0)]
    for j, r in enumerate(rows('data/cl_requests.csv')[:4]):
        check(9,j,[r['n'],r['mean_clp'],*branches[j]])
    for j, shock in enumerate(('-0.01','-0.001','0.001','0.01')):
        check(10,j,[one('finite',change=shock,horizon=h)[k]
                    for h in ('first','both') for k in ('known_min_per_person','known_max_per_person')])
    print(f'Checked {count} printed cells or interval endpoints in 10 paper tables.')


def evidence(tex):
    ledger = rows('evidence/locators.csv')
    keys = {r['id'] for r in ledger}
    require(len(keys) == len(ledger) == 99 and all(r['url'].startswith('https://') and
            ' ' not in r['url'] for r in ledger), 'Source ledger')
    claims = rows('claims.csv')
    require(len({c['claim_id'] for c in claims}) == len(claims), 'Claim identifiers')
    require({k for r in claims for k in r['source_ids'].split()} == keys, 'Source coverage')
    files = {k for r in claims for f in ('inputs','outputs') for k in r[f].split()}
    require({f for f in files if f.startswith('results/')} ==
            {'results/'+p.name for p in (ROOT / 'results').glob('*.csv')}, 'Output coverage')
    files.update(re.findall(r'\\file\{([^}]+)\}', tex))
    files.update('results/'+f+'.csv' for f in re.findall(r'\\res\{([^}]+)\}', tex))
    missing = sorted(f for f in files if not (ROOT / f).is_file())
    require(not missing, ('Broken local references', missing))
    queries = rows('evidence/search.csv')
    ranked = rows('evidence/ranks.csv')
    ids = {r['address_id'] for r in ranked}
    distinct = set()
    for r in ranked:
        require(int(r['seen_earlier']) == int(r['address_id'] in distinct), 'Repeat flag')
        distinct.add(r['address_id'])
    seen = Counter(e['query'] for e in ranked)
    require((len(queries),len(ranked),len(ids)) == (347,2613,1621), 'Search sizes')
    require(all(seen[r['query']] == int(r['hits']) for r in queries), 'Query totals')
    access = rows('evidence/retrieval.csv')
    ids.update(r['address_id'] for r in access)
    require(ids == {str(i) for i in range(1,1762)}, 'Combined lookup identifiers')
    require(Counter(r['text_status'] for r in access) ==
            dict(lines=471,unavailable=92,no_match=14,other=2), 'Access metadata')
    print(f'Checked {len(claims)} claim entries, {len(keys)} source keys, '
          'search counts and output coverage.')


def run():
    tex = (ROOT / 'paper.tex').read_text(encoding='utf8')
    tables(tex)
    evidence(tex.split(r"\begin{document}", 1)[1])


if __name__ == '__main__':
    run()
