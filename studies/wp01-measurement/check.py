"""WP01. Offline reproduction of the October 2026 RPS vintage."""
import csv
import hashlib
import sys
import unittest
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).resolve().parent
with (HERE / "selected.csv").open() as source:
    rows = list(csv.reader(source))[1:]
DATA = {row[0]: tuple(map(D, row[1:])) for row in rows}


def decompose(a, b):
    # Exact symmetric change of h = u * z, z is an aggregate ratio.
    u, h, _ = a
    v, k, _ = b
    x, y = h / u, k / v
    return (v-u)*(x+y)/2, (u+v)*(y-x)/2


def account(s, alpha):
    if s < 0 or not 0 <= alpha <= 1:
        raise ValueError
    return 100*alpha*s/(100+s)


def summary():
    last = DATA["2026-07-01"]
    lines = ["base,user_change_pp,assisted_change_pp,saving_change_pp,reach_term_pp,ratio_term_pp"]
    for date, r in sorted(DATA.items()):
        if date == "2026-07-01":
            continue
        change = [v-u for u, v in zip(r, last)]
        lines.append(date+","+",".join(f"{z:.6f}" for z in [*change, *decompose(r,last)]))
    return "\n".join(lines)+"\n"


class Checks(unittest.TestCase):
    def test_extract(self):
        self.assertEqual(len(rows), 4)
        self.assertEqual(len(DATA), 4)
        for u,h,s in DATA.values():
            self.assertTrue(0 < u <= 100 and 0 < h <= 100 and 0 <= s)

    def test_identity(self):
        for a in DATA.values():
            for b in DATA.values():
                self.assertLess(abs(sum(decompose(a,b))-(b[1]-a[1])),D("1e-22"))

    def test_attribution(self):
        s = DATA["2026-07-01"][2]
        self.assertEqual(account(s,0),0)
        self.assertTrue(D("2.04") < account(s,1) < D("2.05"))
        with self.assertRaises(ValueError):
            account(s,2)

    def test_falling_midpoint_is_not_proof(self):
        for _,h,_ in DATA.values():
            self.assertTrue(0 < 5 < 2*h < 100)


if __name__ == "__main__":
    if sys.argv[1:] == ["--write"]:
        (HERE/"changes.csv").write_bytes(summary().encode())
        names = ["selected.csv","changes.csv","check.py"]
        (HERE/"SHA256SUMS").write_text("".join(
            f"{hashlib.sha256((HERE/n).read_bytes()).hexdigest()}  {n}\n" for n in names))
    elif len(sys.argv)>1:
        sys.exit("accepted option: --write")
    for line in (HERE/"SHA256SUMS").read_text().splitlines():
        digest,name=line.split()
        if hashlib.sha256((HERE/name).read_bytes()).hexdigest()!=digest:
            sys.exit("Check failed: "+name)
    if summary().encode()!=(HERE/"changes.csv").read_bytes():
        sys.exit("Output mismatch")
    print(summary())
    for date,(_,_,s) in DATA.items():
        print(date,"restricted upper endpoint (%)",account(s,1))
    unittest.main(argv=[sys.argv[0]])
