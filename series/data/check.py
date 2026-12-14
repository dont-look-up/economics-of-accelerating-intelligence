"""Reproduce the RD-01 data audit offline. No external Python dependencies."""
import csv
import hashlib
import io
import sys
import unittest
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROUND = D(".05")


def rows(name):
    with (HERE / name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def bounds(total, destination, cross):
    """Identified set for one cell, without a destination × mode table."""
    if not (0 <= destination <= total and 0 <= cross <= total):
        raise ValueError("Incompatible margins")
    return max(0, destination + cross - total), min(destination, cross)


def changes(first, last):
    return last[0] - first[1], last[1] - first[0]


def generate():
    data = rows("margins.csv")
    intervals = []
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["fy_end", "us_mix_pct", "mode1_ex_presence_pct",
                     "us_mode1_low_bn", "us_mode1_high_bn"])
    for row in data:
        total, dest, mode = (D(row[k]) for k in ("total", "usa", "cross_border"))
        interval = bounds(total, dest, mode)
        intervals.append(interval)
        writer.writerow([row["fy_end"], f"{100*dest/total:.3f}",
                         f"{100*mode/total:.3f}", *interval])
    return output.getvalue(), changes(intervals[0], intervals[-1])


class Audit(unittest.TestCase):
    def test_denominators(self):
        trade = rows("margins.csv")
        self.assertEqual([r["fy_end"] for r in trade], list(map(str, range(2023, 2027))))
        for r in trade:
            total = D(r["total"])
            self.assertLessEqual(D(r["uk"]), D(r["europe"]))
            self.assertLessEqual(sum(D(r[k]) for k in ("usa","europe","asia")), total)
            self.assertLessEqual(abs(total+D(r["commercial_presence"])-D(r["inclusive"])), 3*ROUND)
            modes = sum(D(r[k]) for k in ("cross_border","consumption_abroad","persons"))
            self.assertLessEqual(abs(total-modes), 4*ROUND)
            for x in bounds(total, D(r["usa"]), D(r["cross_border"])):
                cells = [x, D(r["usa"])-x, D(r["cross_border"])-x,
                         total-D(r["usa"])-D(r["cross_border"])+x]
                self.assertGreaterEqual(min(cells), 0)
                self.assertEqual(sum(cells), total)

    def test_exhaustive_small_tables(self):
        for t in range(10):
            for d in range(t+1):
                for m in range(t+1):
                    feasible = [x for x in range(t+1)
                                if min(d-x,m-x,t-d-m+x) >= 0]
                    self.assertEqual(bounds(t,d,m), (min(feasible),max(feasible)))
        with self.assertRaises(ValueError):
            bounds(5,6,1)

    def test_change(self):
        self.assertEqual(generate()[1], (D("-0.4"),D("36.8")))

    def test_labour(self):
        a,b = rows("labour.csv")
        for r in [a,b]:
            p,e,u = (D(r[k]) for k in ("participation_pct","employment_population_pct",
                                      "unemployment_pct"))
            self.assertLessEqual((p-ROUND)*(1-(u+ROUND)/100),e+ROUND)
            self.assertGreaterEqual((p+ROUND)*(1-(u-ROUND)/100),e-ROUND)
        for k in ["age_min","status","population","start","end"]:
            self.assertNotEqual(a[k],b[k])

    def test_sources(self):
        ids = {r["release"] for r in rows("sources.csv")}
        self.assertEqual(ids, {r["release"] for f in ["margins.csv","labour.csv"] for r in rows(f)})


if __name__ == "__main__":
    if sys.argv[1:] == ["--write"]:
        (HERE/"bounds.csv").write_bytes(generate()[0].encode())
        names = ["margins.csv","labour.csv","sources.csv","bounds.csv","check.py"]
        (HERE/"SHA256SUMS").write_text("".join(
            f"{hashlib.sha256((HERE/n).read_bytes()).hexdigest()}  {n}\n" for n in names))
    elif len(sys.argv) != 1:
        sys.exit("accepted option: --write")
    for line in (HERE/"SHA256SUMS").read_text().splitlines():
        digest, name = line.split()
        if hashlib.sha256((HERE/name).read_bytes()).hexdigest() != digest:
            sys.exit(f"Changed input or artifact: {name}")
    table, interval = generate()
    if (HERE/"bounds.csv").read_bytes() != table.encode():
        sys.exit("Regenerated bounds differ")
    print(table, "USD billion change interval:", *interval)
    unittest.main(argv=[sys.argv[0]])
