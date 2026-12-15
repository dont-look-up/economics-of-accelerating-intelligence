import json,unittest
from check import base,band,calculate,pooling,validate

class Checks(unittest.TestCase):
    def setUp(self):
        self.raw=json.loads((base/"inputs.json").read_text())
        self.out=validate()
    def test_denominator(self):
        d=self.out["F01"]
        self.assertAlmostEqual(d["joint"],.640332)
        self.assertAlmostEqual(d["response_sum"],1.271)
        self.assertLess(d["joint_rounding"][0],d["joint"])
        self.assertGreater(d["joint_rounding"][1],d["joint"])
        self.assertAlmostEqual(d["at_least_both"],.106596)
    def test_pool(self):
        d=self.out["F05"]
        self.assertEqual((d["design"],d["analyzed"]),(5120,4867))
        self.assertAlmostEqual(sum(d["pooled"]["weights"].values()),1)
        self.assertEqual(round(d["pooled"]["estimate"],2),26.08)
        self.assertEqual(round(d["pooled"]["se"],1),10.3)
        self.assertEqual([s for s,x in d["omit"].items() if x["normal95"][0]<0],["Microsoft"])
    def test_limits(self):
        self.assertAlmostEqual(pooling({"x":[2,1],"y":[4,1]})["estimate"],3)
        self.assertAlmostEqual(pooling({"x":[2,3]})["se"],3)
        for data in ({},{"x":[2,0]}):
            with self.assertRaises(ValueError):pooling(data)
    def test_supervision(self):
        a=self.out["F07"]
        self.assertEqual(round(a["conditional_projection"]*100,2),2.03)
        self.assertAlmostEqual(a["no_takeover"],1-7195/11069)
        self.raw["F07"]["technical"]+=1
        with self.assertRaises(ValueError):calculate(self.raw)
    def test_mix(self):
        r=self.raw["F07"]["ratings"]
        for q,t in ((0,"ineligible"),(1,"eligible")):
            self.assertAlmostEqual(band(q,r)["rating"],r[t][0])
            self.assertAlmostEqual(band(q,r)["max_se"],r[t][1])
        self.assertAlmostEqual(band(self.out["F07"]["mix_break_even"],r)["rating"],0)
        self.assertLess(band(.5,r)["outer95"][1],0)
        with self.assertRaises(ValueError):band(1.1,r)

if __name__=="__main__":unittest.main()
