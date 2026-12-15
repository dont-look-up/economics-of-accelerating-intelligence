"""Check manuscript labels and signed numerical cells against the released outputs."""
from decimal import Decimal as D
import re
import unittest

from extension import ROOT, rows

TEXT = (ROOT/"paper.tex").read_text(encoding="utf-8")
EXPANDED = re.sub(r"\\rawinput (extension/\w+\.tex)",lambda m:(ROOT/m[1]).read_text(encoding="utf-8"),TEXT)
TABLES = [m[2] for m in re.finditer(
    r"\\smalltable\{Table (\d+).*?\\begin\{tabular\*\}(.*?)\\end\{tabular\*\}",EXPANDED,re.S)]
LABELS = ["India, computer", "Israel, computer", "Israel, professional", "Costa Rica, professional"]
KEYS = [("IND","computer"),("ISR","computer"),("ISR","professional"),("CRI","professional")]


def numeric(s):
    return [D(x) for x in re.findall(r"[-+]?(?:\d+(?:\.\d+)?|\.\d+)",s.replace(",","").replace("--"," "))]


def values(r, seq):
    return [D(r[k]) for k in seq.split()]


def primary(r):
    return D(r["foreign_share"])==1 and D(r["elasticity"])==D("1.5")


def key(r):
    return r["country"],r["sector"]


def table2():
    src = rows("current_scenarios.csv")
    for pair in KEYS:
        def selected(u,k):
            r, = [r for r in src if key(r)==pair and D(r["u"])==u and D(r["k"])==k]
            return r
        base = selected(0,1)
        yield [D(base["delta"]),D(selected(1,1)["delta"]),100*D(base["break_u"]),
               D(base["break_k"]),D(selected(1,D(".8"))["delta"])]


def table4():
    src = rows("extension/decisions.csv")
    for pair in KEYS:
        def find(cut,policy):
            r, = [x for x in src if key(x)==pair and x["case"]==policy
                  and D(x["saving"])==D(cut) and D(x["manual"])==1
                  and D(x["foreign_share"])==1 and D(x["setup"])==0]
            return r
        a,b,c = find(".1","capacity"),find(".2","capacity"),find(".2","add")
        yield [D(a["saving_required"])*100,D(a["profit_change"]),D(b["profit_change"]),
               D(c["profit_change"]),D(c["d_delta"])]


