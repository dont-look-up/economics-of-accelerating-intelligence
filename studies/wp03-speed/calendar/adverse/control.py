"""C4f. Outward dated transition vertices and elementary stock envelopes.

Count one unscaled arrival each month for which a schedule is active.
Stored coordinates are U and N still waiting, *excluding* today's entrant.
First job absorbs. The stock cannot rise after the last arrival.
"""
import sys
from pathlib import Path
from functools import lru_cache

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'persistence'))
from peak import rates, Q, S
from history_chain import DATES

EXTREME = (-1, 0, 1)
ZERO = 0, 0
UNIT = 60*S


def choices(coupled):
    return tuple((u, u) for u in EXTREME) if coupled else tuple(
        (u, n) for u in EXTREME for n in (-1, 1))


@lru_cache(16)
def vertices(k, coupled, up):
    """Each tuple gives U or N output after a new U, old U or old N."""
    assert 0 <= k <= Q
    tab = {a: rates(k*a, up) for a in EXTREME}
    return [tuple(tab[u][i][:4]+tab[n][i][4:] for u, n in choices(coupled))
            for i in range(len(tab[0]))]


def apply(row, pt, up, new=True):
    a, b, c, d, e, f = row
    x, y = pt
    rnd = S-1 if up else 0
    return (c*x+e*y+rnd)//S+new*a, (d*x+f*y+rnd)//S+new*b


def step(rows, pt, up, new=True):
    pick = max if up else min
    return tuple(map(pick, zip(*(apply(row, pt, up, new) for row in rows))))


def envelope(k, coupled, up, n):
    """A lower or upper envelope across every possible start at that length."""
    table = vertices(k, coupled, up)
    shift = 24 if n == 12 else 0
    result = []
    for s in range(251):
        pt = ZERO
        path = [pt]
        for rows in table[s+shift:s+shift+n-1]:
            pt = step(rows, pt, up)
            path.append(pt)
        result.append(path)
    return result


def loose(k, coupled):
    f = envelope(k, coupled, False, 12)
    d = envelope(k, coupled, True, 60)
    return min((5*(S+max(map(sum, x)))-S-max(map(sum, y)), s,
                max((sum(t), i) for i,t in enumerate(x))[1]+24,
                max((sum(t), i) for i,t in enumerate(y))[1])
               for s, (x,y) in enumerate(zip(f,d)))


if __name__ == '__main__':
    for k in range(32, 53, 2):
        for flag in (False, True):
            g, s, f, d = loose(k*(Q//64), flag)
            print(k, int(flag), round(g/UNIT, 6), DATES[s], f, d)
