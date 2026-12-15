"""Exploratory, explicit candidate rosters. None are inferred by subset search."""
from cohorts import EU, G7, Frame
from common import require, read, code, INPUT, make, dec, F

FY26 = dict(CRI='Upper middle', CPV='Lower middle', WSM='Lower middle', NAM='Upper middle')
FY27 = dict(JOR='Lower middle', FSM='Lower middle', PHL='Lower middle',
            LKA='Lower middle', VNM='Lower middle', TGO='Low')
# Group claims are restricted to the 189-area model frame.
BRICS5 = set('BRA CHN IND RUS ZAF'.split())
BRICS9 = BRICS5 | set('EGY ETH IRN ARE'.split())
G19 = set('ARG AUS BRA CAN CHN FRA DEU IND IDN ITA JPN KOR MEX RUS SAU ZAF TUR GBR USA'.split())
APEC = set('AUS BRN CAN CHL CHN HKG IDN JPN KOR MYS MEX NZL PNG PER PHL RUS SGP TWN THA USA VNM'.split())
ASEAN = set('BRN KHM IDN LAO MYS MMR PHL SGP THA VNM'.split())
LEAGUE = set('DZA BHR COM DJI EGY IRQ JOR KWT LBN LBY MRT MAR OMN PSE QAT SAU SOM SDN SYR TUN ARE YEM'.split())
CARICOM = set('ATG BHS BRB BLZ DMA GRD GUY HTI JAM MSR KNA LCA VCT SUR TTO'.split())
POLITICAL = {'X82', 'X83', 'X84', 'X85', 'X87', 'X88', 'X89', 'X90', 'X91', 'X92', 'X97'}


def income(c, variant):
    live = {r['code']: r['income'] for r in read(INPUT/'live.csv')}
    require(set(live) == set(c.detail), 'ILO membership')
    if variant == 'live':
        return live
    out = {k: c.area.get(k, {}).get('wdi_income_group', '').replace(' income', '') for k in c.detail}
    out.update(TWN='High', ESH='Lower middle')
    if variant in ('FY25', 'FY25V'):
        for k, grade in {**FY26, **FY27}.items():
            if k in out:
                out[k] = grade
    if variant == 'FY25V':
        out['VEN'] = live['VEN']
    require(set(out.values()) == {'High', 'Low', 'Upper middle', 'Lower middle'}, 'income labels')
    return out


def members(c, variant, enlarged=False, plus_eu=False):
    labels = income(c, variant)
    world = set(c.detail)
    def combined(*ids):
        return set().union(*(c.roster['X'+str(ix)] for ix in ids))
    geo = dict(c.groups)
    geo.update({'World': world, 'Africa': combined(10, 17, 18, 19, 20),
                'Sub-Saharan Africa': combined(17, 18, 19, 20),
                'Americas': combined(31, 32, 33, 34),
                'Latin America and the Caribbean': combined(31, 32, 33),
                'Asia and the Pacific': combined(45, 54, 55, 56),
                'South-Eastern Asia and the Pacific': combined(54, 55),
                'Europe and Central Asia': combined(67, 68, 69, 70, 74, 79),
                'Northern, Southern and Western Europe': combined(67, 68, 69),
                'Central and Western Asia': combined(74, 79)})
    brics = BRICS9 if enlarged else BRICS5
    hard = {'X98': world - {'CHN', 'IND'}, 'X82': EU | {'GBR'}, 'X83': G19 | (EU if plus_eu else set()),
            'X84': ASEAN, 'X85': brics, 'X87': world-brics, 'X88': G7,
            'X89': combined(10, 36), 'X90': LEAGUE, 'X91': CARICOM, 'X92': EU, 'X97': APEC}
    out = {}
    for d, row in c.model.items():
        if not row['I']:
            continue
        if d in hard:
            out[d] = hard[d] & world
        else:
            area, _, grade = row['name'].partition(': ')
            if not grade:
                out[d] = set(geo[area])
                continue
            group, _, excluded = grade.partition(' excluding ')
            group = group.replace(' income', '').replace('-', ' ')
            out[d] = {k for k in geo[area] if labels[k] == group}
            if excluded:
                out[d] -= {'India': {'IND'}, 'China': {'CHN'}}[excluded]
        require(out[d] and out[d] <= world, 'unusable set ' + d)
    return out


def check(c, subset, area, field):
    # Necessary marginal closure test. Hold back any unpublished country level.
    val = lambda k: int(c.model[k][field])
    target = val(area)
    direct = sum(val(k) for k in subset if k in c.model)
    anonymous = 0
    margin = F(1 + sum(k in c.model for k in subset), 2)
    wiggle = False
    for d, ks in c.roster.items():
        unseen = ks - c.model.keys()
        if not unseen or not subset & unseen:
            continue
        balance = val(d) - sum(val(k) for k in ks if k in c.model)
        radius = F(1 + len(ks) - len(unseen), 2)
        margin += radius
        if unseen <= subset:
            anonymous += balance
        else:
            wiggle = True
    gap = target - direct - anonymous
    return gap, margin, not wiggle and abs(gap) <= margin


if __name__ == '__main__':
    f = Frame()
    for t in ['live', 'modern', 'FY25', 'FY25V']:
        x = members(f, t)
        print(t, 'not certified by three checks')
        for d, s in x.items():
            if not all(check(f, s, d, col)[2] for col in ['E', 'Unemployed', 'youthE']):
                print(d, ','.join(str(check(f, s, d, col)[0]) for col in ['E', 'Unemployed', 'youthE']),end=' / ')
        print()
    for test in ['X83', 'X85', 'X87']:
        print('expanded', test, check(f, members(f, 'FY25V', True, True)[test], test, 'E'))
