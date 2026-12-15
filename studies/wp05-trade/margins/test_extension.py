"""Numerical and scope checks added for the integrated T2 chapter."""
import csv
from decimal import Decimal as D
import hashlib
from itertools import product
import math
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import audit
import extension as e
from extension import ROOT, rows
import typeset


def match(r, t):
    return (r["country"],r["sector"]) == (t["country"],t["sector"])


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Versions(unittest.TestCase):
    def test_history(self):
        for folder, expected in (("first",10),("revised",27)):
            base = ROOT/"archive"/folder
            hashes = (base/"SHA256SUMS.txt").read_text().splitlines()
            self.assertEqual(len(hashes), expected)
            for line in hashes:
                h, filename = line.split(maxsplit=1)
                saved = base/(filename+".txt")
                self.assertEqual(h, sha(saved if saved.exists() else ROOT/filename), filename)
        h, name = (ROOT/"EXTENSION.sha256").read_text().split()
        self.assertEqual(h, sha(ROOT/name))
        full = (ROOT/"review/review.md.txt").read_text(encoding="utf-8")
        trade = (ROOT/"review/T2.md").read_text(encoding="utf-8")
        self.assertEqual(trade[trade.index("## T2-1"):].rstrip(), full[full.index("## T2-1"):full.index("## F2-1")].rstrip())

    def test_logs(self):
        for sub in (".", "extension", "review"):
            for path in (ROOT/sub).glob("*.csv"):
                with path.open(encoding="utf-8", newline="") as src:
                    header, *records = csv.reader(src)
                self.assertTrue(records and len(header)==len(set(header)), path)
                self.assertTrue(all(len(row)==len(header) for row in records), path)
        orig = rows("searches.csv")
        q, data = rows("review/searches.csv"), rows("review/results.csv")
        self.assertEqual((len(orig),len(q),len(data)),(27,21,125))
        self.assertEqual(len(set(x["id"] for x in q)),len(q))
        for x in q:
            ranks = [int(y["rank"]) for y in data if y["id"] == x["id"]]
            self.assertEqual(ranks, list(range(1,1+int(x["results_with_URL"]))))
        self.assertEqual(len(rows("review/unverified_requests.csv")),6)

    def test_canonical_output(self):
        with TemporaryDirectory(dir=ROOT) as tmp:
            out = Path(tmp)
            e.export(out)
            typeset.export(out)
            self.assertEqual(len(list(out.iterdir())),11)
            self.assertEqual({p.name for p in out.iterdir()}, {p.name for p in (ROOT/"extension").iterdir()})
            for p in out.iterdir():
                self.assertEqual(sha(p),sha(ROOT/"extension"/p.name),p.name)


