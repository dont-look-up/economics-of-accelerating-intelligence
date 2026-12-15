"""Signed origin accounts for an otherwise unchanged international experiment."""
from common import make, dec, F, require, SIGMAS
from cohorts import PRIMARY
from primary import payroll_sample, effect

EPS = F(1, 10**8)


def sign(x):
    return 1 if x > EPS else -1 if x < -EPS else 0


def minimum(start, by, wanted, available, remove):
    """Sort signed improvements. An earlier prefix maximizes the change at its size."""
    if not wanted:
        return None
    change = -1 if remove else 1
    candidates = sorted(available, key=lambda k: (-wanted*change*by[k], k))
    total = start
    choices = []
    for key in candidates:
        if sign(total) == wanted:
            break
        if wanted*change*by[key] <= 0:
            return None
        choices.append(key)
        total += change * by[key]
    return choices if sign(total) == wanted else None


def restoration(selected, by, full):
    a = effect(by, selected)
    missing = set(by)-selected
    t = sign(full)
    require(a + effect(by, missing) == full, 'chain does not sum')
    needed, sufficient, robust = [], [], []
    for k in sorted(missing):
        other = [t*by[j] for j in missing if j != k]
        best = t*a + sum(v for v in other if v > 0)
        worst_with = t*(a+by[k]) + sum(v for v in other if v < 0)
        if best <= EPS:
            needed.append(k)
        if t*(a+by[k]) > EPS:
            sufficient.append(k)
        if worst_with > EPS:
            robust.append(k)
    return needed,sufficient,robust


def code_list(xs):
    return ' '.join(xs) if xs is not None else 'impossible'


def analyze(c):
    focus, changes, counterfactuals, omitted = [], [], [], []
    samples = c.masks()
    for yr in (2019, 2022):
        for field in ('emp','pay'):
            for sigma in SIGMAS:
                by = payroll_sample(c, yr, sigma, field)
                start = effect(by,c.codes)
                require(start == sum(by.values()) and sign(start), 'missing origin or ambiguous sign')
                d = dict(year=yr, sigma=sigma, outcome=field)
                selected = c.main & set(by)
                missing = set(by) - selected
                vals = [by[k] for k in missing]
                a = effect(by,selected)
                signflip = sign(a)*sign(start) < 0
                m = minimum(start, by, -sign(start), set(by), True)
                lost = minimum(start, by, -sign(start), missing, True)
                add = minimum(a, by, sign(start), missing, False)
                needed, sufficient, robust = restoration(selected, by, start) if signflip else ([],[],[])
                focus.append(dict(**d, n_all=len(by), all_change=dec(start,12), US=dec(by['USA'],12),
                                  n_main=len(selected), selected_change=dec(a,12), flip=int(signflip),
                                  excluded_sum=dec(start-a,12), add_CHN=dec(a+by['CHN'],12),
                                  least_with_CHN=dec(a+by['CHN']+sum(by[k] for k in missing-{'CHN'}
                                                                        if by[k]<0),12),
                                  most_with_CHN=dec(a+by['CHN']+sum(by[k] for k in missing-{'CHN'}
                                                                       if by[k]>0),12),
                                  no_CHN=dec(start-by['CHN'],12), no_MAR=dec(start-by['MAR'],12),
                                  remove_any=code_list(m), remove_outside=code_list(lost),
                                  restore=code_list(add), required=code_list(needed),
                                  sufficient=code_list(sufficient), robust=code_list(robust)))
                for k in sorted(missing):
                    omitted.append(dict(**d, code=k, change=dec(by[k],12),
                                       failing=''.join(g for g in PRIMARY if k not in c.gate[g])))
                for name, ids in c.drops.items():
                    b = effect(by, set(by)-ids)
                    z = effect(by, selected-ids)
                    counterfactuals.append(dict(**d, omit=name, broader=dec(b,12), main=dec(z,12),
                                                flip=int(sign(b)*sign(z)<0)))
                for key, group in samples.items():
                    subtotal = effect(by,group)
                    changes.append(dict(**d, mask=key, US_in=int('USA' in group),
                                        n=len(group&set(by)), sign=sign(subtotal),
                                        opposite=int(sign(subtotal)*sign(start)<0)))
    return dict(network=make(focus), network_omissions=make(omitted),
                network_drops=make(counterfactuals), network_signs=make(changes))
