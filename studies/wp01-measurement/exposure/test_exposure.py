"""Independent finite and source checks. Run from the supplement directory."""
from __future__ import annotations
import itertools
from math import sqrt
import os
from pathlib import Path
import random
import tempfile
import unittest

from analyze import run,load,CASES
from inputs import ROOT, digest, indexed, read
from ranking import (boxes,certify,corr,pair_counts,precedes,ranks,realize,
                     stats,top,verify_certificate,worst)

GD = os.environ.get("WP01_GLOBAL")


def greedy_order(boxes_, ids):
    # Oracle for a specified permutation. The earliest attainable coordinate on
    # each axis satisfies a given order iff it fits every corresponding upper end.
    x=y=-float("inf")
    for i in ids:
        l,u,m,v=boxes_[i]
        x,y=max(l,x),max(m,y)
        if x>u or y>v:
            return False
    return True


def brute_size(b):
    for n in range(len(b),-1,-1):
        if any(greedy_order(b,p) for p in itertools.permutations(b,n)):
            return n
    raise AssertionError("empty subset always feasible")


class ToyCases(unittest.TestCase):
    def test_midrank_top_ties(self):
        x=dict(B=9,A=9,C=7,D=5)
        self.assertEqual(ranks(x),dict(D=1,C=2,B=3.5,A=3.5))
        self.assertEqual(top(x),["A"])
        self.assertAlmostEqual(corr(x,{k:-v for k,v in x.items()}),-1)

    def test_ties_and_denominators(self):
        a={0:0,1:1,2:1,3:1}
        b={0:1,1:1,2:0,3:0}
        p=pair_counts(a,b)
        self.assertEqual((p["discordant"],p["x_only_tie"],p["y_only_tie"],p["both_tie"]),(2,2,1,1))
        self.assertAlmostEqual(p["tau"],-2/sqrt(12))
        self.assertEqual(p["reversal"],1)
        self.assertIsNone(stats({}, {})["reversal"])
        self.assertIsNone(corr(a,{i:1 for i in a}))
        self.assertIsNone(corr(a,b,a))

    def test_product_weighting(self):
        q=pair_counts(dict(a=0,b=1,c=2),dict(a=1,b=3,c=2),dict(a=2,b=3,c=5))
        self.assertAlmostEqual(q["reversal"],15/31)
        with self.assertRaises(ValueError):
            pair_counts({"c":1},{"c":2},{"c":0})
        with self.assertRaises(ValueError):
            corr({"c":1},{"d":2})
        with self.assertRaises(ValueError):
            indexed([{"code":"X"},{"code":"X"}])

    def test_touch_is_allowed(self):
        b={"a":(0,1,2,3),"b":(1,2,0,1)}
        self.assertFalse(precedes(b["a"],b["b"]))
        self.assertEqual(len(certify(b)[1]),2)
        b["a"]=(0,0,2,3)
        self.assertEqual(len(certify(b)[0]),1)
        with self.assertRaises(ValueError):
            realize(b,set(b))

    def test_chain_and_network_checks(self):
        b={i:(i,i,6-i,6-i) for i in range(6)}
        m,w,k=certify(b)
        self.assertEqual((len(m),len(w),k),(5,1,15))
        with self.assertRaises(ValueError):
            verify_certificate(b,{0:1,2:1},w)
        with self.assertRaises(ValueError):
            verify_certificate(b,m,{next(iter(w)):(1,20,20)})

    def test_all_small_triples(self):
        ints=list(itertools.combinations_with_replacement(range(3),2))
        all_boxes=[a+b for a,b in itertools.product(ints,repeat=2)]
        for trial in itertools.combinations_with_replacement(all_boxes,3):
            b=dict(enumerate(trial))
            self.assertEqual(brute_size(b),len(certify(b)[1]))

    def test_random_six_boxes(self):
        rng=random.Random(15889)
        for _ in range(100):
            b={i:tuple(sorted(rng.choices(range(8),k=2))+sorted(rng.choices(range(8),k=2)))
               for i in range(6)}
            self.assertEqual(brute_size(b),len(certify(b)[1]))

    def test_radius_by_enumeration(self):
        rng=random.Random(107)
        for _ in range(100):
            x={k:rng.randrange(9) for k in range(4)}
            y={k:rng.randrange(9)*2 for k in x}
            r=rng.randrange(3)
            free={rng.choice(list(x))}
            b=boxes(x,y,r,0,free,8,16)
            threshold=worst(b,y,free)[0]/2
            direct=next(s for s in range(17) if brute_size(boxes(x,y,r,s,free,8,16))==4)
            self.assertEqual(threshold,direct)


