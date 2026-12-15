import copy
import unittest
from fractions import Fraction as F
import audit


class Arithmetic(unittest.TestCase):
    def setUp(self):
        self.inputs = audit.inputs()
        self.s = self.inputs["synthetic"]
        self.r = audit.compute(self.inputs)

    def test_swiss_levels_and_signs(self):
        c = self.r["P01"]
        self.assertEqual([round(2*row["net_chf_case"]) for row in c["rounded_table9"]],
                         [-99830, -84800, -119035, -12155])
        self.assertAlmostEqual(c["break_even_days"], float(F(159300, 25*167)))
        self.assertAlmostEqual(c["table3_net_chf_case"], -50082)
        self.assertTrue(all(t < 0 for t in c["table3_net_normal95_chf_case"]))
        self.assertAlmostEqual(c["rounded_table9"][0]["net_chf_million"],-392.182155)

    def test_small_and_large_transcription_differences(self):
        d=copy.deepcopy(self.inputs["P01"])
        d["published_savings_case"][0]+=1
        audit.swiss(d)
        d["published_savings_case"][0]+=1
        with self.assertRaises(ValueError):
            audit.swiss(d)

    def test_voucher_users_and_displacement(self):
        j=self.r["P04"]
        self.assertEqual((j["recorded_users"],j["recorded_months"]),(300,1620))
        self.assertEqual(j["residual_months_if_full_payments"],6)
        totals=j["cost_jd_per_net_month_scenarios"]
        self.assertAlmostEqual(totals[2]["jd"], float(F(243900*10,598*11)))
        self.assertAlmostEqual(j["employment_effects_pp"][2],1.5)
        with self.assertRaises(ValueError):
            audit.jordan(self.inputs["P04"],[1])
        self.inputs["P04"]["outlay_jd"]+=150
        with self.assertRaises(ValueError):
            audit.jordan(self.inputs["P04"],[0])

    def test_earnings_and_aggregate_hours(self):
        self.assertAlmostEqual(self.r["P05"][1]["effect_pct_control"],100*26825/220126)
        self.assertAlmostEqual(self.r["P07"]["sum_h"], 61.92)
        self.assertAlmostEqual(self.r["P07"]["normal95_h"][0], -70.968)
        self.assertAlmostEqual(self.r["P08"]["annual_offer_difference_usd"],11400)
        self.assertAlmostEqual(self.r["P08"]["pooled_normal95_pp"][1],-0.868)
        self.assertAlmostEqual(self.r["P11"]["employment_pp"][2],3.3)
        self.inputs["P07"]["hours_wage_nonagself_agself"][-1] += 1
        with self.assertRaises(ValueError):
            audit.work(self.inputs)

    def test_draw_index_and_shock(self):
        f=self.r["P10"]
        self.assertAlmostEqual(f["draw_usd_million"],3996.871)
        self.assertAlmostEqual(f["early_minus_correct_usd_million"],(64877.8-84675.5)/100)
        for row in f["synthetic_path"]:
            weight = min(5, max(0,row["year"]-1))
            self.assertAlmostEqual(row["smoothed_draw"],5-.3*weight)
        self.s["fund_shock"]=0
        for row in audit.alaska(self.inputs["P10"],self.s)["synthetic_path"]:
            self.assertEqual(row["smoothed_draw"],row["current_draw"])

    def test_tax_and_government_counterpart(self):
        t=self.r["R_synthetic"]
        self.assertAlmostEqual(t["immediate_npv"],4/3)
        for row in t["deferred"]:
            self.assertAlmostEqual(row["npv"]+row["pv_tax"],t["pretax_npv"])
            self.assertEqual(row["npv"]>0,row["minimum_receipt"]<107)
        self.assertLess(t["deferred"][0]["npv"],0)
        self.assertAlmostEqual(t["deferred"][2]["npv"],4/3)
        self.assertLess(t["deferred"][3]["npv"],0)
        self.assertGreater(t["deferred"][4]["npv"],t["pretax_npv"])
        for receipt in (0,100,105,110,200):
            self.s["receipt"]=receipt
            for rate in (0,.2,.6,.95):
                self.s["tax"]=rate
                out=audit.rent(self.s)
                self.assertAlmostEqual(out["immediate_npv"],(1-rate)*out["pretax_npv"])
                self.assertAlmostEqual(out["deferred"][2]["npv"],out["immediate_npv"])

    def test_sharing_constraint_and_no_residual(self):
        for row in self.r["X_synthetic"]:
            self.assertEqual(row["feasible"],row["required_residual_share"]<=1)
            self.assertEqual(row["feasible"],row["minimum_collection"]<=row["collection"])
        self.assertAlmostEqual(self.r["X_synthetic"][3]["gap_if_all_residual_sent"],3.9)
        self.s.update({"collection_share":[.3],"donor_commitment":[6]})
        r=audit.sharing(self.s)[0]
        self.assertIsNone(r["required_residual_share"])
        self.assertFalse(r["feasible"])
        self.s["collection_share"]=[.1]
        with self.assertRaises(ValueError):
            audit.sharing(self.s)

    def test_delay_and_long_horizon(self):
        for h in (6,12,24,60,120,240):
            for d in range(h):
                paths=audit.delay(h,d)
                self.assertAlmostEqual(paths["completion_at_old_end_if_shifted"] *
                                       paths["compressed_over_uniform_peak"],1)
        for d in (-1,12,25):
            with self.assertRaises(ValueError):
                audit.delay(12,d)

    def test_supplement(self):
        f=self.r["followup"]
        self.assertEqual(f["calendar_discrepancy_months"],12)
        self.assertEqual(f["printed_calendar_inclusive"],28)
        self.assertAlmostEqual(f["experience_months_table4"],2.153)
        self.assertAlmostEqual(f["jd_per_added_month_table4"],243900000/(2153*598))
        self.assertEqual([x["net_either_schedule"] for x in f["schedule_identity"]],[100,150,200,250])
        self.assertAlmostEqual(f["upper_break_even_chf_day"]*25*37.80828,159300)
        self.assertAlmostEqual(f["hours_to_headcount_change_pct"][1],-100/18)

    def test_corpus(self):
        r=audit.verify_records()
        self.assertEqual((r["families"],r["instruments"],r["sources"]),(14,18,32))
        self.assertEqual((r["queries"],r["returned"],r["repeat_urls"]),(71,345,71))
        for path in ("inputs.json","checks.json"):
            self.assertTrue((audit.HERE/path).is_file())
        self.assertEqual(audit.render(self.r),(audit.HERE/"checks.json").read_text(encoding="utf-8"))


if __name__=="__main__":
    unittest.main()
