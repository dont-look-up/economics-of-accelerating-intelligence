"""Alternative T4 calculation. Rational transport primal and dual, no study imports."""
import argparse
import csv
from dataclasses import dataclass
from fractions import Fraction as Q
from pathlib import Path

HOME = Path(__file__).resolve().parent
ZERO = Q(0)
ONE = Q(1)


def rows(filename):
    with (HOME / filename).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def save(path, data):
    with path.open("w", encoding="utf-8", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator="\n")
        wr.writeheader()
        wr.writerows(data)


def dot(a, b):
    if len(a) != len(b):
        raise ValueError("different lengths")
    return sum((x*y for x, y in zip(a, b) if x and y), ZERO)


class Infeasible(ValueError):
    pass


def maximum(A, b, c):
    """Max c'x with Ax=b, x>=0. Exact two phase simplex with Bland pivots."""
    m = len(A)
    n = len(c)
    if len(b) != m or any(len(r) != n for r in A) or min(b) < 0:
        raise ValueError("this solver requires a conforming system with b >= 0")
    basis = list(range(n, n+m))
    table = [[Q(v) for v in r]+[Q(j == i) for j in range(m)]+[Q(b[i])]
             for i, r in enumerate(A)]

    def eliminate(row, pivot, factor):
        if not factor:
            return row
        return [a-factor*z if z else a for a, z in zip(row, pivot)]

    def update(i, j):
        leading = table[i][j]
        table[i] = [a/leading for a in table[i]]
        for h, row in enumerate(table):
            if h != i:
                table[h] = eliminate(row, table[i], row[j])
        basis[i] = j

    def step(cost):
        col = len(cost)
        reduced = [Q(v) for v in cost]
        for i, j in enumerate(basis):
            reduced = eliminate(reduced, table[i][:col], cost[j])
        for _ in range(2000):
            j = next((k for k, v in enumerate(reduced) if v > 0), None)
            if j is None:
                return sum(cost[k]*table[i][-1] for i, k in enumerate(basis))
            candidates = [(row[-1]/row[j], basis[i], i)
                          for i, row in enumerate(table) if row[j] > 0]
            if not candidates:
                raise ArithmeticError("unbounded")
            i = min(candidates)[2]
            update(i, j)
            reduced = eliminate(reduced, table[i][:col], reduced[j])
        raise ArithmeticError("iteration limit")

    phase1 = step([ZERO]*n+[-ONE]*m)
    if phase1:
        raise Infeasible("no distribution matches the constraints")
    for i in reversed(range(m)):
        if basis[i] >= n:
            k = next((j for j, v in enumerate(table[i][:n]) if v), None)
            if k is not None:
                update(i, k)
            else:  # linearly dependent equality
                del table[i], basis[i]
    v = step(c)
    x = [ZERO]*n
    for i, k in enumerate(basis):
        x[k] = table[i][-1]
    y = [sum(c[k]*table[i][n+j] for i, k in enumerate(basis)) for j in range(m)]
    certify(A, b, c, x, y, v)
    return v, x, y


def certify(A, b, c, x, y, v):
    if len(x) != len(c) or len(b) != len(y) or min(x) < 0:
        raise ValueError("incorrect certificate dimensions or sign")
    if [dot(row, x) for row in A] != b:
        raise ValueError("infeasible assignment")
    if any(dot(col, y) < value for col, value in zip(zip(*A), c)):
        raise ValueError("price violation")
    if not (dot(b, y) == v == dot(c, x)):
        raise ValueError("nonzero duality gap")


@dataclass(frozen=True)
class Report:
    year: int
    N: Q
    C: Q
    B: Q
    a: Q
    saudi: Q
    uae: Q
    z: Q
    m: Q
    t: Q

    @property
    def pair(self):
        return self.saudi+self.uae

    @property
    def l(self):
        return 1-self.z-self.m-self.t

    @property
    def o(self):
        return 1-self.a

    @property
    def d(self):
        return self.pair/10

    def share(self, group):
        return {"Saudi": self.saudi, "UAE": self.uae,
                "pair": self.pair, "all": ONE}[group]


