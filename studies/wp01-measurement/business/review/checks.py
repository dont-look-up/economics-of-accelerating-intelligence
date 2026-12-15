"""Small standard-library helpers for WP01-B internal numerical review."""
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from io import StringIO
import csv

HERE = Path(__file__).resolve().parent


def verify(condition, detail):
    if not condition:
        raise ValueError(detail)


def check_inputs(base, stamp):
    lines = (HERE/stamp).read_text(encoding="utf-8").splitlines()
    verify(lines,"Empty manifest")
    for line in lines:
        expected, path = line.split(maxsplit=1)
        actual = sha256((base/path).read_bytes()).hexdigest()
        verify(actual == expected, f"Changed review input {path}")


def display(val):
    if isinstance(val,float):
        return f"{val:.10f}"
    if isinstance(val,F):
        return str(val.numerator) if val.denominator==1 else f"{float(val):.10f}"
    return "" if val is None else str(val)


def encode(labels, rows):
    buf = StringIO(newline="")
    out = csv.writer(buf,lineterminator="\n")
    header = labels.split()
    out.writerow(header)
    for row in rows:
        verify(len(row)==len(header),f"Incorrect width {header}")
        out.writerow([display(v) for v in row])
    return buf.getvalue().encode("utf-8")


def compare(tables, dst):
    verify(set(tables)=={f.name for f in dst.glob("*.csv")},"Output inventory")
    for name,data in tables.items():
        verify((dst/name).read_bytes()==data,f"Difference for {name}")
