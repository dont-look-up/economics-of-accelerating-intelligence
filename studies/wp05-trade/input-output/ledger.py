"""Open input-output accounts and importing-user demand. No external packages."""
import csv
from dataclasses import dataclass
from itertools import chain
from math import exp, fsum, log
from extract import ROOT, GROUPS

TOL = 1e-10


def check(value, msg):
    if not value:
        raise ValueError(msg)


def dot(x, y):
    if hasattr(x,"__len__") and hasattr(y,"__len__") and len(x)!=len(y):
        raise ValueError("vector dimension")
    return fsum(a * b for a, b in zip(x, y))


def multiply(matrix, x):
    return [dot(row, x) for row in matrix]


def inverse(matrix):
    # Gauss-Jordan with pivoting. Check both dual identities downstream.
    n = len(matrix)
    augmented = [row[:] + [float(i == j) for j in range(n)] for i, row in enumerate(matrix)]
    for j in range(n):
        k = max(range(j, n), key=lambda i: abs(augmented[i][j]))
        augmented[j], augmented[k] = augmented[k], augmented[j]
        pivot = augmented[j][j]
        check(abs(pivot) > 1e-12, "ill conditioned pivot")
        reduced = [v / pivot for v in augmented[j][j+1:]]
        augmented[j][j:] = [1.] + reduced
        for i, row in enumerate(augmented):
            if i == j or not row[j]:
                continue
            a = row[j]
            row[j+1:] = [v - a * k for v, k in zip(row[j+1:], reduced)]
            row[j] = 0.
    return [row[n:] for row in augmented]


def read_csv(folder, name):
    with (folder/name).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


@dataclass
class Accounts:
    year: int
    node: list
    X: list
    Z: list
    va: list
    tax: list
    pay: list
    emp: list
    gfcf: list

    @classmethod
    def load(cls, year):
        d = ROOT / "data" / str(year)
        book = read_csv(d, "accounts.csv")
        node = [r["node"] for r in book]
        groups = [a[:3] + "_" + g for a in node[::3] for g in GROUPS]
        check(groups == node and len(set(node)) == len(node) == 243, "node order")
        z = {r["supplier"]: [int(r[n]) for n in node] for g in GROUPS
             for r in read_csv(d, "z_" + g + ".csv")}
        matrix = [z[n] for n in node]
        inv = {r["supplier"]: int(r["USA"]) for r in read_csv(d, "investment.csv")}
        check(len(inv) == 81 and min(inv.values()) >= 0, "GFCF")
        def ints(name):
            return [int(r[name]) if r[name] else None for r in book]
        for j, row in enumerate(book):
            uses = sum(int(row[k]) for k in ("HFCE","NPISH","GGFC","GFCF","INVNT","DPABR"))
            check(int(row["out"]) == sum(matrix[j]) + uses + int(row["sales_gap"]), "sales")
            check(int(row["out"]) == sum(z[j] for z in matrix)
                  + sum(int(row[k]) for k in ("va","tls","cost_gap")), "cost")
        return cls(year, node, ints("out"), matrix, ints("va"), ints("tls"),
                   ints("pay_usd100k"), ints("emp_100"),
                   [inv[n[:3]] if n.endswith("_E") else 0 for n in node])

    def merged(self):
        """Aggregate before dividing, preserving US and foreign initial weights.

        Missing satellite entries contribute nothing to the *observed subtotal*.
        All foreign production remains in the denominator, so this is a
        three-industry technology for a pooled foreign supplier.
        """
        nodes = [c + "_" + g for c in ("USA", "FOR") for g in GROUPS]
        groups = [[i for i, n in enumerate(self.node)
                   if n[-1] == g and (n[:3] == "USA") == (c == "USA")]
                  for c, g in (v.split("_") for v in nodes)]
        def group(values):
            return [sum(values[i] for i in ids if values[i] is not None) for ids in groups]
        flows = [[sum(self.Z[i][j] for i in ii for j in jj) for jj in groups] for ii in groups]
        check(sum(chain(*flows)) == sum(chain(*self.Z)), "aggregation")
        return Accounts(self.year, nodes, group(self.X), flows, group(self.va), group(self.tax),
                        group(self.pay), group(self.emp), group(self.gfcf))


