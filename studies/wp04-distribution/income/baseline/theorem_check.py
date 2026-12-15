"""Independent finite checks of the common portfolio order argument.

Run with Python 3.10+ from the study directory. All decisions are integer.
The 5x5 threshold cases impose monotonicity on both axes. A second loop allows
arbitrary row orders to check the more general prefix augmentation proof.
"""
from collections import Counter
from itertools import combinations_with_replacement, permutations, product
from split import support


def rotate(r):
    """Use 1-based cutoffs listed in order of the CURRENT assignment's columns."""
    n = len(r)
    old = tuple(range(1, n+1))
    v = next((j for j in old if r[j-1] < j), None)
    if v is None:
        return None
    # Shorten the starting column while preserving a chain to v.
    chain = [v]
    for h in range(v-1, 0, -1):
        if r[h-1] >= chain[0]:
            chain.insert(0, h)
    m = chain[0]
    k = next((j for j in old if m <= r[j-1] < j), None)
    if k is None:
        return None
    if k != v:
        chain.append(k)
    new = list(old)
    for j, h in zip(chain, chain[1:] + [m]):
        new[j-1] = h
    return tuple(new)


def test_rotation(n):
    base = tuple(range(1, n+1))
    orders = tuple(permutations(base))

    def score(cutoffs, order):
        return sum(j <= r for r, j in zip(cutoffs, order))

    # Maximum is unchanged by reordering rows.
    target = {r: max(score(r, order) for order in orders)
              for r in combinations_with_replacement(range(n+1), n)}
    paths = 0
    for r in product(range(n+1), repeat=n):
        new = rotate(r)
        old = score(r, base)
        if (new is None) != (old == target[tuple(sorted(r))]):
            raise ArithmeticError(("failure to find chain", r))
        if new is not None:
            paths += 1
            if sorted(new) != list(base) or score(r, new) != old + 1:
                raise ArithmeticError(("invalid improvement", r, new))
            if sum(j < h for j,h in zip(new, base)) != 1:
                raise ArithmeticError(("more than one column decreases", r, new))
    return (n+1)**n, paths


def staircases():
    """Check every two-axis monotone threshold pair by three independent criteria."""
    orders = tuple(permutations(range(1, 6)))
    counts = [tuple(sum(j <= r for j,r in zip(order, reversed(cuts))) for order in orders)
              for cuts in combinations_with_replacement(range(6), 5)]
    tally = Counter()
    for a, low in product(counts, repeat=2):
        b = tuple(5-z for z in low)
        pure = any(x >= 3 and y >= 3 for x,y in zip(a,b))
        integer = max(a) >= 3 and max(b) >= 3 and max(x+y for x,y in zip(a,b)) >= 6
        split = support(a,b) is not None
        if pure != integer or pure != split:
            raise ArithmeticError((a, b))
        tally[pure] += 1
    return tally[True], tally[False]


def reverse_example():
    """Counterexample with no common ordering across the two matrices."""
    a = ((0,0,1), (0,1,0), (1,0,0))
    b = ((0,0,0), (0,0,1), (1,0,0))
    counts = [tuple(sum(table[i][j] for i,j in enumerate(order)) for table in (a,b))
              for order in permutations(range(3))]
    if max((1 + int(y>=2))/(2 - int(x>=2)) for x,y in counts) != 1:
        raise ArithmeticError(counts)
    # Zero-index orders (1,2,0) and (2,1,0) have lexicographic indices 3 and 5.
    mixed = tuple(3*u+v for u,v in zip(counts[3], counts[5]))
    if mixed != (6, 7):
        raise ArithmeticError(mixed)
    return counts, mixed


def report():
    rows = ['n, row-prefix vectors, successful rotations']
    rows += [f"{n}, {total}, {good}" for n in range(1,7)
             for total,good in [test_rotation(n)]]
    rows.append('5 x 5 monotone threshold pairs, feasible and infeasible')
    rows.append(str(staircases()))
    rows.append('3 x 3 no common order, pure counts and mixed counts out of 12')
    rows.append(str(reverse_example()))
    return '\n'.join(rows) + '\n'


if __name__ == '__main__':
    print(report(),end='')
