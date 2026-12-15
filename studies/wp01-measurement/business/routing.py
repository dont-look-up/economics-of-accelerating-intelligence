"""India case counts only. Never substitute these unweighted cells for published weights."""
import csv
from common import ROOT


def records():
    with (ROOT/'india'/'counts.csv').open(newline='', encoding='utf8') as stream:
        return {int(r['variable']): {k: (v if k=='code' else int(v or 0))
                                     for k, v in r.items()} for r in csv.DictReader(stream)}


def possible_union(n, a, b):
    """All (union, overlap) under a common respondent base."""
    assert 0 <= a <= n and 0 <= b <= n
    return [(u, a+b-u) for u in range(max(a,b), min(n,a+b)+1)]


def threshold(large, small, overlap):
    # Common cases cancel. Unit weight on large-only, maximal weight on small-only.
    assert 0 <= overlap <= small < large
    return (large-overlap)/(small-overlap) if small > overlap else None


def reconstruct(out):
    rr = records()
    counts = out.sheet('in_cases', 'variable code file_n routed_n known_binary_n yes no dk na')
    unions = out.sheet('in_union', 'pair union_n common left_only right_only '
                       'outside conditional_route_gap missed_by_left_pct')
    stress = out.sheet('in_route', 'pair deviations min_union max_union min_overlap max_overlap '
                       'min_missed_pct max_missed_pct')
    weights = out.sheet('in_weights', 'contrast assumption weight_ratio lower_event upper_event '
                        'overlap')
    n = rr[17]['valid']
    for i, r in rr.items():
        assert r['valid']+r['invalid'] == n
        if i in [17,18]:
            continue  # Binary numeric variables without displayed category counts.
        a,b,c,d = [r['code'+str(j)] for j in range(1,5)]
        assert r['valid'] == a+b+c+d+r['dont_know']+r['not_applicable']
        assert r['invalid'] == r['system_missing']
        if i not in (79,80):
            counts(i,r['code'],n,r['valid'],a+b,a,b,r['dont_know'],r['not_applicable'])
    assert len({rr[i]['valid'] for i in (19,20,21)})==1
    assert len({rr[i]['valid'] for i in (75,76,77,78)})==1
    assert rr[80]['valid']==rr[75]['code1']
    for name, a, b, u in [('layoff_slow',76,77,79), ('chat_agent',12,13,19)]:
        first, second = rr[a]['code1'], rr[b]['code1']
        followup = rr[u]['valid']
        base = rr[a]['valid']
        assert base == rr[b]['valid']
        possible = possible_union(base, first, second)
        for union, common in possible:
            unions(name, union, common, first-common, second-common, base-union, union-followup,
                   100*(union-first)/union)
        for limit in (None,0,1,2):
            pairs = [(tot,k) for tot,k in possible if limit is None or abs(tot-followup)<=limit]
            if not pairs:
                raise ArithmeticError('follow-up outside compatibility range')
            low,high = pairs[0][0],pairs[-1][0]
            label = 'none' if limit is None else str(limit)
            stress(name,label,low,high,first+second-high,first+second-low,
                   100*(low-first)/low,100*(high-first)/high)
            if name == 'layoff_slow':
                # Minimize over all intersections compatible with the case counts.
                overlap = first+second-high
                weights('slow_over_layoff',label,threshold(second, first, overlap),
                        first,second,overlap)
                hired = rr[75]['code1']
                joint = max(0,hired+high-base)
                weights('hire_over_union',label,threshold(hired,high,joint),high,hired,joint)