class NationalPanels(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d,cls.world,cls.groups,cls.audit=load(GD)
        cls.temp=tempfile.TemporaryDirectory()
        cls.out=Path(cls.temp.name)
        run(cls.out,GD)
        cls.s=indexed(read(cls.out/"comparisons.csv"),"case")
        cls.core={c for c,r in cls.d.items() if r["core"] and r["q2_26"] is not None}

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_deterministic_tables(self):
        saved=(ROOT/"results/SHA256SUMS").read_text()
        self.assertEqual(saved,(self.out/"SHA256SUMS").read_text())
        for line in saved.splitlines():
            h,file=line.split()
            self.assertEqual(h,digest(ROOT/"results"/file))

    def test_source_audit(self):
        self.assertEqual(sum(g["ntasks"] for g in self.groups.values()),3265)
        self.assertEqual(sum(g["n4"] for g in self.groups.values()),427)
        self.assertEqual([o["isco4"] for o in self.audit if o["outside_half_unit"]],["7126"])
        self.assertAlmostEqual(next(r["raw"] for r in self.audit if r["isco4"]=="7126"),.1515)
        self.assertEqual(sum(g["gmax"] for g in self.groups.values()),7)
        self.assertTrue(all(g["gmin"]==0 for g in self.groups.values()))
        self.assertEqual(sum(r["core"] for r in self.d.values()),141)
        self.assertTrue(all(abs(r["gap"])<=.00005 for r in self.d.values() if r["core"]))

    def test_code_matching(self):
        self.assertIn("CUB",self.core)
        self.assertNotIn("CHN",self.core)
        self.assertNotIn("XKX",self.core)
        self.assertEqual(self.d["XKX"]["original"],"KOS")
        self.assertEqual(self.s["extended"]["n"],"110")
        self.assertEqual(self.s["high"]["n"],"105")
        self.assertEqual(sum(self.d[c]["marker"] for c in self.core),24)
        self.assertEqual(self.s["economic"]["n"],"106")

    def test_independent_pair_and_earlier_benchmark(self):
        d=self.d
        pairs=[(i,j) for i,j in itertools.product(self.core,repeat=2)
               if d[i]["x"]<d[j]["x"] and d[i]["q2_26"]!=d[j]["q2_26"]]
        self.assertEqual(len(pairs),5585)
        self.assertEqual(sum(d[i]["q2_26"]>d[j]["q2_26"] for i,j in pairs),1045)
        self.assertAlmostEqual(float(self.s["prior_q1_26"]["rho"]),.8035469551902152,places=11)
        self.assertAlmostEqual(float(self.s["primary"]["rho"]),.8045783201359166,places=11)
        self.assertEqual(self.s["primary"]["top_common"],"21")

    def test_certificate_files(self):
        rows=read(self.out/"certificates.csv")
        for case,r,s,free in CASES:
            part=indexed(q for q in rows if q["case"]==case)
            self.assertEqual(set(part),self.core)
            b={c:tuple(int(v[k]) for k in ("xmin","xmax","ymin","ymax")) for c,v in part.items()}
            x={i:round(1e6*self.d[i]["x"]) for i in self.core}
            y={i:round(100*self.d[i]["q2_26"]) for i in self.core}
            f={i for i in self.core if free and self.d[i]["marker"]}
            self.assertEqual(b,boxes(x,y,r,s,f,1000000,10000))
            succ={c:q["chain_successor"] for c,q in part.items() if q["chain_successor"]}
            w={c:tuple(int(q[k]) for k in ("order","xstar","ystar"))
                for c,q in part.items() if q["order"]}
            verify_certificate(b,succ,w)
            need=dict(point=74,rounding=72,moderate=43,stress=21,stress_free=16,free_only=60)
            self.assertEqual(len(succ),need[case])

    def test_weak_order_by_longest_subsequence(self):
        # Independent point-data oracle. Sort y ascending within equal x.
        from bisect import bisect_right
        tails=[]
        for x,y in sorted((self.d[c]["x"],self.d[c]["q2_26"]) for c in self.core):
            pos=bisect_right(tails,y)
            tails[pos:pos+1]=[y]
        self.assertEqual(len(tails),33)

    def test_margins_and_weights(self):
        p=read(self.out/"partition.csv")
        inside,outside=[r for r in p if r["sample"]=="core" and r["partition"]=="income"]
        self.assertEqual((inside["discordant"],outside["discordant"]),("499","546"))
        q=[r for r in read(self.out/"weights.csv") if r["panel"]=="strict"]
        self.assertEqual({int(r["n"]) for r in q},{103})
        self.assertTrue(all(float(r["reversal"]) > float(r["raw"]) for r in q))
        self.assertTrue(all(0<float(r["coverage"])<1 for r in q))

    def test_wages(self):
        r=read(self.out/"wages.csv")
        self.assertEqual(len(r),116)
        self.assertEqual(sum(q["diff_w"]=="1" for q in r),18)
        self.assertEqual(sum(q["diff_x"]=="1" for q in r),13)
        self.assertEqual(self.s["wage_common_x"]["n"],"91")
        self.assertEqual(self.s["wage_recent_x"]["n"],"71")
        self.assertEqual(self.s["wage_agree_x"]["rho"],self.s["wage_agree_m_x"]["rho"])

    def test_other_outcomes(self):
        self.assertEqual(self.s["eu_common_firms"]["n"],"21")
        self.assertEqual(self.s["eu_without_NLD_persons"]["n"],"20")
        self.assertEqual(self.s["lac_figure_automation"]["strict"],"111")
        self.assertEqual(self.s["lac_unflagged_total"]["n"],"15")
        r=read(self.out/"work.csv")
        a=next(q for q in r if q["sample"]=="survey" and q["group"]=="within_only")
        self.assertEqual((a["n"],a["strict"],a["reversed"]),("52","622","167"))
        self.assertEqual(a["rho"],"")

    def test_composition_sensitivity(self):
        last=read(self.out/"composition.csv")[-1]
        self.assertEqual((last["forced"],last["forced_free"]),("2","0"))


if __name__=="__main__":
    unittest.main()