class Trade(unittest.TestCase):
    def close(self, x, y):
        self.assertAlmostEqual(float(x),float(y),delta=1.0e-10)

    def test_thresholds_independently(self):
        new, old = [], []
        data = rows("extension/capacity.csv")
        self.assertEqual(len(data),24)
        for item in data:
            r, = [x for x in rows("current.csv") if match(x,item)]
            d,f = map(float,(r["D"],r["F"]))
            z = 0.05*float(item["foreign_share"])
            gamma = float(item["elasticity"])
            q = math.pow(0.9,-gamma)

            def roots(a,b):
                g = b/(a+b)
                before = q*(a-(.1+z)*(a+b))-a
                gain = q*(a+b)*min(z,.2*g)
                required = -before/(q*(a+b))
                return before, before+gain, required/z, required/g, required

            low, high, u, lam, t = roots(d,f)
            for name, ref in zip(("minimum","maximum","u","old","removal"),(low,high,u,lam,t)):
                self.close(item[name],ref)
            self.assertEqual(int(item["gain_possible"]),int(t<min(z,f/(d+f))))
            self.assertEqual(int(item["feasible_equality"]),int(0 <= t <= min(z,f/(d+f))))
            # Check the same linear bounds on a denser rectangular grid.
            half = .5 if r["D"]=="21" else .05
            mesh = [roots(d+half*i/4,f+.05*j/4) for i,j in product(range(-4,5),repeat=2)]
            for a, b, j in (("max_display_low","max_display_high",1),
                            ("new_min","new_max",2), ("old_min","old_max",3)):
                self.close(item[a],min(v[j] for v in mesh))
                self.close(item[b],max(v[j] for v in mesh))
            k = [a/(a+roots(a,b)[1]) for a,b in product((d-half,d+half),(f-.05,f+.05))]
            self.close(item["k_critical"],d/(d+high))
            self.close(item["k_min"],min(k))
            self.close(item["k_max"],max(k))
            critical = float(item["elasticity_critical"])
            self.close((d+high)*math.pow(.9,gamma-critical),d)
            if gamma==1:
                self.assertGreater(t,z)
            if gamma==2 or (gamma==1.5 and z==.025):
                self.assertLess(t,0)
            if gamma==1.5 and z==.05:
                self.assertTrue(all((v[1]<0)==(r["country"]=="IND") for v in mesh))
                self.assertTrue(.997 < min(k) <= max(k) < 1.001)
                new.append((u,r["country"]))
                old.append((lam,r["country"]))
                self.close(e.account(D(r["D"]),D(r["F"]),D(str(t)))["d_delta"],0)
        self.assertEqual(min(new)[1],"IND")
        self.assertEqual(max(old)[1],"IND")

    def test_decisions_independently(self):
        data = rows("extension/decisions.csv")
        self.assertEqual(len(data),192)
        keys = set()
        for item in data:
            x, = [r for r in rows("current.csv") if match(r,item)]
            d,f = float(x["D"]), float(x["F"])
            sales = d+f
            z = .05*float(item["foreign_share"])
            t = {"add":0,"capacity":min(z,.2*f/sales),"full":z}[item["case"]]
            cost, setup = .7*sales, float(item["setup"])*sales
            manual, cut = float(item["manual"]), float(item["saving"])
            q = 1/math.sqrt(.9**3)
            gross = .9*q*sales
            legacy = q*(f-sales*t)
            local = q*cost*(1-cut)
            new = q*.05*sales
            pi = gross-legacy-local-new-setup
            gain = pi-manual*(d-cost)
            dy = pi+local+new*(1-float(item["foreign_share"]))+setup-d
            needed = 1 - (gross-legacy-new-setup-manual*(d-cost))/(q*cost)
            for name, ref in (("d_delta",dy),("profit_change",gain),("take",int(gain>0)),
                              ("d_if_voluntary",dy if gain>0 else (manual-1)*d),("retired",t),
                              ("z",z), ("g",f/sales),("q",q),("saving_required",needed),
                              ("setup_ceiling",(gain+setup)/sales)):
                self.close(item[name],ref)
            keys.add((item["country"],item["sector"],item["case"],z,setup,manual,cut))
        self.assertEqual(len(data),len(keys))

    def test_equality_and_feasibility(self):
        z = D(0)
        zero = e.account(D(100), z, z, p=D(1),bill=z)
        self.assertEqual((zero["take"],zero["profit_change"],zero["d_if_voluntary"]),(0,0,0))
        k0 = e.account(D(90),D(10),z,k=z)
        self.assertEqual((k0["d_delta"],k0["saving_required"]),(-90,""))
        with self.assertRaises(ValueError):
            e.roots(D(100),z)
        with self.assertRaises(ValueError):
            e.roots(D(90),D(10),bill=z)
        for d,f,t,p in [(99,1,".02",".90"),(80,20,".051",".90"),(90,10,"0",".15"),(90,10,"-.01",".95")]:
            with self.assertRaises(ValueError):
                e.account(D(d),D(f),D(t),p=D(p))
        one = e.account(D(90),D(10),z)
        half = e.account(D(90),D(10),z,foreign_share=D(".5"))
        self.assertEqual(one["profit_change"],half["profit_change"])
        self.close(half["d_delta"]-one["d_delta"],D("2.5")*half["q"])

    def test_neighboring_special_cases(self):
        # T1's nonresident stake is a profit share, not a share of all domestic production.
        rate,beta,fee,labor,s,h = .25,.35,.22,.5,.4,.3
        x = 1+rate
        q = 1.3
        d1 = q*((fee+labor)*x-fee)
        share0 = beta*rate/x
        share1 = beta*rate*q*(fee+labor)/d1
        self.close((1-share1)*d1-(1-share0)*x+s*h*fee*q,
                   q*(labor+(1-beta)*rate*(fee+labor)+s*h*fee)-(1+(1-beta)*rate))
        for fee, q, m in product((8,20), (D("1.15"),D("1.3")), (D(1),D(".8"))):
            for t in (0,2,min(fee,10)):
                r = e.account(D(90),D(10),D(t)/100,p=D(".95"),bill=D(fee)/100,
                              e=D(0),k=q,c=D(".6"),saved=D(".3"),manual=m)
                self.close(r["d_delta"],(85-fee+t)*q-90)
                self.close(r["profit_change"],(43-fee+t)*q-30*m)
                if m==1 and t==0:
                    self.assertEqual(r["take"],int(fee==8))

    def test_tax_caps(self):
        # Count the feasible losses for a discrete analogue with ten jobs,
        # each owing at most 10 units. Nine retained jobs can carry all 90.
        possible = {0}
        for _ in range(9):
            possible = {x+y for x in possible for y in range(11)}
        removed = [r for r in range(11) if 90-r in possible]
        self.assertEqual((min(removed),max(removed)),(0,10))

    def test_destination_box_and_boundary(self):
        # Independent vertex enumeration on a grid with points either side
        # of X1=S and on that plane. Only the analytical proof extends it
        # continuously across the rectangle.
        r, = [x for x in rows("extension/joint.csv") if x["country"]=="ISR"]
        def seq(a,b,n):
            return [D(a)+(D(b)-D(a))*i/n for i in range(n+1)]
        lows, highs, flex = [], [], []
        regions = set()
        for d1,f1,d2,f2,us in product(seq("20.5","21.5",10),seq("1.85","1.95",2),
                                     seq("12.75","12.85",2),seq("1.35","1.45",2),
                                     seq("23.25","23.35",2)):
            cells = [(d1,f1),(d2,f2)]
            regions.add((d1+f1).compare(us))
            lo, hi = audit.vertices(cells,us)
            given = e.joint_result(cells,us)
            self.close(given["min_uniform"],lo)
            self.close(given["max_change"],hi)
            lows.append(lo)
            highs.append(hi)
            flex.append(hi-audit.Q*us*D(".17"))
            self.close(given["min_flex"],flex[-1])
            self.assertLessEqual(flex[-1],lo)
        self.assertEqual(regions,{-1,0,1})
        for name, values in (("min_uniform",lows),("max_change",highs),("min_flex",flex)):
            self.close(r[name+"_lo"],min(values))
            self.close(r[name+"_hi"],max(values))
        data = rows("extension/marginal_sets.csv")
        self.assertTrue(all(D(x["minimum"])==0 and D(x["maximum"])==1 for x in data))
        self.close(data[1]["min_of_maxima"],23.25/23.45)

    def test_scope_and_units(self):
        def corners(a,b,t):
            # A feasible table has four nonnegative cells. Since row
            # and column sums are known, at least one vanishes at an end.
            choices = (D(0),a,b,a+b-t)
            possible = [x for x in choices if min(x,a-x,b-x,t-a-b+x)>=0]
            return min(possible),max(possible)
        src, out = rows("rbi_scope.csv"),rows("extension/rbi_bounds.csv")
        self.assertEqual(len(src),4)
        for x, r in zip(src,out,strict=True):
            self.assertEqual((r["unit"],r["period"]),(x["unit"],x["period"]))
            total = D(x["total_with_affiliates"])-D(x["mode3"])
            for name, a, b in (("computer_us","US","computer"),("uk_mode1","UK","mode1"),("uk_offsite","UK","offsite")):
                lo, hi = corners(D(x[a]),D(x[b]),total)
                self.close(r[name+"_min"],lo)
                self.close(r[name+"_max"],hi)
            self.assertTrue(0 < D(r["min_pct"]) < D(r["max_pct"]) < 100)
        actual = {x["measure"]:(D(x["lower"]),D(x["upper"])) for x in rows("extension/scope_check.csv") if x["unit"]=="USD_bn"}
        self.assertEqual(actual,{"uk_mode1":(D("-16.5"),D("21.5")),"uk_offsite":(D("-16.2"),D("21.2"))})


if __name__=="__main__":
    unittest.main()
