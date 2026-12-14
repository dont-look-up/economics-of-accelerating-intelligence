"""Independent review replay. Run with Python 3.10+ and assertions enabled."""
from itertools import product
from pathlib import Path
import argparse
import csv
import primal
import referee as ref


def tiny():
    # First rule x1 + 2 x2 = 0, second rule y1+y2 = 0.
    # With e=0 or 1 the polygon vertices lie on this half-unit grid.
    a,b = (1,2),(1,1)
    r = ref.R
    grid = range(-r,r+1,ref.STEP//2)
    feasible = [((-2*t,t),(-v,v)) for t,v in product(grid,grid) if abs(t)*2<=r]
    tests = 0
    for q in [(1,0),(1,1),(2,-1)]:
        table = ref.pair_table(q,a,b)
        for mask,e in product(range(4),[0,ref.STEP]):
            obs = {j for j in range(2) if mask & (1<<j)}
            def objective(x,y):
                return sum(c*(s-t) for c,s,t in zip(q,x,y))
            brute = max(objective(x,y) for x,y in feasible if
                        all(abs(x[i]-y[i])<=2*e for i in obs))
            x,y = primal.cross(q,a,obs,e)
            assert brute == table[e][mask] == objective(x,y)
            tests += 1
    assert ref.pair_table((1,0),a,a)[0][2] == ref.pair_table((1,0),b,b)[0][2] == 0
    assert ref.pair_table((1,0),a,b)[0][2] == ref.STEP
    # Extra cases outside the empirical sign pattern test all four error levels.
    for q,a in [((0,0,0),(1,1,1)), ((1,3,-2),(5,7,2)), ((-7,0,8),(2,2,2))]:
        table = ref.pair_table(q,a,(1,)*len(q))
        for mask,e in product(range(1<<len(q)),ref.TOLS):
            obs = {i for i in range(len(q)) if mask & (1<<i)}
            x,y = primal.cross(q,a,obs,e)
            assert sum(c*(s-t) for c,s,t in zip(q,x,y)) == table[e][mask]
            tests += 1
    print(tests,'cross-rule checks, including 24 exact grid enumerations.')


def matches(file,rows):
    with (ref.HERE/file).open(encoding='utf-8',newline='') as f:
        src = csv.reader(f)
        header = next(src)
        stored = list(src)
    assert len(rows)==len(stored) and all(len(r)==len(header) for r in rows)
    assert stored==[list(map(str,row)) for row in rows]
    print(file, len(rows),'rows agree.')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    parser = argparse.ArgumentParser()
    parser.add_argument('--frame',type=Path)
    data = ref.panel(parser.parse_args().frame)
    tiny()
    age = ref.calculate('age',data)
    equal = ref.calculate('equal',data)
    matches('frontier.csv',age[3]+equal[3])
    primal.optimum_check(*age[:3])
    matches('attainment.csv',primal.witness(*age[:3]))
