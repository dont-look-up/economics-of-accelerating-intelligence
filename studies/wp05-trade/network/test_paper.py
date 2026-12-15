"""Check all seven table bodies in the English manuscript against the numerical files."""
from fractions import Fraction as F
from itertools import product
import re
import unittest

from network import BASE, read, source, quantity

TEX = (BASE/'paper.tex').read_text(encoding='utf-8')


def fmt(value,digits):
    return f"{float(value):,.{digits}f}"


def extract():
    content = re.findall(r'\\begin\{tabular\*\}.*?\\midrule\s*(.*?)\\bottomrule',TEX,re.S)
    tables = []
    for body in content:
        for old,new in [(r'\midrule',''),(r'\quad',''),('$',''),(r'\%','%'),
                        ('{,}',','),(r'\textbf',''),('{',''),('}','')]:
            body = body.replace(old,new)
        tables.append([[' '.join(a.split()) for a in row.split('&')]
                      for row in body.split(r'\\') if row.strip()])
    return tables


def rows(name):
    return read(name+'.csv')


def get(name,**filters):
    candidates = [r for r in rows(name) if all(r[k]==str(v) for k,v in filters.items())]
    if len(candidates)!=1:
        raise AssertionError((name,filters))
    return candidates[0]


class Paper(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.one,cls.two,cls.three,cls.four,cls.five,cls.six,cls.seven = extract()

    def test_margins_table(self):
        references = [('All activities','total'),('US destination','US'),('UK destination','UK'),
                      ('Remaining destinations','rest'),('BPO, final estimate','BPO'),
                      ('BPO, reporting companies','respondent_bpo'), ('Computer services','computer'),
                      ('Off-site delivery','offsite'), ('Cross-border supply (Mode 1)','mode1')]
        obs = list(map(source,rows('margins')))
        self.assertEqual(self.one, [[label]+[fmt(r[k],int(i>=2)) for i,r in enumerate(obs)]
                                     for label,k in references])

    def test_bound_table(self):
        references = [('US, Mode 1','US','mode1'), ('UK, Mode 1','UK','mode1'),
                      ('US + UK, Mode 1','combined','mode1'), ('US + UK, off-site','combined','offsite'),
                      ('US + UK, computer and off-site','combined','computer+offsite'),
                      ('US alone or US + UK, BPO','US','BPO')]
        expected = []
        for label, buyer, category in references:
            row = [label]
            for decimals,unit in enumerate(('INR_crore','USD_bn')):
                r = get('bounds',buyer=buyer,classification=category,unit=unit)
                for k in ('min_change','max_change'):
                    row.append(fmt(r[k],decimals))
                    if category=='BPO':
                        self.assertEqual(r[k],get('bounds',buyer='combined',classification='BPO',unit=unit)[k])
            expected.append(row)
        self.assertEqual(self.two,expected)

    def test_affiliate_table(self):
        targets = list(product(('local','to_India'),('2024-25','2025-26')))
        expected = []
        for host in ('US','UK'):
            expected.append([host+' share, %']+[fmt(get('affiliate_comparison',host=host,period=p,
                                                          flow=f)['share_pct'],2) for f,p in targets])
        totals = [sum(F(r['INR_crore']) for r in rows('affiliate_comparison')
                      if r['flow']==f and r['period']==p) for f,p in targets]
        expected.append([r'All hosts, \unit']+[fmt(x,0) for x in totals])
        self.assertEqual(self.three,expected)

    def test_factors_income_and_cutoffs(self):
        four,five,seven = [],[],[]
        for code,pattern,description in [('diffusion','A','Expansion in all markets'),
                                         ('dominance','B','US contraction and growth elsewhere')]:
            factors = [fmt(F(v,100),2) for v in quantity[code]]
            for fee in (8,20):
                r = get('sensitivity',demand=code,fee=fee,cap='1.00000000',margin='0.60000000',
                        owner='1.00000000',sort='common')
                if fee==8:
                    four.append([pattern+' '+description]+factors+[fmt(r['order_factor'],4)])
                fields = ('delta_gross','delta_wages','resident_theta0','resident_theta1')
                five.append([pattern,str(fee)]+[fmt(r[k],2) for k in fields]+[fmt(r['break_even_theta'],3)])
                d = get('decisions',pattern=pattern,fee=fee,separate=0,probe='base')
                adopt = get('decisions',pattern=pattern,fee=fee,separate=0,probe='benchmark')
                seven.append([pattern,str(fee),fmt(d['bundle_gain_needed_pct'],2)+'%',
                              fmt(d['bundle_retirement_needed'],2),'Yes' if adopt['US']=='1' else 'No'])
        self.assertEqual(self.four,four)
        self.assertEqual(self.five,five)
        self.assertEqual(self.seven,seven)

    def test_contract_table(self):
        expected = []
        for split,label in enumerate(('All three','UK and remaining markets only')):
            b = get('decisions',pattern='B',fee=8,probe='base',separate=split)
            fields = ('private_gain','delta_wages','delta_Y_stake','delta_Y_full')
            expected.append([label]+[f'{float(b[k]):+.2f}' for k in fields])
        self.assertEqual(self.six,expected)

    def test_plotted_zero_crossings(self):
        for field in ('A_low','B_high'):
            candidates = [r for r in rows('frontier') if F(r[field])==0]
            r, = candidates
            mark = '('+r['cap_pct']+',0)'
            self.assertIn(mark,TEX)
            self.assertIn(fmt(r['cap_pct'],2)+r'\%',TEX)
        self.assertEqual(TEX.count('{frontier.csv}'),4)

    def test_german_summary_tables(self):
        de = (BASE/'summary_de.md').read_text(encoding='utf-8')
        lines = [r.split('|')[1:-1] for r in de.splitlines() if r.startswith('|')]
        self.assertEqual(len(lines),10)
        def render(english):
            value = float(english.replace(',',''))
            signs = '+' if value>0 else '−'
            return signs+english.lstrip('+-').translate(str.maketrans(',.','.,'))
        def pair(a,b):
            return render(a)+' bis '+render(b)
        for pos,idx in zip((2,3,4,5),(0,1,2,5)):
            _,a,b,c,d = self.two[idx]
            self.assertEqual(lines[pos][1:],[pair(a,b),pair(c,d)])
        for pos,(_,a,b,c,d) in enumerate(self.six,start=8):
            self.assertEqual(lines[pos][1:],[render(a),render(b),pair(c,d)])
        for symbol in ('94,78 %','30.820','32.517','83 Milliarden Rupien','42,86 %','5.172'):
            self.assertIn(symbol,de)

    def test_reviewed_claim_links(self):
        claims = rows('claims')
        expected = {f'T3.{i}' for i in range(1,14)}
        self.assertEqual({r['claim_id'] for r in claims},expected)
        self.assertEqual(len(claims),len(expected))
        for claim in claims:
            self.assertIn(claim['claim_id']+r' \enspace',TEX)
            self.assertTrue(all(claim.values()))
            for field in ('implementation','reproduction'):
                for name in claim[field].split():
                    self.assertTrue((BASE/name).is_file(),name)
        search_log = rows('searches')
        self.assertEqual((len(search_log),sum(int(r['returned']) for r in search_log)), (15,119))


if __name__ == '__main__':
    unittest.main()