def inputs():
    return [Report(int(r["year"]), Q(r["workers_m"]), Q(r["cash_bn"]),
                   Q(r["asia_cash_bn"]), *(Q(r[key+"_pct"])/100
                                            for key in ("asia", "saudi", "uae",
                                                        "no_cash", "mid", "top")))
            for r in rows("survey.csv")]


def program(r, group, fraction, cap):
    """The same masses enter geography and cash brackets.

    Each cell decomposes into endpoint weights. With no ceiling the top
    interval uses a mass at 100 plus a pure excess cash column. This is
    the closed cone. Positive feasible solutions recover strict intervals.
    """
    if cap is not None and cap < 100:
        raise ValueError("ceiling below high bracket")
    selected = fraction*r.share(group)
    # Moment order: national mass, Asia, affected, zero, below 40, 40–100,
    # Asia PHP billion and non-Asia PHP billion. Highest share is residual.
    b = [ONE, r.a, selected, r.z, r.l, r.m, r.B, r.C-r.B]
    columns, names, loss = [], [], []
    for name, asia, hit in (("A", 1, 1), ("B", 1, 0), ("O", 0, 0), ("D", 0, 1)):
        if hit and not asia and group != "all":
            continue
        # A row with structurally zero mass cannot absorb an excess.
        # The closed cone argument needs a positive feasible row.
        if group == "all" and fraction == 1 and not hit:
            continue
        if fraction == 0 and hit:
            continue
        types = [("zero", 0, 0), ("low0", 1, 0), ("low40", 1, 40),
                 ("mid40", 2, 40), ("mid100", 2, 100), ("top100", 3, 100),
                 ("extra", -1, 1) if cap is None else ("topK", 3, cap)]
        for label, bracket, val in types:
            p = Q(bracket != -1)
            money = r.N*val
            columns.append([p, p*asia, p*hit, Q(bracket == 0),
                            Q(bracket == 1), Q(bracket == 2),
                            money*asia, money*(1-asia)])
            names.append(name+"_"+label)
            loss.append(money*hit)
    return [list(row) for row in zip(*columns)], b, loss, names


def strict(A, b):
    # An interior witness means each nonzero-width bin can be placed
    # strictly inside the interval and every excess has positive mass.
    tiny = Q(1, 1_000_000)
    shifted = [val-tiny*sum(row) for row, val in zip(A, b)]
    _, x, _ = maximum(A, shifted, [ZERO]*len(A[0]))
    if [dot(row, [v+tiny for v in x]) for row in A] != b:
        raise ArithmeticError("bad strictly feasible witness")


def solve(r, group, fraction, cap, tag, interior=True):
    A, b, objective, names = program(r, group, fraction, cap)
    if interior:
        strict(A, b)
    out = []
    for direction in (-1, 1):
        c = [direction*v for v in objective]
        v, x, y = maximum(A, b, c)
        out.append(dict(year=r.year, group=group, test=tag, fraction=fraction,
                        cap_k=cap if cap is not None else "open",
                        end="min" if direction == -1 else "max", exact_bn=direction*v,
                        positive=" ".join(f"{key}={z}" for key, z in zip(names, x) if z),
                        prices=" ".join(map(str, y))))
    return out


def knots(r):
    K0 = (r.C/r.N-40*r.l-100*r.m)/r.t
    K1 = (r.B/r.N-40*r.l-100*r.m)/(r.t-r.o)
    ceiling = r.B-r.N*(40*r.m+100*(r.t-r.o-r.d))
    K2 = ceiling/(r.N*r.d)
    # Sufficient inequalities for the analytic interpolation in review.md.
    outside = (r.C-r.B)/r.N
    if not (r.z > r.d > 0 and r.o < min(r.m, r.t-r.d) and
            100 < outside/r.o < K0 < K1 < K2 and
            40*(r.m-r.o)+100*(r.t-r.d) < r.B/r.N-K1*r.d):
        raise ValueError("interpolation proof requires new data checks")
    for k in (K0, K1):
        u = (outside-100*r.o)/(k-100)
        if not 0 < u < r.o:
            raise ArithmeticError("non-Asian assignment failed")
    return K0, K1, K2, ceiling


