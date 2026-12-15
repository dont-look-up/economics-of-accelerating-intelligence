import unittest
import csv
from analyze import read, contrasts


class Check(unittest.TestCase):
    def test_cells(self):
        x=read()
        self.assertEqual(len(x),248)
        self.assertEqual(x['2021-11']['y_code'],58)
        self.assertEqual(x['2022-11']['y_helc'],32)
        self.assertEqual(x['2026-08']['y_le'],33)
        self.assertEqual(contrasts(x['2022-11'],x['2026-08'],'m','helc'),(.5,-.1,.6))

    def test_contrasts(self):
        d=read()
        with open("contrasts.csv") as f:
            rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),150)
        for row in rows:
            a,b=d[row['start']],d[row['end']]
            k=row['group']
            z=row['reference']
            def delta(g):
                return b['y_'+g]-a['y_'+g]-b[z+'_'+g]+a[z+'_'+g]
            self.assertEqual(float(row['difference_pp']),(delta(k)-delta('le'))/10)

    def test_stress(self):
        with open('composition.csv') as f:
            rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),60)
        d=read()
        for row in rows:
            k='y_'+row['group']
            h0,h1=d['2022-11'][k]/10,d['2026-08'][k]/10
            x=float(row['change_component_pp'])
            self.assertTrue(-h0<=x<=h1)
            self.assertAlmostEqual(float(row['break_even_end_pct'])*h1/100,
                                   h0*float(row['initial_share_pct'])/100,places=5)
