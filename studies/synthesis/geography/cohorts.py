"""Named geography, source availability and the independent order of gates."""
from itertools import combinations
from collections import defaultdict
from common import INPUT, F, SIGMAS, require, read, index

MASSES = ('population', 'employment', 'gdp')
PRIMARY = 'AXTU'
EU = set('AUT BEL BGR HRV CYP CZE DNK EST FIN FRA DEU GRC HUN IRL ITA LVA LTU LUX MLT NLD POL PRT ROU SVK SVN ESP SWE'.split())
G7 = set('CAN FRA DEU ITA JPN GBR USA'.split())
CORE3 = {'USA', 'CHN', 'IND'}


def records(name):
    return read(INPUT / (name + '.csv'))


def subsets(letters):
    for n in range(len(letters) + 1):
        for parts in combinations(letters, n):
            yield ''.join(parts) or 'all'


class Frame:
    def __init__(self):
        a = index(records('areas'))
        world = a.pop('WLD')
        self.area = a
        self.world = {r['mass']: F(r['world']) for r in records('world')}
        require(all(self.world[key] == F(world[key]) for key in MASSES), 'WLD disagreement')
        self.mass = {m: {k: F(r[m]) for k, r in a.items() if r[m] != ''} for m in MASSES}
        self.model = index(records('model'))
        self.modern = {r['code']: int(r['persons']) for r in records('modern')}
        self.roster = {r['area']: frozenset(r['members'].split()) for r in records('roster')}
        self.detail = {k: p for p, ks in self.roster.items() for k in ks}
        require(len(self.detail) == sum(map(len, self.roster.values())) == 189, 'ILO roster')
        require(self.world['employment'] == self.modern['X01'], 'ILO world')
        require({k: self.modern[k] for k in self.detail if k in self.modern} ==
                self.mass['employment'], 'modern labels and levels')
        self.groups = {r['region']: self.roster[r['area']] for r in records('roster')}
        for r in records('roster'):
            require(self.model[r['area']]['name'] == r['region'], 'regional name')
        self.X = index(records('exposure'))
        self.H = index(records('history'))
        self.io = defaultdict(dict)
        for row in records('origins'):
            ys = int(row['year']), int(row['sigma'])
            self.io[ys][row['code']] = {v: F(row[v]) if row[v] else None for v in ('pay', 'emp')}
        require(set(self.io) == {(y, s) for y in (2019, 2022) for s in SIGMAS}, 'years/sigmas')
        self.trade = set(self.io[2022, 0]) - {'ROW'}
        for (y, s), by in self.io.items():
            require(set(by) == self.trade | {'ROW'}, 'stable trade universe')
            require(by['ROW'] == dict(pay=None, emp=None), 'ROW coverage')
            for k in by:
                for v in ('emp', 'pay'):
                    require((by[k][v] is None) == (self.io[y, 0][k][v] is None),
                            'variable coverage inside one year')
        self.codes = set(a) | set(self.detail) | set(self.X) | set(self.H) | self.trade
        require(not {'WLD', 'ROW', 'CHA', 'KOS'} & self.codes and
                not any(self.codes & {k for k in self.model if self.model[k]['I']}), 'double count')
        self.nat = {q: {} for q in ('U', 'injury', 'informal')}
        for r in records('benefits') + records('informality'):
            key, t, value = r['code'], int(r['year']), F(r['pct'])
            require(2019 <= t <= 2024 and 0 <= value <= 100, 'national reference')
            table = self.nat[r['item']]
            if key not in table or t > table[key][0]:
                table[key] = (t, value)
        self.gate = {
            'A': {k for k in a if a[k]['A'] == '1'},
            'X': {k for k, row in self.X.items() if row['quality'] != 'low'},
            'T': {k for k in self.trade if self.io[2022, 0][k]['emp'] is not None},
            'U': set(self.nat['U']) & self.codes, 'H': set(self.H)}
        self.samples = {s: self.intersect(s) for s in subsets(PRIMARY + 'H')}
        self.main = self.samples[PRIMARY]
        self.drops = {k: {k} for k in sorted(CORE3 | {'MAR'})}
        self.leaders = {}
        for key, by in self.mass.items():
            self.leaders[key] = sorted(by, key=lambda k: (-by[k], k))[:4]
            for k in self.leaders[key]:
                self.drops[k] = {k}
        self.drops.update(three=CORE3, G7=G7)
        self.strict = {
            'Aclean': self.gate['A'] - {k for k in a if a[k]['shared_earlier'] == '1'},
            'Xrecent': {k for k in self.gate['X'] if 2019 <= int(self.X[k]['year']) <= 2025},
            'Urecent': {k for k, v in self.nat['U'].items() if v[0] >= 2022}}
        self.alternatives = {k: self.main & group for k, group in self.strict.items()}
        self.alternatives.update(
            strict=self.main.intersection(*self.strict.values()),
            Xwide=self.samples['ATU'] & set(self.X),
            informal=self.main & set(self.nat['informal']),
            informal24=self.main & {k for k, v in self.nat['informal'].items() if v[0] == 2024})

    def intersect(self, name):
        if name == 'all':
            return set(self.codes)
        return self.codes.intersection(*(self.gate[k] for k in name))

    def masks(self):
        return {**self.samples, **self.alternatives,
                **{'omit_' + k: self.main - grp for k, grp in self.drops.items()}}

    def amount(self, group, mass):
        if mass == 'count':
            return len(group)
        return sum((self.mass[mass].get(k, 0) for k in sorted(group)), F(0))

    def rank(self, group, field='employment'):
        by = self.mass[field]
        return min(group & set(by), key=lambda k: (-by[k], k), default='')