def calculate():
    book = {(int(t["year"]), t["host"]): t for t in rows("results/exposure.csv")
            if not Q(t["recovery"])}
    checks, frontier, knots_rows = [], [], []
    for r in inputs():
        for host in ("Saudi", "UAE", "pair", "all"):
            for label, f, cap, lo, hi in [
                ("baseline", ONE, None, "base_lo_bn", "base_hi_bn"),
                ("shock", Q(1, 10), None, "sorted_lo_bn", "sorted_hi_bn"),
                ("capped", Q(1, 10), Q(250), "sorted_lo_bn", "capped_hi_bn")]:
                # The national baseline is an identity and has structural zeros.
                records = solve(r, host, f, cap, label, not (host == "all" and f == 1))
                for row, key in zip(records, (lo, hi)):
                    if row["exact_bn"] != Q(book[r.year, host][key]):
                        raise ArithmeticError((r.year, host, label, key))
                checks.extend(records)

        k0, k1, k2, upper = knots(r)
        try:
            solve(r, "pair", Q(1, 10), k0-Q(1, 1000000), "below floor", False)
        except Infeasible:
            pass
        else:
            raise ArithmeticError("incompatible ceiling accepted")
        p5, p10 = (r.C*s/(100*r.N*r.d) for s in (5, 10))
        knots_rows.append(dict(year=r.year, minimum_limit_k=k0,
                                full_top_outside_k=k1, saturation_k=k2, upper_bn=upper,
                                minimum_worst_pct=100*k0*r.N*r.d/r.C, five_pct_k=p5, ten_pct_k=p10))
        probes = sorted({k0, (k0+k1)/2, k1, p10, Q(250), (k1+k2)/2, k2, 2*k2})
        for cap in probes:
            pair = solve(r, "pair", Q(1, 10), cap, "frontier", cap > k0)
            expected = min(upper, cap*r.N*r.d)
            if not (pair[0]["exact_bn"] == 0 and pair[1]["exact_bn"] == expected):
                raise ArithmeticError("frontier mismatch")
            checks.extend(pair)
            frontier.append(dict(year=r.year, cap_k=f"{float(cap):.9f}",
                                 worst_bn=f"{float(expected):.9f}",
                                 worst_pct=f"{float(expected*100/r.C):.9f}",
                                 half_pct=f"{float(expected*50/r.C):.9f}"))
    return {"lp.csv": checks, "cap_knots.csv": knots_rows, "cap_curve.csv": frontier,
            "cap_2025.csv": [p for p in frontier if p["year"] == 2025]}


def verify(filename):
    # Read only the input files and certificates here. No optimization.
    source = {r.year: r for r in inputs()}
    with filename.open(encoding="utf-8", newline="") as f:
        certificates = list(csv.DictReader(f))
    seen = set()
    for cert in certificates:
        r = source[int(cert["year"])]
        group = cert["group"]
        f = Q(cert["fraction"])
        raw = cert["cap_k"]
        cap = None if raw == "open" else Q(raw)
        A, b, c, names = program(r, group, f, cap)
        assignments = {k: Q(v) for k, v in
                       (s.split("=") for s in cert["positive"].split())}
        if set(assignments)-set(names):
            raise ValueError("unknown column")
        x = [assignments.get(k, ZERO) for k in names]
        y = [Q(z) for z in cert["prices"].split()]
        sign = {"min": -1, "max": 1}[cert["end"]]
        certify(A, b, [sign*z for z in c], x, y, sign*Q(cert["exact_bn"]))
        seen.add((r.year, group, cert["test"], f, cap, sign))
    if len(seen) != 80 or len(certificates) != 80:
        raise ValueError("incomplete or duplicated certificates")
    print("80 exact primal and dual certificates verified.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=HOME / "audit")
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    if not args.verify_only:
        args.out.mkdir(exist_ok=True, parents=True)
        for filename, records in calculate().items():
            save(args.out / filename, records)
    verify(args.out / "lp.csv")
