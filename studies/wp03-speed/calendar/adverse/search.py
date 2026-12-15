"""Pilot dyadic search. Results independently checked over a full cover.

Uses initial witnesses inferred from the first trial runs. No assumption
of a monotone effect along any one witness is used in the certificate.
"""
from control import DATES, Q, S, UNIT, vertices, choices
from separate import bound, simulate
from hull import partial


def check(k,s,coupled,seq):
    tables = [vertices(k,coupled,up)[s:s+59] for up in (False, True)]
    return simulate(*tables,seq)


def bracket(s,coupled,seq,amt,hi):
    l, r = 0, hi
    assert check(r,s,coupled,seq) < -amt
    while r-l>1:
        m=(l+r)//2
        if check(m,s,coupled,seq) < -amt:
            r=m
        else:
            l=m
    return l,r


def search(coupled,amt):
    if coupled:
        s=120
        seq=partial(13139604,True,s)[-1]
    else:
        s=244
        seq=tuple([1]*24+[5]*6+[4]*5+[1]*24)
    hi=Q
    for attempt in range(12):
        k,hi=bracket(s,coupled,seq,amt,hi)
        print('search',coupled,amt/UNIT,attempt,k,hi,DATES[s],''.join(map(str,seq)),flush=True)
        failed=[]
        total=0
        for j in (s,)+tuple(i for i in range(251) if i!=s):
            z=partial(k,True,j) if coupled else bound(k,j,amt)
            if not coupled:
                total+=z[4]['nodes']
            if z[0] <= -amt:
                failed.append((z[1],j,z[-1]))
                print('  looseness',DATES[j],z[0]/UNIT,z[1]/UNIT,flush=True)
        print('evaluated',total,'failed',len(failed),flush=True)
        if not failed:
            return k,hi,s,seq
        val,s,seq=min(failed)
        if val >= -amt:
            raise ArithmeticError('tighten relaxation')
        hi=k
    raise ArithmeticError('attempt limit')


if __name__=='__main__':
    for flag in (False,True):
        for margin in [0,UNIT//100]:
            a,b,c,d=search(flag,margin)
            print('result',flag,margin/UNIT,a,b,a/Q,b/Q,DATES[c],''.join(map(str,d)),flush=True)
