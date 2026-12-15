"""Deterministic I/O, checks and elementary regression routines for WP06-B."""
import csv
from fractions import Fraction
from hashlib import sha256
from io import StringIO
from math import fsum, isfinite, sqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOL = 1e-10


def check(ok, message="internal check failed"):
    if not ok:
        raise ArithmeticError(message)


def same(x, y, tol=TOL):
    check(abs(x-y) <= tol, f"discrepancy {x} versus {y}")


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def validate():
    for p in sorted(ROOT.glob("*.sha256")):
        for line in p.read_text(encoding="utf-8").splitlines():
            h, name = line.split()
            check(digest(ROOT/name)==h, "changed input " + name)


def read(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def load(file):
    return read(ROOT/"data"/(file+".csv"))


def fmt(x):
    if isinstance(x,(float,Fraction)):
        check(isfinite(x), f"nonfinite {x}")
        return f"{float(x) if abs(x)>5e-11 else 0.:.10f}"
    return str(x)


def encode(rows):
    head = list(dict.fromkeys(k for row in rows for k in row))
    text=StringIO()
    writer=csv.DictWriter(text,fieldnames=head,lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k:fmt(v) for k,v in row.items()})
    return text.getvalue()


def compare(root, result, write=False, extras=True):
    if write:
        root.mkdir(parents=True,exist_ok=True)
    for filename,content in result.items():
        p=root/filename
        raw=content.encode("utf-8")
        if write:
            p.write_bytes(raw)
        check(p.read_bytes()==raw,"replay failed "+filename)
    if extras:
        check(not {p.name for p in root.iterdir() if p.is_file()}-set(result),
              "unexpected files in "+str(root))


def mean(seq):
    items=list(seq)
    return fsum(items)/len(items)


def dot(a,b):
    check(len(a)==len(b))
    return fsum(x*y for x,y in zip(a,b))


def clip(x,a=0.,b=1.):
    return min(b,max(a,x))


def scores(real,pred,size=None):
    check(len(real)==len(pred)>0)
    err=[p-y for y,p in zip(real,pred)]
    out=dict(n=len(real),mae=mean(map(abs,err)),rmse=sqrt(mean(v*v for v in err)),
             bias=mean(err))
    if size is not None:
        check(min(size)>0)
        out["wmae"]=dot(list(map(abs,err)),size)/fsum(size)
    return out


def slope(xs,ys):
    check(dot(xs,xs)>0)
    return clip(dot(xs,ys)/dot(xs,xs))


def least_squares(rows,ys):
    """Small full-rank system, column scaling, pivoting and a score check."""
    check(len(rows)==len(ys))
    raw=list(zip(*rows))
    norm=[sqrt(dot(v,v)) for v in raw]
    check(min(norm)>TOL,"zero column")
    X=[[v/n for v in x] for x,n in zip(raw,norm)]
    n=len(X)
    A=[[dot(x,z) for z in X]+[dot(x,ys)] for x in X]
    for j in range(n):
        k=max(range(j,n),key=lambda i:abs(A[i][j]))
        A[j],A[k]=A[k],A[j]
        check(abs(A[j][j])>TOL,"rank failure")
        A[j]=[v/A[j][j] for v in A[j]]
        for i in range(n):
            if i!=j:
                A[i]=[x-A[i][j]*y for x,y in zip(A[i],A[j])]
    beta=[a[-1]/q for a,q in zip(A,norm)]
    residual=[v-dot(x,beta) for v,x in zip(ys,rows)]
    check(max(abs(dot(v,residual)) for v in X)<TOL,"OLS score")
    return beta