class Table:
    """Use existing foreign and domestic supplier columns except in explicit checks."""

    def __init__(self, base, method="full"):
        check(method in ("full", "balanced", "local_rounds", "merged"), "method")
        self.method = method
        self.base = b = base.merged() if method == "merged" else base
        self.N = N = range(len(b.node))
        self.E = [i for i in N if b.node[i].endswith("_E")]
        self.US = [i for i in N if b.node[i][:3] == "USA"]
        self.D = b.node.index("USA_E")
        self.c = [(w or 0) * 1000 / y for w, y in zip(b.pay, b.X)]
        self.n = [(n or 0) * 1000000 / y for n, y in zip(b.emp, b.X)]
        self.v = [v / y for v, y in zip(b.va, b.X)]
        self.t = [t / y for t, y in zip(b.tax, b.X)]
        self.r = [(b.X[j]-b.va[j]-b.tax[j]-sum(b.Z[i][j] for i in N))/b.X[j] for j in N]
        self.leak = [0.] * len(N)
        matrix = [[z / y for z, y in zip(row, b.X)] for row in b.Z]
        check(min(b.X) > 0 and min(chain(*matrix)) >= 0, "unsupported accounts")
        check(min(self.c) >= 0 and min(self.n) >= 0 and
              all(c <= v for c, v in zip(self.c, self.v)), "labor coverage")
        if method == "balanced":
            for j, col in enumerate(zip(*matrix)):
                s = fsum(col)
                w = 1 - self.v[j] - self.t[j]
                check(w > 0 and s > 0, "infeasible proportional adjustment")
                for i in N:
                    matrix[i][j] *= w / s
                self.r[j] = 0.
        if method == "local_rounds":
            for j in N:
                abroad = [i for i in N if b.node[i][:3] != b.node[j][:3]]
                self.leak[j] = fsum(matrix[i][j] for i in abroad)
                for i in abroad:
                    matrix[i][j] = 0.
        self.A = matrix
        self.norm = max(fsum(col) for col in zip(*matrix))
        check(self.norm < 1, "no contraction certificate")
        self.L = inverse([[float(i == j)-matrix[i][j] for j in N] for i in N])
        check(min(chain(*self.L)) >= -1e-13, "negative inverse")
        self.LE = [[row[j] for j in self.E] for row in self.L]
        self.b = [b.gfcf[i] / sum(b.gfcf) for i in self.E]
        self.Lt = list(zip(*self.L))

    def quantities(self, q):
        return multiply(self.LE, q)

    def quantity_gap(self, x, q):
        check(len(self.E)==len(q), "order dimension")
        final = dict(zip(self.E, q))
        return max(abs(x[i] - dot(self.A[i], x) - final.get(i, 0.)) for i in self.N)


def demand(weights, prices, sigma, eta):
    """CES conditional physical demands and composite price in old dollars."""
    check(min(prices) > 0 and min(weights) >= 0 and
          abs(fsum(weights)-1.) < 1e-12, "demand domain")
    if sigma == 1:
        p = exp(dot(weights, map(log, prices)))
    else:
        p = dot(weights, (k ** (1.-sigma) for k in prices)) ** (1./(1.-sigma))
    q = [w * k ** (-sigma) * p ** (sigma - eta) for w, k in zip(weights, prices)]
    check(abs(dot(prices, q)-p**(1.-eta)) < TOL, "CES expenditure")
    return q, p


@dataclass
class Delta:
    q: list
    P: float
    x: list
    dx: list
    pay: list
    emp: list
    va: list
    saving: float
    tax: float
    wedge: float
    leak: float
    receipts: float
    error: float


class Shock:
    def __init__(self, table, origins=("USA",), a=.2, tau=1., local_only=False):
        self.table = t = table
        self.a, self.tau, self.origins = a, tau, origins
        check(0. <= tau <= 1. and 0. <= a < 1., "shock domain")
        self.b = [float(i == t.D) for i in t.E] if local_only else t.b
        self.x0 = t.quantities(self.b)
        self.y0 = dot(t.v, self.x0)
        self.init_gap = t.quantity_gap(self.x0, self.b)
        self.affected = [i for i in t.E if t.base.node[i][:3] in origins]
        check(len(self.affected) == len(origins) and
              all(t.base.pay[i] is not None for i in self.affected), "unmatched shock")
        self.h = h = [a * t.c[i] if i in self.affected else 0. for i in t.N]
        self.ncut = [a * t.n[i] if i in self.affected else 0. for i in t.N]
        self.p = p = [1. - tau * dot(row, h) for row in t.Lt]
        self.pE = [p[i] for i in t.E]
        self.v1 = [v - tau * z for v, z in zip(t.v, h)]
        self.cost_error = max(abs(p[i] - self.v1[i] - t.t[i] - t.r[i] - t.leak[i] - dot(col, p))
                              for i, col in enumerate(zip(*t.A)))
        check(self.cost_error < TOL and self.init_gap < TOL and min(p) > 0,
              "price balance or initial quantity")
        check(abs(fsum(dot(w, self.x0) for w in (t.v,t.t,t.r,t.leak))-1.) < TOL,
              "benchmark closure")

    def equilibrium(self, sigma, eta=1.):
        q, P = demand(self.b, self.pE, sigma, eta)
        return self.compare(q, P)

    def compare(self, q, P):
        t = self.table
        x = t.quantities(q)
        dx = [u - v for u, v in zip(x, self.x0)]
        pay = [t.c[i] * dx[i] - self.h[i] * x[i] for i in t.N]
        emp = [t.n[i] * dx[i] - self.ncut[i] * x[i] for i in t.N]
        va = [t.v[i] * dx[i] - self.tau * self.h[i] * x[i] for i in t.N]
        tax, wedge, leak = [dot(vec, dx) for vec in (t.t,t.r,t.leak)]
        receipts = dot(self.pE,q)
        error = max(t.quantity_gap(x,q), self.cost_error, self.init_gap,
                    abs(receipts - dot(self.v1, x) - fsum(dot(vec,x) for vec in (t.t,t.r,t.leak))),
                    abs(receipts-1. - fsum(va) - tax - wedge - leak))
        check(error < TOL and min(x) >= -TOL, "quantity or receipt identity")
        return Delta(q, P, x, dx, pay, emp, va, dot(self.h,x), tax, wedge, leak, receipts,error)