class Paper(unittest.TestCase):
    def check_table(self, n, expected, labels=LABELS):
        body = TABLES[n-1]
        candidates = [line for line in body.splitlines() if line.split("&",1)[0].strip() in labels]
        self.assertEqual([line.split("&",1)[0].strip() for line in candidates],labels,n)
        for line,want in zip(candidates,expected,strict=True):
            actual = numeric(line.split("&",1)[1])
            self.assertEqual(len(actual),len(want),line)
            for shown,target in zip(actual,want,strict=True):
                rounding = D(".5")*D(10)**shown.as_tuple().exponent
                # Older CSV shares are stored to nine decimal places, with
                # a possible factor 100 to move from fractions to percentages.
                self.assertLessEqual(abs(shown-target),rounding+D("5.01e-8"),(n,line,shown,target))
        return len(candidates)

    def test_table_bodies(self):
        self.assertEqual(len(TABLES),10)
        size = 0
        data = rows("current.csv")+rows("inputs.csv")
        self.assertEqual(list(map(key,data)),KEYS*2)
        series = []
        for x in data:
            d,f = values(x,"D F")
            series.append([d,f,d+f,100*f/(d+f)])
        size += self.check_table(1,series,["India","Israel","Israel","Costa Rica"]*2)
        self.assertEqual([s.split("&")[1].strip() for s in TABLES[0].splitlines() if s.startswith(("India","Israel","Costa Rica"))],
                         (["Computer and information"]*2+["Professional and scientific"]*2)*2)
        size += self.check_table(2,table2())
        cap = [x for x in rows("extension/capacity.csv") if primary(x)]
        self.assertEqual(list(map(key,cap)),KEYS)
        size += self.check_table(3,[[100*y for y in values(x,"removal u old")]
                                     +values(x,"maximum max_display_low max_display_high") for x in cap])
        size += self.check_table(4,table4())
        buyers = rows("sector_orders.csv")
        self.assertEqual(list(map(key,buyers)),KEYS)
        size += self.check_table(5,[[D(x["national_us"]),100*D(x["h_star"])]
                                     +values(x,"us_break min_delta max_delta proportional_delta") for x in buyers])
        combos = [(a,b) for a,b in zip(rows("rbi_scope.csv"),rows("extension/rbi_bounds.csv"),strict=True)
                  if a["unit"]=="INR_crore"]
        size += self.check_table(6,[values(a,"total US computer")
                                     +values(b,"computer_us_min computer_us_max min_pct max_pct")
                                     for a,b in combos],["2024--25","2025--26"])
        r = rows("thresholds.csv")
        self.assertEqual(list(map(key,r)),KEYS*2)
        self.assertEqual([x["release"] for x in r],["2026-11"]*4+["2026-02-cache"]*4)
        size += self.check_table(7,[[100*y for y in values(x,"r_star_b20 r_min r_max")]
                                     +[D(x["cap_delta"])] for x in r[:4]])
        size += self.check_table(8,[values(a,"jobs_thousands monthly_nis monthly_tax_nis")
                                     +[D(b["annual_tax_bn"]),D(a["annual_tax_bn_nis"])]
                                     for a,b in zip(rows("jobs.csv"),rows("reconciliation.csv"),strict=True)],["Local","Foreign"])
        size += self.check_table(9,[[D(100)*v for v in values(x,"wage_bill_loss_share tax_loss_share net_pay_loss_share residual_if_80pct_replaced")]
                                     for x in rows("incidence.csv")],["All local","Proportional","All foreign"])
        size += self.check_table(10,[values(a,"usd_mn_fva_2022_feb_cached usd_mn_fva_2022_nov usd_mn_fva_2024_nov")
                                      +values(b,"same_year_vs_cache nov_2024_minus_2022")
                                      for a,b in zip(rows("margins.csv"),rows("vintages.csv"),strict=True)],["India","Israel","Costa Rica"])
        self.assertEqual(size,38)

    def test_figures_signs_and_ranges(self):
        plot = (ROOT/"extension/thresholds.tex").read_text()
        self.assertIn(r"\input{extension/thresholds.tex}",TEXT)
        self.assertIn(r"\pgfplotstableread[col sep=comma]{thresholds.csv}\roots",TEXT)
        self.assertEqual(re.findall(r"\\band\{(\d)\}",TEXT),list("01234567"))
        cap = [x for x in rows("extension/capacity.csv") if primary(x)]
        german = (ROOT/"DE.md").read_text(encoding="utf-8")
        rows_de = [row.strip("|").split("|") for row in german.splitlines() if row.startswith(("|Indien,","|Israel,","|Costa Rica,"))]
        self.assertEqual(len(rows_de),4)
        for line, row in zip(cap,rows_de,strict=True):
            numbers = [D(t.replace(",",".").replace("−","-")) for t in row[1:]]
            rounded = [(100*D(line[k])).quantize(D(".01")) for k in ("u","old")]
            self.assertEqual(numbers,rounded+[D(line["maximum"]).quantize(D(".0001"))])
            for a, b in (("old","old"),("new","u")):
                self.assertIn("{"+f'{100*D(line[b]):.2f}'+"};",plot)
                for s in ("_min","_max"):
                    self.assertIn(f'{100*D(line[a+s]):.5f}',plot)
        self.assertIn(f'{min(D(x["k_min"]) for x in cap):.5f}'.lstrip("0"),TEXT)
        self.assertIn(f'{max(D(x["k_max"]) for x in cap):.5f}',TEXT)
        for i, sign in zip(("$D_1$","$F_1$","$D_2$","$F_2$","$S$"),"+++--",strict=True):
            line, = [s for s in TEXT.splitlines() if s.startswith(i+" &")]
            self.assertIn("& $"+sign+"$",line)
        uk = [x for x in rows("extension/scope_check.csv") if x["unit"]=="USD_bn"]
        for x in uk:
            self.assertIn(f'[{D(x["lower"]):+.1f},{D(x["upper"]):+.1f}]',TEXT)
            phrase = f'{D(x["lower"]):+.1f} bis {D(x["upper"]):+.1f}'
            self.assertIn(phrase.replace(".",",").replace("-","−"),german)
        for x in rows("extension/rbi_bounds.csv"):
            if x["unit"]=="INR_crore":
                phrase = f'{D(x["min_pct"]):.2f} und {D(x["max_pct"]):.2f} Prozent'
                self.assertIn(phrase.replace(".",","),german)
        isr, = [x for x in rows("extension/joint.csv") if x["country"]=="ISR"]
        for name in ("min_uniform_lo","min_uniform_hi","min_flex_lo","min_flex_hi","max_change_lo","max_change_hi"):
            self.assertIn(f'{D(isr[name]):.5f}',TEXT,name)


if __name__=="__main__":
    unittest.main()
